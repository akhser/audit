# Performance Audit — botanic.com.pl

**Date:** 2026-04-17
**Prompt version:** performance-audit-prompt-v7
**Platform:** IdoSell / Shoper (DCSaaS multi-tenant SaaS), theme `rwd_shoper_15` + merchant-custom `user.js`
**Scope:** home `/`, category `/szklarnie`, product `/pl/p/Szklarnia-Botanic-Rolnik-4M-PRO/75`

---

## TL;DR

**The origin is fast. Everything downstream is broken.** TTFB sits at 48–66 ms and TLS 1.3 is already deployed. But on a 4G-throttled Moto G Power (Lighthouse default mobile target), users wait **17–45 seconds** for the Largest Contentful Paint on the three flagship pages. The gap is entirely a payload-weight + main-thread problem:

- a **4.02 MB single JPEG banner** on the homepage with no `srcset`;
- **six overlapping Google Tag Manager / gtag bundles** (~850 KB compressed) fired on every page;
- **Google reCAPTCHA v3** (361 KB) eagerly loaded on every product page before any form is touched;
- **Ringostat** call-tracking + **Yandex Metrica** + **Microsoft Clarity** stacked on top of GA4 and Google Ads remarketing;
- **HTTP/1.1 only**, so the 99–217 resources per page serialize through a 6-connection-per-origin pipe;
- a naive hand-rolled Service Worker with a global `v2` cache key and **no `response.ok` check**;
- desktop CLS on the category page = **0.674** — ~2.7× the "poor" threshold.

Five Tier-0 changes (content + GTM + HSTS + form lazy-load), estimated at **≤16 person-hours** total, are expected to move mobile Lighthouse Performance from **0.38–0.51** to **0.7–0.8**. A subsequent Tier-1 effort (HTTP/2 at origin, Speculation Rules prerender, Workbox rewrite, main-bundle split) is expected to land the site in the 0.85+ range and make category→product navigation feel instant.

---

## 1. Core Web Vitals (lab surrogate — Lighthouse 13.1.0, 4G, Moto G Power)

| URL       | Perf  | LCP        | FCP        | TBT      | CLS      | Speed Index | TTFB   |
|-----------|-------|------------|------------|----------|----------|-------------|--------|
| home      | 0.51  | **26.6 s** | 7.4 s      | 282 ms   | 0        | 9.6 s       | 57 ms  |
| category  | 0.38  | **17.3 s** | 7.8 s      | **708 ms** | 0.09   | 7.9 s       | 49 ms  |
| product   | 0.46  | **45.2 s** | **17.9 s** | 381 ms   | 0.001    | 18.0 s      | 66 ms  |

Desktop preset (wired, unthrottled) is decent (LCP 1.5–5.8 s, Perf 0.45–0.66). This confirms the origin and infrastructure are not the bottleneck — **all of the mobile collapse is in the payload and main-thread**, which is the scope the merchant can actually control.

---

## 2. What is actually going wrong

### 2.1 Payload weight (the single biggest lever)

| Page     | Total transfer | Images    | Single worst asset                                              |
|----------|---------------:|----------:|-----------------------------------------------------------------|
| home     | **13.5 MB**    | 146       | `userdata/public/news/images/58.jpg` = **4.02 MB**              |
| category | 2.17 MB        | 130       | banners ≈ 1 MB                                                  |
| product  | 10.5 MB        | **217**   | gallery thumbs + 6 iframes                                      |

No `srcset`, no `sizes`, no `fetchpriority`, no explicit `width`/`height` on most banners. The theme ships sibling WebP banners (`banner_0704.webp`, `banner_0501.webp`) but the largest asset is an unoptimized JPEG in the merchant's `/userdata/public/news/` upload folder — a content-management artifact, not a theme bug.

### 2.2 Third-party JavaScript sprawl

The product page loads **six GTM/gtag bundles**, **reCAPTCHA v3**, **Ringostat**, **Yandex Metrica**, **MS Clarity**, **Common Ninja**, **Comfino BNPL**, **Zoho Forms**, **DCSaaS CDN scripts**, and **WiseCommerce feed scripts** — from **28 unique hosts**. Lighthouse's `unused-javascript` audit estimates **5.79 s of wall-clock savings** on the product page alone if the dead bytes go away:

| File                                                           | Size   | Waste | Waste %  |
|----------------------------------------------------------------|-------:|------:|---------:|
| `gstatic.com/recaptcha/…/recaptcha__en.js` (product only)      | 361 KB | 162 KB| 45%      |
| `botanic.com.pl/assets/js/frontstore/main.89d7…min.js`         | 257 KB | 161 KB| 63%      |
| `googletagmanager.com/gtag/js?id=G-59ZWDP9ZH4&cx=c`            | 177 KB | 113 KB| 64%      |
| `script.ringostat.com/v4/…`                                    | 144 KB | 107 KB| 74%      |
| `cdn.commoninja.com/scripts/sdk/main.js`                       | 137 KB |  89 KB| 65%      |
| `googletagmanager.com/gtm.js?id=GTM-5KCPK6FS`                  | 148 KB |  69 KB| 47%      |
| `gtag/js?id=G-59ZWDP9ZH4&l=dataLayer`                          | 177 KB |  61 KB| 34%      |
| `gtag/js?id=G-3Q5ZV276CY&l=campaignLayer`                      | 140 KB |  60 KB| 43%      |
| `gtag/js?id=AW-16606992802`                                    | 140 KB |  55 KB| 39%      |
| `mc.yandex.ru/metrika/tag.js?id=104806250`                     |  97 KB |  45 KB| 47%      |

The "six GTMs" is the classic symptom of **two separate marketing agencies both installing their own GA4 + Google Ads stack** without reconciling through one GTM container. It is pure redundant download and parse.

### 2.3 Transport layer

- `HTTP/1.1`, no `Alt-Svc`, no advertised HTTP/3. Every resource competes for 6 sockets per origin.
- TLS 1.3 with `TLS_AES_256_GCM_SHA384` — good.
- `HSTS: max-age=60` — effectively disabled (should be 31,536,000).
- No `103 Early Hints` observed.
- 0-RTT / early-data not available.

### 2.4 Main-thread (LoAF attribution, unthrottled Chrome)

The heaviest Long Animation Frames aren't on the homepage (worst blocking = 34 ms) — they're on **product and category pages, attributed to `skins/user/rwd_shoper_15/js/user.js`** (merchant-custom JS) and `main.89d7…min.js` event-listener `B`:

- Product page: 320 ms + 249 ms blocking durations — real INP risk.
- Category: 91 ms on `user.js` user-callback.

Lighthouse mobile `mainthread-work-breakdown` agrees — product page is at **24.2 s** of mainthread work, 4.7 s of that is JS bootup.

### 2.5 Layout stability

Desktop category CLS = **0.674**. Two attributed shifters:
1. `div.wrap > div.main > div.innermain > div` — the product grid injecting after initial paint.
2. `div.rngst_phone_button` — the Ringostat floating phone widget injecting post-load.

Mobile CLS is better (0.09 on category, near-zero on product) but the desktop number alone will drag the site's CrUX CWV grade.

### 2.6 Service Worker

A hand-rolled SW at `/libraries/scripts/sw.js` (4.8 KB, activated) uses **naive CacheFirst** with a single global cache name `v2`, no expiration, no `response.ok` check, no Workbox, no precache manifest, and no HTML-navigation caching. It *does* work — flow-trace confirmed 66.7% cache hit rate on a warm homepage revisit with **0 bytes of transfer** — but it doesn't help first-visit LCP (the bottlenecked path), and it risks cache-poisoning on a 5xx response.

### 2.7 What's already OK

- TTFB 48–66 ms — the origin is fast.
- Connection reuse rate 90–95% once connected.
- **bfcache is eligible and active** (`performance.notRestoredReasons() === null`, `pageshow.persisted === true` on back-nav).
- `<link rel=preload>` × 5 per page is present.
- Product-page CLS on mobile is effectively zero (gallery dimensions are set).

---

## 3. Prioritized roadmap

The full roadmap with justification and code snippets lives in `audit-strategy/strategy.md`. Condensed view:

### Tier 0 — ≤16 hours, content/GTM/config only (expected Perf 0.38–0.51 → 0.7–0.8)

| # | Action                                                                  | Effort | LCP win (mobile)    |
|---|-------------------------------------------------------------------------|-------:|---------------------|
| T0-1 | Ship `srcset`/`sizes`/WebP for banners; re-upload 4 MB hero at right sizes | 4–8 h | –8 to –15 s home |
| T0-2 | Collapse six GTM/gtag bundles into one container; remove inline duplicates | 4 h   | –2 to –4 s everywhere |
| T0-3 | Reserve space for Ringostat widget; add `width`/`height` to category images; fix grid-injection CLS | 2–4 h | desktop CLS 0.67 → <0.1 |
| T0-4 | Defer reCAPTCHA v3 to form-interaction                                  | 1–2 h | –1 to –2 s on PDP |
| T0-5 | HSTS `max-age=60` → `31536000`                                          | 15 min| –1 RTT on refresh |

