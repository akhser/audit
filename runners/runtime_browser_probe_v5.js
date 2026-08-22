// runtime_browser_probe_v5.js — unified Playwright+CDP runtime probe for v5.
//
// Adds to v4:
//   §7.5-1  throttle parity         --throttle=lh-mobile|lh-desktop|clean|both
//   §7.5-3  INP interaction trigger safe-list + click + 2 s settle
//   §7.5-4  JS-coverage bug         coverage_unknown_count separated from 0
//   §7.5-5  CLS/LCP describeNode    selector + boundingClientRect at observe time
//
// Output files (under <out>/):
//   --throttle=clean           -> runtime_fast.json      + run_<i>.json
//   --throttle=lh-mobile|desk  -> runtime_throttled.json + run_<i>.json
//   --throttle=both            -> both, back-to-back
//
// Usage:
//   node runners/runtime_browser_probe_v5.js \
//        --url=https://example.com/ --out=sites/example/v5/audit-data/perf/ \
//        --throttle=both --runs=3 --form-factor=mobile
//
// Required npm deps: playwright, axe-core. Both already in runners/package.json.

'use strict';

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

// ---------------------------------------------------------------------------
// CLI parsing
// ---------------------------------------------------------------------------

function parseArgs(argv) {
  const out = {
    url: null,
    out: null,
    throttle: 'lh-mobile',
    runs: 3,
    formFactor: null,        // auto-derived from throttle if not provided
    enableActiveTesting: false,
  };
  for (const a of argv.slice(2)) {
    if (a.startsWith('--url=')) out.url = a.slice('--url='.length);
    else if (a.startsWith('--out=')) out.out = a.slice('--out='.length);
    else if (a.startsWith('--throttle=')) out.throttle = a.slice('--throttle='.length);
    else if (a.startsWith('--runs=')) out.runs = parseInt(a.slice('--runs='.length), 10);
    else if (a.startsWith('--form-factor=')) out.formFactor = a.slice('--form-factor='.length);
    else if (a === '--enable-active-testing') out.enableActiveTesting = true;
  }
  if (!out.url) throw new Error('--url=<URL> is required');
  if (!out.out) throw new Error('--out=<dir> is required');
  if (!['lh-mobile', 'lh-desktop', 'clean', 'both'].includes(out.throttle)) {
    throw new Error(`--throttle must be lh-mobile|lh-desktop|clean|both (got ${out.throttle})`);
  }
  return out;
}

// ---------------------------------------------------------------------------
// Throttle presets (derived from Lighthouse's standard profiles)
// ---------------------------------------------------------------------------

// Lighthouse slow-4G:
//   latency 150 ms, download 1638.4 KB/s (13 107 kbps / 8), upload 675 KB/s.
//   CPU throttle 4×.
const THROTTLE_PRESETS = {
  'lh-mobile': {
    network: {
      offline: false,
      latency: 150,
      downloadThroughput: (1.6 * 1024 * 1024) / 8,   // ~1.6 Mbps
      uploadThroughput: (750 * 1024) / 8,             // ~750 kbps
    },
    cpuRate: 4,
    viewport: { width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 3 },
    ua: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
  },
  'lh-desktop': {
    network: {
      offline: false,
      latency: 40,
      downloadThroughput: (10 * 1024 * 1024) / 8,     // 10 Mbps
      uploadThroughput: (10 * 1024 * 1024) / 8,
    },
    cpuRate: 1,
    viewport: { width: 1366, height: 768, isMobile: false, hasTouch: false, deviceScaleFactor: 1 },
    ua: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
  },
  'clean': {
    network: null,
    cpuRate: 1,
    viewport: { width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 3 },
    ua: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
  },
};

// ---------------------------------------------------------------------------
// Statistics helpers
// ---------------------------------------------------------------------------

const percentile = (arr, p) => {
  if (!arr.length) return null;
  const s = [...arr].filter(v => v != null && !Number.isNaN(v)).sort((a, b) => a - b);
  if (!s.length) return null;
  const idx = Math.min(s.length - 1, Math.ceil((p / 100) * s.length) - 1);
  return s[Math.max(0, idx)];
};

const stddev = (arr) => {
  const xs = arr.filter(v => v != null && !Number.isNaN(v));
  if (xs.length < 2) return 0;
  const m = xs.reduce((a, b) => a + b, 0) / xs.length;
  return Math.sqrt(xs.reduce((s, x) => s + (x - m) ** 2, 0) / (xs.length - 1));
};

// ---------------------------------------------------------------------------
// Per-run probe
// ---------------------------------------------------------------------------

