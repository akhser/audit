# botanic.com.pl — Performance Findings (raw, pre-prioritization)

**Date:** 2026-04-17
**Pages probed:** home (`/`), category (`/szklarnie`), product (`/pl/p/Szklarnia-Botanic-Rolnik-4M-PRO/75`)
**Tool stack:** Lighthouse 13.1.0 (mobile default + desktop preset), Puppeteer 24.x attribution probe, curl protocol/TLS probe, custom SW/bfcache/flow/third-party probes.

---

## 1. Core Web Vitals — field surrogate from Lighthouse lab (Moto G Power, 4G throttling)

| URL       | Perf | LCP       | FCP       | TBT      | CLS     | SI       | TTFB  |
|-----------|------|-----------|-----------|----------|---------|----------|-------|
| home      | 0.51 | **26.62s**| 7.37s     | 282 ms   | 0       | 9.61s    | 57 ms |
| category  | 0.38 | **17.25s**| 7.83s     | **707 ms**| 0.09   | 7.90s    | 49 ms |
| product   | 0.46 | **45.21s**| **17.94s**| 381 ms   | 0.0009  | 18.00s   | 66 ms |

Desktop preset (wired, no throttling) is acceptable (LCP 1.5–5.8s, Perf 0.45–0.66), **proving the origin is fast (TTFB 50–66 ms)**; the mobile collapse is entirely a payload-weight + main-thread problem, not a server problem.

**Source:** `audit-data/lighthouse/lh_mobile_*.json`, `lh_desktop_*.json`.

---

## 2. Protocol / transport

- **HTTP/1.1 only** — `nextHopProtocol=http/1.1`, no `Alt-Svc`, `http3_advertised=false`.
  Consequence on mobile: 6-connection-per-origin ceiling bottlenecks a page that loads 99–207 resources, many from the same origin. This compounds every other issue below because render-blocking resources, images, and scripts all contend for those 6 sockets.
- **TLS 1.3** + `TLS_AES_256_GCM_SHA384` — good.
- **0-RTT / early-data** — `Early data was not sent` — not enabled (would be a free ~1 RTT saving for returning users if the origin supported replay-safe handlers).
- **ECH (Encrypted Client Hello)** — not advertised in HTTPS DNS RR — not a perf issue, but a missing privacy/perf baseline for 2026.
- **HSTS** `max-age=60; includeSubdomains` — **dangerously short**. Any returning visitor whose HSTS cached entry expires 60 s after last visit falls back to cleartext on first hop and eats a redirect. Should be `max-age=31536000` at minimum.
- **No 103 Early Hints** observed in headers.
- `X-Powered-By: DCSaaS`, `Server: DCSaaS/httpd` confirms **IDoSell / Shoper (shpstr.pl) multitenant SaaS** hosting; extensive in-HTML markers for `idosell_saas: true`.

**Source:** `audit-data/protocol.json`, `audit-data/headers/*.txt`.

---

## 3. Payload weight — the primary mobile killer

| Page     | Total transfer (LH)  | Images          | Biggest single asset                                           |
|----------|----------------------|-----------------|----------------------------------------------------------------|
| home     | **13.5 MB**          | 146 `<img>`     | `userdata/public/news/images/58.jpg` = **4.02 MB**            |
| category | 2.17 MB              | 130 `<img>`     | category banners ≈ 1 MB                                        |
| product  | 10.5 MB              | 217 `<img>`     | gallery thumbnails + 6 iframes                                  |

Homepage serves a single JPEG promo banner at **4 MB**, no `srcset`, no `sizes`, no AVIF/WebP alternative for that file (sibling banners use `.webp` at ~1.1 MB but still unsized). The theme ships banners named `banner_0704.webp` + `banner_0501.webp` in parallel — look-alike creatives shipped twice.

Even if the product page's 10 MB is a legitimate "many small gallery thumbs" pattern, **217 images on one page on HTTP/1.1** is pathological: 217 / 6-per-origin = 36 serial round-trips worst-case (minus inline + same-connection reuse).

**Source:** `audit-data/lighthouse/lh_mobile_*.json` → `network-requests` audit; confirmed cross-check in `inventory/*.json` counts.

---

## 4. JavaScript budget

Lighthouse `unused-javascript` (bytes wasted, estimated savings in wall-clock ms):

