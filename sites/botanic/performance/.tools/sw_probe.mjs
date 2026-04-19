// D10 Service Worker / Workbox multi-layer detection probe
// Loads the target URL in Puppeteer, waits for SW registration, then inspects:
//  - navigator.serviceWorker.getRegistrations()
//  - SW script bytes (fetched via page.evaluate + fetch)
//  - Workbox tokens (workbox-, WorkboxSW, precacheAndRoute, registerRoute, skipWaiting)
//  - importScripts targets
//  - Runtime namespace (self.workbox, self.__WB_*)
//  - Cache Storage keys + counts
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const URL = process.argv[2];
const OUT = process.argv[3] || "./audit-data/sw_probe.json";

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
await page.setUserAgent("Mozilla/5.0 (Linux; Android 11; moto g power (2021)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36");
await page.setViewport({ width: 412, height: 915, deviceScaleFactor: 2, isMobile: true, hasTouch: true });

try {
  await page.goto(URL, { waitUntil: "load", timeout: 60000 });
  await new Promise(r => setTimeout(r, 5000)); // SW settle time
} catch (e) { console.error("goto failed:", e.message); }

const swReport = await page.evaluate(async () => {
  const out = {
    supported: "serviceWorker" in navigator,
    registrations: [],
    cacheKeys: [],
    cacheItemCounts: {},
    swScriptAnalysis: [],
    runtimeNamespace: {
      hasWorkbox: typeof self.workbox !== "undefined",
      hasWB_MANIFEST: typeof self.__WB_MANIFEST !== "undefined",
      hasWB_DISABLE: typeof self.__WB_DISABLE_DEV_LOGS !== "undefined",
      wbKeys: Object.keys(self).filter(k => /^__WB|^workbox/i.test(k)),
    },
    errors: [],
  };

  if (!out.supported) return out;

  try {
    const regs = await navigator.serviceWorker.getRegistrations();
    for (const r of regs) {
      out.registrations.push({
        scope: r.scope,
        scriptURL: r.active?.scriptURL || r.installing?.scriptURL || r.waiting?.scriptURL,
        state: r.active?.state || r.installing?.state || r.waiting?.state,
        updateViaCache: r.updateViaCache,
      });
    }
  } catch (e) { out.errors.push("getRegistrations: " + String(e)); }

  try {
    if (self.caches) {
      const keys = await caches.keys();
      out.cacheKeys = keys;
      for (const k of keys) {
        try {
          const c = await caches.open(k);
          const items = await c.keys();
          out.cacheItemCounts[k] = items.length;
        } catch (e) { out.cacheItemCounts[k] = "err:" + String(e); }
      }
    }
  } catch (e) { out.errors.push("caches: " + String(e)); }

  // Fetch each SW script and analyze
  for (const r of out.registrations) {
    if (!r.scriptURL) continue;
    try {
      const resp = await fetch(r.scriptURL);
      const txt = await resp.text();
      const analysis = {
        scriptURL: r.scriptURL,
        size: txt.length,
        contentType: resp.headers.get("content-type"),
        cacheControl: resp.headers.get("cache-control"),
        tokens: {
          workboxKeyword: /workbox[-_]/i.test(txt),
          WorkboxSW: /WorkboxSW/.test(txt),
          precacheAndRoute: /precacheAndRoute/.test(txt),
          registerRoute: /registerRoute/.test(txt),
          skipWaiting: /skipWaiting/.test(txt),
          clientsClaim: /clientsClaim/.test(txt),
          NetworkFirst: /NetworkFirst/.test(txt),
          CacheFirst: /CacheFirst/.test(txt),
          StaleWhileRevalidate: /StaleWhileRevalidate/.test(txt),
          wbManifest: /__WB_MANIFEST/.test(txt),
          selfGoogle: /storage\.googleapis\.com\/workbox-cdn/.test(txt),
        },
        importScripts: [...txt.matchAll(/importScripts\s*\(\s*['"`]([^'"`]+)['"`]/g)].map(m => m[1]),
        buildArtifacts: {
          // detect specific build-time precache manifests (array of {url, revision})
          precacheManifestEntries: (txt.match(/\{\s*url\s*:\s*['"`][^'"`]+['"`]\s*,\s*revision\s*:/g) || []).length,
        },
        preview: txt.slice(0, 500),
      };
      out.swScriptAnalysis.push(analysis);
    } catch (e) {
      out.swScriptAnalysis.push({ scriptURL: r.scriptURL, error: String(e) });
    }
  }

  return out;
});

writeFileSync(OUT, JSON.stringify(swReport, null, 2));
await browser.close();
console.log(`wrote ${OUT}: ${swReport.registrations.length} regs, ${swReport.cacheKeys.length} cache buckets`);