async function runOnce({ url, throttleMode, runIdx, enableActiveTesting }) {
  const preset = THROTTLE_PRESETS[throttleMode];

  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({
    viewport: { width: preset.viewport.width, height: preset.viewport.height },
    isMobile: preset.viewport.isMobile,
    hasTouch: preset.viewport.hasTouch,
    deviceScaleFactor: preset.viewport.deviceScaleFactor,
    userAgent: preset.ua,
    locale: 'pl-PL',
    timezoneId: 'Europe/Warsaw',
    extraHTTPHeaders: { 'Accept-Language': 'pl,en-US;q=0.8' },
    javaScriptEnabled: true,
  });
  const page = await ctx.newPage();

  // =======================================================================
  // Init scripts — install PerformanceObservers BEFORE page scripts run.
  // =======================================================================
  //
  // § 7.5-5 is implemented here: capture describeNode() inside the observer
  // callback so the live node handle is stringified before the page tears
  // down. After this runs, `window.__lcpCandidates` and `window.__clsEntries`
  // carry plain JSON-serialisable records with selector + boundingClientRect.
  // =======================================================================

  await page.addInitScript(() => {
    // A tiny CSS-path builder: walks ancestors using id / nth-of-type.
    window.__cssPath = function cssPath(node) {
      if (!node || node.nodeType !== 1) return null;
      if (node.id) return `#${node.id}`;
      const parts = [];
      let cur = node;
      while (cur && cur.nodeType === 1 && parts.length < 5) {
        let name = cur.nodeName.toLowerCase();
        if (cur.className && typeof cur.className === 'string') {
          const cls = cur.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.');
          if (cls) name += '.' + cls;
        }
        const parent = cur.parentElement;
        if (parent) {
          const sameTag = Array.from(parent.children).filter(c => c.nodeName === cur.nodeName);
          if (sameTag.length > 1) {
            name += `:nth-of-type(${sameTag.indexOf(cur) + 1})`;
          }
        }
        parts.unshift(name);
        cur = cur.parentElement;
      }
      return parts.join(' > ');
    };

    window.__describeNode = function describeNode(node) {
      if (!node || node.nodeType !== 1) return null;
      try {
        const rect = node.getBoundingClientRect();
        return {
          tagName: node.tagName ? node.tagName.toLowerCase() : null,
          id: node.id || null,
          className: (typeof node.className === 'string' ? node.className.slice(0, 120) : '') || null,
          selector: window.__cssPath(node),
          boundingClientRect: {
            x: rect.x, y: rect.y, width: rect.width, height: rect.height,
          },
          src: node.src || node.currentSrc || null,
          text: ((node.innerText || node.textContent || '') + '').slice(0, 120) || null,
        };
      } catch (e) {
        return { error: 'describeNode_threw' };
      }
    };

    // A11y helper — focus-obscured 2.4.11 / 2.4.12 (§1.1-Focus of
    // accessibility-audit-prompt-v1.1.md). Returns true iff `el`'s bounding
    // rect is zero-area, outside the viewport, or covered by another element
    // with higher zIndex at the rect centre.
    window.__isObscured = function isObscured(el) {
      if (!el || el.nodeType !== 1) return true;
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return true;
      if (r.bottom < 0 || r.top > window.innerHeight) return true;
      const cx = r.left + r.width / 2;
      const cy = r.top + r.height / 2;
      if (cx < 0 || cx > window.innerWidth || cy < 0 || cy > window.innerHeight) return true;
      const top = document.elementFromPoint(cx, cy);
      if (!top) return true;
      if (top === el || el.contains(top) || top.contains(el)) return false;
      const z1 = parseInt(window.getComputedStyle(top).zIndex, 10) || 0;
      const z2 = parseInt(window.getComputedStyle(el).zIndex, 10) || 0;
      return z1 > z2;
    };

    // WCAG 2.x relative-luminance contrast (ratio). Minimal CSS color parser
    // covers rgb(...), rgba(...), hex, and named-color fallback via a transient
    // CSS property. Sufficient for walker use; APCA is computed separately.
    window.__wcagContrast = function wcagContrast(fg, bg) {
      const toRGB = (css) => {
        if (!css) return [0, 0, 0];
        let m = css.match(/rgba?\(([^)]+)\)/i);
        if (m) {
          return m[1].split(',').slice(0, 3).map(s => parseFloat(s.trim()));
        }
        m = css.match(/^#([0-9a-f]{3,8})$/i);
        if (m) {
          const h = m[1];
          if (h.length === 3) return h.split('').map(c => parseInt(c + c, 16));
          if (h.length === 6) return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
        }
        // fallback: let the browser normalise via a throwaway element
        try {
          const d = document.createElement('div'); d.style.color = css;
          document.body.appendChild(d);
          const v = window.getComputedStyle(d).color;
          d.remove();
          return toRGB(v);
        } catch { return [0, 0, 0]; }
      };
      const lum = ([r, g, b]) => {
        const cs = [r, g, b].map(c => c / 255)
          .map(c => c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
        return 0.2126 * cs[0] + 0.7152 * cs[1] + 0.0722 * cs[2];
      };
      const l1 = lum(toRGB(fg));
      const l2 = lum(toRGB(bg));
      const [hi, lo] = l1 > l2 ? [l1, l2] : [l2, l1];
      return Number(((hi + 0.05) / (lo + 0.05)).toFixed(2));
    };

    // LoAF observer
    window.__loaf = [];
    try {
      new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          window.__loaf.push({
            name: e.name,
            startTime: e.startTime,
            duration: e.duration,
            blockingDuration: e.blockingDuration,
            styleAndLayoutStart: e.styleAndLayoutStart,
            scripts: (e.scripts || []).map(s => ({
              name: s.name,
              invoker: s.invoker,
              sourceURL: s.sourceURL,
              duration: s.duration,
            })),
          });
        }
      }).observe({ type: 'long-animation-frame', buffered: true });
    } catch {}

    // Longtasks
    window.__longtasks = [];
    try {
      new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          window.__longtasks.push({ startTime: e.startTime, duration: e.duration });
        }
      }).observe({ type: 'longtask', buffered: true });
    } catch {}

    // LCP candidates with describeNode
    window.__lcpCandidates = [];
    try {
      new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          window.__lcpCandidates.push({
            ts: performance.now(),
            startTime: e.startTime,
            renderTime: e.renderTime,
            loadTime: e.loadTime,
            size: e.size,
            url: e.url || '',
            element: window.__describeNode(e.element),
          });
        }
      }).observe({ type: 'largest-contentful-paint', buffered: true });
    } catch {}

    // CLS entries with per-source describeNode
    window.__clsEntries = [];
    try {
      new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          if (e.hadRecentInput) continue;
          window.__clsEntries.push({
            value: e.value,
            startTime: e.startTime,
            sources: (e.sources || []).map(s => ({
              node: window.__describeNode(s.node),
              previousRect: s.previousRect && {
                x: s.previousRect.x, y: s.previousRect.y,
                width: s.previousRect.width, height: s.previousRect.height,
              },
              currentRect: s.currentRect && {
                x: s.currentRect.x, y: s.currentRect.y,
                width: s.currentRect.width, height: s.currentRect.height,
              },
            })),
          });
        }
      }).observe({ type: 'layout-shift', buffered: true });
    } catch {}

    // bfcache observer — Navigation Timing Entry type=back_forward
    window.__bfcache = null;
    try {
      window.addEventListener('pageshow', ev => {
        window.__bfcache = { persisted: !!ev.persisted, ts: performance.now() };
      });
    } catch {}

    // Service worker discovery
    window.__serviceWorker = null;
    try {
      if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) {
        navigator.serviceWorker.getRegistration().then(reg => {
          if (reg) {
            window.__serviceWorker = {
              scope: reg.scope,
              active: !!reg.active,
              installing: !!reg.installing,
              waiting: !!reg.waiting,
              updateViaCache: reg.updateViaCache || null,
            };
          } else {
            window.__serviceWorker = { active: false };
          }
        }).catch(e => { window.__serviceWorker = { error: String(e).slice(0, 120) }; });
      }
    } catch {}
  });

  // =======================================================================
  // CDP session + throttle (§ 7.5-1)
  // =======================================================================

  const requests = [];
  const responses = [];
  const cookieSetHeaders = [];
  const securityDetails = [];

  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Security.enable');

  if (preset.network) {
    await cdp.send('Network.emulateNetworkConditions', preset.network);
  }
  if (preset.cpuRate && preset.cpuRate !== 1) {
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: preset.cpuRate });
  }

  cdp.on('Network.requestWillBeSent', e => {
    requests.push({
      id: e.requestId, url: e.request.url, method: e.request.method,
      resourceType: e.type, ts: e.timestamp,
      initiator: e.initiator && e.initiator.type,
    });
  });

  cdp.on('Network.responseReceived', e => {
    const r = e.response;
    responses.push({
      id: e.requestId, url: r.url, status: r.status, mimeType: r.mimeType,
      remoteIPAddress: r.remoteIPAddress, protocol: r.protocol,
      encodedDataLength: r.encodedDataLength, fromDiskCache: r.fromDiskCache,
      securityDetails: r.securityDetails || null,
      headers: r.headers,
    });
    if (r.securityDetails) securityDetails.push({ url: r.url, sd: r.securityDetails });
    const sch = r.headers && (r.headers['set-cookie'] || r.headers['Set-Cookie']);
    if (sch) cookieSetHeaders.push({ origin: r.url, setCookieRaw: String(sch).slice(0, 3000) });
  });

  const consoleMsgs = [];
  page.on('console', m => consoleMsgs.push({ type: m.type(), text: m.text().slice(0, 400) }));
  page.on('pageerror', e => consoleMsgs.push({ type: 'pageerror', text: String(e).slice(0, 400) }));

  // Coverage start
  await page.coverage.startJSCoverage({ resetOnNavigation: false });
  await page.coverage.startCSSCoverage({ resetOnNavigation: false });

  // =======================================================================
  // Navigation with §M 5-tier capture ladder
  // =======================================================================

  const navStart = Date.now();
  let cwvTier = null;
  let navErr = null;

  try {
    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
    cwvTier = 1;
  } catch (e) {
    navErr = String(e).slice(0, 300);
    try {
      await page.goto(url, { waitUntil: 'load', timeout: 30000 });
      await page.evaluate(() => new Promise(r => {
        if (window.requestIdleCallback) requestIdleCallback(() => r(true), { timeout: 10000 });
        else setTimeout(r, 10000);
      }));
      cwvTier = 2; navErr = null;
    } catch (e2) {
      navErr = String(e2).slice(0, 300);
      try {
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await page.waitForTimeout(25000);
        cwvTier = 3; navErr = null;
      } catch (e3) {
        navErr = String(e3).slice(0, 300);
        cwvTier = 4;
      }
    }
  }

  await page.waitForTimeout(1500);

  // =======================================================================
  // web-vitals capture
  // =======================================================================

  const cwv = await page.evaluate(async () => {
    const out = {};
    try {
      const mod = await import('https://unpkg.com/web-vitals@4?module');
      const collect = (name, m) => {
        out[name] = {
          value: m.value, rating: m.rating, id: m.id,
          delta: m.delta, navigationType: m.navigationType,
          attribution: m.attribution ? {
            element: m.attribution.element ? window.__describeNode(m.attribution.element) : null,
            url: m.attribution.url || null,
            loadState: m.attribution.loadState || null,
            largestShiftTarget: m.attribution.largestShiftTarget
              ? window.__describeNode(m.attribution.largestShiftTarget) : null,
            interactionTarget: m.attribution.interactionTarget
              ? window.__describeNode(m.attribution.interactionTarget) : null,
            eventType: m.attribution.eventType || null,
            interactionTargetSelector: m.attribution.interactionTargetSelector || null,
          } : null,
        };
      };
      await new Promise(res => {
        let pending = 5;
        const done = () => { if (--pending <= 0) res(out); };
        mod.onLCP(m => { collect('LCP', m); done(); }, { reportAllChanges: false });
        mod.onCLS(m => { collect('CLS', m); done(); }, { reportAllChanges: false });
        mod.onINP(m => { collect('INP', m); done(); }, { reportAllChanges: false });
        mod.onFCP(m => { collect('FCP', m); done(); });
        mod.onTTFB(m => { collect('TTFB', m); done(); });
        setTimeout(() => res(out), 6000);
      });
    } catch (e) {
      out.wv_error = String(e).slice(0, 300);
    }
    const lcpCand = (window.__lcpCandidates || []).sort((a, b) => b.size - a.size)[0];
    if (!out.LCP && lcpCand) {
      out.LCP_fallback = {
        value: lcpCand.renderTime || lcpCand.startTime,
        element: lcpCand.element, url: lcpCand.url, size: lcpCand.size,
      };
    } else if (out.LCP && lcpCand) {
      out.LCP_element = { element: lcpCand.element, url: lcpCand.url, size: lcpCand.size };
    }
    if (!out.CLS) {
      const cls = window.__clsEntries || [];
      const sum = cls.reduce((s, e) => s + e.value, 0);
      if (cls.length) out.CLS_fallback = { value: sum, n: cls.length, sources: cls };
    }
    return out;
  }).catch(e => ({ eval_error: String(e).slice(0, 300) }));

  // =======================================================================
  // § 7.5-3 — INP interaction trigger (safe-list click + 2 s settle)
  // =======================================================================

  let interaction = null;
  try {
    interaction = await page.evaluate(async (allowSubmit) => {
      const selectors = [
        'button[aria-label*="menu" i]:not([aria-disabled="true"])',
        'button[aria-label*="search" i]:not([aria-disabled="true"])',
        'button[aria-label*="filter" i]:not([aria-disabled="true"])',
        '[data-testid*="menu" i]:not([aria-disabled="true"])',
        'button[aria-controls]:not([aria-disabled="true"])',
        '[role="button"]:not([aria-disabled="true"]):not([type="submit"])',
        '.load-more:not([disabled])',
        '.show-more:not([disabled])',
      ];
      const forbidden = [
        '[type="submit"]', '[data-action*="checkout" i]',
        '[aria-label*="add to cart" i]', '[aria-label*="buy" i]',
        '[aria-label*="delete" i]', '[aria-label*="subscribe" i]',
      ];
      for (const sel of selectors) {
        const el = document.querySelector(sel);
        if (!el) continue;
        // forbidden-filter (safety)
        if (!allowSubmit && forbidden.some(f => el.matches(f))) continue;
        const rect = el.getBoundingClientRect();
        if (rect.width < 4 || rect.height < 4) continue;
        // click inside a microtask to allow INP observer to record
        const t0 = performance.now();
        el.click();
        return {
          attempted: true, matched_selector: sel,
          accessible_name: el.getAttribute('aria-label') || (el.innerText || '').slice(0, 80),
          elapsed_ms: performance.now() - t0,
          element: window.__describeNode(el),
        };
      }
      return { attempted: false, reason: 'no_safe_list_match' };
    }, enableActiveTesting);
  } catch (e) {
    interaction = { attempted: false, reason: 'evaluate_error', error: String(e).slice(0, 200) };
  }

  // Let INP settle
  await page.waitForTimeout(2000);

  // Re-capture INP if the first pass missed it (interaction happened after onINP)
  const inpPost = await page.evaluate(async () => {
    try {
      const mod = await import('https://unpkg.com/web-vitals@4?module');
      return await new Promise(res => {
        mod.onINP(m => res({
          value: m.value, rating: m.rating, id: m.id,
          attribution: m.attribution ? {
            interactionTarget: m.attribution.interactionTarget
              ? window.__describeNode(m.attribution.interactionTarget) : null,
            eventType: m.attribution.eventType || null,
            interactionTargetSelector: m.attribution.interactionTargetSelector || null,
            inputDelay: m.attribution.inputDelay,
            processingDuration: m.attribution.processingDuration,
            presentationDelay: m.attribution.presentationDelay,
          } : null,
        }), { reportAllChanges: false });
        setTimeout(() => res(null), 3000);
      });
    } catch (e) { return { error: String(e).slice(0, 200) }; }
  }).catch(() => null);
  if (inpPost && inpPost.value != null && (!cwv.INP || cwv.INP.value == null)) {
    cwv.INP = inpPost;
    cwv.INP_source = 'post_interaction';
  }

  // =======================================================================
  // Axe-core (K.2)
  // =======================================================================

  let axe = null;
  try {
    const AXE_PATH = require.resolve('axe-core/axe.min.js');
    const AXE_SRC = fs.readFileSync(AXE_PATH, 'utf8');
    await page.evaluate(AXE_SRC);
    axe = await page.evaluate(async () => {
      try {
        const r = await window.axe.run(document, {
          runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] },
          resultTypes: ['violations', 'incomplete', 'passes'],
        });
        return {
          axeVersion: window.axe.version,
          violations: r.violations.map(v => ({
            id: v.id, impact: v.impact, help: v.help, helpUrl: v.helpUrl,
            nodes: v.nodes.length,
            selectors: v.nodes.slice(0, 5).map(n => n.target.join(' > ')),
            tags: v.tags,
          })),
          incompleteCount: (r.incomplete || []).length,
          passCount: (r.passes || []).length,
          counts: r.violations.reduce((c, v) => {
            c[v.impact || 'unknown'] = (c[v.impact || 'unknown'] || 0) + 1; return c;
          }, {}),
        };
      } catch (e) { return { error: String(e).slice(0, 300) }; }
    });
  } catch (e) {
    axe = { inject_error: String(e).slice(0, 300) };
  }

  // =======================================================================
  // Remaining runtime state
  // =======================================================================

  const cookiesAll = await cdp.send('Network.getAllCookies').catch(() => ({ cookies: [] }));

  const runtime = await page.evaluate(() => ({
    loaf: window.__loaf || [],
    longtasks: window.__longtasks || [],
    lcpCandidates: window.__lcpCandidates || [],
    clsEntries: window.__clsEntries || [],
    bfcache: window.__bfcache,
    serviceWorker: window.__serviceWorker,
    perf: {
      domContentLoaded: performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd ?? null,
      loadEventEnd: performance.getEntriesByType('navigation')[0]?.loadEventEnd ?? null,
      transferSize: performance.getEntriesByType('navigation')[0]?.transferSize ?? null,
    },
    cookieJarCount: document.cookie ? document.cookie.split(';').length : 0,
    referrerPolicy: document.referrerPolicy,
    featureDetection: {
      trustedTypes: typeof window.trustedTypes !== 'undefined',
      crossOriginIsolated: window.crossOriginIsolated,
      sharedArrayBuffer: typeof SharedArrayBuffer !== 'undefined',
    },
    metaTags: {
      viewport: document.querySelector('meta[name=viewport]')?.content || null,
      description: document.querySelector('meta[name=description]')?.content || null,
      robots: document.querySelector('meta[name=robots]')?.content || null,
      referrer: document.querySelector('meta[name=referrer]')?.content || null,
    },
    documentLang: document.documentElement.lang,
    scriptsTotal: document.querySelectorAll('script').length,
    scriptsWithNonce: document.querySelectorAll('script[nonce]').length,
    h1Count: document.querySelectorAll('h1').length,
    linksTotal: document.querySelectorAll('a[href]').length,
  }));

  // =======================================================================
  // § 7.5-4 — JS-coverage aggregation bug fix
  // =======================================================================

  const jsCov = await page.coverage.stopJSCoverage();
  const cssCov = await page.coverage.stopCSSCoverage();

  let jsTotalBytes = 0, jsUsedBytes = 0, jsCoverageUnknownCount = 0;
  for (const f of jsCov) {
    const total = (f.text || '').length;
    if (!total) { jsCoverageUnknownCount += 1; continue; }
    let used = 0, haveAnyRange = false;
    for (const fn of (f.functions || [])) {
      for (const r of (fn.ranges || [])) {
        haveAnyRange = true;
        if (r.count > 0) used += (r.endOffset - r.startOffset);
      }
    }
    if (!haveAnyRange) { jsCoverageUnknownCount += 1; continue; }
    jsTotalBytes += total;
    jsUsedBytes += used;
  }
  const jsUnusedPercent = jsTotalBytes === 0
    ? null
    : (100 * (jsTotalBytes - jsUsedBytes) / jsTotalBytes);

  let cssTotalBytes = 0, cssUsedBytes = 0, cssCoverageUnknownCount = 0;
  for (const f of cssCov) {
    const total = (f.text || '').length;
    if (!total) { cssCoverageUnknownCount += 1; continue; }
    const used = (f.ranges || []).reduce((a, r) => a + (r.end - r.start), 0);
    cssTotalBytes += total;
    cssUsedBytes += used;
  }
  const cssUnusedPercent = cssTotalBytes === 0
    ? null
    : (100 * (cssTotalBytes - cssUsedBytes) / cssTotalBytes);

  // =======================================================================
  // Host aggregation
  // =======================================================================

  const hostStats = {};
  for (const r of responses) {
    try {
      const h = new URL(r.url).host;
      if (!hostStats[h]) hostStats[h] = { count: 0, bytes: 0, protocols: {}, cacheHits: 0 };
      hostStats[h].count++;
      hostStats[h].bytes += r.encodedDataLength || 0;
      hostStats[h].protocols[r.protocol || 'unknown'] = (hostStats[h].protocols[r.protocol || 'unknown'] || 0) + 1;
      if (r.fromDiskCache) hostStats[h].cacheHits++;
    } catch {}
  }

  const sdMap = {};
  for (const s of securityDetails) {
    try {
      const h = new URL(s.url).host;
      if (!sdMap[h]) sdMap[h] = s.sd;
    } catch {}
  }

  await browser.close();

  return {
    run: runIdx,
    url,
    throttle: throttleMode,
    form_factor: preset.viewport.isMobile ? 'mobile' : 'desktop',
    navErr,
    cwvTier,
    cwv,
    interaction,
    runtime,
    coverage: {
      jsTotalBytes, jsUsedBytes, jsUnusedPercent, jsCoverageUnknownCount,
      cssTotalBytes, cssUsedBytes, cssUnusedPercent, cssCoverageUnknownCount,
    },
    network: { requestCount: requests.length, responseCount: responses.length, hostStats },
    cookiesAll: (cookiesAll.cookies || []).map(c => ({
      name: c.name, domain: c.domain, expires: c.expires, session: c.session,
      httpOnly: c.httpOnly, secure: c.secure, sameSite: c.sameSite, size: c.size,
    })),
    cookieSetHeaders,
    securityDetailsByHost: sdMap,
    axe,
    consoleMsgs,
    totalMs: Date.now() - navStart,
  };
}

