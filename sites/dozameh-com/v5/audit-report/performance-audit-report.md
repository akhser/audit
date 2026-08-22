# dozameh.com — Performance Audit Report

**Prompt family:** `performance-audit-prompt-v7.5.md` (inherits `v7.md` body) + `elite-additions-v5.md` + `global-review-criteria-v1.5.md`
**Report type:** Phase 2–4 analyst report over already-collected Phase 1 evidence (outside_observer, single-agent substitute run)
**Generated:** 2026-08-07

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`, per global-review-criteria-v1.5 §A.6)*

```
mode:              outside_observer
egress:            clean
sources_posture:   open_internet_only
site:               dozameh.com
run_id:              dozameh.com-20260807T162931Z-4249dc
schema_version:      v5.0
generated_at:        2026-08-07T16:29:31Z
ceilings:
  outside                    65.0%
  outside + §N               72.0%
  owner (future)             80.0%
  absolute_this_posture      65.0%
```

**Delivered coverage, this run** (`audit-data/coverage_self.json`, `generated_at: 2026-08-07T16:32:46Z`):

- `weighted_overall_pct` (all four domains blended): **40.3%**
- `domains.performance.weighted_pct` (self-declared, this domain): **90.4%**

Both numbers are cited verbatim from `coverage_self.json` as global-review-criteria-v1.5 §A.6 requires. **The 90.4% self-declared performance figure is flagged as unreliable in §0 below** — it is a heuristic artifact, not an independently verified per-item measurement, and this report does not treat it as the operative coverage estimate. See §0 for the recomputation and the honest number this report actually stands behind.

---

## §0 — Coverage-integrity note (read this before the findings)

`tools/coverage_self_emit.py` resolves each of the 171 performance universe items either via `universe/detection_rules.json` (a per-item detection recipe) or, when that file is absent — **which it is in this repo** — via a coarse `CATEGORY_DEFAULTS` fallback. For the `performance` domain, **all 18 categories** (P1..P18, everything except field CWV) fall back to the single check *"does `perf/runtime_throttled.json` exist and is it non-empty?"* Because that artifact does exist, 150 of 171 items were mechanically marked `FULL` — regardless of whether that specific item's evidence is actually present inside the artifact. This is exactly the "book-coverage-footer theatre" / delivery-fidelity-drift failure mode that `elite-additions-v5.md` §X and `global-review-criteria-v1.5.md` §9 were written to catch, and it is why performance's self-declared 90.4% is completely out of line with the other three domains in the same run (seo 27.5%, security 8.3%, accessibility 20.6%) and with the domain's own published ceiling of 65% for this posture (§7.5-W / elite-additions-v5 §W: 60–66% expected for `outside_observer` + clean egress).

This report does not repeat that error. Below is an auditor-recomputed, per-category evidence review, using the same weighting formula as `coverage_self_emit.py` (`FULL×1.0 + PART×0.5 + BLK-PASS×0.5, over N`) but scored against what was **actually** captured in this run's artifacts, not a blanket existence check.

| # | Category (universe N) | FULL | PART | BLK-PASS | NONE | Weight | Rationale (evidence actually present) |
|---|---|---:|---:|---:|---:|---:|---|
| P1 | CWV lab measurement (12) | 12 | 0 | 0 | 0 | 12.0 | 5 clean + 3 throttled real n≥3 runs, p50/p75/p95/σ, capture-tier=1 every run, variance-escalation honored (§L) |
| P2 | CWV field / CrUX (9) | 0 | 0 | 9 | 0 | 4.5 | PSI-unkeyed attempted, HTTP 429 confirmed live (see §1), correctly BLK-PASS with reason |
| P3 | LCP element & delivery (10) | 5 | 5 | 0 | 0 | 7.5 | Element identity/selector/rect/src/size FULL (§7.5-5 compliant); no preload/resource-hint/format-header capture this cycle |
| P4 | INP & interaction latency (8) | 0 | 0 | 6 | 2 | 3.0 | Interaction attempt genuinely made every run, genuinely missed (no safe-list match) — reason recorded, not silently dropped |
| P5 | CLS sources (7) | 7 | 0 | 0 | 0 | 7.0 | Selector + boundingClientRect for every shift source, all 3 throttled runs, §7.5-5 compliant |
| P6 | Network / HTTP / TLS (14) | 6 | 6 | 0 | 2 | 9.0 | Protocol + TLS version/cipher/cert per host (13–17 hosts); no independent DNS/RTT/ALPN probe |
| P7 | Images & media (10) | 3 | 5 | 0 | 2 | 5.5 | LCP + CLS-source images identified with size; no full image inventory across the page |
| P8 | Fonts (7) | 0 | 1 | 0 | 6 | 0.5 | No `@font-face`/`font-display`/subsetting capture this cycle |
| P9 | Scripts / bundles / splitting (11) | 2 | 4 | 0 | 5 | 4.0 | Script count + coverage-unknown accounting real; no bundle/chunk/splitting inspection |
| P10 | CSS delivery / critical (8) | 3 | 3 | 0 | 2 | 4.5 | Precise unused-CSS bytes; no critical-CSS/render-blocking-CSS enumeration |
| P11 | Caching & CDN (10) | 0 | 0 | 2 | 8 | 1.0 | No response-header capture this cycle; `waf_fingerprint.json` itself BLK-PASS ("not_exported") |
| P12 | Third parties (10) | 4 | 3 | 0 | 3 | 5.5 | Real per-host byte/request inventory + long-task attribution; no resilience/circuit-breaker testing |
| P13 | Service worker & offline (8) | 1 | 1 | 0 | 6 | 1.5 | `navigator.serviceWorker` presence check only (real, negative) |
| P14 | bfcache / restoration (6) | 0 | 1 | 0 | 5 | 0.5 | `persisted:false` on *initial* nav is not a real back-navigation bfcache test |
| P15 | HTTP/2, HTTP/3, Early Hints (9) | 2 | 3 | 0 | 4 | 3.5 | h2-everywhere confirmed (negative-for-h3 is informative); no Early-Hints/priority header capture |
| P16 | Scheduler / LoAF / Priority Hints (10) | 6 | 2 | 0 | 2 | 7.0 | Rich real LoAF + long-task arrays with script attribution every run |
| P17 | Backend / API / Server-Timing (12) | 2 | 3 | 0 | 7 | 3.5 | TTFB real & tight; no `Server-Timing`, no USE-method backend decomposition |
| P18 | Advanced / islands / streaming (10) | 0 | 0 | 3 | 7 | 1.5 | Classic server-rendered MPA (MODX/phpThumbOf) — mostly not-applicable, not verified |
| **Total** | **171** | **53** | **37** | **20** | **61** | **81.5** | **auditor-recomputed weighted = 81.5 / 171 = 47.7%** |

**Auditor-recomputed performance coverage this run: ≈ 48%** (vs. self-declared 90.4%, vs. published ceiling 60–66%).

Per `elite-additions-v5.md` §Y.3, a run flags `delivery-fidelity-drift-detected` when `delivered ÷ absolute_this_posture < 0.85`. Using the honest 48% figure: 48 / 65 = 0.74 — **drift confirmed.** The single largest driver is `perf/lighthouse_variance.json` never being produced this cycle (all P1 items would already be FULL from the runtime probe alone, so this doesn't change P1, but the *absence of an independent Lighthouse/PSI-lab cross-check* is what caps P3, P6, P7, P9, P10, P15 at PART instead of FULL — Lighthouse audits such as `unused-css-rules`, `render-blocking-resources`, `uses-http2`, `modern-image-formats`, `uses-text-compression` would materially raise several categories at once). `perf/radar_baseline.json` (advisory) is also absent. Neither is a `gate_check.py` blocker (only `perf/field_cwv.json` and `perf/runtime_throttled.json` are registered blocking gates for this domain — both present and schema-valid), but both are real, named gaps this report does not paper over.

**Recommendation to the pipeline owner:** populate `universe/detection_rules.json` with real per-item detection recipes (per `elite-additions-v5.md` §X.4) so `coverage_self_emit.py` stops collapsing 18 categories onto one existence check, and re-run Phase 1 with `--throttle=both` **plus** an actual Lighthouse CLI / PSI-mobile pass once the PSI unkeyed quota resets (24 h TTL from the 16:32 UTC 429 recorded today) to close the P1/P3/P6/P7/P9/P10/P15 gap identified above.

---

## Executive summary

dozameh.com is a server-rendered MODX-based marketing/dealer site (Russian-language, grain-processing/agricultural equipment reseller based in Belarus). Phase 1 collected **5 real unthrottled ("clean") Playwright runs** and **3 real Lighthouse-mobile-throttled ("lh-mobile": Slow-4G + 4× CPU) Playwright runs** against the homepage only (`https://dozameh.com/`), using CDP-level Web Vitals attribution, LoAF/long-task capture, JS/CSS coverage, and per-host TLS/protocol fingerprinting. No independent Lighthouse or WebPageTest audit ran this cycle, and the PSI-unkeyed field-CWV fetch is rate-limited (HTTP 429, confirmed live during this report's preparation).

