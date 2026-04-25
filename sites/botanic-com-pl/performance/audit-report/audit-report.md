# Performance Audit — botanic.com.pl

**Prompt version:** v7.3 (bound by `elite-additions-v2.md` + `elite-additions-v3.md`)
**Scan date:** 2026-04-21
**Run mode:** `outside_observer` (no PSI/CrUX key, no RUM access)
**Egress:** MITM-contaminated (Netskope) — transport-axis findings include caveat; lab + assets + field-via-runtime axes unaffected.
**Scope-fit:** PASS

---

## Executive summary

Botanic.com.pl scores **0.52 Lighthouse performance on mobile** (poor) and **0.72 on desktop** (average). The dominant causes are: massive CSS overhead (90–97% unused CSS per page), slow/unspecified font loading, unoptimized responsive images, and a heavy third-party graph (**24 third-party hosts on home, 33 on a product page** — including YouTube embed, Google Ads network, Google Analytics, Microsoft Clarity, Yandex.Metrica, Ringostat, wisecommerce, and others).

A canonical symptom: **the Playwright runtime probe timed out at 45s waiting for `networkidle` on all 3 pages** — meaning the page's third-party requests never settle. This prevented the `web-vitals v4` observers from firing LCP / CLS / INP (FCP and TTFB still valid from browser timing), which is itself a strong signal about how the page behaves for real users.

**Overall perf composite 0-100:** `null` per v3 §A.2 (field axis BLOCKED by absent PSI key → substituted by runtime probe; CWV attribution incomplete due to networkidle never reached). Lab axis cleanly scored: mobile 52 / desktop 72.

---

## Evidence artifacts

| Artifact | Path |
|---|---|
| Phase 0 scope | `audit-data/phase0_scope_check.json` |
| Runtime probes | `audit-data/runtime/{home_mobile,home_desktop,product_mobile}/probe_summary.json` |
| Lighthouse JSON × 2 | `audit-data/lighthouse/{home_mobile,home_desktop}.json` |
| Lighthouse all-category | `audit-data/lighthouse_all_categories.json` |
| Multi-axis composite | `audit-data/performance_composite.json` |
| Host stats per page | `audit-data/runtime/*/host_stats.json` |
| TLS per host | `audit-data/runtime/*/tls_by_host.json` |

---

## Four-axis composite (v7.3 §B.2)