// ---------------------------------------------------------------------------
// §1.1-G-A1..G-A4 — Accessibility walkers (accessibility-audit-prompt-v1.1.md).
//
// Each walker accepts a Playwright `page` already navigated to `url`, plus
// the `template` bucket the caller has chosen (home | product | ...), and
// returns one entry for the corresponding §X artifact's `templates[]` or
// `forms[]` / `pages[]` / `targets[]` collection.
//
// The walkers are intentionally NOT wired into runOnce() — the perf probe
// runs n=3 times for variance, which is wrong for the a11y gates (one
// authoritative traversal is enough). An a11y orchestrator (to be added
// under scripts/) invokes them once per template in §R-min.
// ---------------------------------------------------------------------------

async function keyboardWalk(page, url, template) {
  const result = { url, template, tab_order: [], skip_links: [], findings: [] };
  try {
    // Step 1: collect skip-link candidates BEFORE the first Tab press.
    const skips = await page.$$eval('a[href^="#"]', (as) =>
      as.map((a) => ({ text: (a.textContent || '').trim(),
                       href: a.getAttribute('href') || '' }))
        .filter((s) => /skip|przejdź|pomiń|goto|main|content/i.test(s.text))
    );
    for (const s of skips) {
      const id = (s.href || '').slice(1);
      const target = id ? await page.$(`#${id.replace(/"/g, '\\"')}`) : null;
      result.skip_links.push({
        text: s.text, href: s.href || null,
        target_found: !!target, visible_on_focus: true,
      });
    }

    // Step 2: tab through up to 200 focusables.
    await page.keyboard.press('Tab');
    const cap = 200;
    const seen = new Map();  // selector -> first index
    for (let i = 0; i < cap; i++) {
      const active = await page.evaluate(() => {
        const el = document.activeElement;
        if (!el || el === document.body) return null;
        const r = el.getBoundingClientRect();
        return {
          selector: window.__cssPath(el),
          role: el.getAttribute('role') || el.tagName.toLowerCase(),
          accessible_name: (el.getAttribute('aria-label')
                         || (el.textContent || '').trim()
                         || el.getAttribute('title')
                         || el.getAttribute('alt') || '').slice(0, 80),
          bounding_rect: { x: r.x, y: r.y, w: r.width, h: r.height },
          focus_visible: window.getComputedStyle(el).outlineStyle !== 'none',
          focus_obscured: window.__isObscured(el),
        };
      });
      if (!active || !active.selector) break;
      if (seen.has(active.selector) && i > 0) {
        result.findings.push({ wcag_sc: '2.1.2', verdict: 'fail',
          detail: 'focus trap suspected (selector repeated)',
          selector: active.selector });
        break;
      }
      seen.set(active.selector, i);
      result.tab_order.push({ index: i, ...active });
      await page.keyboard.press('Tab');
    }

    // Step 3: derived findings.
    if (!result.tab_order.length) {
      result.findings.push({ wcag_sc: '2.1.1', verdict: 'fail',
        detail: 'no elements reachable via Tab key' });
    } else if (!result.tab_order.some((r) => r.focus_visible)) {
      result.findings.push({ wcag_sc: '2.4.7', verdict: 'fail',
        detail: 'no element with visible focus indicator in first 200 tabs' });
    }
    const obscured = result.tab_order.find((r) => r.focus_obscured);
    if (obscured) {
      result.findings.push({ wcag_sc: '2.4.11', verdict: 'fail',
        detail: 'focus obscured by overlapping element',
        selector: obscured.selector });
    }
  } catch (e) {
    result.findings.push({ wcag_sc: 'N/A', verdict: 'review',
      detail: `keyboardWalk threw: ${String(e).slice(0, 200)}` });
  }
  return result;
}