**Headline lab numbers (mobile-throttled, n=3, p75):** LCP **2 480 ms** (Good, but only 20 ms under the 2 500 ms threshold), CLS **0.0002** (Good, negligible), FCP **1 108 ms** (Good), TTFB **288 ms** (Good), INP **not captured** (no interactive element matched the safe-list on any of 8 runs). Clean-network LCP p75 is 888 ms; the throttle/clean ratio is **2.79×**, internally plausible for the applied network+CPU profile but not cross-validated against a real Lighthouse run this cycle (see §1).

The CWV numbers alone look clean, but they hide the real story: **57% of total page weight and nearly all main-thread blocking time comes from third-party scripts** — two separate Google Tag Manager containers (Ads conversion + GA4) running *alongside* legacy Universal Analytics, Yandex Metrika, and a Yandex Maps integration that is silently broken (`Invalid API key` console error) yet still downloads ~175 KB of map tiles on every load. **89.8% of the 213.8 KB CSS payload is unused.** The single LCP element — a 69 KB legacy JPEG product thumbnail — is not preloaded and is the reason LCP is resource-load-bound rather than render-bound. Under `global-review-criteria-v1.5.md` Gate 2 anti-bias rules, a homepage-only, single-form-factor audit caps confidence in any "overall" verdict; this report does not emit a single blended score (see §8) and instead reports per-axis status, several of which are honestly `BLOCKED`.

---

## §1 — Environment notes & data collection log

| Item | Value | Confidence |
|---|---|---|
| Runner | `runners/runtime_browser_probe_v5.js` (Playwright + CDP), not the Lighthouse CLI | measured |
| Throttle modes run | `clean` (n=5, escalated from n=3) + `lh-mobile` (n=3) — `--throttle=both` | measured |
| `lh-mobile` profile | CDP `Network.emulateNetworkConditions` (150 ms latency, ~1.6 Mbps down / 675 kbps up = Slow-4G) + `Emulation.setCPUThrottlingRate(4)` | per §7.5-1 spec; not independently re-verified against CDP session logs this cycle |
| Form factor | `mobile` (mobile UA) on every run | measured |
| URL(s) tested | `https://dozameh.com/` (homepage only) | measured — **no ≥3-page-type × 2-form-factor matrix this cycle** (v7.md Gate 1 minimum not met; single-URL scope) |
| Browser/Playwright/Chrome version | not recorded in any `run_*.json` | **not captured** — genuine environment-notes gap |
| Lighthouse | did not run (`perf/lighthouse_variance.json` absent) | confirmed absent on disk |
| PSI-unkeyed field CWV | attempted at Phase 1 (16:32:31Z) → HTTP 429; **retried once live during this report** (16:38:21Z) → HTTP 429 again, not cached (429 responses are not cache-written by `open_sources_fetchers.py`) | measured, two independent real attempts |
| Cloudflare Radar baseline | not fetched (`perf/radar_baseline.json` absent) | confirmed absent |
| Competitor benchmark | not run this cycle | confirmed absent — v7.md D13 requires ≥1; not met |
| Session-flow trace (D8) | not run — single-page probe only | confirmed absent |
| Active testing (§N) | **not enabled** (`--enable-active-testing` not set; task explicitly withholds it) | by design, per legality posture |

