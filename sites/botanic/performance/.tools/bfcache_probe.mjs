// Bfcache probe — navigates to URL, goes to another page, then back,
// and captures whether the restore was from bfcache via NotRestoredReasons API
// plus pageshow.persisted.
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const URL = process.argv[2];
const OUT = process.argv[3] || "./audit-data/bfcache.json";
const SECOND = "about:blank"; // neutral second page

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
await page.setUserAgent("Mozilla/5.0 (Linux; Android 11; moto g power (2021)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36");
await page.setViewport({ width: 412, height: 915, deviceScaleFactor: 2, isMobile: true, hasTouch: true });

await page.evaluateOnNewDocument(() => {
  window.__bfcache = { pageshowEvents: [], pagehideEvents: [], notRestoredReasons: null };
  addEventListener("pageshow", (e) => {
    window.__bfcache.pageshowEvents.push({
      persisted: e.persisted,
      timeStamp: e.timeStamp,
    });
  });
  addEventListener("pagehide", (e) => {
    window.__bfcache.pagehideEvents.push({
      persisted: e.persisted,
      timeStamp: e.timeStamp,
    });
  });
});

const result = { url: URL, navigations: [], errors: [] };

try {
  await page.goto(URL, { waitUntil: "load", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1500));

  // Capture headers that affect bfcache eligibility
  const resp = await page.evaluate(async (u) => {
    try {
      const r = await fetch(u, { method: "GET", cache: "no-store" });
      return {
        "cache-control": r.headers.get("cache-control"),
        "no-store": /no-store/i.test(r.headers.get("cache-control") || ""),
      };
    } catch (e) { return { err: String(e) }; }
  }, URL);
  result.navigations.push({ step: "initial-load", resp });

  // Snapshot NotRestoredReasons on first load (should be null since this is a fresh nav)
  const nrrInitial = await page.evaluate(() => {
    try {
      const nav = performance.getEntriesByType("navigation")[0];
      return nav && typeof nav.notRestoredReasons === "function"
        ? nav.notRestoredReasons() : (nav ? nav.notRestoredReasons : "api-unavailable");
    } catch (e) { return "err:" + String(e); }
  });
  result.navigations.push({ step: "initial-nrr", nrrInitial });

  // Go forward to neutral page
  await page.goto(SECOND, { waitUntil: "load", timeout: 30000 });
  await new Promise(r => setTimeout(r, 500));

  // Go back
  await page.goBack({ waitUntil: "load", timeout: 30000 });
  await new Promise(r => setTimeout(r, 1500));

  const backReport = await page.evaluate(() => {
    const nav = performance.getEntriesByType("navigation")[0];
    let nrr = null;
    try {
      nrr = nav && typeof nav.notRestoredReasons === "function"
        ? nav.notRestoredReasons() : (nav ? nav.notRestoredReasons : "api-unavailable");
    } catch (e) { nrr = "err:" + String(e); }
    return {
      bfcacheState: window.__bfcache,
      navigationType: nav?.type,
      notRestoredReasons: nrr,
    };
  });
  result.navigations.push({ step: "back-restore", backReport });

  // Determine inferred bfcache eligibility
  const shown = backReport.bfcacheState.pageshowEvents;
  const lastShown = shown[shown.length - 1];
  result.bfcacheRestored = Boolean(lastShown?.persisted);
} catch (e) {
  result.errors.push(String(e));
}

writeFileSync(OUT, JSON.stringify(result, null, 2));
await browser.close();
console.log(`wrote ${OUT}: restored=${result.bfcacheRestored}`);