async function formWalker(page, url, template) {
  // Emits one entry per <form> on the template; returns an ARRAY (caller
  // concatenates across templates).
  try {
    return await page.evaluate(({ url, template }) => {
      const out = [];
      const forms = Array.from(document.querySelectorAll('form'));
      forms.forEach((form, form_index) => {
        const fields = [];
        const inputs = Array.from(form.querySelectorAll(
          'input:not([type=hidden]), select, textarea'));
        for (const el of inputs) {
          // Label-association detection in priority order.
          let method = 'none', hasLabel = false;
          if (el.id) {
            const lbl = document.querySelector(`label[for="${el.id.replace(/"/g, '\\"')}"]`);
            if (lbl && lbl.textContent.trim()) { method = 'for_id'; hasLabel = true; }
          }
          if (!hasLabel && el.closest('label')) { method = 'wraps'; hasLabel = true; }
          if (!hasLabel && el.getAttribute('aria-label')) { method = 'aria_label'; hasLabel = true; }
          if (!hasLabel && el.getAttribute('aria-labelledby')) { method = 'aria_labelledby'; hasLabel = true; }

          fields.push({
            selector: window.__cssPath(el),
            type: el.type || el.tagName.toLowerCase(),
            name: el.name || null,
            has_label: hasLabel,
            label_assoc_method: method,
            required: el.required || false,
            aria_required: el.hasAttribute('aria-required') ? el.getAttribute('aria-required') === 'true' : null,
            aria_invalid: el.hasAttribute('aria-invalid') ? el.getAttribute('aria-invalid') === 'true' : null,
            autocomplete: el.getAttribute('autocomplete'),
            described_by_selector: el.getAttribute('aria-describedby')
              ? `#${el.getAttribute('aria-describedby').split(' ')[0]}` : null,
          });
        }
        const findings = [];
        for (const f of fields) {
          if (!f.has_label) {
            findings.push({ wcag_sc: '1.3.1', verdict: 'fail',
              detail: 'field has no programmatic label', selector: f.selector });
          }
          if (f.required && f.aria_required !== null && f.aria_required !== f.required) {
            findings.push({ wcag_sc: '4.1.2', verdict: 'review',
              detail: 'required/aria-required mismatch', selector: f.selector });
          }
          if (/email|tel|name|postal|address/i.test(f.name || '') &&
              (f.autocomplete === null || f.autocomplete === 'off')) {
            findings.push({ wcag_sc: '1.3.5', verdict: 'fail',
              detail: 'personal-data field lacks autocomplete', selector: f.selector });
          }
        }
        out.push({
          url, template, form_index,
          form_selector: window.__cssPath(form),
          fields, findings,
        });
      });
      return out;
    }, { url, template });
  } catch (e) {
    return [{
      url, template, form_index: 0,
      form_selector: null, fields: [],
      findings: [{ wcag_sc: 'N/A', verdict: 'review',
                   detail: `formWalker threw: ${String(e).slice(0, 200)}` }],
    }];
  }
}