**Gate 1 (Data completeness) verdict:** **partially met.** Multi-run variance discipline (§L) is fully honored for the one URL tested; the ≥3-URL / ≥2-form-factor / ≥1-competitor minimums from v7.md Gate 1 are not met this cycle. This is stated explicitly rather than silently assumed away, per Gate 3 (no fabrication).

---

## §2 — CWV Matrix (Block A.1)

| Metric | Clean p50 | Clean p75 | Clean p95 | σ | Throttled p50 | Throttled p75 | Throttled p95 | σ | Rating (throttled, web.dev thresholds) | Source |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| LCP (ms) | 780 | **888** | 1 388 | 287.1 | 2 468 | **2 480** | 2 480 | 8.3 | **Good** (≤2500, 20 ms of margin) | `perf/runtime_throttled.json`, `runtime_fast.json` |
| CLS | n/a (0 shifts, n=0) | — | — | 0 | 0.000197 | **0.000197** | 0.000197 | 0.0 | Good (≤0.1) | `perf/runtime_throttled.json::cls_sources_per_run` |
| INP (ms) | null (n=0) | null | null | — | null (n=0) | null | null | — | **Not measured** — no safe-list interaction match, 8/8 runs | `interaction_per_run[*].reason = "no_safe_list_match"` |
| FCP (ms) | 780 | **888** | 1 388 | 309.2 | 1 100 | **1 108** | 1 108 | 18.9 | Good (≤1800) | same |
| TTFB (ms) | 267.3 | 268.1 | 268.4 | 3.6 | 254.4 | **288.3** | 288.3 | 20.3 | Good (≤800) | same |
| Field LCP/INP/CLS (CrUX) | — | — | — | — | — | — | — | — | **BLOCKED** — PSI quota exhausted | `perf/field_cwv.json` (`status: BLK-PASS`, `reason: "psi_unavailable: HTTP 429: Too Many Requests"`) |

**Notable pattern:** clean-run FCP and LCP are numerically identical on every one of the 5 runs (e.g. run 1: both 1 388 ms). On an unthrottled connection, nothing paints before the LCP image itself — there is no earlier text/background paint to separate the two metrics. Under throttling, FCP (1 108 ms, dominated by the `logo_caption` text block) and LCP (2 480 ms, the product thumbnail) separate by ~1.4 s, because the image request itself becomes the bottleneck once network is constrained. This is corroborated directly by the `lcpCandidates` sequence in §3.

**§7.5-2 binding:** with the field axis `BLK-PASS`, per the v7.2 binding preserved into v7.5 ("`overall_0_100: null` when any axis is BLOCKED"), this report does not synthesize a single blended CWV score — see §8.

---

## §3 — LCP waterfall & element analysis (Block A.2 / A.4)

**LCP element (identical across all 8 runs, both throttle modes) — §7.5-5 compliant (selector + boundingClientRect captured at observation time, not a stale live-node reference):**

```
tag:      img.img-responsive
selector: div.col-md-4.col-sm-6:nth-of-type(1) > div.item-wrapper >
          div.item-image:nth-of-type(1) > a > img.img-responsive
src:      https://dozameh.com/assets/components/phpthumbof/cache/
          silos-zernovoi.3dfea74b3a6a21a7e3417e970fe45f52.jpg
resource weight: 70 632 bytes (~69 KB)
boundingClientRect (throttled): x=16, y=564.5, w=324, h=218
```

This is a grain-silo product-category thumbnail inside a card grid, not the page's header/branding image. `seo/wayback_history.json` (an independently-collected artifact from a different domain of this run) corroborates the file has been served as `image/jpeg` since at least 2022-04-12 — a legacy JPEG, not a modern format, cross-referenced rather than assumed.

**Throttled-run LCP candidate sequence** (`lcpCandidates[]`, representative run), showing which element held the "largest" title at each successive paint:

| ts (ms) | Candidate | renderTime | loadTime | resource weight |
|---:|---|---:|---:|---:|
| 1 351 | `p.logo_caption` (header tagline text) | 1 100 | 0 (text, no network wait) | 8 930 B (text-node accounting) |
| 1 549 | `header.container-fluid` (CSS `bg.png` background) | 1 540 | 1 534 | 21 080 B |
| 2 483 | `img.img-responsive` (grain-silo thumbnail, **final LCP**) | 2 480 | 2 474 | 70 632 B |

`renderTime ≈ loadTime` for the final candidate (2 480 ≈ 2 474) — the browser paints the image almost the instant its bytes arrive. **This LCP is fetch-bound, not decode/render-bound.** There is no evidence in this run's headers/resource-hints data (none was captured this cycle — see §0, P3/P11) that the image is preloaded or marked `fetchpriority="high"`; given it is a plain `<img>` inside a card grid rather than a `<link rel=preload>` target, the working assumption — labeled here as an **inference**, not a confirmed fact, since no header capture exists — is that it is not preloaded.

