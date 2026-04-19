# botanic.com.pl — Performance Strategy & Prioritized Roadmap

**Site context:** Polish e-commerce on **IdoSell / Shoper (DCSaaS)** with the `rwd_shoper_15` theme and merchant-custom `user.js`. Product vertical = greenhouses / garden structures. Primary traffic is mobile (Polish CrUX origin data not available without API key but the mobile Lighthouse numbers alone establish this is the dominant UX tier). Conversion-path canon: **home → category (`/szklarnie`) → product (PDP) → add-to-cart → checkout**. The non-negotiable KPI-driving surfaces are **PDP and category**, in that order.

Strategy below scores each fix on a four-factor session-impact model:
`score = severity × frequency_of_exposure × conversion_proximity × implementation_tractability`
and then re-sorts by `(impact ÷ effort)`.

---

## Tier 0 — Stop-the-bleed (days 1–7)

These are quick wins that require **no platform or engineering-team dependency** — they are purely content / GTM / CDN / theme-config changes that the merchant can make directly through the IdoSell admin or the Google Tag Manager UI. They collectively are expected to cut mobile LCP by **8–15 s on the homepage** and cut product-page transfer by **>600 KB**.

### T0-1 Ship responsive images and kill the 4 MB banner
**Problem:** `userdata/public/news/images/58.jpg` is 4.02 MB on the homepage; plus six other unsized banners in the 200 KB–1 MB range. There is no `srcset`/`sizes`, so mobile downloads desktop-resolution assets.
**Fix:**
1. In the IdoSell / Shoper admin → Promotional content → Banner manager: re-upload each banner at desktop (1920w), tablet (1024w), and mobile (640w) sizes and ensure the `.webp` variant is generated. IdoSell has had auto-WebP since 2022; if the merchant hasn't toggled "Generate WebP for banners" in `Appearance → Graphics`, toggle it.
2. Replace `<img>` tags in the theme homepage templates (`skins/user/rwd_shoper_15/templates/main.tpl` or editor overrides) with `<img srcset="banner_640.webp 640w, banner_1024.webp 1024w, banner_1920.webp 1920w" sizes="(max-width: 767px) 100vw, 50vw" loading="lazy" decoding="async" width="…" height="…">`.
3. Add explicit `width`/`height` attributes — this single change will eliminate most of the category CLS 0.674 observation if the shifter is an image (see T0-3).
**Impact:** –8 to –15 s mobile LCP on home; –3 to –6 MB page weight. **Effort:** 4–8 h (content + one theme-tpl edit).

### T0-2 Collapse six GTM bundles into one container
**Problem:** Site ships `GTM-5KCPK6FS` **plus** five independent `gtag/js?id=…` variants (two different `G-59ZWDP9ZH4` instances, `G-3Q5ZV276CY` campaignLayer, `AW-16606992802` Google Ads conversion, `&cx=c` bootstrap). Cumulative gzipped JS download ~850 KB per page.
**Fix:**
1. Audit GTM container `GTM-5KCPK6FS`: verify all GA4 + Google Ads conversion tags live inside it. Any `gtag.js` snippets embedded directly in the Shoper admin's "HTML header / footer" fields should be removed — GTM will fire them.
2. Consolidate the two GA4 streams: `G-59ZWDP9ZH4` appearing twice (once as `cx=c&gtm=…`, once as `l=dataLayer`) is the symptom of Google Tag having its auto-installed snippet *plus* a manual copy. Remove the manual copy.
3. Use GTM's built-in **consent-gated trigger** + `wait_for_update` so Google Ads remarketing tags (`AW-…`) don't load on non-consenting sessions (GDPR + perf win).
4. Remove `G-3Q5ZV276CY` (campaignLayer) unless it's a genuinely separate property; usually this is a legacy test GA4 from an agency handoff.
**Impact:** –600 KB JS, –2 to –4 s TBT/LCP (Lighthouse `unused-javascript` estimated 4.83 s savings, most of it here). **Effort:** 4 h in GTM UI + 1 h regression-test of event firings.