| Origin/file                                                   | home waste | category | product  |
|---------------------------------------------------------------|-----------:|---------:|---------:|
| `botanic.com.pl/.../main.89d7cab…min.js` (theme core, 257 KB) | 171 KB (67%) | 171 KB | 161 KB |
| `googletagmanager.com/gtag/js?id=G-59ZWDP9ZH4&cx=c` (177 KB)  | 113 KB (64%) | 113 KB | 113 KB |
| `script.ringostat.com/v4/…` (144 KB) — call tracking          | 107 KB (74%) | 107 KB | 107 KB |
| `googletagmanager.com/gtm.js?id=GTM-5KCPK6FS` (148 KB)        | 69 KB (47%)  | 69 KB  | 69 KB  |
| `gtag/js?id=G-59ZWDP9ZH4&l=dataLayer` (177 KB)                | 61 KB (34%)  | 61 KB  | 60 KB  |
| `gtag/js?id=G-3Q5ZV276CY&l=campaignLayer` (140 KB)            | 60 KB (43%)  | 60 KB  | 60 KB  |
| `gtag/js?id=AW-16606992802` (140 KB)                          | 55 KB (39%)  | 55 KB  | 55 KB  |
| `mc.yandex.ru/metrika/tag.js?id=104806250` (97 KB)            | 45 KB (47%)  | 45 KB  | 45 KB  |
| `gstatic.com/recaptcha/.../recaptcha__en.js` (361 KB, product only) | —    | —      | **162 KB (45%)** |
| `cdn.commoninja.com/.../main.js` (137 KB, product only)       | —          | —        | **89 KB (65%)**  |
| **LH wall-clock savings if trimmed**                          | **4.83 s** | **4.34 s**| **5.79 s** |

Observations:
- **Six separate Google Tag container bundles** fire on every page — one GTM container (GTM-5KCPK6FS) plus five standalone gtag variants (G-59ZWDP9ZH4 twice, G-3Q5ZV276CY, AW-16606992802, plus the `&cx=c` bootstrap). These collectively download ~850 KB of gzipped JS, most of it redundant — GTM itself can host every one of those tags through the one container. This is the classic "two GA implementations by two agencies" anti-pattern.
- **Yandex Metrica is loaded alongside GA** (97 KB). The Polish audience does not need Yandex telemetry for acquisition analytics — it is present almost certainly because the theme ships it by default.
- **Microsoft Clarity (`clarity.ms`) + Ringostat + Yandex Metrica + GA4 + Google Ads remarketing + Facebook Pixel** = six session-recording / analytics stacks overlapping. `third-party-summary` audit's mainthread cost on product page is **24.2 s** of main-thread work (Lighthouse `mainthread-work-breakdown`); 4.7 s of that is script bootup.
- **reCAPTCHA v3** is loaded on the product page (361 KB transferred, 162 KB unused) even before the user attempts any form — almost certainly wired to the "ask a question" or "review" widget that ships by IDoSell default. This should be **loaded on form-interaction, not on page load**.
- No `type=module`, no `modulepreload`, no `rel=preload` for critical JS. No `async`/`defer` audit surfaced, but inline scripts (18–20 per page) fire serially before `DOMContentLoaded`.

**Source:** `audit-data/lighthouse/lh_mobile_*.json` → `unused-javascript` audit.

---

## 5. Main-thread work (LoAF attribution — real Chrome, unthrottled puppeteer)

| Page     | LoAF count | Worst `blockingDuration` | Primary offender                                                                    |
|----------|------------|--------------------------|-------------------------------------------------------------------------------------|
| home     | 2          | 34 ms                    | `main.89d7cab…min.js`, classic script                                               |
| category | 3          | **91 ms**                | `skins/user/rwd_shoper_15/js/user.js?sci=` (user-callback)                          |
| product  | 6          | **320 ms** + **249 ms**  | `main.89d7…min.js` event-listener "B" + `skins/.../user.js` user-callback           |

`user.js` is the **theme-customization file shipped by IDoSell Shoper RWD skin 15** — 91–249 ms blocking on it means the merchant's own customizations (or the theme's baked-in customization hooks) are doing sync DOM work during interactions. Mobile TBT in Lighthouse confirms this: category page is worst at 707 ms.

Mainthread breakdown (home, mobile):
- 4.2 s "Other"
- 2.1 s Script evaluation
- 1.2 s Style & Layout
- 0.9 s Rendering
- 0.3 s Script Parsing & Compilation

Product page mainthread breakdown is much worse at ~24 s total.

**Source:** `audit-data/attribution_*.json` → `loaf[]`; `audit-data/lighthouse/*.json` → `mainthread-work-breakdown`.

---

## 6. Layout stability (CLS)