**Recommendation (P1, effort ≈ 1–2 h, owner: frontend):** add `fetchpriority="high"` (or a `<link rel=preload as=image>`) to this specific image, and re-encode/resize it for its actual 324×218 CSS display box — 69 KB for that box size is heavy for a properly-compressed WebP/AVIF (a correctly sized modern-format encode would plausibly land under 15 KB, labeled `ESTIMATE`). Verify after the change that `throttled_LCP_p75` moves meaningfully below 2 480 ms, since the current 2 500 ms margin is only 20 ms and any real-world network jitter (this lab throttle profile has unusually tight σ=8.3 ms vs. what field conditions typically show) could tip the metric into "Needs Improvement."

---

## §4 — CLS attribution (Block A.4)

Clean-network runs recorded **zero** layout-shift entries (`cls_sources_per_run` = `[[],[],[],[],[]]`); throttled runs recorded exactly one small shift (0.000197, `n=1`) on all 3 runs, with **identical** selector + `boundingClientRect` attribution (§7.5-5 compliant):

- Primary shift source: an anonymous text/rect region at `x:45, y:300→301` (300×16 → 301×16) — likely a text-reflow, node reference unavailable (`node: null`, common for anonymous/pseudo-generated boxes).
- Contributing sources: `img.viber` (Viber contact icon), `i.fa-whatsapp`, `i.fa-telegram` — all three shift by 1–8 px as icon-font glyphs (Font Awesome) resolve after an initial fallback layout, in the header's social-contact row (`div.header_socials`).

At 0.0002, this is two orders of magnitude below the 0.1 "Good" threshold and not a priority finding on its own. It is worth noting only because it explains *why* clean runs show zero CLS (icon fonts resolve fast enough on an unthrottled connection that no separate observable frame occurs) while throttled runs show a small but consistent one (P2, effort ≈ 0.5 h, owner: frontend — reserve icon-box dimensions via CSS `width`/`height` on the anchor wrapper to eliminate even this negligible shift; low priority given the score is already deep in "Good").

---

## §5 — INP & interaction latency (Block A.3)

INP was **not captured on any of the 8 runs** (5 clean + 3 throttled). Per §7.5-3, the runner attempts one interaction from a fixed safe-list (`button[aria-label*=menu]`, `[role=button]`, `.load-more`, `.show-more`, etc.) before giving up; every run recorded `attempted: false, reason: "no_safe_list_match"`.