### T0-3 Kill the category-page CLS ≥ 0.67
**Problem:** Desktop CLS on `/szklarnie` is **0.674** — catastrophic. Layout-shifts audit names `div.wrap > div.main > div.innermain > div` (late grid population) and `body#shop_category16 > div.rngst_phone_button` (Ringostat floating button injected post-load).
**Fix:**
1. **Reserve space for the Ringostat floating phone button** before its script executes: add `<div class="rngst_phone_button" style="position:fixed; bottom:16px; right:16px; width:56px; height:56px"></div>` as an empty shell in the theme body, so the Ringostat widget fills an already-reserved box instead of injecting one. (Or `aspect-ratio: 1` + explicit dimensions on whatever element Ringostat targets.)
2. **Category product grid:** audit the template — if the grid is server-rendered, shifts are likely from lazy-loaded images without `width`/`height`. If grid is AJAX-injected, reserve `min-height` based on expected row count (3–4 rows × 380 px card ≈ `min-height: 1520px`), or better: **SSR the grid fully** (IdoSell supports this via "Render category on server" option in the SEO panel).
3. **Cookie banner CMP** — verify any consent banner sets a fixed-position overlay rather than a flow-layout shifter.
**Impact:** CLS 0.674 → <0.1 on desktop. Keeps mobile CLS low-risk. **Effort:** 2–4 h.

### T0-4 Defer reCAPTCHA v3 until form interaction (product page)
**Problem:** `gstatic.com/recaptcha/…/recaptcha__en.js` is 361 KB transferred, 162 KB unused, on every product page. It's there for the "ask about this product" or "review" form.
**Fix:** Wrap the `<script src="…/recaptcha">` inclusion behind **import-on-interaction** — attach `pointerdown` / `focusin` listeners to the form fieldset, and inject the recaptcha script tag on first interaction. IdoSell themes expose `user.js` where this can live:
```js
document.querySelector('.product-ask-form')?.addEventListener('focusin', loadRecaptcha, { once: true });
function loadRecaptcha() {
  const s = document.createElement('script');
  s.src = 'https://www.google.com/recaptcha/api.js?render=YOUR_KEY';
  s.async = true;
  document.head.append(s);
}
```
**Impact:** –361 KB on product-page initial load; –1 to –2 s LCP on PDP. **Effort:** 1–2 h.

### T0-5 Raise HSTS to 1 year
**Problem:** `Strict-Transport-Security: max-age=60`. That's a 60-second TTL — functionally equivalent to not having HSTS.
**Fix:** In IdoSell admin → SEO & Security → HTTP headers, set HSTS to `max-age=31536000; includeSubdomains`. Once verified stable for a week, add `; preload` and submit to hstspreload.org.
**Impact:** saves ~1 RTT per returning user on non-HTTPS-first requests; also measurably improves Lighthouse "Best Practices" score. **Effort:** 15 min.

---

## Tier 1 — Framework & platform work (weeks 2–4)

These need a theme-developer or the merchant's agency. They unlock structural wins, not just content.

### T1-1 Enable HTTP/2 (and ideally HTTP/3) on DCSaaS
**Problem:** Origin negotiates `http/1.1` with no `Alt-Svc`. On a mobile page with 99–207 resources, 6-connection-per-origin saturates instantly and every additional resource eats a head-of-line block. HTTP/2 multiplexing alone is worth 1–3 s on pages this connection-bound, and HTTP/3 eliminates the TLS 1.3 + TCP round-trip entirely on poor-cellular networks (the target audience for a PL gardening retailer).
**Fix:** IdoSell / Shoper customers can request protocol upgrades through support; the underlying nginx / HAProxy stack at `DCSaaS/httpd` has H2 available but not enabled on this tenant. Open a ticket — "enable HTTP/2 for botanic.com.pl, and H3 + Alt-Svc if available on the tenant tier."
**Impact:** –1 to –3 s LCP on mobile; biggest lever once images are right-sized (T0-1). **Effort:** 1 h to file + wait on provider.