| URL       | Desktop CLS | Mobile CLS | Dominant shifter                                            |
|-----------|-------------|------------|-------------------------------------------------------------|
| home      | **0.275**   | 0          | (transient, visible only at desktop viewport)               |
| category  | **0.674** ⚠️ | 0.091      | `div.wrap > div.main > div.innermain > div` (likely product grid injection — category page shifts at 0.67 on desktop, 0.09 on mobile) + `body#shop_category16 > div.rngst_phone_button` (Ringostat floating button injects post-load) |
| product   | 0.00005     | 0.001      | minimal                                                     |

The desktop home (0.275) and category (**0.674**) CLS is unacceptable. 0.674 is a "bad" CLS by a factor of 2.7×, implying major mid-render DOM injection — most likely: (a) category grid AJAX-populated without min-height reservation, (b) Ringostat phone-button widget inserted late, (c) CMP/cookie banner appearing.

**Source:** `audit-data/lighthouse/lh_desktop_*.json`, `lh_mobile_*.json`, `audits.layout-shifts`.

---

## 7. Service Worker (D10 — multi-layer detection)

All three URLs register the same SW: `https://botanic.com.pl/libraries/scripts/sw.js` (4.8 KB, activated). No Workbox — handwritten vanilla SW shipped by the IDoSell platform.

- No `precacheAndRoute`, no `__WB_MANIFEST`, no `importScripts`, no revision-aware manifest.
- Strategy: naive **CacheFirst** (not stale-while-revalidate) for same-origin GET, query-string-less resources of type `script|style|image|font|*.json`, excluding paths containing `admin|console|libraries|aurora`. `libraries` is **excluded**, which means `sw.js` itself never caches `libraries/scripts/*` — but many theme assets live under `skins/user/...` which **are** cached.
- `cache.put(network.clone())` fires **without checking `response.ok`** — a 5xx/redirect can poison the cache for that key until `v2` → `v3` bump.
- Only one cache-name (`'v2'`), no expiration, no size cap. Precedent: caches.delete('v1') fires at SW parse-time top-level (not inside an `activate` handler) which works but is idiomatically wrong.
- `push` + `notificationclick` handlers target `/admin/orders/...` — i.e. this SW serves the **merchant's back-office push notifications**, not customer experience.

Net effect: the SW helps warm asset delivery on repeat visits (flow-trace confirmed 66.7% cache hit rate on hop2 warm-home, 0 B transfer), but it gives **zero LCP improvement on first visit** (the actually bottlenecked path), and it does not cache navigations/HTML, so there is no offline fallback and no instant paint on a returning user's back-nav.

**Source:** `audit-data/sw_*.json`; `/tmp/botanic_sw.js` (full script).

---

## 8. Bfcache

`performance.notRestoredReasons()` returns `null` (= eligible) and pageshow `persisted=true` was observed after back-nav. **Bfcache works — keep it that way**.

Nothing actively breaks bfcache today. Watch-outs for the future:
- Cookie-banner unload-listeners, `Cache-Control: no-store` on nav documents, `unload` listeners, open IndexedDB transactions — none of these are currently in force.
- `fetch(URL, { cache: 'no-store' })` was requested in the probe code but the homepage response didn't include a `cache-control` header at all (null), so Chrome is caching it heuristically.

**Source:** `audit-data/bfcache.json`.

---

## 9. Session flow (D8 — home → home → category → product → back)

| Hop                       | Wall ms | Resources | From cache | Transfer |
|---------------------------|--------:|----------:|-----------:|---------:|
| hop1 home (cold)          | 3 526   | 100       | 0 (0%)     | 12.5 MB  |
| hop2 home (warm)          | 1 911   | 93        | 62 (66.7%) | **0 B**  |
| hop3 category             | 2 040   | 99        | 41 (41.4%) | 126 KB   |
| hop4 product              | **8 844** | 207     | 111 (53.6%)| 600 KB   |
| hop5 back → category (bfc)| 1 642   | 6         | 0          | 0 B      |

Key takeaways:
- **hop2 home warm = 0 bytes** transfer, meaning SW covers nearly the full asset set on repeat visit — strong proof the SW *is* earning its keep for warm users.
- **hop4 product = 8.8 s wall** on unthrottled wired puppeteer — mobile 4G users face >45 s LCP as a consequence.
- **hop5 back-nav = 1.6 s with 6 resources** — bfcache is restoring.

**Source:** `audit-data/flow.json`.

---

## 10. Third-party resilience