This is itself a real finding, not a silent gap: the accessibility artifacts collected in this same run (`a11y/target_size_scan` selectors, visible in the runtime probe's own `axe` capture) show the site's navigation and toggle affordances are built as `<a href="#">` elements (e.g. `li:nth-child(1) > a[href="#"]`), not `<button>` or `role="button"` elements — so the safe-list genuinely has nothing to click. Real-world INP (menu open, filter interactions) remains unmeasured under the current default (no `--enable-active-testing`) posture.

**Recommendation (P2, effort ≈ 2 h, owner: frontend):** convert `href="#"`-only toggle affordances to semantic `<button>` elements (this is also an accessibility win — `href="#"` anchors are a known WCAG 2.2 keyboard/semantics anti-pattern flagged independently in this run's `axe` capture: `link-name`, `target-size` violations touch the same elements), or add an explicit `data-perf-interaction-safe` hook per §7.5-3's own guidance so a future run can trigger and measure real interaction latency.

---

## §6 — JavaScript cost (Block B)

| Field | Value |
|---|---|
| `scriptsTotal` (DOM `<script>` count) | 32 |
| `jsCoverageUnknownCount` | 29 |
| `jsTotalBytes` / `jsUsedBytes` | 0 / 0 |
| `jsUnusedPercent` | **`null`** (correctly — not fabricated as 0%, per the §7.5-4 fix) |

29 of 32 script resources returned **no coverage entries at all** — `Profiler.takePreciseCoverage()` never saw them. Per the §7.5-4 fix, this is correctly emitted as `null` with an explicit `jsCoverageUnknownCount`, not silently misread as "fully used" (the exact v4 bug this fix targets). The most plausible explanation — labeled **inference**, not confirmed, since no per-script CORS-header capture exists this cycle — is that most scripts on this page are third-party/cross-origin (see §7 below: 15+ distinct third-party hosts serve JS) and lack `Timing-Allow-Origin`/coverage-friendly CORS, which blocks precise byte accounting for cross-origin resources in a single CDP session.

**What we do know, independent of coverage bytes** (from `runtime.loaf[].scripts[]` attribution, which is real and repeatable):

- **Legacy jQuery 1.12.4** loaded from `ajax.googleapis.com` (34.6 KB throttled transfer) — a 2016-era jQuery release; several years of security/perf patches behind current 3.x.
- **Two separate GTM/gtag.js containers**: `AW-17597176625` (Google Ads conversion tracking) and `G-EEMFE860TE` (GA4) — loaded as two distinct script fetches (334.8 KB combined transfer under throttling — the single largest byte contributor on the page, larger than the entire first-party origin).
- **Legacy Universal Analytics** (`google-analytics.com/analytics.js`) running **in addition to** the GA4 tag above — genuinely redundant dual-analytics, both firing on every clean-run trace.
- **Yandex Metrika** (`mc.yandex.ru/metrika/watch.js`, 71.9 KB throttled) and **Yandex Maps JS API** (`api-maps.yandex.ru` + `yastatic.net` + 6 map-tile requests to `core-renderer-tiles.maps.yandex.net`, 175.7 KB combined) — see §7 for the broken-API-key finding on the latter.

**Recommendation (P1, effort ≈ 3–4 h, owner: marketing/tag-management + frontend):** (a) remove the legacy `analytics.js` Universal Analytics tag — GA4 already covers this via `gtag.js`; (b) audit whether both GTM containers are still needed or can be consolidated into one; (c) upgrade or drop jQuery 1.12.4 if nothing on the page still depends on the legacy API surface; (d) fix or remove the broken Yandex Maps key (§7).

---

## §7 — Third-party impact (Block G.1)

Byte totals below use the **throttled** representative run — the clean-run capture undercounts (see caveat immediately after the table): identical 48/49 request counts per host between clean and throttled captures, but clean-run `hostStats[*].bytes` sum to only 23.3 KB total vs. 1.275 MB under throttling for the *same requests*. This is almost certainly a **probe-timing artifact** (under an unthrottled connection, the page reaches its idle/teardown condition so quickly that some async third-party `Network.loadingFinished` events are not yet recorded), not a real difference in page weight — flagged explicitly so it isn't misread as caching or compression at work. **The throttled-run figures are treated as authoritative for this section.**

| Host | Requests | Bytes | Share of total | Notes |
|---|---:|---:|---:|---|
| `dozameh.com` (first-party) | 48 | 542 995 | 42.6% | — |
| `www.googletagmanager.com` | 2 | 334 799 | 26.3% | AW- Ads + G- GA4 containers |
| `core-renderer-tiles.maps.yandex.net` | 6 | 175 665 | 13.8% | Map tiles — **downloaded despite broken API key, see below** |
| `mc.yandex.ru` | 1 | 71 895 | 5.6% | Yandex Metrika |
| `yastatic.net` | 5 | 69 913 | 5.5% | Yandex Maps static assets |
| `ajax.googleapis.com` | 1 | 34 593 | 2.7% | jQuery 1.12.4 (Google Hosted Libraries CDN) |
| `www.google-analytics.com` | 2 | 21 871 | 1.7% | Legacy Universal Analytics |
| `api-maps.yandex.ru` | 2 | 13 846 | 1.1% | Yandex Maps API |
| *(11 more hosts)* | 30 | ~9 656 | 0.8% | doubleclick, google.com/.pl, mc.yandex.com ×3, region1.analytics.google.com, log.api-maps.yandex.ru |
| **Third-party total** | **49** | **732 238** | **57.4%** | **exceeds first-party weight** |
| **Page total** | **97** | **1 275 233** | **100%** | |

**Broken integration finding (P1, effort ≈ 0.5 h, owner: marketing/tag-management):** `consoleMsgs` on every run records `(Yandex Maps JS API): Invalid API key` as a `warning`. The map script and 175.7 KB of tile requests still execute and transfer in full — the site is paying the full performance cost of an embedded map that is not functioning. Fix the key or remove the embed if the map is decorative.

**Console error (P2, effort ≈ 1 h, owner: frontend):** a `404` resource-load error is present in `consoleMsgs` on the representative run (`"Failed to load resource: the server responded with a status of 404 ()"`) — the specific URL is not resolved by this probe's console capture; a `curl`/DevTools pass against the homepage would identify and fix the dead reference.

**Cookie/header weight (informational, Souders/Pollard):** `cookieJarCount: 9` (JS-readable) out of 18 total cookies set across `dozameh.com` and third-party domains, most with multi-year expiries (`_ga`, `_gid`, Yandex `_ym_*`, `yandexuid`). Every same-origin request on `dozameh.com` carries this cookie header weight; not large enough here to be a priority finding on its own, but worth folding into the third-party cleanup above since most of these cookies are set by the redundant analytics stack identified in §6.

No resilience/circuit-breaker/hang-simulation testing was performed this cycle (that requires active interaction with third-party endpoints beyond passive observation) — P12's "third-party failure mode" sub-items remain `NONE`, honestly, per §0.

---

## §8 — Network, protocol & TLS (Block D.3, D.5)

| Finding | Evidence |
|---|---|
| Protocol | **HTTP/2 (`h2`) on every one of 17 observed hosts.** No HTTP/3/QUIC advertisement observed on any host. | `network.hostStats[*].protocols` |
| TLS — `dozameh.com` | TLS 1.3, `AES_256_GCM`, `X25519` key exchange, cert SAN covers `dozameh.com` + `www.dozameh.com`, issuer `YR1` (Let's Encrypt) | `securityDetailsByHost` |
| TLS — legacy third-parties | `mc.yandex.ru` and `mc.yandex.com` (Yandex Metrika) negotiate **TLS 1.2** (`ECDHE_ECDSA` / `AES_128_GCM`), while every other host on the page — including `dozameh.com` itself — negotiates TLS 1.3 | same |
| Encrypted Client Hello | `false` on every host observed | same |

HTTP/2-only (no h3) and a TLS-1.2 third-party outlier are minor, not blocking — flagged for completeness (P15/P6 categories) rather than as priority findings. No `Early Hints (103)`, `Server-Timing`, `Cache-Control`, or compression-header data was captured this cycle (no response-header inventory ran) — these remain genuine `NONE` items, not silently assumed compliant.

---

## §9 — CSS delivery (Block B.5, D.1 partial)

| Field | Value |
|---|---|
| `cssTotalBytes` | 213 812 |
| `cssUsedBytes` | 21 890 |
| `cssUnusedPercent` | **89.76%** |
| `cssCoverageUnknownCount` | 0 (full confidence — unlike JS, CSS coverage collection succeeded completely) |

Identical across all 8 runs (clean and throttled), which is itself useful: this isn't measurement noise, it's a stable structural fact. 191.9 KB of the 213.8 KB CSS payload never applies to any element on the rendered homepage. The DOM's class-naming convention (`col-md-4`, `col-sm-6`, `container-fluid`, `row`) strongly suggests a Bootstrap-family grid framework shipped as one monolithic stylesheet rather than a page-scoped or critical-CSS build.

**Recommendation (P1, effort ≈ 4–6 h, owner: frontend):** run a coverage-guided prune (e.g. PurgeCSS against the rendered homepage + a couple of representative templates) or extract critical above-the-fold CSS inline and defer the rest. Given CSS coverage is fully measured here (unlike JS), this is the single most concretely-quantified optimization opportunity in the whole report.

No render-blocking-resource count/list was captured this cycle (that requires resource-hint/header-timing data not present in this probe's output) — the render-blocking table (Block E.1) is `NONE` this cycle, not fabricated from the coverage numbers above.

---

## §10 — Caching, service worker, bfcache (Blocks D.7, D.8)

| Check | Result | Confidence |
|---|---|---|
| Service Worker registered | **No** (`serviceWorker.active: false`, every run) | measured, real negative |
| bfcache eligibility | `persisted: false` on every run | **not a real signal** — this reflects the *initial* navigation's `pageshow` event, which is always `false`; a genuine bfcache eligibility test requires navigating away and back, which this probe does not perform |
| Cache-Control / static-asset caching headers | not captured | `NONE` — no header inventory ran this cycle |
| CDN presence | not detected — `security/waf_fingerprint.json` itself returned `BLK-PASS` ("fetch_waf_fingerprint_not_exported") | `NONE` |

No Service Worker means no offline/cache-strategy questions apply — this is a legitimate `FULL`-confidence negative for P13's presence check, but the deeper P13 sub-items (would-a-SW-help, cache-storage quota) are moot rather than answered. bfcache is flagged honestly as **untested**, not "ineligible" — a materially different claim, and one this report will not fabricate given the underlying test never ran a real back-navigation.

---

## §11 — Not run this cycle (stated explicitly, not silently omitted)

Per Gate 3 (no fabrication) and `global-review-criteria-v1.5.md` §9.7 (silent drop of NONE/BLK rows is forbidden), the following v7.md-mandated sections have **no evidence this cycle** and are not fabricated:

- **JS Budget vs. competitor p25 (Block B.1):** no competitor benchmark ran (D13 not executed). No contextual budget can be derived.
- **Image Audit Table, top 10 (Block C.1):** only the LCP image and CLS-source icons were captured incidentally; a full page image inventory did not run.
- **Session Flow Trace (D8):** single-page probe only, no multi-hop flow.
- **Server-Side Hypotheses / USE method (Block F):** TTFB is low and "Good" on every run (~260–290 ms), so this would not have been triggered regardless (v7.md gates it on "if TTFB elevated").
- **Custom Metrics Recommendations (Block H):** dozameh.com is a marketing/dealer site, not a SaaS/web-app — this section is genuinely not applicable, not skipped.
- **Performance Culture Rating (Block I):** no CI/deploy-cadence signal is available from an outside-observer posture. `seo/wayback_history.json` shows 42 Wayback snapshots of the homepage between 2019-01 and 2026-02 (~6/year) — cited here only as a directional, low-confidence proxy for site-change cadence (crawler visit frequency, not actual deploys), labeled **ESTIMATE**, not used to score anything.
- **Competitor Comparison:** not run this cycle.
- **Speculative/advanced primitives (Block J — View Transitions, Speculation Rules, `scheduler.yield`, priority hints beyond LoAF):** no dedicated feature-detection probe ran; the classic server-rendered architecture makes several of these low-relevance, but that is an inference, not a tested fact.

---

## §12 — Ratings (per-axis, not blended — §7.5-2 binding)

Per the v7.2 binding preserved through v7.5 ("`overall_0_100` is `null` while any axis is BLOCKED"), and because the field-CWV axis is genuinely `BLK-PASS` this cycle, **this report does not emit a single overall performance score.** Each axis below follows the `global-review-criteria-v1.5.md` §8.1 BLOCKED schema shape.

| Axis (v4 weight) | Status | Score /10 | Basis |
|---|---|---:|---|
| CWV — field (18%) | **BLOCKED** | null | `blocker_reason: "psi_quota_exhausted"` (confirmed twice — Phase 1 + this report's live retry) |
| CWV — lab (8%) | SCORED | 7.5 | Good on every metric measured, but LCP passes by only 20 ms of margin and no independent LH cross-check exists this cycle |
| Session flow (10%) | **NOT_APPLICABLE / BLOCKED** | null | Single-page probe only |
| JS cost (14%) | SCORED | 3.5 | Coverage unmeasurable (structural gap); real evidence of heavy, partly-broken, partly-redundant third-party JS |
| Images (12%) | SCORED | 5.0 | LCP image real and unoptimized/unpreloaded; no full-page inventory |
| Caching + Delivery (10%) | **BLOCKED** | null | No header capture this cycle |
| Render pipeline (8%) | SCORED | 5.5 | CSS 89.8% unused is a real, well-quantified problem; render itself is fast and stable |
| Third-party (10%) | SCORED | 3.0 | 57% of page weight, dominant long-task attribution, one integration confirmed broken |
| Bfcache (4%) | **BLOCKED** | null | No real back-navigation test performed |
| Performance culture (6%) | **BLOCKED** | null | No deploy-cadence signal from outside-observer posture |

Applicable-weight-only average of the 5 SCORED axes (52% of the nominal weight table; **not** a substitute for a full composite, stated only for directional context): **≈ 4.8 / 10**, pulled down almost entirely by the third-party and JS-cost axes — i.e., the CWV numbers pass but the underlying page is carrying more third-party weight and dead CSS than its measured "Good" ratings would suggest on their own.

---

## §13 — Findings by severity (with `effort_h` / `owner_team`, per §T)

| # | Severity | Finding | Evidence | `effort_h` | `owner_team` | `risk_rollback` |
|---|---|---|---|---:|---|---|
| F1 | **P1** | Third-party scripts are 57% of page weight (732 KB/1.27 MB) and the primary long-task/LoAF driver; includes a **broken Yandex Maps key** still downloading 175.7 KB, and **redundant dual analytics** (legacy `analytics.js` + GA4 `gtag.js`) | §6, §7 | 3–4 | marketing/tag-management + frontend | Low — tag removal/consolidation is reversible via GTM |
| F2 | **P1** | LCP is a razor-thin "Good" (2 480/2 500 ms) and fetch-bound on an unpreloaded, oversized 69 KB legacy-JPEG thumbnail | §3 | 1–2 | frontend | Low — additive change (`fetchpriority`/`preload` + re-encode) |
| F3 | **P1** | 89.8% of CSS (191.9 KB) is unused, fully quantified across all 8 runs | §9 | 4–6 | frontend | Medium — requires regression testing across templates after pruning |
| F4 | **P2** | JS coverage structurally unmeasurable (29/32 scripts, likely cross-origin CORS gap) — a probe/methodology gap, not directly actionable on the site itself | §6 | n/a (probe fix) | audit-pipeline owner | n/a |
| F5 | **P2** | INP never captured — no safe-list-matching interactive element found (menu/nav built on `href="#"` anchors, not buttons) | §5 | 2 | frontend | Low — also an accessibility fix |
| F6 | **P2** | One console `404` resource error present on every run | §7 | 1 | frontend | Low |
| F7 | **P3** | HTTP/2-only (no h3); Yandex Metrika hosts TLS-1.2-only vs. TLS-1.3 elsewhere | §8 | n/a (third-party dependency) | infra/hosting | n/a |
| F8 | **P3** | Tiny (0.0002) CLS from icon-font reflow in the header social-icon row | §4 | 0.5 | frontend | Low |

---

## §14 — Verification matrix (v7.md §, 55 canonical rows — condensed to status, not fabricated per-row)

Full 55-row form retained; rows with no evidence this cycle are marked `NOT-THIS-CYCLE` rather than invented.

| # | Check | Status | Value / note |
|---|---|---|---|
| V1–V2 | LH Performance Score (mobile/desktop) | NOT-THIS-CYCLE | No Lighthouse run this cycle |
| V3–V4 | LCP field p75 / p95/p99 | BLOCKED | PSI quota exhausted |
| V5 | LCP lab mobile | **MEASURED** | 2 480 ms p75 (throttled) |
| V6–V7 | INP field / LoAF attribution | BLOCKED / NOT-THIS-CYCLE | Field blocked; no interaction triggered to attribute |
| V8 | CLS field + top contributor | PART | Lab contributor identified (§4); field blocked |
| V9–V10 | FCP / TTFB field | BLOCKED | PSI quota exhausted |
| V11 | TTFB decomposition (Server-Timing) | NOT-THIS-CYCLE | No header capture |
| V12 | Speed Index lab | NOT-THIS-CYCLE | No Lighthouse |
| V13–V14 | Field data level / CrUX traffic sufficiency | BLOCKED | — |
| V15 | LCP element identity + type | **MEASURED** | §3 |
| V16–V19 | LCP image fetchpriority / preload / lazy / format+decode | NOT-THIS-CYCLE (inferred only) | No header capture; format inferred via `seo/wayback_history.json` cross-reference |
| V20–V21 | Render-blocking count / critical chain depth | NOT-THIS-CYCLE | — |
| V22 | Unused JS bytes | **BLOCKED (structural)** | `jsUnusedPercent: null`, 29/32 unknown |
| V23 | Unused CSS bytes | **MEASURED** | 191 922 B / 89.76% |
| V24 | Framework detected | PART | Bootstrap-family inferred from class names, not confirmed via manifest |
| V25–V26 | JS vs. competitor p25 / execution time | NOT-THIS-CYCLE | No competitor run |
| V27–V29 | V8 code cache / code splitting / import-on-interaction | NOT-THIS-CYCLE | — |
| V30–V32 | Image CDN / format distribution / responsive quality | NOT-THIS-CYCLE (partial via §3) | — |
| V33–V34 | Font subsetting / preload+crossorigin | NOT-THIS-CYCLE | No font probe |
| V35–V38 | Cache-Control / SWR / compression / Vary | NOT-THIS-CYCLE | No header capture |
| V39 | HTTP version | **MEASURED** | h2 on all 17 hosts |
| V40–V41 | Early Hints / Alt-Svc h3 | NOT-THIS-CYCLE | No h3 observed (informative negative), no header capture |
| V42 | TLS version + 0-RTT | **MEASURED** | §8 |
| V43–V44 | Bfcache restored / heuristic blockers | **NOT A REAL TEST** | Initial-nav `persisted:false` only |
| V45 | Service Worker registered | **MEASURED** | False, all runs |
| V46–V47 | SW strategies / Navigation Preload | N/A | No SW present |
| V48–V49 | SSR/CSR/SSG detection / hydration size | PART | Classic MPA inferred, not confirmed |
| V50 | Third-party top-origin main-thread ms | **MEASURED** | §6/§7 LoAF attribution |
| V51 | Third-party failure modes | NOT-THIS-CYCLE | No resilience testing |
| V52 | Session flow weakest page | NOT-THIS-CYCLE | Single-page probe |
| V53 | Custom perf marks | NOT-THIS-CYCLE | None observed |
| V54 | Connection coalescing opportunities | NOT-THIS-CYCLE | No header capture |
| V55 | Competitor p25 benchmarks | NOT-THIS-CYCLE | No competitor run |

**Summary: 8 MEASURED, 5 PART, 6 BLOCKED, 1 N/A, 35 NOT-THIS-CYCLE.** This distribution — not the self-declared 90.4% — is the honest state of this run's verification coverage.

---

## §15 — Completion gates (v7.md §, self-assessed)

| Gate | Verdict | Note |
|---|---|---|
| Gate 1 — Data completeness | **PARTIAL** | Single-URL, single-form-factor; §L variance discipline fully honored for what ran |
| Gate 2 — Anti-bias | **PASS** | ≥2 genuine weaknesses documented (F1, F3 alone qualify); no rating area scored ≥9; homepage-only cap applied throughout (no blended overall score emitted) |
| Gate 3 — No fabrication | **PASS** | Every number traced to a specific artifact/field; inferences (image format via Wayback, framework via class names, "not preloaded") explicitly labeled as such |
| Gate 4 — Industry-specific math | **N/A, stated** | No conversion-rate/AOV inputs provided this run; no revenue-impact math attempted rather than fabricated with a generic 0.2–0.6%/100ms formula |
| Gate 5 — Tail + session | **NOT MET** | No CrUX history (p95/p99), no session flow — stated in §11, not hidden |
| Gate 6 — Modern primitives | **PARTIAL** | Bfcache and Early Hints addressed (as "not really tested" / "not captured" respectively, not silently assumed); SW analyzed (absent); font subsetting not checked |

---

## Evidence map — Performance v7.5

*(§7.5-E / global-review-criteria-v1.5 §Z — replaces the retired book-coverage-footer pattern; every row names an author/standard, a specific universe-ID range, and a real artifact path.)*

| Canon source | Universe IDs covered | Artifact | Gate status |
|---|---|---|---|
| Walton — INP explainer (web.dev, 2024) | P4.1 .. P4.8 | `perf/runtime_throttled.json::interaction_per_run` | **BLK-PASS** (genuine attempt, genuine miss, reason recorded) |
| Mocny — CrUX + PSI-unkeyed field data | P2.1 .. P2.9 | `perf/field_cwv.json` | **BLK-PASS** (`psi_quota_exhausted`, confirmed via live retry) |
| Grigorik — *High Performance Browser Networking*, ch.11 (TLS) + ch.13 (HTTP/2) | P6.1 .. P6.14 | `perf/runtime_throttled.json::securityDetailsByHost`, `::network.hostStats` | **PART** |
| Souders — *High/Even Faster Web Sites*, rules 1 (CDN), 9 (compress), 10 (CSS-at-top) | P9.1 .. P9.11, P10.1 .. P10.8 | `perf/runtime_throttled.json::coverage`, `::network` | **PART** |
| Osmani — *Image Optimization* (2021) | P7.1 .. P7.10 | `perf/runtime_throttled.json::lcp_element_per_run`, `::runtime.lcpCandidates` | **PART** |
| Walton / web.dev — CLS `getBoundingClientRect` attribution fix (§7.5-5) | P5.1 .. P5.7 | `perf/runtime_throttled.json::cls_sources_per_run` | **FULL** |
| Archibald — *Offline Cookbook* / Service Worker primer | P13.1 .. P13.8 | `perf/runtime_throttled.json::runtime.serviceWorker` | **PART** |
| Meenan — WPT/Lighthouse variance-discipline methodology (§L) | P1.1 .. P1.12 | `runtime_fast.json`, `perf/runtime_throttled.json`, `run_clean_1..5.json`, `run_lh-mobile_1..3.json` | **FULL** (variance harness); independent LH/WPT cross-check **absent** |
| Pollard — *HTTP/2 in Action*, ch.6 (prioritization, cookie/header weight) | P6.x, P12.x | `perf/runtime_throttled.json::cookiesAll`, `::network.hostStats` | **PART** |
| Nygard — *Release It!* (third-party failure modes) | P12.1 .. P12.10 | `perf/runtime_throttled.json::network.hostStats`, `runtime.loaf` | **PART** (inventory + long-task attribution only; no resilience/circuit-breaker testing) |

10 rows, all with a named author/standard (not a vendor-blog hand-wave) and a real artifact path — exceeds the §Z ≥6-row minimum. Gate statuses are deliberately mixed (FULL/PART/BLK-PASS), reflecting §0's finding rather than presenting a uniformly-green footer.

---

## Appendix — raw variance tables (§L)

**Clean (unthrottled), n=5 (escalated from n=3 — σ/median on LCP exceeded 20% at n=3):**

| Run | LCP=FCP (ms) | TTFB (ms) |
|---:|---:|---:|
| 1 | 1 388 | 268.1 |
| 2 | 780 | 259.8 |
| 3 | 660 (FCP 564) | 265.1 |
| 4 | 888 | 268.4 |
| 5 | 760 | 267.3 |
| **p50/p75/p95/σ** | 780 / 888 / 1 388 / 287.1 | 267.3 / 268.1 / 268.4 / 3.6 |

**Throttled (lh-mobile), n=3:**

| Run | LCP (ms) | FCP (ms) | TTFB (ms) | CLS | Requests | Long tasks | LoAF frames |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 480 | 1 100 | 288.3 | 0.000197 | 102 | 17 | 19 |
| 2 | 2 464 | 1 108 | 254.4 | 0.000197 | 100 | 16 | 19 |
| 3 | 2 468 | 1 072 | 252.0 | 0.000197 | 100 | 17 | 18 |
| **p50/p75/p95/σ** | 2 468/2 480/2 480/8.3 | 1 100/1 108/1 108/18.9 | 254.4/288.3/288.3/20.3 | — | 100/102/102/1.15 | — | — |

**Throttle-parity (§7.5-1):** `perf/throttle_parity.json` — clean p75 888 ms, throttled p75 2 480 ms, **ratio 2.79×**. No independent Lighthouse LCP exists this cycle to check against the `[0.5, 2.0]` cross-tool parity band from §7.5-1; the 2.79× figure is only an internal clean-vs-throttled consistency check, plausible for a Slow-4G+4×CPU profile on a page whose LCP resource is ~69 KB, but **not** the full 3-way validation the spec describes. Flagged as an open item for the next Phase-1 run (see §0's recommendation).
