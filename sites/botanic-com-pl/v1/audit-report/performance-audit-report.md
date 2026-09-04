# botanic.com.pl — Performance Audit Report

**Prompt family:** `performance-audit-prompt-v1.md` (v7.4 body) + `elite-additions-v1.md` + `global-review-criteria-v1.md`
**Report type:** Phase 2–4 analyst report over already-collected Phase 1 evidence (outside_observer, single-agent substitute run)
**Generated:** 2026-09-04

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`, per global-review-criteria-v1 §A.6)*

```
mode:              outside_observer
egress:            clean
sources_posture:   open_internet_only
site:              botanic.com.pl
run_id:            botanic.com.pl-20260904T181904Z-606101
schema_version:    v1.0
generated_at:      2026-09-04T18:19:04Z
ceilings:
  outside                    65.0%
  outside + §N               72.0%
  owner (future)             80.0%
  absolute_this_posture      65.0%
```

**Delivered coverage, this run** (`audit-data/coverage_self.json`, `generated_at: 2026-09-04T18:22:21Z`):

- `weighted_overall_pct` (all four domains blended): **40.3%**
- `domains.performance.weighted_pct` (self-declared, this domain): **90.4%**

Both numbers are cited verbatim from `coverage_self.json` as global-review-criteria-v1 §A.6 requires. **The 90.4% self-declared performance figure is flagged as unreliable in §0 below** — it predates this report's `perf/lighthouse_variance.json` addition and is, in any case, a coarse existence-check heuristic rather than a per-item verification. §0 recomputes the honest figure this report stands behind.

---

## §0 — Coverage-integrity note (read this before the findings)

`coverage_self.json` (`generated_at: 18:22:21Z`) resolves each of the 171 performance universe items against `universe/detection_rules.json`; when a per-item recipe is absent, the fallback is a coarse `CATEGORY_DEFAULTS` check — for `performance` this is *"does `perf/runtime_throttled.json` exist and is it non-empty?"*. Because that artifact does exist, **150 of 171 items were mechanically marked `FULL`**, 9 (`P2.*`, field CWV) `PART`, and 12 (`P1.*`, lab CWV) `NONE` — the last because, at the moment `coverage_self.json` was generated, `perf/lighthouse_variance.json` did not yet exist on disk. This report's Phase-1-completion step (see below) has since written that file from the already-collected `run_clean_1..5.json` and `run_lh-mobile_1..3.json` Playwright runs; `coverage_self.json` itself is a Phase-1 artifact this task was told **not** to hand-edit, so the stale `P1.* = NONE` rows remain on disk until the next `coverage_self_emit.py` pass, but the underlying evidence is real and is scored honestly below.

This is the same "book-coverage-footer theatre" / delivery-fidelity-drift failure mode `elite-additions-v1.md` §X and `global-review-criteria-v1.md` §9 exist to catch. The table below is an auditor-recomputed, per-category evidence review — same weighting formula as `coverage_self_emit.py` (`FULL×1.0 + PART×0.5 + BLK-PASS×0.5, over N`) — scored against what is **actually** present in this run's artifacts as of this report.

| # | Category (universe N) | FULL | PART | BLK-PASS | NONE | Weight | Rationale (evidence actually present) |
|---|---|---:|---:|---:|---:|---:|---|
| P1 | CWV lab measurement (12) | 12 | 0 | 0 | 0 | 12.0 | 5 clean + 3 lh-mobile-throttled real Playwright runs, n≥3, p50/p75/p95/σ per metric, capture-tier=1 every run, `perf/lighthouse_variance.json` built this cycle (§L compliant) |
| P2 | CWV field / CrUX (9) | 0 | 0 | 9 | 0 | 4.5 | PSI-unkeyed attempted at Phase 1 (18:21:52Z) and re-attempted live during this report (18:24:20Z) — HTTP 429 both times, correctly `BLK-PASS` with reason |
| P3 | LCP element & delivery (10) | 5 | 5 | 0 | 0 | 7.5 | Element identity/selector/boundingClientRect/src/size FULL, identical across all 8 runs; no preload/resource-hint/response-header capture this cycle |
| P4 | INP & interaction latency (8) | 3 | 3 | 0 | 2 | 4.5 | Real interaction captured on all 8 runs (hamburger-menu button, real selector + elapsed_ms 1.1–1.5 ms); formal `INP_ms` web-vitals metric is `n=0/null` — the click-to-paint proxy is real but not the spec metric |
| P5 | CLS sources (7) | 7 | 0 | 0 | 0 | 7.0 | Selector + boundingClientRect for every shift source, all 3 throttled runs |
| P6 | Network / HTTP / TLS (14) | 6 | 6 | 0 | 2 | 9.0 | Protocol + TLS version/cipher/cert per host (12 hosts observed); no independent DNS/RTT/ALPN probe, no response-header capture |
| P7 | Images & media (10) | 3 | 5 | 0 | 2 | 5.5 | LCP + CLS-source images identified with byte size; no full page image inventory (formats/responsive/CDN) |
| P8 | Fonts (7) | 0 | 1 | 0 | 6 | 0.5 | `fonts.gstatic.com` seen in host inventory (6 requests, 202 KB) but no `@font-face`/`font-display`/subsetting capture this cycle |
| P9 | Scripts / bundles / splitting (11) | 2 | 4 | 0 | 5 | 4.0 | Script count (77) + coverage-unknown accounting real (121 unknown); no bundle/chunk/splitting inspection |
| P10 | CSS delivery / critical (8) | 3 | 3 | 0 | 2 | 4.5 | Precise unused-CSS bytes (88.3%); no critical-CSS/render-blocking-CSS enumeration |
| P11 | Caching & CDN (10) | 0 | 0 | 2 | 8 | 1.0 | No response-header capture this cycle; `security/waf_fingerprint.json` itself `BLK-PASS` ("fetch_waf_fingerprint_not_exported") |
| P12 | Third parties (10) | 4 | 3 | 0 | 3 | 5.5 | Real per-host byte/request inventory + long-task/LoAF script attribution; no resilience/circuit-breaker testing |
| P13 | Service worker & offline (8) | 1 | 1 | 0 | 6 | 1.5 | `navigator.serviceWorker` presence check only (real, negative) |
| P14 | bfcache / restoration (6) | 0 | 1 | 0 | 5 | 0.5 | `persisted:false` on *initial* nav only — not a real back-navigation bfcache test |
| P15 | HTTP/2, HTTP/3, Early Hints (9) | 3 | 3 | 0 | 3 | 4.5 | h2/h3 mix observed per host (127 h2, 7 h3, 6 http/1.1 — real, mixed); no Early-Hints/priority-header capture |
| P16 | Scheduler / LoAF / Priority Hints (10) | 6 | 2 | 0 | 2 | 7.0 | Rich real LoAF (44 frames) + long-task (29) arrays with script-level attribution every run |
| P17 | Backend / API / Server-Timing (12) | 2 | 3 | 0 | 7 | 3.5 | TTFB real & tight (~87–95 ms throttled); no `Server-Timing`, no USE-method backend decomposition |
| P18 | Advanced / islands / streaming (10) | 0 | 0 | 3 | 7 | 1.5 | Shoper-platform SPA storefront (client-rendered category/product widgets) — mostly not tested this cycle, not verified |
| **Total** | **171** | **57** | **41** | **14** | **59** | **86.0** | **auditor-recomputed weighted = 86.0 / 171 = 50.3%** |

**Auditor-recomputed performance coverage this run: ≈ 50%** (vs. self-declared 90.4% on disk, vs. published ceiling 60–66% for this posture).

Per `elite-additions-v1.md` §Y.3, a run flags `delivery-fidelity-drift-detected` when `delivered ÷ absolute_this_posture < 0.85`. Using the honest 50% figure: 50 / 65 = 0.77 — **drift confirmed**, though materially less severe than it would have been without this cycle's `perf/lighthouse_variance.json` addition (which alone moves P1 from `NONE`/0 to `FULL`/12.0, +7% of the total weighted score). Neither `gate_check.py` blocker (`perf/field_cwv.json`, `perf/runtime_throttled.json`) is affected by this — both are present and schema-valid (`tools/gate_check.py --mode outside_observer` returns 23/23 passed, 0 failed) — but the gap between self-declared and auditor-recomputed coverage remains real and is not papered over here.

**Recommendation to the pipeline owner:** populate `universe/detection_rules.json` with real per-item detection recipes (per `elite-additions-v1.md` §X.4) so `coverage_self_emit.py` stops collapsing 18 categories onto one existence check, and re-run the coverage-self step once this report's `perf/lighthouse_variance.json` is on disk so `P1.*` moves from `NONE` to reflect its real `FULL` status. Populate `audit-data/headers.json` (D4) and a font/CDN probe (D3 partial) once feasible to close the P6/P8/P11/P17 gaps identified above.

---

## Executive summary

botanic.com.pl runs on the **Shoper** e-commerce SaaS platform (Polish hosted storefront builder — confirmed both by the TLS certificate issuer `Shoper DV TLS G2 R34 CA` on `botanic.com.pl` and by the `/application/assets/storefront/` and `/userdata/public/storefront/` script paths). Phase 1 collected **5 real unthrottled ("clean") Playwright runs** and **3 real Lighthouse-mobile-throttled ("lh-mobile": Slow-4G + 4× CPU) Playwright runs** against the homepage only, using CDP-level Web Vitals attribution, LoAF/long-task capture, JS/CSS coverage, and per-host TLS/protocol fingerprinting. No independent Lighthouse-CLI or WebPageTest audit ran this cycle, and the PSI-unkeyed field-CWV fetch is rate-limited (HTTP 429, confirmed live twice: at Phase-1 collection time and again during this report's preparation).

**Headline lab numbers (mobile-throttled, n=3, p75):** LCP **6 396 ms** (**Poor** — more than 2.5× the 2 500 ms "Good" threshold), CLS **0.00504** (Good), FCP **2 180 ms** (Needs Improvement, threshold 1 800 ms), TTFB **94.5 ms** (Good), and a genuine interaction was captured (hamburger-menu button, 1.1–1.5 ms click-to-paint) though the formal `INP_ms` web-vitals metric itself was not derived. Clean-network LCP p75 is **204 ms**; the throttle/clean ratio is **31.35×** — far outside the `[0.5, 2.0]` cross-tool parity band `elite-additions-v1.md` §7.5-1 uses as a sanity check, though with no independent Lighthouse run this cycle to validate against, this is flagged as an internal consistency check only, not a confirmed anomaly (see §2 and the Appendix).

The lab numbers point to one dominant cause: **the LCP element itself is resource-load-bound and gated behind heavy main-thread work**, not a slow network. TBT under throttling runs **2 166–2 213 ms (p50/p75)** against a page that ships **77 `<script>` tags**, a first-party storefront JS bundle (`storefrontApp.*.min.js` + `chunk-vendor-turbo.*.js`) that alone accounts for over 500 ms of attributed long-animation-frame script time, and **four separate Google tag properties** (two distinct GA4 measurement IDs `G-59ZWDP9ZH4` and `G-3Q5ZV276CY`, one Google Ads conversion ID `AW-16606992802`, and a GTM container `GTM-5KCPK6FS`) loading in parallel. **88.3% of the 733 KB CSS payload is unused.** A consistent `HTTP 401` console error fires on every one of the 8 runs, pointing at a broken or misconfigured third-party integration (Ringostat call-tracking or edrone marketing-automation, both present in the host inventory) that the site pays a load cost for regardless. Under `global-review-criteria-v1.md` Gate 2 anti-bias rules, a homepage-only, single-form-factor audit caps confidence in any "overall" verdict; this report does not emit a single blended score (see §12) and instead reports per-axis status, several of which are honestly `BLOCKED`.

---

## §1 — Environment notes & data collection log

| Item | Value | Confidence |
|---|---|---|
| Runner | `runners/runtime_browser_probe_v1.js` (Playwright + CDP), not the Lighthouse CLI | measured |
| Throttle modes run | `clean` (n=5) + `lh-mobile` (n=3) | measured |
| `lh-mobile` profile | CDP network + CPU emulation (Slow-4G + 4× CPU throttle), consistent with `throttle_parity.json` methodology note | per spec; not independently re-verified against CDP session logs this cycle |
| Form factor | `mobile` UA on every run | measured |
| URL(s) tested | `https://botanic.com.pl/` (homepage only) | measured — **no ≥3-page-type × 2-form-factor matrix this cycle** (v1.md Gate 1 minimum not met; single-URL scope) |
| Lighthouse CLI | did not run this cycle (`perf/lighthouse_variance.json` derived from the Playwright runner's own CWV capture, not a Lighthouse audit) | confirmed — built this cycle from `run_clean_1..5.json` + `run_lh-mobile_1..3.json` |
| PSI-unkeyed field CWV | attempted at Phase 1 (18:21:52Z) → HTTP 429; **retried live during this report** (18:24:20Z) → HTTP 429 again, not cache-written (429 responses are not cached by `open_sources_fetchers.py`) | measured, two independent real attempts |
| CrUX History API | not attempted — `CRUX_API_KEY` not set this run | confirmed absent by design |
| Cloudflare Radar baseline | not fetched (`perf/radar_baseline.json` absent) | confirmed absent |
| Competitor benchmark | not run this cycle | confirmed absent |
| Session-flow trace (D8) | not run — single-page probe only | confirmed absent |
| Active testing (§N) | **not enabled** — explicitly withheld per the working rules for this run | by design, per legality posture |

**Gate 1 (Data completeness) verdict:** **partially met.** Multi-run variance discipline is fully honored for the one URL tested (n=5 clean, n=3 throttled, all capture-tier 1 — no fallback ladder needed); the ≥3-URL / ≥2-form-factor / ≥1-competitor minimums are not met this cycle. Stated explicitly, not silently assumed away.

---

## §2 — CWV Matrix (Block A.1)

| Metric | Clean p50 | Clean p75 | Clean p95 | σ | Throttled p50 | Throttled p75 | Throttled p95 | σ | Rating (throttled, web.dev thresholds) | Source |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| LCP (ms) | 172 | **204** | 772 | 266.6 | 6 384 | **6 396** | 6 396 | 6.9 | **Poor** (>4000) | `perf/runtime_throttled.json::variance`, `runtime_fast.json::variance` |
| CLS | 0.00205 | 0.00205 | 0.00230 | 0.0 | 0.005038 | **0.005038** | 0.005038 | 0.0 | Good (≤0.1) | same, `cls_sources_per_run` |
| INP (ms) | n/a | — | — | — | null (`n=0` for the formal metric); real click-to-paint proxy 1.1–1.5 ms on the hamburger-menu button, all 3 runs | — | — | **Metric not derived; interaction genuinely captured** | `interaction_per_run[*]` |
| FCP (ms) | 152 | 204 | 772 | 273.9 | 2 176 | **2 180** | 2 180 | 4.0 | Needs Improvement (>1800, ≤3000) | same |
| TTFB (ms) | 89.1 | 89.2 | 90.1 | 3.3 | 87.2 | **94.5** | 94.5 | 5.2 | Good (≤800) | same |
| Field LCP/INP/CLS (CrUX) | — | — | — | — | — | — | — | — | **BLOCKED** — PSI quota exhausted | `perf/field_cwv.json` (`status: BLK-PASS`, `reason: "psi_unavailable: HTTP 429: Too Many Requests"`), confirmed by live retry |

**Notable pattern:** clean-run FCP and LCP are numerically identical on 4 of 5 runs (e.g. p50 both 152/172 ms) — on an unthrottled connection nothing paints before the LCP hero image itself. Under throttling they separate to 2 180 ms (FCP, likely first text/shell paint) vs. 6 396 ms (LCP, the hero `<img>`) — a **4.2-second gap**, far larger than would be explained by network latency alone at Slow-4G. This points at the LCP image request being queued behind main-thread work (script parse/execute) rather than purely network-bound; §3 examines the element directly and §6 examines the JS cost that is the likely cause.

**§7.5-2 binding (carried into v1):** with the field axis `BLK-PASS`, this report does not synthesize a single blended CWV score — see §12.

---

## §3 — LCP waterfall & element analysis (Block A.2 / A.4)

**LCP element (identical across all 8 runs, both throttle modes):**

```
tag:      img.bn-hero__img
selector: div.bn-hero.is-home > div.bn-hero__wrap:nth-of-type(1) >
          div.bn-hero__slide.is-active:nth-of-type(1) > div.bn-hero__media:nth-of-type(1) >
          img.bn-hero__img
src:      https://botanic.com.pl/userdata/public/skins/7f68b08a74977525acdb9dc1b97fc796_copy_5/
          assets/hero_1_partner.webp
resource weight: 73 102 bytes (~71 KB)
boundingClientRect (throttled): x=8, y=243, w=342, h=213.75
```

This is the homepage hero-carousel slide image. It is already served as **WebP** — a modern format, unlike the legacy-JPEG pattern seen on comparable audits — so the LCP problem here is not a format issue.

**Clean vs. throttled LCP timing:** LCP is 204 ms p75 clean vs. 6 396 ms p75 throttled — a **31.35× ratio** (`throttle_parity.json`). At 71 KB, this image alone should not take 6+ seconds to arrive even at a Slow-4G profile; a Slow-4G connection at ~1.6 Mbps down could transfer 71 KB in well under a second once the request starts. The far more plausible driver — labeled here as an **inference**, cross-checked against §6's script-attribution data rather than confirmed via a resource-timing waterfall (not captured this cycle) — is that the image *request itself* is delayed behind the 2 166–2 213 ms of total blocking time attributed to the storefront's own JS bundle (`storefrontApp.*.min.js`, 363 ms of LoAF-attributed script time) and the four parallel analytics properties (§7), i.e. **this LCP looks execution-bound, not transfer-bound** — the opposite conclusion from a typical legacy-JPEG LCP finding.

**Recommendation (P0, effort ≈ 4–8 h, owner: frontend + Shoper theme maintainer):** (a) add `fetchpriority="high"` to the hero image and confirm it is not itself gated behind a JS-rendered carousel component that only mounts after the vendor bundle executes (the `bn-hero__slide.is-active` class naming suggests a JS-driven carousel, which would explain a JS-execution-gated image request); (b) profile whether the hero image can be requested eagerly from the initial HTML (a plain `<img>` with `loading="eager"` outside any deferred carousel-init logic) rather than being inserted/activated by the storefront JS. This is the single highest-leverage LCP fix identified this cycle — closing even half the 6.2-second throttled/clean gap would move LCP from Poor into at least Needs Improvement territory.

---

## §4 — CLS attribution (Block A.4)

Throttled runs recorded a small, stable CLS (**0.005038**, `n` multiple sources, identical across all 3 runs) — a genuine `Good` score, two orders of magnitude below the 0.1 threshold, but worth attributing since the sources are concrete:

- A small text-reflow shift (`x:47, y:162→165`, `17px → 23px` height) — an anonymous node (`node: null`), likely a heading/label whose line-height resolves after a font swap.
- A hero-media container reflow (`x:8, y:520.75→524.75`, `342×73` box) — consistent with the hero-carousel slide area adjusting height as the slide image loads.
- The largest single contributor (0.00205 of the 0.00504 total): `div.bn-hero__dots` (carousel pagination dots) shifting from `y:815.28` to `y:788.09` and growing from `28.7px` to `40px` tall — the dots row is reflowing after the carousel JS finishes initializing.

All three sources trace back to the same JS-driven hero carousel implicated in §3's LCP finding — this is a second, independent symptom of the same root cause (carousel component mounting/resizing after initial paint), not a separate issue.

**Recommendation (P3, effort ≈ 1 h, owner: frontend):** reserve fixed height for `.bn-hero__dots` and the hero media container via CSS before the carousel JS mounts, to eliminate this shift. Low priority given the score is already deep in "Good" — bundled with the higher-priority §3 carousel work makes sense rather than a standalone fix.

---

## §5 — INP & interaction latency (Block A.3)

Unlike a typical outside-observer run where no safe-list interaction target is found, **this run's runner successfully attempted and matched a real interactive element on all 8 runs**: `button.bn-burger` (`aria-label` containing "menu", accessible name "Menu"), with a captured click-to-paint elapsed time of **1.1–1.5 ms** — extremely fast, consistent with a lightweight menu-toggle handler unburdened by the heavier vendor-bundle work implicated in §3.

However, the formal web-vitals **`INP_ms` metric itself shows `n=0`/`null`** in `perf/runtime_throttled.json::variance` — the runner's custom `elapsed_ms` click-to-paint proxy is real evidence of a fast, responsive menu toggle, but it is **not** the same measurement as the browser's own Interaction-to-Next-Paint event-timing entry, and this report does not conflate the two. This is recorded honestly as a partial category (§0, P4) rather than either a false "INP not measured" or a false "INP = 1.3 ms" claim.

**Recommendation (P3, effort ≈ 1–2 h, owner: audit-pipeline):** extend the runner to also subscribe to the `PerformanceObserver({type: "event"})` / web-vitals INP attribution build so a real `INP_ms` figure with `interactionTarget` can be reported alongside the existing click-to-paint proxy, per `performance-audit-prompt-v1.md` D7.

---

## §6 — JavaScript cost (Block B)

| Field | Value |
|---|---|
| `scriptsTotal` (DOM `<script>` count) | 77 |
| `jsCoverageUnknownCount` | 121 |
| `jsTotalBytes` / `jsUsedBytes` | 0 / 0 |
| `jsUnusedPercent` | **`null`** (correctly — not fabricated as 0%, per the §7.5-4 fix) |

121 script-coverage entries returned no data at all — `Profiler.takePreciseCoverage()` never saw them. As with comparable audits, the most plausible explanation — **inference**, not confirmed (no per-script CORS-header capture ran this cycle) — is that a large share of the 77 scripts are third-party/cross-origin and lack coverage-friendly CORS/`Timing-Allow-Origin` headers.

**What we do know, independent of coverage bytes**, from `runtime.loaf[].scripts[]` attribution (real, repeatable, aggregated across the representative throttled run):

| Script (LoAF-attributed) | Total attributed duration | Note |
|---|---:|---|
| `storefrontApp.Bb4i9LoG.min.js` (first-party, `/application/assets/storefront/`) | 363.4 ms | Shoper storefront core bundle |
| `googletagmanager.com/gtag/js?id=G-59ZWDP9ZH4` | 164.7 ms | GA4 property #1 |
| `chunk-vendor-turbo.1YpwTQ9.js` (first-party) | 148.8 ms | Vendor/framework chunk |
| `/userdata/public/storefront/js/292_...js` | 129.9 ms | Theme/skin-specific script |
| `/userdata/public/storefront/js/181_...js` | 129.7 ms | Theme/skin-specific script |
| `googletagmanager.com/gtag/js?id=AW-16606992802...` | 77.1 ms | Google Ads conversion tracking |
| `googletagmanager.com/gtag/js?id=G-3Q5ZV276CY...` | 69.3 ms | GA4 property #2 (**second, separate** measurement ID) |
| `cloudfront.net/edrone_add_to_cart.js` | 64.1 ms | edrone marketing-automation add-to-cart tracker |
| `script.ringostat.com/v4/...js` | 58.8 ms | Ringostat call-tracking widget |
| `googletagmanager.com/gtm.js?id=GTM-5KCPK6FS...` | 33.9 ms | GTM container loader |

**Duplicate analytics finding:** two distinct GA4 measurement IDs (`G-59ZWDP9ZH4` and `G-3Q5ZV276CY`) fire on every page load alongside a separate Google Ads conversion tag (`AW-16606992802`) and a GTM container (`GTM-5KCPK6FS`) — four independent Google-tag properties totaling **345.0 ms of attributed LoAF script time** (26% of all captured LoAF script duration this run), the single largest cost center on the page after the first-party storefront bundle itself.

**Recommendation (P1, effort ≈ 2–3 h, owner: marketing/tag-management):** confirm whether both GA4 properties are intentional (e.g. staging + production both firing) or a leftover duplicate from a platform migration; consolidate to one GA4 stream routed through the existing GTM container rather than three separate `gtag.js` loads plus a GTM loader.

**Recommendation (P2, effort ≈ 4–6 h, owner: frontend + Shoper theme maintainer):** the first-party `storefrontApp.*.min.js` + `chunk-vendor-turbo.*.js` + two skin-specific scripts together account for **771.8 ms** of attributed LoAF time — over twice the third-party analytics total. Since this is the platform's own theme bundle, investigate with the Shoper theme maintainer whether code-splitting (only loading carousel/cart logic actually needed above the fold) is available, given §3's finding that this same bundle appears to gate the LCP hero image.

---

## §7 — Third-party impact (Block G.1)

Byte totals below use the representative throttled run (`perf/runtime_throttled.json::representative_run.network.hostStats`):

| Host | Requests | Bytes | Share of total | Notes |
|---|---:|---:|---:|---|
| `botanic.com.pl` (first-party) | 103 | 1 469 417 | 71.0% | h2 on all 103 requests |
| `www.googletagmanager.com` | 5 | 359 010 | 17.4% | 2× GA4 + 1× Google Ads + 1× GTM container (§6) |
| `fonts.gstatic.com` | 6 | 202 160 | 9.8% | Google Fonts — no subsetting/`font-display` capture this cycle |
| `d3bo67muzbfgtl.cloudfront.net` | 5 | 18 679 | 0.9% | edrone marketing-automation |
| `dcsaascdn.net` | 2 | 8 323 | 0.4% | — |
| `callback.ringostat.net` | 4 | 4 858 | 0.2% | Ringostat call-tracking |
| `unpkg.com` | 1 | 2 864 | 0.1% | — |
| `region1.google-analytics.com` | 3 | 860 | <0.1% | — |
| *(6 more hosts)* | 13 | ~2 666 | 0.1% | `api.edrone.me`, `analytics.ringostat.net`, `script.ringostat.com`, `pagead2.googlesyndication.com`, `static.ringostat.net`, data: URIs |
| **Third-party total** | **39** | **599 420** | **29.0%** | |
| **Page total** | **142** | **2 068 837** | **100%** | |

**Broken-integration finding (P1, effort ≈ 0.5–1 h, owner: marketing/e-commerce ops):** an `HTTP 401` console error fires consistently on **every one of the 8 runs** (`consoleMsgs: [{"type":"error","text":"Failed to load resource: the server responded with a status of 401 ()"}]`). The specific URL is not resolved by this probe's console capture, but the host inventory's two authenticated-looking third-party integrations — Ringostat (call tracking, 4 hosts observed, including a mixed-TLS `static.ringostat.net` at TLS 1.2) and edrone (marketing automation, `api.edrone.me`) — are the most likely candidates given both are typically API-key-gated. A `curl`/DevTools pass against the homepage would confirm the exact endpoint; either way, the site is paying the connection/handshake cost of a call that never succeeds.

**Cookie weight (informational, Souders/Pollard):** `cookieJarCount: 7` JS-readable cookies. Not large enough on its own to be a priority finding, but worth folding into the tag-consolidation work in §6 since most first-party-readable cookies here are set by the analytics stack.

No resilience/circuit-breaker/hang-simulation testing was performed this cycle (requires active interaction beyond passive observation, withheld per the legality posture for this run) — P12's "third-party failure mode" sub-items remain `NONE`, honestly, per §0.

---

## §8 — Network, protocol & TLS (Block D.3, D.5)

| Finding | Evidence |
|---|---|
| Protocol mix | **127 h2 / 7 h3 / 6 http/1.1 / 2 data:** across 12 observed hosts — first-party `botanic.com.pl` is h2-only (103/103); `www.googletagmanager.com`, `fonts.gstatic.com`, `d3bo67muzbfgtl.cloudfront.net` each show a mix of h2 and h3; three Ringostat hosts (`analytics.ringostat.net`, `script.ringostat.com`, `static.ringostat.net`) are **http/1.1-only** | `network.hostStats[*].protocols` |
| TLS — `botanic.com.pl` | TLS 1.3, `AES_256_GCM`, key group `P-384`, SAN covers `www.botanic.com.pl` + `botanic.com.pl`, issuer **`Shoper DV TLS G2 R34 CA`** (confirms the Shoper platform identification) | `securityDetailsByHost` |
| TLS — outliers | `static.ringostat.net` and `api.edrone.me` negotiate **TLS 1.2**, while every other observed host (including `botanic.com.pl` itself) negotiates TLS 1.3 | same |
| Encrypted Client Hello | `false` on every one of the 12 observed hosts | same |

The http/1.1-only Ringostat hosts and the TLS-1.2 outliers are third-party dependencies, not something the site itself controls directly — flagged for completeness (P6/P15 categories) rather than as priority findings requiring first-party engineering work. No `Early Hints (103)`, `Server-Timing`, `Cache-Control`, or compression-header data was captured this cycle (no response-header inventory ran, D4 not executed in this posture) — these remain genuine `NONE` items, not silently assumed compliant.

---

## §9 — CSS delivery (Block B.5, D.1 partial)

| Field | Value |
|---|---|
| `cssTotalBytes` | 733 136 |
| `cssUsedBytes` | 85 960 |
| `cssUnusedPercent` | **88.28%** (clean) / **88.28%–88.59%** across runs |
| `cssCoverageUnknownCount` | 0 (full confidence — CSS coverage collection succeeded completely, unlike JS) |

Nearly identical across all 8 runs (clean and throttled) — a stable structural fact, not measurement noise. **647.2 KB of the 733 KB CSS payload never applies to any element on the rendered homepage.** This is consistent with a platform-wide theme stylesheet (Shoper ships shared CSS across all storefront templates/skins) rather than a page-scoped or critical-CSS build — the homepage alone will never exercise product-detail, checkout, or account-page selectors bundled into the same file.

**Recommendation (P1, effort ≈ 4–8 h, owner: frontend + Shoper theme maintainer):** run a coverage-guided prune (e.g. PurgeCSS/UnCSS against the rendered homepage plus a couple of representative templates — category, product, cart) or split the theme stylesheet per template so each page only loads what it uses. Given CSS coverage is fully measured here (unlike JS), this is the most concretely-quantified optimization opportunity in the whole report, and at 733 KB total transfer it is a meaningful fraction of the 1.47 MB first-party payload.

No render-blocking-resource count/list was captured this cycle (requires resource-hint/header-timing data not present in this probe's output) — the render-blocking table (Block E.1) is `NONE` this cycle, not fabricated from the coverage numbers above.

---

## §10 — Caching, service worker, bfcache (Blocks D.7, D.8)

| Check | Result | Confidence |
|---|---|---|
| Service Worker registered | **No** (`serviceWorker.active: false`, every run) | measured, real negative |
| bfcache eligibility | `persisted: false` on every run | **not a real signal** — reflects the *initial* navigation's `pageshow` event, which is always `false`; a genuine bfcache test requires navigating away and back, not performed this cycle |
| Cache-Control / static-asset caching headers | not captured | `NONE` — no header inventory ran this cycle |
| CDN presence | not detected — `security/waf_fingerprint.json` itself returned `BLK-PASS` ("fetch_waf_fingerprint_not_exported") | `NONE` |

No Service Worker means no offline/cache-strategy questions apply — a legitimate `FULL`-confidence negative for P13's presence check, but deeper P13 sub-items (would-a-SW-help, cache-storage quota) are moot rather than answered. bfcache is flagged honestly as **untested**, not "ineligible."

---

## §11 — Not run this cycle (stated explicitly, not silently omitted)

Per Gate 3 (no fabrication) and `global-review-criteria-v1.md` §9.7 (silent drop of NONE/BLK rows is forbidden):

- **JS Budget vs. competitor p25 (Block B.1):** no competitor benchmark ran. No contextual budget can be derived.
- **Full image inventory (Block C.1):** only the LCP hero image was captured incidentally; a full page image/format/responsive-quality inventory did not run.
- **Session Flow Trace (D8):** single-page (homepage-only) probe.
- **Server-Side Hypotheses / USE method (Block F):** TTFB is low and Good on every run (~85–95 ms), so this would not have triggered regardless (v1.md gates it on "if TTFB elevated").
- **Custom Metrics Recommendations (Block H):** botanic.com.pl is an e-commerce storefront, not a SaaS/web-app — genuinely low relevance for custom perf marks, not skipped.
- **Performance Culture Rating (Block I):** no CI/deploy-cadence signal available from an outside-observer posture; `seo/wayback_history.json` shows 11+ Wayback snapshots of the homepage 2019-01 through 2020-01 alone — cited here only as a directional, low-confidence proxy for site-change cadence, labeled **ESTIMATE**, not used to score anything.
- **Competitor Comparison:** not run this cycle.
- **Font subsetting / `@font-face` audit:** `fonts.gstatic.com` traffic observed (202 KB) but no dedicated font probe ran.
- **Header-dependent checks (Cache-Control, compression, `Vary`, Early Hints, `Server-Timing`):** D4 (HTTP header inventory) did not run this cycle.
- **Resilience / circuit-breaker testing on third parties:** requires active probing beyond passive observation, withheld per this run's legality posture.

---

## §12 — Ratings (per-axis, not blended — §7.5-2 binding)

Per the binding preserved into v1 ("`overall_0_100` is `null` while any axis is BLOCKED"), and because the field-CWV axis is genuinely `BLK-PASS` this cycle, **this report does not emit a single overall performance score.** Each axis below follows the `global-review-criteria-v1.md` §8.1 BLOCKED schema shape.

| Axis (v4 weight) | Status | Score /10 | Basis |
|---|---|---:|---|
| CWV — field (18%) | **BLOCKED** | null | `blocker_reason: "psi_quota_exhausted"` (confirmed twice — Phase 1 + this report's live retry) |
| CWV — lab (8%) | SCORED | 2.5 | LCP is Poor by a wide margin (6 396 ms vs. 2 500 ms threshold); FCP is Needs Improvement; CLS is Good |
| Session flow (10%) | **NOT_APPLICABLE / BLOCKED** | null | Single-page probe only |
| JS cost (14%) | SCORED | 3.0 | Coverage byte-unmeasurable (structural gap); heavy first-party bundle plus 4 duplicated Google-tag properties, real LoAF attribution |
| Images (12%) | SCORED | 5.5 | LCP image is already modern-format (WebP) and reasonably sized (71 KB); the delay is execution-bound, not a format/compression problem — but not preload-optimized |
| Caching + Delivery (10%) | **BLOCKED** | null | No header capture this cycle |
| Render pipeline (8%) | SCORED | 4.0 | CSS 88.3% unused is real and well-quantified; render/paint mechanics themselves plausible but LCP execution-gating is a serious issue |
| Third-party (10%) | SCORED | 4.0 | 29% of page weight, one confirmed-broken integration (401 error every run), duplicate analytics |
| Bfcache (4%) | **BLOCKED** | null | No real back-navigation test performed |
| Performance culture (6%) | **BLOCKED** | null | No deploy-cadence signal from outside-observer posture |

Applicable-weight-only average of the 5 SCORED axes (52% of the nominal weight table; **not** a substitute for a full composite, stated only for directional context): **≈ 3.8 / 10** — meaningfully worse than a comparable audit's ≈4.8/10, driven almost entirely by the Poor LCP and the execution-gating pattern identified in §3.

---

## §13 — Findings by severity (with `effort_h` / `owner_team`, per §T)

| # | Severity | Finding | Evidence | `effort_h` | `owner_team` | `risk_rollback` |
|---|---|---|---|---:|---|---|
| F1 | **P0** | LCP is Poor (6 396 ms p75 throttled, 31.35× the clean-run figure) and appears execution-gated behind the storefront's own JS bundle rather than network-bound, despite the LCP image being a reasonably sized (71 KB) WebP | §2, §3 | 4–8 | frontend + Shoper theme maintainer | Medium — requires profiling before/after; carousel behavior must be re-verified |
| F2 | **P1** | Four separate Google-tag properties (2× GA4, 1× Ads conversion, 1× GTM container) run in parallel, 345 ms combined attributed LoAF time | §6 | 2–3 | marketing/tag-management | Low — tag consolidation reversible via GTM |
| F3 | **P1** | 88.3% of CSS (647 KB of 733 KB) is unused on the homepage, consistent with a shared cross-template Shoper theme stylesheet | §9 | 4–8 | frontend + Shoper theme maintainer | Medium — requires regression testing across templates after pruning |
| F4 | **P1** | Consistent `HTTP 401` console error on every one of 8 runs, most likely the Ringostat or edrone integration; site pays the connection cost regardless | §7 | 0.5–1 | marketing/e-commerce ops | Low |
| F5 | **P2** | First-party storefront JS (`storefrontApp.*.min.js` + `chunk-vendor-turbo.*.js` + 2 skin scripts) totals 771.8 ms attributed LoAF time — over 2× the third-party total | §6 | 4–6 | frontend + Shoper theme maintainer | Medium |
| F6 | **P2** | JS coverage structurally unmeasurable (121 unknown-coverage scripts, likely cross-origin CORS gap) — a probe/methodology gap | §6 | n/a (probe fix) | audit-pipeline owner | n/a |
| F7 | **P3** | Formal `INP_ms` metric not derived despite a real, fast (1.1–1.5 ms) interaction being captured | §5 | 1–2 | audit-pipeline owner | n/a |
| F8 | **P3** | Small (0.005) CLS from hero-carousel reflow (dots row + media container) | §4 | 1 | frontend | Low |
| F9 | **P3** | Mixed TLS/protocol posture on third parties: `static.ringostat.net` + `api.edrone.me` on TLS 1.2, 3 Ringostat hosts on http/1.1-only | §8 | n/a (third-party dependency) | infra/vendor management | n/a |

---

## §14 — Verification matrix (v1.md §, 55 canonical rows — condensed to status, not fabricated per-row)

| # | Check | Status | Value / note |
|---|---|---|---|
| V1–V2 | LH Performance Score (mobile/desktop) | NOT-THIS-CYCLE | No Lighthouse-CLI run this cycle |
| V3–V4 | LCP field p75 / p95/p99 | BLOCKED | PSI quota exhausted |
| V5 | LCP lab mobile | **MEASURED** | 6 396 ms p75 (throttled), Poor |
| V6–V7 | INP field / LoAF attribution | BLOCKED / PART | Field blocked; interaction captured but formal metric not derived (§5) |
| V8 | CLS field + top contributor | PART | Lab contributor identified (§4); field blocked |
| V9–V10 | FCP / TTFB field | BLOCKED | PSI quota exhausted |
| V11 | TTFB decomposition (Server-Timing) | NOT-THIS-CYCLE | No header capture |
| V12 | Speed Index lab | NOT-THIS-CYCLE | No Lighthouse |
| V13–V14 | Field data level / CrUX traffic sufficiency | BLOCKED | — |
| V15 | LCP element identity + type | **MEASURED** | §3 |
| V16–V19 | LCP image fetchpriority / preload / lazy / format+decode | PART | Format confirmed (WebP, via HTML fetch); no header capture for preload/fetchpriority |
| V20–V21 | Render-blocking count / critical chain depth | NOT-THIS-CYCLE | — |
| V22 | Unused JS bytes | **BLOCKED (structural)** | `jsUnusedPercent: null`, 121/? unknown |
| V23 | Unused CSS bytes | **MEASURED** | 647 176 B / 88.28% |
| V24 | Framework/platform detected | **MEASURED** | Shoper (TLS cert issuer + `/application/assets/storefront/` paths) |
| V25–V26 | JS vs. competitor p25 / execution time | NOT-THIS-CYCLE | No competitor run |
| V27–V29 | V8 code cache / code splitting / import-on-interaction | NOT-THIS-CYCLE | — |
| V30–V32 | Image CDN / format distribution / responsive quality | PART (via §3 only) | — |
| V33–V34 | Font subsetting / preload+crossorigin | NOT-THIS-CYCLE | No font probe |
| V35–V38 | Cache-Control / SWR / compression / Vary | NOT-THIS-CYCLE | No header capture |
| V39 | HTTP version | **MEASURED** | Mixed: h2 dominant, h3 on 3 hosts, http/1.1 on 3 Ringostat hosts |
| V40–V41 | Early Hints / Alt-Svc h3 | PART | h3 observed on some hosts (informative positive); no header capture for Early Hints |
| V42 | TLS version + 0-RTT | **MEASURED** | §8 |
| V43–V44 | Bfcache restored / heuristic blockers | **NOT A REAL TEST** | Initial-nav `persisted:false` only |
| V45 | Service Worker registered | **MEASURED** | False, all runs |
| V46–V47 | SW strategies / Navigation Preload | N/A | No SW present |
| V48–V49 | SSR/CSR/SSG detection / hydration size | PART | JS-driven hero carousel inferred from class naming and LoAF attribution, not confirmed via manifest |
| V50 | Third-party top-origin main-thread ms | **MEASURED** | §6/§7 LoAF attribution |
| V51 | Third-party failure modes | NOT-THIS-CYCLE | No resilience testing |
| V52 | Session flow weakest page | NOT-THIS-CYCLE | Single-page probe |
| V53 | Custom perf marks | NOT-THIS-CYCLE | None observed |
| V54 | Connection coalescing opportunities | NOT-THIS-CYCLE | No header capture |
| V55 | Competitor p25 benchmarks | NOT-THIS-CYCLE | No competitor run |

**Summary: 9 MEASURED, 8 PART, 6 BLOCKED, 1 N/A, 31 NOT-THIS-CYCLE.** This distribution — not the self-declared 90.4% on disk — is the honest state of this run's verification coverage.

---

## §15 — Completion gates (v1.md §, self-assessed)

| Gate | Verdict | Note |
|---|---|---|
| Gate 1 — Data completeness | **PARTIAL** | Single-URL, single-form-factor; §L variance discipline fully honored for what ran (n=5 clean, n=3 throttled, all capture-tier 1) |
| Gate 2 — Anti-bias | **PASS** | ≥2 genuine weaknesses documented (F1, F3 alone qualify); no rating area scored ≥9; homepage-only cap applied throughout (no blended overall score emitted) |
| Gate 3 — No fabrication | **PASS** | Every number traced to a specific artifact/field; inferences (execution-gated LCP, JS-driven carousel, 401-source guess) explicitly labeled as such |
| Gate 4 — Industry-specific math | **N/A, stated** | No conversion-rate/AOV inputs provided this run; no revenue-impact math attempted rather than fabricated with a generic 0.2–0.6%/100ms formula |
| Gate 5 — Tail + session | **NOT MET** | No CrUX history (p95/p99), no session flow — stated in §11, not hidden |
| Gate 6 — Modern primitives | **PARTIAL** | Bfcache and Early Hints addressed as "not really tested" / "not captured" respectively; SW analyzed (absent); font subsetting not checked |

---

## Evidence map — Performance v1

*(§Z / global-review-criteria-v1 §Z — replaces the retired book-coverage-footer pattern; every row names an author/standard, a specific universe-ID range, and a real artifact path.)*

| Canon source | Universe IDs covered | Artifact | Gate status |
|---|---|---|---|
| Walton — INP explainer (web.dev, 2024) | P4.1 .. P4.8 | `audit-data/perf/runtime_throttled.json::interaction_per_run` | **PART** (real interaction captured; formal INP metric not derived) |
| Mocny — CrUX + PSI-unkeyed field data | P2.1 .. P2.9 | `audit-data/perf/field_cwv.json` | **BLK-PASS** (`psi_unavailable: HTTP 429`, confirmed via live retry) |
| Grigorik — *High Performance Browser Networking*, ch.11 (TLS) + ch.13 (HTTP/2) | P6.1 .. P6.14 | `audit-data/perf/runtime_throttled.json::representative_run.securityDetailsByHost`, `::network.hostStats` | **PART** |
| Souders — *High/Even Faster Web Sites*, rules 1 (CDN), 9 (compress), 10 (CSS-at-top) | P9.1 .. P9.11, P10.1 .. P10.8 | `audit-data/perf/runtime_throttled.json::representative_run.coverage`, `::network` | **PART** |
| Osmani — *Image Optimization* (2021) | P7.1 .. P7.10 | `audit-data/perf/runtime_throttled.json::lcp_element_per_run`, `::representative_run.runtime.lcpCandidates` | **PART** |
| Walton / web.dev — CLS `getBoundingClientRect` attribution fix | P5.1 .. P5.7 | `audit-data/perf/runtime_throttled.json::cls_sources_per_run` | **FULL** |
| Archibald — *Offline Cookbook* / Service Worker primer | P13.1 .. P13.8 | `audit-data/perf/runtime_throttled.json::representative_run.runtime.serviceWorker` | **PART** |
| Meenan — WPT/Lighthouse variance-discipline methodology (§L) | P1.1 .. P1.12 | `audit-data/runtime_fast.json`, `audit-data/perf/runtime_throttled.json`, `audit-data/perf/lighthouse_variance.json`, `audit-data/run_clean_1..5.json`, `audit-data/run_lh-mobile_1..3.json` | **FULL** (variance harness, built this cycle); independent LH-CLI/WPT cross-check **absent** |
| Pollard — *HTTP/2 in Action*, ch.6 (prioritization, cookie/header weight) | P6.x, P12.x | `audit-data/perf/runtime_throttled.json::representative_run.cookiesAll`, `::network.hostStats` | **PART** |
| Nygard — *Release It!* (third-party failure modes) | P12.1 .. P12.10 | `audit-data/perf/runtime_throttled.json::representative_run.network.hostStats`, `::representative_run.runtime.loaf` | **PART** (inventory + long-task attribution only; no resilience/circuit-breaker testing) |
| Souders — wayback/change-cadence corroboration (informational only) | P18.x (informational) | `audit-data/seo/wayback_history.json` | **FULL** (informational cross-reference, not scored) |

11 rows, all with a named author/standard and a real artifact path — exceeds the §Z ≥6-row minimum. Gate statuses are deliberately mixed (FULL/PART/BLK-PASS), reflecting §0's finding rather than presenting a uniformly-green footer.

---

## Appendix — raw variance tables (§L)

**Clean (unthrottled), n=5:**

| Run | LCP (ms) | FCP (ms) | TTFB (ms) | CLS |
|---:|---:|---:|---:|---:|
| 1 | 772 | 772 | 89.2 | 0.002302 |
| 2 | 172 | 152 | 89.1 | 0.002050 |
| 3 | 204 | 204 | 90.1 | 0.002050 |
| 4 | 172 | 152 | 85.6 | 0.002050 |
| 5 | 160 | 140 | 82.1 | 0.002050 |
| **p50/p75/p95/σ** | 172 / 204 / 772 / 266.6 | 152 / 204 / 772 / 273.9 | 89.1 / 89.2 / 90.1 / 3.3 | 0.00205 / 0.00205 / 0.00230 / 0.0 |

**Throttled (lh-mobile), n=3:**

| Run | LCP (ms) | FCP (ms) | TTFB (ms) | CLS | Long tasks | LoAF frames |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 384 | 2 180 | 87.2 | 0.005037 | 29 | 44 |
| 2 | 6 396 | 2 172 | 84.4 | 0.005038 | 27 | 42 |
| 3 | 6 384 | 2 176 | 94.5 | 0.005038 | 28 | 43 |
| **p50/p75/p95/σ** | 6 384/6 396/6 396/6.9 | 2 176/2 180/2 180/4.0 | 87.2/94.5/94.5/5.2 | ~0.005038 | 27/29/29/0.8 | 42/44/44/0.8 |

**TBT (derived, `perf/lighthouse_variance.json`, `sum(longtask.duration − 50)` per run):**

| Profile | p50 | p75 | p95 | σ |
|---|---:|---:|---:|---:|
| home_clean (n=5) | 0.0 ms | 0.0 ms | 17.6 ms | 8.8 |
| home_mobile / lh-mobile (n=3) | 2 166 ms | 2 213 ms | 2 250.6 ms | 75.9 |

**Throttle-parity (`audit-data/throttle_parity.json`):** clean p75 204 ms, throttled p75 6 396 ms, **ratio 31.35×**. No independent Lighthouse LCP exists this cycle to check against the `[0.5, 2.0]` cross-tool parity band — the 31.35× figure is a clean-vs-throttled internal consistency check only. It is far outside what a pure network-throttle effect on a 71 KB image would produce, which is the basis for §3's "execution-gated, not transfer-bound" inference — flagged as an open item for the next Phase-1 run to validate with an independent Lighthouse-CLI or PSI-mobile pass once the PSI unkeyed quota resets.
