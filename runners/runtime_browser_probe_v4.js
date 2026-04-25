// Elite-grade runtime browser probe v4
// Adds to v3: (K) axe-core injection, (L) multi-run variance, (M) 5-tier CWV fallback ladder,
// (P) per-cookie lifecycle via Set-Cookie header parsing, per-3rd-party payload capture (light).
// Usage: node runtime_browser_probe_v4.js <URL> <OUT_DIR> <form_factor> [runs]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const URL_ARG = process.argv[2];
const OUT_DIR = process.argv[3];
const FORM_FACTOR = process.argv[4] || 'mobile';
const RUNS = parseInt(process.argv[5] || '3', 10);

const AXE_SRC = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');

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

async function runOnce(runIdx) {
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({
    viewport: FORM_FACTOR === 'mobile' ? { width: 390, height: 844 } : { width: 1366, height: 768 },
    userAgent: FORM_FACTOR === 'mobile'
      ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
      : 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
    locale: 'pl-PL',
    timezoneId: 'Europe/Warsaw',
    extraHTTPHeaders: { 'Accept-Language': 'pl,en-US;q=0.8' },
    javaScriptEnabled: true,
  });
  const page = await ctx.newPage();

  await page.addInitScript(() => {
    window.__loaf = [];
    try {
      const obs = new PerformanceObserver(list => {
        for (const e of list.getEntries()) window.__loaf.push({ name: e.name, startTime: e.startTime, duration: e.duration, blockingDuration: e.blockingDuration });
      });
      obs.observe({ type: 'long-animation-frame', buffered: true });
    } catch (e) {}
    window.__longtasks = [];
    try {
      const obs2 = new PerformanceObserver(list => {
        for (const e of list.getEntries()) window.__longtasks.push({ startTime: e.startTime, duration: e.duration });
      });
      obs2.observe({ type: 'longtask', buffered: true });
    } catch (e) {}
    // LCP candidate polling (M tier 5)
    window.__lcpCandidates = [];
    try {
      const obs3 = new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          window.__lcpCandidates.push({
            ts: performance.now(),
            startTime: e.startTime,
            renderTime: e.renderTime,
            loadTime: e.loadTime,
            size: e.size,
            url: e.url || '',
            tagName: e.element ? e.element.tagName : '',
            id: e.element ? e.element.id : '',
            className: e.element ? (e.element.className || '').slice(0, 80) : '',
          });
        }
      });
      obs3.observe({ type: 'largest-contentful-paint', buffered: true });
    } catch (e) {}
    // CLS candidate polling
    window.__clsEntries = [];
    try {
      const obs4 = new PerformanceObserver(list => {
        for (const e of list.getEntries()) if (!e.hadRecentInput) {
          window.__clsEntries.push({ value: e.value, startTime: e.startTime, sources: (e.sources || []).map(s => ({ node: s.node ? s.node.nodeName : '' })) });
        }
      });
      obs4.observe({ type: 'layout-shift', buffered: true });
    } catch (e) {}
  });

  const requests = [];
  const responses = [];
  const cookieSetHeaders = [];
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Security.enable');
  let securityDetails = [];
  cdp.on('Network.requestWillBeSent', e => requests.push({ id: e.requestId, url: e.request.url, method: e.request.method, resourceType: e.type, ts: e.timestamp }));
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
    // Capture Set-Cookie headers for lifecycle (§P)
    const sch = r.headers && (r.headers['set-cookie'] || r.headers['Set-Cookie']);
    if (sch) cookieSetHeaders.push({ origin: r.url, setCookieRaw: String(sch).slice(0, 3000) });
  });

  const consoleMsgs = [];
  page.on('console', m => consoleMsgs.push({ type: m.type(), text: m.text().slice(0, 400) }));
  page.on('pageerror', e => consoleMsgs.push({ type: 'pageerror', text: String(e).slice(0, 400) }));

  await page.coverage.startJSCoverage();
  await page.coverage.startCSSCoverage();

  const navStart = Date.now();
  // === M: 5-tier CWV capture fallback ladder ===
  let cwvTier = null;
  let navErr = null;
  // Tier 1: networkidle 45s
  try {
    await page.goto(URL_ARG, { waitUntil: 'networkidle', timeout: 45000 });
    cwvTier = 1;
  } catch (e) {
    navErr = String(e).slice(0, 300);
    // Tier 2: load + 10s idle via RIC
    try {
      await page.goto(URL_ARG, { waitUntil: 'load', timeout: 30000 });
      await page.evaluate(() => new Promise(r => { if (window.requestIdleCallback) requestIdleCallback(() => r(true), { timeout: 10000 }); else setTimeout(r, 10000); }));
      cwvTier = 2;
      navErr = null;
    } catch (e2) {
      navErr = String(e2).slice(0, 300);
      // Tier 3: domcontentloaded + 25s hard wait
      try {
        await page.goto(URL_ARG, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await page.waitForTimeout(25000);
        cwvTier = 3;
        navErr = null;
      } catch (e3) {
        navErr = String(e3).slice(0, 300);
        cwvTier = 4; // we'll rely on buffered:true PO for tier 4/5
      }
    }
  }
  await page.waitForTimeout(1500);

  // === CWV: web-vitals v4 + fallback reads ===
  const cwv = await page.evaluate(async () => {
    const out = {};
    try {
      const mod = await import('https://unpkg.com/web-vitals@4?module');
      const collect = (name, metric) => { out[name] = { value: metric.value, rating: metric.rating, id: metric.id }; };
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
    } catch (e) { out.wv_error = String(e).slice(0, 300); }
    // Tier 5 fallback: read LCP-candidate snapshots even if web-vitals missed
    const lcpCand = (window.__lcpCandidates || []).sort((a, b) => b.size - a.size)[0];
    if (!out.LCP && lcpCand) {
      out.LCP_fallback = { value: lcpCand.renderTime || lcpCand.startTime, tagName: lcpCand.tagName, url: lcpCand.url, id: lcpCand.id, className: lcpCand.className, size: lcpCand.size };
    } else if (out.LCP && lcpCand) {
      out.LCP_element = { tagName: lcpCand.tagName, url: lcpCand.url, id: lcpCand.id, className: lcpCand.className, size: lcpCand.size };
    }
    // CLS fallback
    if (!out.CLS) {
      const clsEntries = window.__clsEntries || [];
      const clsSum = clsEntries.reduce((s, e) => s + e.value, 0);
      if (clsEntries.length) out.CLS_fallback = { value: clsSum, n: clsEntries.length };
    }
    return out;
  }).catch(e => ({ eval_error: String(e).slice(0, 300) }));

  // === K: axe-core injection + violations ===
  let axe = null;
  try {
    await page.evaluate(AXE_SRC);
    axe = await page.evaluate(async () => {
      try {
        const r = await axe.run(document, {
          runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] },
          resultTypes: ['violations', 'incomplete', 'passes']
        });
        return {
          axeVersion: axe.version,
          violations: r.violations.map(v => ({
            id: v.id, impact: v.impact, help: v.help, helpUrl: v.helpUrl,
            nodes: v.nodes.length,
            selectors: v.nodes.slice(0, 5).map(n => n.target.join(' > ')),
            tags: v.tags,
          })),
          incompleteCount: (r.incomplete || []).length,
          passCount: (r.passes || []).length,
          counts: r.violations.reduce((c, v) => { c[v.impact || 'unknown'] = (c[v.impact || 'unknown'] || 0) + 1; return c; }, {}),
        };
      } catch (e) { return { error: String(e).slice(0, 300) }; }
    });
  } catch (e) { axe = { inject_error: String(e).slice(0, 300) }; }

  // Cookies via CDP (more authoritative than document.cookie)
  const cookiesAll = await cdp.send('Network.getAllCookies').catch(() => ({ cookies: [] }));

  const runtime = await page.evaluate(() => ({
    loaf: window.__loaf || [],
    longtasks: window.__longtasks || [],
    lcpCandidates: window.__lcpCandidates || [],
    clsEntries: window.__clsEntries || [],
    perf: {
      domContentLoaded: performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd,
      loadEventEnd: performance.getEntriesByType('navigation')[0]?.loadEventEnd,
      transferSize: performance.getEntriesByType('navigation')[0]?.transferSize,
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
    headingOutline: Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).slice(0, 60).map(h => ({ level: h.tagName, text: h.textContent.trim().slice(0, 120) })),
    landmarks: ['main', 'nav', 'header', 'footer', 'aside', 'form', '[role="main"]', '[role="navigation"]', '[role="banner"]', '[role="contentinfo"]'].map(s => ({ sel: s, count: document.querySelectorAll(s).length })),
    consentBannerHeuristic: (() => {
      const t = document.body.innerText.toLowerCase();
      return ['cookie', 'consent', 'zaakceptuj', 'akceptuję', 'wyrażam zgodę', 'gdpr', 'privacy'].filter(p => t.includes(p));
    })(),
  }));

  const jsCov = await page.coverage.stopJSCoverage();
  const cssCov = await page.coverage.stopCSSCoverage();
  const jsCovSum = jsCov.reduce((s, f) => {
    const total = (f.text || '').length;
    const used = (f.functions || []).reduce((a, fn) => a + (fn.ranges || []).reduce((b, r) => b + (r.count > 0 ? (r.endOffset - r.startOffset) : 0), 0), 0);
    return { total: s.total + total, used: s.used + used };
  }, { total: 0, used: 0 });
  const cssCovSum = cssCov.reduce((s, f) => {
    const total = (f.text || '').length;
    const used = (f.ranges || []).reduce((b, r) => b + (r.end - r.start), 0);
    return { total: s.total + total, used: s.used + used };
  }, { total: 0, used: 0 });

  const hostStats = {};
  for (const r of responses) {
    try {
      const h = new URL(r.url).host;
      if (!hostStats[h]) hostStats[h] = { count: 0, bytes: 0 };
      hostStats[h].count++;
      hostStats[h].bytes += r.encodedDataLength || 0;
    } catch (e) {}
  }

  const sdMap = {};
  for (const s of securityDetails) { try { const h = new URL(s.url).host; if (!sdMap[h]) sdMap[h] = s.sd; } catch {} }

  await browser.close();

  return {
    run: runIdx,
    url: URL_ARG,
    form_factor: FORM_FACTOR,
    navErr,
    cwvTier,
    cwv,
    runtime,
    coverage: {
      jsUnusedPercent: jsCovSum.total ? (100 * (1 - jsCovSum.used / jsCovSum.total)) : null,
      cssUnusedPercent: cssCovSum.total ? (100 * (1 - cssCovSum.used / cssCovSum.total)) : null,
    },
    network: { requestCount: requests.length, responseCount: responses.length, hostStats },
    cookiesAll: (cookiesAll.cookies || []).map(c => ({ name: c.name, domain: c.domain, expires: c.expires, session: c.session, httpOnly: c.httpOnly, secure: c.secure, sameSite: c.sameSite, size: c.size })),
    cookieSetHeaders,
    securityDetailsByHost: sdMap,
    axe,
    consoleMsgs,
    totalMs: Date.now() - navStart,
  };
}

