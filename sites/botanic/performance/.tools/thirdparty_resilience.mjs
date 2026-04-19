// Third-party resilience probe — for each detected 3P host, test whether the
// page still works when that host is blocked (fail-closed detection), and whether
// load time / LCP changes meaningfully.
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const URL = process.argv[2] || "https://botanic.com.pl/";
const OUT = process.argv[3] || "./audit-data/thirdparty.json";

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});

async function probe(blockHosts) {
  const page = await browser.newPage();
  await page.setUserAgent("Mozilla/5.0 (Linux; Android 11; moto g power (2021)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36");
  await page.setViewport({ width: 412, height: 915, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await page.setRequestInterception(true);
  const blocked = [];
  page.on("request", (req) => {
    try {
      const host = new URL(req.url()).host;
      if (blockHosts.some(h => host === h || host.endsWith("." + h))) {
        blocked.push(req.url());
        return req.abort();
      }
      req.continue();
    } catch { req.continue(); }
  });

  await page.evaluateOnNewDocument(() => {
    window.__lcp = null;
    try {
      new PerformanceObserver((list) => {
        const e = list.getEntries();
        const last = e[e.length - 1];
        if (last) window.__lcp = last.startTime;
      }).observe({ type: "largest-contentful-paint", buffered: true });
    } catch {}
  });

  const t0 = Date.now();
  let err = null;
  try { await page.goto(URL, { waitUntil: "load", timeout: 60000 }); }
  catch (e) { err = String(e); }
  await new Promise(r => setTimeout(r, 3000));

  const metrics = await page.evaluate(() => {
    const nav = performance.getEntriesByType("navigation")[0];
    const paints = performance.getEntriesByType("paint");
    return {
      lcp: window.__lcp,
      fcp: paints.find(p => p.name === "first-contentful-paint")?.startTime,
      load: nav?.loadEventEnd,
      dcl: nav?.domContentLoadedEventEnd,
      bodyText: document.body?.innerText?.length || 0,
      visibleImages: [...document.querySelectorAll("img")].filter(img => img.complete && img.naturalHeight > 0).length,
      jsErrors: (window.__errs || []).length,
    };
  });
  await page.close();
  return { blockHosts, blockedCount: blocked.length, wallClockMs: Date.now() - t0, err, metrics };
}

// Step 1: baseline (no blocking)
const baseline = await probe([]);

// Step 2: identify candidates from baseline run (use resource entries from attribution probe data)
// For this run we use a pre-known list of common 3P hosts + whatever appears
const candidateHosts = [
  "www.google-analytics.com",
  "www.googletagmanager.com",
  "connect.facebook.net",
  "stats.g.doubleclick.net",
  "www.google.com",
  "s.shpstr.pl",
  "static.shoper.pl",
  "cdn.shoper.pl",
];

const results = [{ label: "baseline", ...baseline }];

for (const h of candidateHosts) {
  const r = await probe([h]);
  results.push({ label: `block_${h}`, ...r });
}

// Step N: block all non-origin hosts
const allOffOrigin = await probe(candidateHosts);
results.push({ label: "block_all_known_3p", ...allOffOrigin });

writeFileSync(OUT, JSON.stringify({ url: URL, runs: results }, null, 2));
await browser.close();

console.log(`wrote ${OUT}`);
for (const r of results) {
  console.log(`  ${r.label}: lcp=${r.metrics?.lcp?.toFixed(0)}ms fcp=${r.metrics?.fcp?.toFixed(0)}ms load=${r.metrics?.load?.toFixed(0)}ms blocked=${r.blockedCount} wall=${r.wallClockMs}ms`);
}
