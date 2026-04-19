// Elite-grade runtime browser probe
// Collects: network waterfall, LoAF, long tasks, CWV attribution, runtime third-parties,
// fingerprinting probe calls, consent banner behavior, coverage, security details.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const URL = process.argv[2];
const OUT_DIR = process.argv[3];
const FORM_FACTOR = process.argv[4] || 'mobile'; // mobile|desktop

(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({
    viewport: FORM_FACTOR === 'mobile' ? { width: 390, height: 844 } : { width: 1366, height: 768 },
    userAgent: FORM_FACTOR === 'mobile'
      ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
      : 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
    locale: 'en-US',
    timezoneId: 'America/New_York',
    extraHTTPHeaders: { 'Accept-Language': 'en-US,en;q=0.9' },
    javaScriptEnabled: true,
  });
  const page = await ctx.newPage();

  // Collect fingerprinting probe calls via an injected hook
  await page.addInitScript(() => {
    window.__fp = { canvas: [], webgl: [], audio: [], fonts: [], rtc: [], plugins: [] };
    const wrap = (obj, method, bucket) => {
      const orig = obj[method];
      if (!orig) return;
      obj[method] = function(...args) {
        window.__fp[bucket].push({ method, ts: performance.now() });
        return orig.apply(this, args);
      };
    };
    if (HTMLCanvasElement) wrap(HTMLCanvasElement.prototype, 'toDataURL', 'canvas');
    if (HTMLCanvasElement) wrap(HTMLCanvasElement.prototype, 'toBlob', 'canvas');
    if (HTMLCanvasElement) wrap(HTMLCanvasElement.prototype, 'getContext', 'canvas');
    if (typeof OfflineAudioContext !== 'undefined') {
      window.__fp.audio.push({ available: true });
    }
    if (navigator.mediaDevices && navigator.mediaDevices.enumerateDevices) {
      const orig = navigator.mediaDevices.enumerateDevices.bind(navigator.mediaDevices);
      navigator.mediaDevices.enumerateDevices = function(...args) { window.__fp.rtc.push({method:'enumerateDevices', ts: performance.now()}); return orig(...args); };
    }
    if (document.fonts && document.fonts.check) {
      const orig = document.fonts.check.bind(document.fonts);
      document.fonts.check = function(...args) { window.__fp.fonts.push({method:'check', ts: performance.now(), family: args[0]}); return orig(...args); };
    }
    // LoAF collector
    window.__loaf = [];
    try {
      const obs = new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          window.__loaf.push({
            name: e.name, startTime: e.startTime, duration: e.duration,
            blockingDuration: e.blockingDuration, renderStart: e.renderStart,
            styleAndLayoutStart: e.styleAndLayoutStart,
            scripts: (e.scripts||[]).map(s=>({name:s.name, duration:s.duration, invoker:s.invoker, sourceURL:s.sourceURL, forcedStyleAndLayoutDuration:s.forcedStyleAndLayoutDuration}))
          });
        }
      });
      obs.observe({ type: 'long-animation-frame', buffered: true });
    } catch (e) {}

    // Long tasks
    window.__longtasks = [];
    try {
      const obs2 = new PerformanceObserver(list => {
        for (const e of list.getEntries()) {
          window.__longtasks.push({ startTime: e.startTime, duration: e.duration, attribution: (e.attribution||[]).map(a=>({name:a.name, containerType:a.containerType, containerSrc:a.containerSrc})) });
        }
      });
      obs2.observe({ type: 'longtask', buffered: true });
    } catch (e) {}
  });

  // Network waterfall
  const requests = [];
  const responses = [];
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Security.enable');
  let securityDetails = [];
  cdp.on('Network.requestWillBeSent', e => { requests.push({ id: e.requestId, url: e.request.url, method: e.request.method, resourceType: e.type, initiator: e.initiator, ts: e.timestamp, wallTime: e.wallTime }); });
  cdp.on('Network.responseReceived', e => {
    const r = e.response;
    responses.push({
      id: e.requestId, url: r.url, status: r.status, mimeType: r.mimeType,
      remoteIPAddress: r.remoteIPAddress, protocol: r.protocol,
      timing: r.timing || null, encodedDataLength: r.encodedDataLength,
      fromDiskCache: r.fromDiskCache, fromServiceWorker: r.fromServiceWorker,
      securityState: r.securityState,
      securityDetails: r.securityDetails || null,
      headers: r.headers
    });
    if (r.securityDetails) securityDetails.push({ url: r.url, sd: r.securityDetails });
  });

  // console
  const consoleMsgs = [];
  page.on('console', m => consoleMsgs.push({ type: m.type(), text: m.text().slice(0, 500) }));
  page.on('pageerror', e => consoleMsgs.push({ type: 'pageerror', text: String(e).slice(0,500) }));

  // Coverage for unused JS/CSS
  await page.coverage.startJSCoverage();
  await page.coverage.startCSSCoverage();

  const navStart = Date.now();
  let navErr = null;
  try {
    await page.goto(URL, { waitUntil: 'networkidle', timeout: 45000 });
  } catch (e) { navErr = String(e).slice(0, 500); }
  await page.waitForTimeout(2000);

  // CWV + bfcache probe: inject web-vitals v4 and read attribution
  const cwv = await page.evaluate(async () => {
    try {
      const mod = await import('https://unpkg.com/web-vitals@4?module');
      const out = {};
      const collect = (name, metric) => { out[name] = { value: metric.value, id: metric.id, entries: (metric.entries||[]).length, rating: metric.rating, attribution: metric.attribution || null }; };
      return await new Promise(res => {
        let pending = 6;
        const done = () => { if (--pending <= 0) res(out); };
        mod.onLCP(m => { collect('LCP', m); done(); }, { reportAllChanges: false });
        mod.onCLS(m => { collect('CLS', m); done(); }, { reportAllChanges: false });
        mod.onINP(m => { collect('INP', m); done(); }, { reportAllChanges: false });
        mod.onFCP(m => { collect('FCP', m); done(); });
        mod.onTTFB(m => { collect('TTFB', m); done(); });
        setTimeout(() => res(out), 4000);
      });
    } catch (e) { return { error: String(e).slice(0, 500) }; }
  });

  // Grab the fingerprinting + LoAF + longtasks buckets
  const runtime = await page.evaluate(() => ({
    fp: window.__fp,
    loaf: window.__loaf,
    longtasks: window.__longtasks,
    perf: {
      navigationType: performance.getEntriesByType('navigation')[0]?.type,
      transferSize: performance.getEntriesByType('navigation')[0]?.transferSize,
      encodedBodySize: performance.getEntriesByType('navigation')[0]?.encodedBodySize,
      decodedBodySize: performance.getEntriesByType('navigation')[0]?.decodedBodySize,
      domContentLoaded: performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd,
      loadEventEnd: performance.getEntriesByType('navigation')[0]?.loadEventEnd,
    },
    cookieJarCount: document.cookie ? document.cookie.split(';').length : 0,
    cookiePreview: document.cookie ? document.cookie.slice(0, 200) : '',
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
    consentBannerHeuristic: (() => {
      const t = document.body.innerText.toLowerCase();
      const patterns = ['cookie', 'consent', 'accept all', 'wyrażam zgodę', 'akceptuję', 'zaakceptuj', 'gdpr', 'privacy', 'tracking'];
      return patterns.filter(p => t.includes(p));
    })(),
  }));

  const jsCov = await page.coverage.stopJSCoverage();
  const cssCov = await page.coverage.stopCSSCoverage();
  const jsCovSum = jsCov.reduce((s, f) => {
    const total = (f.text||'').length;
    const used = (f.functions||[]).reduce((a,fn)=>a+(fn.ranges||[]).reduce((b,r)=>b+(r.count>0?(r.endOffset-r.startOffset):0),0),0);
    return { total: s.total+total, used: s.used+used, files: s.files+1 };
  }, { total:0, used:0, files:0 });
  const cssCovSum = cssCov.reduce((s, f) => {
    const total = (f.text||'').length;
    const used = (f.ranges||[]).reduce((b,r)=>b+(r.end-r.start),0);
    return { total: s.total+total, used: s.used+used, files: s.files+1 };
  }, { total:0, used:0, files:0 });

  // Third-party host breakdown
  const hostStats = {};
  for (const r of responses) {
    try {
      const h = new URL(r.url).host;
      if (!hostStats[h]) hostStats[h] = { count:0, bytes:0, firstParty: h.endsWith('google.com')||h.endsWith('gstatic.com') };
      hostStats[h].count++;
      hostStats[h].bytes += r.encodedDataLength || 0;
    } catch (e) {}
  }

  // SecurityDetails de-duplicate
  const sdMap = {};
  for (const s of securityDetails) {
    try { const h = new URL(s.url).host; if (!sdMap[h]) sdMap[h] = s.sd; } catch {}
  }

  const out = {
    url: URL,
    form_factor: FORM_FACTOR,
    navErr,
    finalUrl: page.url(),
    timingsMs: { totalSinceGoto: Date.now() - navStart },
    cwv,
    runtime,
    coverage: { js: jsCovSum, css: cssCovSum, jsUnusedPercent: jsCovSum.total? (100*(1-jsCovSum.used/jsCovSum.total)):null, cssUnusedPercent: cssCovSum.total? (100*(1-cssCovSum.used/cssCovSum.total)):null },
    network: { requestCount: requests.length, responseCount: responses.length, hostStats },
    securityDetailsByHost: sdMap,
    consoleMsgs,
  };
  fs.writeFileSync(path.join(OUT_DIR, 'probe_summary.json'), JSON.stringify(out, null, 2));
  fs.writeFileSync(path.join(OUT_DIR, 'network_responses.json'), JSON.stringify(responses, null, 2));
  fs.writeFileSync(path.join(OUT_DIR, 'network_requests.json'), JSON.stringify(requests, null, 2));
  console.log('OK wrote', Object.keys(out));
  await browser.close();
})().catch(e => { console.error('PROBE_ERR:', e.stack); process.exit(1); });