### T1-2 Ship a Speculation Rules manifest for predictive prerender
**Problem:** Zero use of Speculation Rules API, even though the site has a dead-obvious funnel.
**Fix:** Inject into every page template:
```html
<script type="speculationrules">
{
  "prerender": [
    { "where": { "href_matches": "/pl/p/*" },        "eagerness": "moderate" },
    { "where": { "href_matches": "/szklarnie*" },    "eagerness": "conservative" }
  ],
  "prefetch":  [
    { "where": { "href_matches": "/koszyk" },        "eagerness": "moderate" }
  ]
}
</script>
```
`moderate` = prerender on pointer-hover 200 ms; `conservative` = prerender on pointerdown. With bfcache eligible and no unload listeners, prerendered PDPs will commit in <100 ms when the user clicks through from category. This is the single highest-leverage change for the measured conversion path.
**Impact:** category → PDP LCP goes from 17–45 s to effectively 0 (instant page) for any user who hovers. Budget: a prerender is a full browser navigation — be sure NOT to prerender URLs that mutate state (cart add, checkout). **Effort:** 2 h to write and QA.

### T1-3 Rework the Service Worker into a revision-aware SWR layer
**Problem:** Current SW is plain CacheFirst with one global cache name `v2` and no `response.ok` check. Risk of cache poisoning, unbounded growth, and stale-content without refresh.
**Fix:** Replace with Workbox v7 recipe:
- **Navigation route:** NetworkFirst with 3 s timeout, fallback to `/offline.html`. Allows **navigation preload** so the parse of `sw.js` doesn't block the next page request.
- **Static assets (CSS/JS/fonts) under `/skins/*` and `/assets/*`:** StaleWhileRevalidate with `CacheExpirationPlugin({ maxEntries: 300, maxAgeSeconds: 30d })` and explicit revision from build hash (the current URLs already carry `main.89d7cab…min.js` hashes — use them as the revision key).
- **Image route for `/userdata/public/*` + `/skins/*/images/*`:** CacheFirst with `maxEntries: 60, maxAgeSeconds: 30d` and **respond with `response.ok` filter** to never cache 4xx/5xx.
- **API / AJAX under `/aurora/*` or `/webapi/*`:** NetworkOnly.
- Enable **navigation preload**: `self.registration.navigationPreload.enable()` in activate handler.
**Impact:** repeat-visit LCP −0.5 to −1.5 s; offline resilience; no cache-poisoning risk. **Effort:** 2–3 d theme dev.

### T1-4 Split the 257 KB `main.min.js`
**Problem:** 67% of `main.89d7cab…min.js` is unused on every page type. It's a bundle for "all theme capabilities" shipped to pages that only use a subset.
**Fix:**
1. If the IdoSell theme build tooling supports code-splitting (the `rwd_shoper_15` base is a webpack-5 theme), break the bundle into route-shaped chunks: `main.core.js` (header/nav/search), `main.home.js`, `main.category.js`, `main.product.js`. Conditionally load the route-shaped one via `<script type="module" src="...">` + `modulepreload` hint for the route file matching `document.body.id` (`shop_main`, `shop_category*`, `shop_product_*`).
2. Even a coarse two-way split (home vs non-home) captures ~120 KB of waste per home visit.
**Impact:** –120 to –170 KB gzip JS per page; –1 to –2 s TBT. **Effort:** 1–2 weeks theme dev if the theme has no current split; ~3 d if webpack config is sane.

### T1-5 Load Ringostat on scroll / idle, not on page load
**Problem:** Ringostat script is 144 KB, 107 KB of it unused; it's for call-tracking and its widget doesn't need to exist above the fold.
**Fix:** Inject the Ringostat script tag after `requestIdleCallback` or after the first `scroll` event (whichever fires first):
```js
const loadRingostat = () => { /* original Ringostat snippet */ };
('requestIdleCallback' in window) 
  ? requestIdleCallback(loadRingostat, { timeout: 3000 })
  : addEventListener('scroll', loadRingostat, { once: true, passive: true });
```
This works because Ringostat's core feature is phone-number swapping on the page — any user who has stayed long enough to scroll or for the browser to be idle is past the "initial LCP" moment.
**Impact:** –0.5 s TBT; –107 KB initial JS. **Effort:** 2 h.

---

## Tier 2 — Advanced / 2026-era optimizations (months 2+)