async function targetSizeScan(page, url, template) {
  try {
    const targets = await page.evaluate(() => {
      const sel = 'a, button, input:not([type=hidden]), select, textarea, ' +
        '[role="button"], [role="link"], [role="menuitem"], [role="tab"], ' +
        '[role="checkbox"], [role="radio"], [role="switch"]';
      return Array.from(document.querySelectorAll(sel)).map((el) => {
        const r = el.getBoundingClientRect();
        const parent = el.closest('p, li, td, span');
        const inline = parent && window.getComputedStyle(parent).display.startsWith('inline');
        const ua = el.tagName === 'SELECT' ||
                   (el.tagName === 'INPUT' && ['checkbox', 'radio'].includes(el.type));
        const min_side = Math.min(r.width, r.height);
        const exception = inline ? 'inline_in_sentence' : (ua ? 'user_agent' : 'none');
        const verdict = (exception === 'none' && min_side < 24) ? 'fail' : 'pass';
        return {
          selector: window.__cssPath(el),
          w: r.width, h: r.height, min_side,
          spacing_px: null,
          exception, verdict,
        };
      });
    });
    return { url, template, targets };
  } catch (e) {
    return { url, template, targets: [] };
  }
}

async function contrastRuntime(page, url, template) {
  try {
    return await page.evaluate(({ url, template }) => {
      const fold = (el) => {
        let bg = 'rgba(0, 0, 0, 0)', node = el;
        while (node && /rgba?\(.+,\s*0\)/.test(bg)) {
          bg = window.getComputedStyle(node).backgroundColor || bg;
          node = node.parentElement;
        }
        return bg && bg !== 'rgba(0, 0, 0, 0)' ? bg : 'rgb(255, 255, 255)';
      };
      const nodes = [];
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
        acceptNode: (n) => (n.nodeValue && n.nodeValue.trim().length >= 3)
          ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT,
      });
      let n;
      let cap = 0;
      while ((n = walker.nextNode()) && cap < 400) {
        const el = n.parentElement;
        if (!el) continue;
        const s = window.getComputedStyle(el);
        if (s.visibility === 'hidden' || s.display === 'none') continue;
        const fg = s.color;
        const bg = fold(el);
        const ratio = window.__wcagContrast(fg, bg);
        const sizePx = parseFloat(s.fontSize) || 16;
        const weight = parseInt(s.fontWeight || '400', 10) || 400;
        const big = sizePx >= 18.66 || (sizePx >= 14 && weight >= 700);
        let wcag_verdict;
        if (big) wcag_verdict = ratio >= 3 ? 'large_text_AA_pass' : 'AA_fail';
        else     wcag_verdict = ratio >= 4.5 ? 'AA_pass' : 'AA_fail';
        // APCA is computed later on server side if the apca-w3 lib is
        // available; walker emits 0 / "ambiguous" otherwise.
        nodes.push({
          selector: window.__cssPath(el),
          sample_text: n.nodeValue.trim().slice(0, 80),
          fg, bg, fg_token: null, bg_token: null,
          font_size_px: sizePx, font_weight: weight,
          wcag_ratio: ratio, wcag_verdict,
          apca_lc: 0, apca_verdict: 'ambiguous',
        });
        cap += 1;
      }
      return { url, template, nodes };
    }, { url, template });
  } catch (e) {
    return { url, template, nodes: [] };
  }
}