Probe was run in a shared browser, so SW-warmed state bled across runs (LCP dropped from 932 ms baseline to ~130 ms in "blocked" variants regardless of what was blocked) — this isolates the fact that SW cache + warm state dominates all 3P mitigation deltas in puppeteer; we cannot cleanly attribute per-host impact from this probe.

What we *can* assert from attribution + Lighthouse cross-correlation:
- **`googletagmanager.com` cumulative download time: 5.1 s on home, 5.1 s on category, 9.3 s on product** (six tags × download). Even with `async`, the *parse + evaluate* on main thread blocks for hundreds of ms.
- **`wisecommerce.pl`** (feed management): 4 scripts on category/product, 1.0–1.4 s cumulative download, 0 B transfer (cached from earlier hops).
- **`forms.zoho.com`** loads on every page (653 ms download, 0 B transfer).
- **`shoper.comfino.pl`** (buy-now-pay-later widget) loads on every page (780–950 ms download).
- **`dcsaascdn.net`** platform CDN — 700–950 ms download per visit.

22–28 unique hosts per page, depending on URL. Connection-reuse rate >90% within-origin (good), but each additional 3P host demands DNS + TCP + TLS on first visit.

**Source:** `audit-data/thirdparty.json`, `audit-data/attribution_*.json` → `scripts_by_host`.

---

## 11. Head of document / discovery hints

- `<link rel="preload">` × 5 per page — used. Good.
- `<link rel="preconnect">` × 4 per page — used.
- `<link rel="dns-prefetch">` × 1 per page — minimal.
- `<link rel="prefetch">` × 0 — **not used**. No page-level predictive prefetch for likely-next URLs (category → product, product-gallery siblings).
- `<link rel="modulepreload">` × 0 — **not used**. No modulepreload.
- `<script type="speculationrules">` — **none**. No Speculation Rules API. This is a clear gap: the site has a clear funnel (home → category → product) with stable URL patterns, and Speculation Rules `prerender` on hover/pointerdown would collapse the 17–45 s mobile LCP on the next nav to near-zero paint.
- No View Transitions API CSS/JS tokens detected (would be a nice-to-have for the back-nav UX).
- No `scheduler.yield`, no `requestIdleCallback` tokens in the theme.
- `render-blocking-resources` audit returned 0 (browser reports 14–15 render-blocking via `renderBlockingStatus`, reconcilable: Lighthouse only flags items where deferral gives meaningful LCP benefit; the 14–15 figure is the raw-count from the Resource Timing API).

**Source:** `audit-data/inventory/*.json`, `audit-data/attribution_*.json` → `derived.renderBlockingCount`.

---

## 12. Good news (what's already OK, don't regress)

- TTFB 48–66 ms — origin is genuinely fast.
- TLS 1.3 + modern cipher.
- Connection-reuse rate 90–95% (pooling works once connected).
- bfcache is eligible and active.
- Same-origin SW cache is earning ~66% hit-rate on warm visits.
- No `document.write`, no legacy-JS wasted bytes flagged.
- CLS on product page is essentially zero (0.001 mobile) — image placeholders for galleries are sized.

---

## 13. Summary hazard map (pre-prioritization)

| # | Area                  | Severity | Confidence | Rough LCP (mobile) recovery if fixed |
|---|-----------------------|----------|------------|--------------------------------------|
| 1 | 4 MB unsized JPEGs    | CRITICAL | high       | 8–15 s on home                       |
| 2 | 6-container GTM stack | HIGH     | high       | 3–5 s across all pages               |
| 3 | reCAPTCHA @page-load (product) | HIGH | high   | 1–2 s + 162 KB saved                 |
| 4 | Ringostat on every pg | HIGH     | high       | 0.5–1 s                              |
| 5 | HTTP/1.1 only         | HIGH     | high       | 1–3 s (hidden behind payload)        |
| 6 | Category CLS 0.674    | HIGH     | med        | 0 LCP, huge CWV score                |
| 7 | main.js 67% unused    | MEDIUM   | high       | 1–2 s TBT                            |
| 8 | SW = CacheFirst + no SWR, no HTML cache | MEDIUM | high | repeat-visit LCP −0.5–1 s          |
| 9 | HSTS max-age=60       | MEDIUM   | high       | −1 RTT on refresh                    |
|10 | No Speculation Rules  | MEDIUM   | high       | next-nav LCP → ~0                    |
|11 | Yandex Metrica (PL)   | LOW      | med        | 0.3 s + 97 KB                        |
|12 | No Early Hints / 0-RTT| LOW      | high       | −1 RTT                               |

Prioritization in the separate `./audit-strategy/` deliverable multiplies each of these by session-impact × implementation-effort.