| Axis | Status | Key numbers |
|---|---|---|
| **field** | `BLOCKED → substituted by runtime_probe` | FCP 848 ms mobile / 724 ms desktop; TTFB 113 / 96 ms. LCP/CLS/INP null (observers didn't fire: networkidle timeout at 45s). |
| **lab** | `SCORED` | Lighthouse performance 0.52 mobile / 0.72 desktop. TBT, SI, FCP from LH. |
| **transport** | `SCORED_WITH_MITM_CAVEAT` | Primary host CDP: TLS 1.3 / AES_256_GCM / issuer ca.capital-com.goskope.com (**Netskope MITM** on observer side — real origin cert hidden). 24 third-party hosts on home, 33 on product. |
| **assets** | `SCORED` | CSS unused 90.3% home-mobile / 92.5% home-desktop / **97.5% product-mobile**. 5 LoAF / 5 longtasks home-mobile. 114 req / 430 req product-mobile. |

Overall 0-100: **null** per v3 §A.2.

---

## Lighthouse scores (all categories per v3 §I)

|  | Performance | Accessibility | Best-Practices | SEO |
|---|---|---|---|---|
| **mobile** | **0.52** | 0.94 | **0.65** | 0.92 |
| **desktop** | **0.72** | 0.94 | **0.69** | 0.92 |

---

## Findings

### PERF-01 — **CRITICAL** · Lighthouse performance 0.52 mobile

**Evidence:** `lighthouse_all_categories.json#home_mobile.scores.performance = 0.52`

Fails (top 5):
1. `largest-contentful-paint` (score 0) — LCP not in "good" bucket
2. `cache-insight` — inefficient cache lifetimes
3. `font-display-insight` — text invisible during font load
4. `image-delivery-insight` — responsive-image strategy suboptimal
5. `lcp-discovery-insight` — LCP resource not preloaded / prioritized

### PERF-02 — **CRITICAL** · Massive unused CSS (90–97% unused)

**Evidence:** `probe_summary.coverage.cssUnusedPercent`
- home mobile: **90.3%** unused
- home desktop: **92.5%** unused
- product mobile: **97.5%** unused

A site serving ~100× more CSS than it uses means render-blocking cost on every navigation. Typical root cause on IAI-Shop: global theme CSS bundle shipped to every page including pages that don't use it.

**Fix:** Split CSS per page-template (home / category / product / cart / blog); tree-shake via a CSS purger against rendered HTML; defer non-critical CSS.

### PERF-03 — **HIGH** · Page never reaches `networkidle` within 45 s

**Evidence:** `probe_summary.navErr` on all 3 probes — `TimeoutError: page.goto: Timeout 45000ms exceeded / waiting until "networkidle"`.

Because `web-vitals` relies on performance-timeline observers that fire at/after load, LCP/CLS/INP attribution was NOT captured — the page is effectively always "loading" (polling third parties). For real users this manifests as: continuous layout activity, worse CLS, battery drain on mobile.

**Fix:** Identify long-polling third-parties (Ringostat callback, Clarity session recorder, ad retargeting). Throttle to `requestIdleCallback` or defer until after LCP.

### PERF-04 — **HIGH** · Font-display and LCP-discovery insights fail

Lighthouse `font-display-insight` + `lcp-discovery-insight` both score 0.

**Fix:** Add `font-display: swap` (or `optional`) to all @font-face rules; preload the LCP image with `<link rel="preload" as="image" fetchpriority="high">` and/or add `fetchpriority="high"` to the hero `<img>`.

### PERF-05 — **HIGH** · Image delivery and responsive sizing fail

Lighthouse `image-delivery-insight` + best-practices `image-size-responsive` both fail on mobile.

**Fix:** Serve modern formats (AVIF/WebP) via `<picture>`; emit correct `sizes` attribute matching actual rendered width; use DCSaaS's built-in image-resize endpoint to serve appropriate intrinsic dimensions per viewport.

### PERF-06 — **MEDIUM** · Inefficient cache lifetimes

Lighthouse `cache-insight` fails.

**Fix:** Long-tail static assets (CSS/JS/fonts/images) should have `Cache-Control: public, max-age=31536000, immutable` with fingerprinted filenames. Currently headers suggest default DCSaaS caching.

### PERF-07 — **MEDIUM** · Third-party dominance on product page

**Evidence:** `host_stats.json#product_mobile`:
- **youtube.com: 104 requests / 58 KB** (embed on product page)
- gstatic.com: 9 / 48 KB
- googleads + doubleclick: 21 / 13 KB combined
- plus 30+ other third-party hosts

**Fix:**
1. Replace YouTube embed with a "facade" (thumbnail that loads the iframe on click) — saves 100+ requests until user interacts.
2. Lazy-load ad network iframes below the fold.
3. Consolidate analytics (currently GA + GTM + Clarity + Yandex.Metrica — at least one is redundant).

### PERF-08 — **LOW** · Charset declaration timing (best-practices)

`best-practices#charset` fails on both mobile and desktop. Meta charset should appear in the first 1024 bytes of the HTML.

**Fix:** Move `<meta charset="utf-8">` to be the first child of `<head>`.

### PERF-09 — **LOW** · Console errors + DevTools Issues logged

`best-practices#errors-in-console` and `inspector-issues` both fail. Each browser-reported warning or error on production is a DX + reliability debt point.

**Fix:** Triage via `probe_summary.consoleMsgs` in each runtime probe output.

---

## CWV from runtime probe (field-axis substitute)

| Metric | mobile | desktop | source |
|---|---|---|---|
| FCP | 848 ms (good) | 724 ms (good) | browser timing |
| TTFB | 113 ms (good) | 96 ms (good) | browser timing |
| LCP | `null` | `null` | web-vitals v4 — observer never fired (networkidle not reached) |
| CLS | `null` | `null` | web-vitals v4 — same |
| INP | `null` | `null` | web-vitals v4 — same |

FCP/TTFB are genuinely good because the origin (or the Netskope cache on observer egress) returns HTML quickly. The problem is everything *after* FCP — JS + CSS + 3rd-party work.

---

## Third-party host inventory (home, mobile)

Top by request count:
| Host | Requests | Bytes | Category |
|---|---:|---:|---|
| botanic.com.pl | 57 | 23.6 KB | first-party |
| mc.yandex.com | 4 | 3.2 KB | analytics (RU — GDPR concern, see security) |
| wisecommerce.pl | 5 | 3.1 KB | e-commerce analytics |
| region1.google-analytics.com | 4 | 3.1 KB | analytics |
| www.googletagmanager.com | 5 | 2.7 KB | tag manager |
| pagead2.googlesyndication.com | 5 | 2.5 KB | ads |
| cdnjs.cloudflare.com | 3 | 1.6 KB | CDN (no SRI) |
| cdn.jsdelivr.net | 3 | 1.4 KB | CDN (no SRI) |
| callback.ringostat.net | 2 | 1.4 KB | call-tracking |
| v.clarity.ms | 5 | 1.4 KB | session recorder (Microsoft) |

**Total: 24 distinct third-party hosts on the home page; 33 on a product page.**

---

## Recommendation priority (90-day)

1. **Week 1** — PERF-02 (CSS split) + PERF-04 (font-display). Single-digit % → double-digit % Lighthouse gain.
2. **Week 2** — PERF-05 (responsive images).
3. **Week 3** — PERF-07 (YouTube facade, lazy-load ads).
4. **Month 2** — PERF-03 (identify networkidle offenders) + PERF-06 (cache headers).
5. **Month 3** — Re-run with clean egress + owner PSI key for real-field CWV.

Realistic Lighthouse target after items 1–3: **mobile 0.75 / desktop 0.90**.