### T2-1 Early Hints (103) from DCSaaS
Request from the provider: respond `103 Early Hints` with `Link:` headers for `skins/user/rwd_shoper_15/css/*`, `main.min.js`, and the hero banner image for each page type. Nginx + HAProxy both support this since 2022 but it is usually off by default at SaaS tier. The origin is already fast (TTFB 50 ms), so early hints buy another ~200 ms on connection setup + preload window.
**Impact:** –0.1 to –0.3 s LCP; free once provider supports. **Effort:** 1 h + provider lead-time.

### T2-2 0-RTT / TLS early-data
Current probe shows `Early data was not sent`. DCSaaS httpd likely doesn't accept 0-RTT. Enabling requires both TLS 1.3 session tickets *and* a replay-safe handler policy (GETs to idempotent paths only). Ask provider to enable with `anti_replay` scope restricted to safe methods. **Impact:** –100–250 ms on mobile returning users. **Effort:** provider-dependent.

### T2-3 View Transitions on back-nav
With the `prefetch + prerender` from T1-2 and bfcache already eligible, layer in the View Transitions API (single-document variant) for the category↔product hop using CSS `@view-transition { navigation: auto }` gated behind a same-origin URL-pattern check. Low risk, high perceived-quality win.

### T2-4 Reconsider Yandex Metrica
The Polish market is served by Google Analytics + Matomo historically; Yandex Metrica is uncommon unless the merchant runs Yandex Ads in Russia. Ship a brief to the marketing team asking: "Do we actively use Yandex Metrica data?" If no → remove (−97 KB). If yes → GTM it behind a region-specific consent trigger.

### T2-5 Move reCAPTCHA v3 to Turnstile or hCaptcha
Cloudflare Turnstile and hCaptcha Enterprise both offer drop-in replacements at ~20 KB vs reCAPTCHA's 361 KB, with better GDPR posture for EU audiences. Pair with T0-4 (import-on-interaction).

### T2-6 Image delivery pipeline
Beyond T0-1's responsive sizes: verify IdoSell's image pipeline serves AVIF where the client Accept header allows, and check for any legacy PNG banners lurking. Also: HTTP/2 Priority Hints (`fetchpriority="high"` on hero banner, `fetchpriority="low"` on below-fold banners) is a cheap extra — supported natively since Chrome 101.

---

## Prioritization matrix (impact × tractability)

```
impact ↑
 CRITICAL  │ T0-1 responsive imgs
           │ T0-2 GTM collapse
           │ T1-1 HTTP/2 on origin
           │ T1-2 Speculation Rules
    HIGH   │ T0-3 Cat CLS
           │ T0-4 reCAPTCHA lazy
           │ T0-5 HSTS
           │ T1-3 Workbox rewrite
           │ T1-4 main.js split
  MEDIUM   │ T1-5 Ringostat lazy
           │ T2-1 Early Hints
           │ T2-3 View Transitions
    LOW    │ T2-2 0-RTT
           │ T2-4 Drop Yandex
           │ T2-5 Turnstile
           │ T2-6 fetchpriority
            ────────────────────────→ effort
             minutes → hours → days → weeks
```

Everything in Tier 0 is **minutes-to-hours** and collectively accounts for the majority of the mobile LCP recovery. Tier 0 alone is estimated to move mobile Lighthouse performance from **0.38–0.51** to **0.7–0.8**; Tier 1 is what moves it into the 0.85+ range and, crucially, makes the site feel instant (Speculation Rules + SWR).

---

## Verification gates after each tier

**After Tier 0:**
- Re-run Lighthouse mobile on all 3 URLs, assert: home LCP <10 s, category LCP <8 s, product LCP <10 s, CLS <0.1.
- Re-run third-party-summary audit, assert total 3P transfer <600 KB per page.
- Confirm GA4 + Google Ads conversion events still fire using GTM Preview.

**After Tier 1:**
- Confirm `nextHopProtocol` = `h2` or `h3` via curl `-I` + browser DevTools.
- CrUX origin data (if API key added) should reflect the mobile LCP drop after ~28 d.
- Register prerender rule firings via GA4 custom dimension tracking `document.prerendering` at first event dispatch.

**After Tier 2:**
- Measure field INP via web-vitals.js on a sample — target P75 INP < 200 ms.
- Validate bfcache restoration is not regressed — `performance.notRestoredReasons()` remains null.