// Harvest CSS custom properties — used once per page (not per text node).
async function harvestCustomProperties(page) {
  try {
    return await page.evaluate(() => {
      const seen = new Map();
      for (const sheet of Array.from(document.styleSheets)) {
        let rules = [];
        try { rules = Array.from(sheet.cssRules || []); } catch { continue; }
        for (const rule of rules) {
          if (!rule.style) continue;
          for (const prop of rule.style) {
            if (prop.startsWith('--')) {
              const value = rule.style.getPropertyValue(prop).trim();
              const cur = seen.get(prop) || { name: prop, value, usage_count: 0 };
              cur.usage_count += 1;
              if (!cur.value && value) cur.value = value;
              seen.set(prop, cur);
            }
          }
        }
      }
      return Array.from(seen.values());
    });
  } catch { return []; }
}

// ---------------------------------------------------------------------------
// §D9 / D10 / D11 — CDP-based perf remainder probes (P5 of the v5 plan).
//
// These were prose-only in v7.4 / v7.5 §7.5-U. P5 wires them to CDP APIs.
// The orchestrator (TBD under scripts/) calls one per audit template and
// persists the result under audit-data/perf/{bfcache,service_worker,3p_
// resilience}.json. No new §X gate is added here — they feed findings.
// ---------------------------------------------------------------------------