(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const runs = [];
  for (let i = 0; i < RUNS; i++) {
    process.stderr.write(`[v4 probe] run ${i + 1}/${RUNS} of ${URL_ARG} (${FORM_FACTOR})\n`);
    try {
      const r = await runOnce(i);
      runs.push(r);
      fs.writeFileSync(path.join(OUT_DIR, `run_${i + 1}.json`), JSON.stringify(r, null, 2));
    } catch (e) {
      process.stderr.write(`[v4 probe] run ${i + 1} FAILED: ${e}\n`);
      runs.push({ run: i, error: String(e).slice(0, 400) });
    }
  }

  // Aggregate L: variance p50/p75/p95
  const pick = (path) => runs.map(r => path.split('.').reduce((o, k) => (o ? o[k] : null), r)).filter(v => v != null && !Number.isNaN(v));
  const stat = (arr) => ({ n: arr.length, p50: percentile(arr, 50), p75: percentile(arr, 75), p95: percentile(arr, 95), min: arr.length ? Math.min(...arr) : null, max: arr.length ? Math.max(...arr) : null, sigma: Number(stddev(arr).toFixed(2)) });

  const aggregated = {
    url: URL_ARG,
    form_factor: FORM_FACTOR,
    runs_total: RUNS,
    runs_successful: runs.filter(r => !r.error).length,
    cwv_capture_tier_per_run: runs.map(r => r.cwvTier),
    variance: {
      // Merge primary + fallback values (primary if present, else fallback)
      LCP_ms: stat(runs.map(r => r.cwv?.LCP?.value ?? r.cwv?.LCP_fallback?.value).filter(v => v != null)),
      CLS: stat(runs.map(r => r.cwv?.CLS?.value ?? r.cwv?.CLS_fallback?.value).filter(v => v != null)),
      INP_ms: stat(pick('cwv.INP.value')),
      FCP_ms: stat(pick('cwv.FCP.value')),
      TTFB_ms: stat(pick('cwv.TTFB.value')),
      cssUnusedPercent: stat(pick('coverage.cssUnusedPercent')),
      jsUnusedPercent: stat(pick('coverage.jsUnusedPercent')),
      requestCount: stat(pick('network.requestCount')),
      loaf_count: stat(runs.map(r => r.runtime?.loaf?.length || 0)),
    },
    lcp_element_per_run: runs.map(r => r.cwv?.LCP_element || r.cwv?.LCP_fallback || null),
    // Representative (p75 run) outputs
    representative_run: runs.find(r => !r.error) || null,
  };
  fs.writeFileSync(path.join(OUT_DIR, 'probe_summary.json'), JSON.stringify(aggregated, null, 2));
  process.stderr.write(`[v4 probe] wrote ${RUNS} runs + aggregated probe_summary.json\n`);
})();
