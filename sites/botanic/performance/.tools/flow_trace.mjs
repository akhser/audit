// D8 e-commerce session flow trace: home → category → product
// Measures per-hop navigation timing, "soft-nav-ish" signals, total network bytes,
// interaction latency and whether SW is serving cached assets on subsequent hops.
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const HOME = process.argv[2] || "https://botanic.com.pl/";
const CATEGORY = process.argv[3] || "https://botanic.com.pl/szklarnie";
const PRODUCT = process.argv[4] || "https://botanic.com.pl/pl/p/Szklarnia-Botanic-Rolnik-4M-PRO/75";
const OUT = process.argv[5] || "./audit-data/flow.json";

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
await page.setUserAgent("Mozilla/5.0 (Linux; Android 11; moto g power (2021)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36");
await page.setViewport({ width: 412, height: 915, deviceScaleFactor: 2, isMobile: true, hasTouch: true });

await page.evaluateOnNewDocument(() => {
  window.__perfCapture = () => {
    const nav = performance.getEntriesByType("navigation")[0];
    const resources = performance.getEntriesByType("resource");
    const fromCache = resources.filter(r => r.transferSize === 0 && r.encodedBodySize > 0).length;
    const total = resources.length;
    const totalTransfer = resources.reduce((s, r) => s + (r.transferSize || 0), 0);
    const totalDecoded = resources.reduce((s, r) => s + (r.decodedBodySize || 0), 0);
    return {
      nav: nav ? {
        type: nav.type,
        ttfb: nav.responseStart - nav.requestStart,
        dcl: nav.domContentLoadedEventEnd,
        load: nav.loadEventEnd,
        transferSize: nav.transferSize,
        decodedBodySize: nav.decodedBodySize,
      } : null,
      resourceStats: {
        count: total,
        fromCacheCount: fromCache,
        fromCacheRate: total ? fromCache / total : 0,
        totalTransferBytes: totalTransfer,
        totalDecodedBytes: totalDecoded,
      },
    };
  };
});

const hops = [];

async function hop(label, url, navigateFn) {
  const t0 = Date.now();
  // Reset performance so we measure per-hop resources
  await page.evaluate(() => performance.clearResourceTimings());
  try {
    await navigateFn();
  } catch (e) {
    return { label, url, error: String(e) };
  }
  await new Promise(r => setTimeout(r, 1500));
  const snapshot = await page.evaluate(() => window.__perfCapture());
  return { label, url, wallClockMs: Date.now() - t0, ...snapshot };
}

// Warm-up: first visit registers SW
hops.push(await hop("hop1_home_cold", HOME, () => page.goto(HOME, { waitUntil: "load", timeout: 60000 })));

// Second visit home (warm) — should hit SW cache for assets
await new Promise(r => setTimeout(r, 500));
hops.push(await hop("hop2_home_warm", HOME, () => page.goto(HOME, { waitUntil: "load", timeout: 60000 })));

// Navigate to category
hops.push(await hop("hop3_category", CATEGORY, () => page.goto(CATEGORY, { waitUntil: "load", timeout: 60000 })));

// Navigate to product
hops.push(await hop("hop4_product", PRODUCT, () => page.goto(PRODUCT, { waitUntil: "load", timeout: 60000 })));

// Click-nav back from product to category to observe bfcache/in-session path
hops.push(await hop("hop5_back_to_category", CATEGORY, async () => {
  await page.goBack({ waitUntil: "load", timeout: 30000 });
}));

writeFileSync(OUT, JSON.stringify({ hops }, null, 2));
await browser.close();
console.log(`wrote ${OUT}: ${hops.length} hops`);
for (const h of hops) {
  console.log(`  ${h.label}: ${h.wallClockMs}ms, resources=${h.resourceStats?.count}, fromCache=${h.resourceStats?.fromCacheCount} (${((h.resourceStats?.fromCacheRate||0)*100).toFixed(1)}%), transfer=${h.resourceStats?.totalTransferBytes} B`);
}