### Tier 1 — days/weeks, needs theme dev + platform (0.7–0.8 → 0.85+)

| # | Action                                                                  | Effort | Win                     |
|---|-------------------------------------------------------------------------|-------:|-------------------------|
| T1-1 | Enable HTTP/2 (and HTTP/3) at DCSaaS via support ticket              | 1 h filed | –1 to –3 s LCP       |
| T1-2 | Speculation Rules manifest: prerender `/pl/p/*` on hover, prefetch cart | 2 h    | **category→PDP → instant** |
| T1-3 | Replace hand-rolled SW with Workbox SWR + nav preload + expiration    | 2–3 d  | repeat-visit −0.5–1.5 s |
| T1-4 | Split `main.89d7…min.js` (257 KB, 67% unused) into route-shaped chunks | 1–2 w  | –120 KB, –1–2 s TBT     |
| T1-5 | Load Ringostat on `requestIdleCallback` / first scroll                 | 2 h    | –0.5 s TBT, –107 KB JS  |

### Tier 2 — 2026-era polish

103 Early Hints from origin; 0-RTT / TLS early data; View Transitions API for back-nav; reconsider Yandex Metrica for PL audience; Turnstile/hCaptcha in place of reCAPTCHA; AVIF + `fetchpriority` hints.

---

## 4. Verification gates

**After Tier 0**
- Re-run Lighthouse mobile on all 3 URLs. Pass bar: home LCP < 10 s, category LCP < 8 s, product LCP < 10 s, category desktop CLS < 0.1.
- `third-party-summary` total transfer < 600 KB / page.
- Confirm GA4 + Google Ads events still fire via GTM Preview mode.

**After Tier 1**
- `curl -I -- https://botanic.com.pl/` reports `HTTP/2` (or `HTTP/3` with `alt-svc`).
- DevTools Application → Speculation Rules lists the manifest; confirm prerender fires on hover.
- CrUX origin reflects the mobile LCP improvement after ~28 days (needs API key to pull).

**After Tier 2**
- Field INP P75 < 200 ms via web-vitals.js sample.
- `performance.notRestoredReasons()` still null on back-nav (bfcache not regressed).

---

## 5. Evidence index

| Artifact path                                                        | What it contains                                         |
|----------------------------------------------------------------------|----------------------------------------------------------|
| `audit-data/protocol.json`                                           | HTTP version, TLS cipher, Alt-Svc, ECH, early-data       |
| `audit-data/headers/*.txt`                                           | Raw response headers for all 3 URLs                      |
| `audit-data/html_*.html`                                             | Captured HTML of each URL                                |
| `audit-data/inventory/*.json`                                        | HTML-parser counts + framework markers                   |
| `audit-data/lighthouse/lh_{mobile,desktop}_*.json`                   | Full Lighthouse reports                                  |
| `audit-data/attribution_*.json`                                      | Puppeteer LoAF + longtask + LCP + resource timing        |
| `audit-data/sw_*.json` + `/tmp/botanic_sw.js`                        | SW multi-layer detection + full script                   |
| `audit-data/bfcache.json`                                            | Bfcache restore confirmation                             |
| `audit-data/flow.json`                                               | 5-hop session-flow trace                                 |
| `audit-data/thirdparty.json`                                         | 3P resilience probe (inconclusive due to SW warming)     |
| `audit-findings/findings.md`                                         | Full diagnostic writeup with tables                      |
| `audit-findings/attribution_summary.json`                            | Per-URL attribution aggregates                           |
| `audit-strategy/strategy.md`                                         | Tiered roadmap with code snippets & effort sizing        |

---

## 6. Notes & caveats

- **PageSpeed Insights (PSI)** was blocked by Google — the anonymous project has 0 daily quota and returned HTTP 429. Marker in `audit-data/psi_status.json`. Lighthouse was run locally as a direct fallback; results are representative but the field-data view (CrUX) is unavailable without an API key.
- **CrUX origin history** (longitudinal) is gated behind the Google API key; requires the merchant to provision one. For a site with this much opportunity, the deltas over 28 d after Tier 0 deploy will be large and well worth pulling.
- **Third-party resilience probe** was inconclusive in isolated puppeteer runs because the SW cache warmed across same-browser page instances. The correct methodology is a one-shot process-per-host run, which wasn't necessary because the GTM stack and reCAPTCHA findings are independently justified by Lighthouse `unused-javascript`. Left as a future refinement.
- **`user.js` under `skins/user/rwd_shoper_15/`** is merchant-customizable: changes there are non-destructive and do not touch the IdoSell platform code.
