import puppeteer, { KnownDevices } from "puppeteer";
import { writeFileSync } from "fs";

const URL = process.argv[2];
const OUT = process.argv[3] || "./audit-data/attribution.json";

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
await page.setUserAgent("Mozilla/5.0 (Linux; Android 11; moto g power (2021)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36");
await page.setViewport({ width: 412, height: 915, deviceScaleFactor: 2, isMobile: true, hasTouch: true });

await page.evaluateOnNewDocument(() => {
  window.__vitals = [];
  window.__loaf = [];
  window.__longTasks = [];
  try {
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.__loaf.push({
          duration: e.duration,
          blockingDuration: e.blockingDuration,
          startTime: e.startTime,
          renderStart: e.renderStart,
          styleAndLayoutStart: e.styleAndLayoutStart,
          scripts: (e.scripts || []).map(s => ({
            name: s.name, duration: s.duration,
            invokerType: s.invokerType, sourceURL: s.sourceURL,
            sourceFunctionName: s.sourceFunctionName,
            forcedStyleAndLayoutDuration: s.forcedStyleAndLayoutDuration,
          })),
        });
      }
    }).observe({ type: "long-animation-frame", buffered: true });
  } catch (e) { window.__loaf_err = String(e); }

  try {
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.__longTasks.push({
          duration: e.duration, startTime: e.startTime,
          attribution: (e.attribution || []).map(a => ({
            containerType: a.containerType, containerSrc: a.containerSrc,
          })),
        });
      }
    }).observe({ type: "longtask", buffered: true });
  } catch (e) {}

  window.__direct = { lcp: null, cls: 0, longestInteraction: 0 };
  try {
    new PerformanceObserver((list) => {
      const entries = list.getEntries();
      const last = entries[entries.length - 1];
      if (last) window.__direct.lcp = { value: last.startTime,
        element: last.element?.tagName, url: last.url, size: last.size };
    }).observe({ type: "largest-contentful-paint", buffered: true });
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) if (!e.hadRecentInput) window.__direct.cls += e.value;
    }).observe({ type: "layout-shift", buffered: true });
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        const d = e.processingEnd - e.startTime;
        if (d > window.__direct.longestInteraction) window.__direct.longestInteraction = d;
      }
    }).observe({ type: "event", durationThreshold: 16, buffered: true });
  } catch (e) { window.__direct_err = String(e); }

  window.__perfCapture = () => {
    const nav = performance.getEntriesByType("navigation")[0];
    const navPhases = nav ? {
      redirect: nav.redirectEnd - nav.redirectStart,
      dns: nav.domainLookupEnd - nav.domainLookupStart,
      tcp: nav.connectEnd - nav.connectStart,
      tls: nav.secureConnectionStart > 0 ? nav.connectEnd - nav.secureConnectionStart : 0,
      request: nav.responseStart - nav.requestStart,
      response: nav.responseEnd - nav.responseStart,
      domInteractive: nav.domInteractive,
      domContentLoaded: nav.domContentLoadedEventEnd,
      loadEvent: nav.loadEventEnd,
      transferSize: nav.transferSize, encodedBodySize: nav.encodedBodySize,
      decodedBodySize: nav.decodedBodySize, nextHopProtocol: nav.nextHopProtocol,
      type: nav.type, activationStart: nav.activationStart,
    } : null;
    const resources = performance.getEntriesByType("resource").map(r => ({
      name: r.name, initiatorType: r.initiatorType, nextHopProtocol: r.nextHopProtocol,
      startTime: r.startTime, redirect: r.redirectEnd - r.redirectStart,
      dns: r.domainLookupEnd - r.domainLookupStart, tcp: r.connectEnd - r.connectStart,
      tls: r.secureConnectionStart > 0 ? r.connectEnd - r.secureConnectionStart : 0,
      ttfb: r.responseStart > 0 ? r.responseStart - r.requestStart : 0,
      download: r.responseEnd - r.responseStart, total: r.duration,
      transferSize: r.transferSize, encodedBodySize: r.encodedBodySize,
      decodedBodySize: r.decodedBodySize, renderBlockingStatus: r.renderBlockingStatus,
    }));
    const sameOrigin = resources.filter(r => {
      try { return new URL(r.name).origin === location.origin; } catch { return false; }
    });
    const reused = sameOrigin.filter(r => r.tcp === 0 && r.dns === 0).length;
    const hits = resources.filter(r => r.transferSize === 0 && r.encodedBodySize > 0).length;
    const hosts = new Set(resources.map(r => { try { return new URL(r.name).host; } catch { return null; } }).filter(Boolean));
    return {
      navigation: navPhases, resources,
      derived: {
        connectionReuseRate: sameOrigin.length ? reused / sameOrigin.length : null,
        cacheHitRate: resources.length ? hits / resources.length : null,
        uniqueHosts: hosts.size,
        totalTransferBytes: resources.reduce((s, r) => s + (r.transferSize || 0), 0),
        totalDecodedBytes: resources.reduce((s, r) => s + (r.decodedBodySize || 0), 0),
        renderBlockingCount: resources.filter(r => r.renderBlockingStatus === "blocking").length,
      },
    };
  };
});

try {
  await page.goto(URL, { waitUntil: "load", timeout: 60000 });
  // Extra wait so lazy-loaded + async scripts register
  await new Promise(r => setTimeout(r, 4000));
} catch (e) { console.error("goto failed:", e.message); }

const clickedSelector = await page.evaluate(() => {
  const candidates = [
    "button:not([disabled]):not([aria-hidden=true])",
    "[role=button]:not([aria-disabled=true])",
    "a.cta, a.btn, a[class*='button']",
    "input[type=submit]",
    "nav a[href]",
    "a[href]:not([href^='#']):not([href^='mailto'])",
  ];
  for (const sel of candidates) {
    const el = document.querySelector(sel);
    if (el) {
      const rect = el.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0 && rect.top < innerHeight * 2) {
        el.scrollIntoView({ block: "center" });
        return sel + (el.textContent ? ` [${el.textContent.slice(0,30).trim()}]` : "");
      }
    }
  }
  return null;
});

if (clickedSelector) {
  const sel = clickedSelector.split(" [")[0];
  await new Promise(r => setTimeout(r, 400));
  try {
    await page.click(sel, { delay: 20 });
    await new Promise(r => setTimeout(r, 1500));
  } catch (e) {}
}
await page.evaluate(() => window.scrollBy(0, 600));
await new Promise(r => setTimeout(r, 800));

const data = await page.evaluate(() => ({
  vitals: window.__vitals, loaf: window.__loaf, longTasks: window.__longTasks,
  directAPI: window.__direct, loafError: window.__loaf_err, directError: window.__direct_err,
  navTiming: window.__perfCapture(),
  navigationType: performance.getEntriesByType("navigation")[0]?.type,
  clickedCTA: null, userAgent: navigator.userAgent,
}));
data.clickedCTA = clickedSelector;

writeFileSync(OUT, JSON.stringify(data, null, 2));
await browser.close();
console.log(`wrote ${OUT}: ${data.loaf.length} LoAF, ${data.longTasks.length} LT, resources=${data.navTiming?.resources?.length || 0}`);