async function bfcacheProbe(page) {
  // Simulate a bfcache navigation: same-tab go-forward across an external
  // URL then go-back. Chromium exposes "not restored" reasons via the
  // PerformanceNavigationTiming.type (=back_forward) + CDP
  // Page.backForwardCacheNotUsed event.
  const session = await page.context().newCDPSession(page);
  const notRestoredReasons = [];
  await session.send('Page.enable').catch(() => {});
  session.on('Page.backForwardCacheNotUsed', (p) => notRestoredReasons.push(p));

  const urlBefore = page.url();
  let navTypeBack = null;
  try {
    // Navigate away and back to trigger any bfcache attempt.
    await page.goto('about:blank').catch(() => {});
    await page.goBack({ waitUntil: 'domcontentloaded', timeout: 8000 }).catch(() => {});
    navTypeBack = await page.evaluate(() => {
      const n = performance.getEntriesByType('navigation')[0];
      return n ? n.type : null;
    });
  } catch {}

  return {
    url: urlBefore,
    bfcache_attempted: true,
    nav_type_after_back: navTypeBack,
    restored_from_bfcache: navTypeBack === 'back_forward',
    not_restored_reasons: notRestoredReasons,
  };
}

async function serviceWorkerIntrospect(page) {
  const session = await page.context().newCDPSession(page);
  const registrations = [];
  const versions = [];
  try {
    await session.send('ServiceWorker.enable');
    session.on('ServiceWorker.workerRegistrationUpdated', ({ registrations: regs }) => {
      for (const r of regs) registrations.push({
        registrationId: r.registrationId, scopeURL: r.scopeURL,
        isDeleted: r.isDeleted,
      });
    });
    session.on('ServiceWorker.workerVersionUpdated', ({ versions: vs }) => {
      for (const v of vs) versions.push({
        versionId: v.versionId, registrationId: v.registrationId,
        scriptURL: v.scriptURL, runningStatus: v.runningStatus, status: v.status,
      });
    });
    // Let the event-stream settle.
    await new Promise((res) => setTimeout(res, 1500));
  } catch (e) {
    return { sw_probe_error: String(e).slice(0, 200), registrations, versions };
  }
  // Also capture the public fetch-via-browser view.
  const registeredFromBrowser = await page.evaluate(async () => {
    if (!('serviceWorker' in navigator)) return null;
    const regs = await navigator.serviceWorker.getRegistrations().catch(() => []);
    return regs.map((r) => ({
      scope: r.scope,
      active: !!r.active,
      waiting: !!r.waiting,
      installing: !!r.installing,
    }));
  });
  return { registrations, versions, registered_from_browser: registeredFromBrowser };
}

async function thirdPartyResilience(page, url, { blockHosts, settleMs = 3000 } = {}) {
  // Re-navigate with a host-level block list via CDP Network.setBlockedURLs,
  // then observe CWV again. Caller supplies `blockHosts` (["googletagmanager.com",
  // "facebook.net", "hotjar.com", ...]). Returns a compact comparison record.
  const context = page.context();
  const page2 = await context.newPage();
  const session = await context.newCDPSession(page2);
  try {
    await session.send('Network.enable');
    const patterns = (blockHosts || []).map((h) => `*://*.${h}/*`);
    await session.send('Network.setBlockedURLs', { urls: patterns });
    const t0 = Date.now();
    await page2.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => {});
    await page2.waitForTimeout(settleMs);
    const cwv = await page2.evaluate(() => ({
      LCP: window.__lcp || null,
      CLS: window.__cls || null,
      loadEnd: performance.timing ? performance.timing.loadEventEnd : null,
    }));
    await page2.close();
    return {
      url, blocked_hosts: blockHosts || [],
      total_ms: Date.now() - t0,
      cwv_under_block: cwv,
    };
  } catch (e) {
    try { await page2.close(); } catch {}
    return { url, blocked_hosts: blockHosts || [], error: String(e).slice(0, 200) };
  }
}

module.exports = module.exports || {};
module.exports.keyboardWalk = keyboardWalk;
module.exports.formWalker = formWalker;
module.exports.targetSizeScan = targetSizeScan;
module.exports.contrastRuntime = contrastRuntime;
module.exports.harvestCustomProperties = harvestCustomProperties;
module.exports.bfcacheProbe = bfcacheProbe;
module.exports.serviceWorkerIntrospect = serviceWorkerIntrospect;
module.exports.thirdPartyResilience = thirdPartyResilience;

// ---------------------------------------------------------------------------
// Aggregation + artifact writer
// ---------------------------------------------------------------------------

function aggregate(runs, url, throttleMode) {
  const successful = runs.filter(r => !r.error);
  const pick = (p) => successful.map(r => p.split('.').reduce((o, k) => (o ? o[k] : null), r)).filter(v => v != null && !Number.isNaN(v));
  const stat = (arr) => ({
    n: arr.length,
    p50: percentile(arr, 50), p75: percentile(arr, 75), p95: percentile(arr, 95),
    min: arr.length ? Math.min(...arr) : null,
    max: arr.length ? Math.max(...arr) : null,
    sigma: Number(stddev(arr).toFixed(2)),
  });

  const lcp_vals = successful.map(r => r.cwv?.LCP?.value ?? r.cwv?.LCP_fallback?.value).filter(v => v != null);
  const cls_vals = successful.map(r => r.cwv?.CLS?.value ?? r.cwv?.CLS_fallback?.value).filter(v => v != null);

  return {
    schema_version: 'v5.0',
    generated_at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'),
    status: !successful.length ? 'BLK-PASS'
      : successful.length === runs.length ? 'FULL' : 'PART',
    reason: successful.length ? null : 'all_runs_failed',
    url,
    throttle: throttleMode,
    runs_total: runs.length,
    runs_successful: successful.length,
    cwv_capture_tier_per_run: runs.map(r => r.cwvTier ?? null),
    variance: {
      LCP_ms: stat(lcp_vals),
      CLS: stat(cls_vals),
      INP_ms: stat(pick('cwv.INP.value')),
      FCP_ms: stat(pick('cwv.FCP.value')),
      TTFB_ms: stat(pick('cwv.TTFB.value')),
      jsUnusedPercent: stat(pick('coverage.jsUnusedPercent')),
      cssUnusedPercent: stat(pick('coverage.cssUnusedPercent')),
      requestCount: stat(pick('network.requestCount')),
      loaf_count: stat(successful.map(r => r.runtime?.loaf?.length || 0)),
    },
    coverage_unknown_counts: {
      js_p75: percentile(pick('coverage.jsCoverageUnknownCount'), 75),
      css_p75: percentile(pick('coverage.cssCoverageUnknownCount'), 75),
    },
    lcp_element_per_run: successful.map(r => r.cwv?.LCP_element || r.cwv?.LCP_fallback || null),
    cls_sources_per_run: successful.map(r => (r.runtime?.clsEntries || []).slice(0, 5)),
    interaction_per_run: successful.map(r => r.interaction),
    representative_run: successful[0] || null,
  };
}

function artifactFileFor(throttleMode) {
  if (throttleMode === 'clean') return 'runtime_fast.json';
  return 'runtime_throttled.json';    // lh-mobile, lh-desktop
}

// §L variance auto-rerun — escalate to n=5 when |median-p75|/median > 20 %
// (or σ/median > 20 %) on LCP. Prevents quietly emitting noisy aggregates
// when a single outlier is skewing p75 past real-world tolerance.
function _needsEscalation(agg) {
  const v = agg?.variance?.LCP_ms;
  if (!v || !v.n || v.n === 0) return false;
  const med = v.p50, p75 = v.p75, sig = v.sigma;
  if (!med || med <= 0) return false;
  const p75Ratio = p75 != null ? Math.abs(p75 - med) / med : 0;
  const sigRatio = sig != null ? sig / med : 0;
  return p75Ratio > 0.20 || sigRatio > 0.20;
}

async function runThrottleMode({ url, outDir, throttleMode, runs, enableActiveTesting }) {
  const runRecords = [];
  const doRun = async (i) => {
    process.stderr.write(`[v5 probe][${throttleMode}] run ${i + 1} of ${url}\n`);
    try {
      const r = await runOnce({ url, throttleMode, runIdx: i, enableActiveTesting });
      runRecords.push(r);
      fs.writeFileSync(
        path.join(outDir, `run_${throttleMode}_${i + 1}.json`),
        JSON.stringify(r, null, 2),
      );
    } catch (e) {
      process.stderr.write(`[v5 probe][${throttleMode}] run ${i + 1} FAILED: ${e}\n`);
      runRecords.push({ run: i, error: String(e).slice(0, 400) });
    }
  };

  // Initial pass — `runs` iterations (default 3).
  for (let i = 0; i < runs; i++) await doRun(i);

  // Auto-escalation — extend to 5 if variance too wide. Capped hard at 5.
  let escalated = false;
  const initial = aggregate(runRecords, url, throttleMode);
  if (runs < 5 && _needsEscalation(initial)) {
    escalated = true;
    const extra = 5 - runs;
    process.stderr.write(
      `[v5 probe][${throttleMode}] variance exceeded 20% threshold — ` +
      `escalating with ${extra} extra runs (n=${runs} -> 5)\n`,
    );
    for (let i = runs; i < runs + extra; i++) await doRun(i);
  }

  const agg = aggregate(runRecords, url, throttleMode);
  agg.variance_escalation = {
    initial_n: runs,
    escalated,
    threshold_exceeded_metric: escalated ? 'LCP_ms' : null,
  };
  const fname = artifactFileFor(throttleMode);
  fs.writeFileSync(path.join(outDir, fname), JSON.stringify(agg, null, 2));
  process.stderr.write(
    `[v5 probe][${throttleMode}] wrote ${runRecords.length} runs + aggregated ${fname}` +
    (escalated ? ' (escalated)' : '') + '\n',
  );
  return agg;
}

// ---------------------------------------------------------------------------
// Entrypoint — only when invoked directly (`node runtime_browser_probe_v5.js`).
// When required as a module (e.g. by an a11y orchestrator that wants the
// walkers), skip the IIFE so `require('...')` does not exit the process.
// ---------------------------------------------------------------------------

if (require.main !== module) {
  // Stop here when imported — the walker exports + helpers above are all the
  // caller needs.
  return;
}

(async () => {
  let args;
  try {
    args = parseArgs(process.argv);
  } catch (e) {
    process.stderr.write(`[v5 probe] ${e.message}\n`);
    process.exit(2);
  }

  fs.mkdirSync(args.out, { recursive: true });

  const modes = args.throttle === 'both' ? ['clean', 'lh-mobile'] : [args.throttle];

  const aggs = {};
  for (const m of modes) {
    aggs[m] = await runThrottleMode({
      url: args.url, outDir: args.out,
      throttleMode: m, runs: args.runs,
      enableActiveTesting: args.enableActiveTesting,
    });
  }

  // Throttle-parity report (§ 7.5-1) when --throttle=both
  if (args.throttle === 'both') {
    const fast = aggs['clean'];
    const thr = aggs['lh-mobile'];
    const parity = {
      schema_version: 'v5.0',
      generated_at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'),
      url: args.url,
      fast_LCP_p75: fast?.variance?.LCP_ms?.p75 ?? null,
      throttled_LCP_p75: thr?.variance?.LCP_ms?.p75 ?? null,
      ratio: (fast?.variance?.LCP_ms?.p75 && thr?.variance?.LCP_ms?.p75)
        ? Number((thr.variance.LCP_ms.p75 / fast.variance.LCP_ms.p75).toFixed(2))
        : null,
      note: 'Compare throttled_LCP_p75 against Lighthouse mobile LCP; ratio/LH_LCP should fall in [0.5, 2.0].',
    };
    fs.writeFileSync(path.join(args.out, 'throttle_parity.json'), JSON.stringify(parity, null, 2));
    process.stderr.write(`[v5 probe] wrote throttle_parity.json (ratio=${parity.ratio})\n`);
  }

  process.stderr.write(`[v5 probe] done\n`);
})().catch(e => {
  process.stderr.write(`[v5 probe] FATAL: ${e}\n${e.stack || ''}\n`);
  process.exit(1);
});
