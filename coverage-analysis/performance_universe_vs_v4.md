# Performance — Universe vs v4 Coverage

> **Meta-audit date:** 2026-04-23
> **Subject:** `performance-audit-prompt-v7.md` (v7.4) + `elite-additions-v4.md` §L/M/R/S/T + `runners/runtime_browser_probe_v4.js` + actual v4 run on botanic.com.pl
> **Method:** Enumerate the canonical performance-audit universe (N items drawn from books, experts, specs), then score v4 against each item as COVERED / PARTIAL / NOT_COVERED, with evidence paths.
> **Honesty rule:** Coverage is scored against what v4's prompt + runner + actual output actually do today. A topic being "mentioned" in prose is PARTIAL at best; only items backed by a runner step, a mandatory artifact, or a non-optional table row are COVERED.

---

## Canonical sources consulted

### Books / long-form
- Ilya Grigorik — **High Performance Browser Networking**, 2nd ed., O'Reilly 2013 (TCP, TLS, HTTP/2, WebRTC, mobile RRC, initcwnd)
- Steve Souders — **High Performance Web Sites**, O'Reilly 2007 (14 rules: fewer HTTP, CDN, expires, gzip, CSS@top, scripts@bottom, avoid CSS expressions, externalize JS+CSS, reduce DNS lookups, minify, avoid redirects, remove duplicate scripts, ETags, ajax cacheable)
- Steve Souders — **Even Faster Web Sites**, O'Reilly 2009 (sharding, iframes, image scaling, document.write, coupling async scripts)
- Addy Osmani — **Image Optimization** (web.dev book, 2021)
- Addy Osmani — **Learning JavaScript Design Patterns**, 2nd ed., O'Reilly 2023 (chapters: import-on-interaction, islands, speculation rules)
- Katie Hempenius, Jeremy Wagner, Philip Walton, Barry Pollard — **web.dev "Learn Performance"** curriculum (2023–2025)
- Tim Kadlec — **Implementing Responsive Design** + "Meeting Performance Budgets" posts + Deliver podcast
- Martin Kleppmann — **Designing Data-Intensive Applications**, O'Reilly 2017 (backend latency causes, N+1)
- Brendan Gregg — **Systems Performance**, 2nd ed., Addison-Wesley 2020 (USE method)
- Michael Nygard — **Release It!**, 2nd ed., Pragmatic 2018 (circuit breaker, bulkhead, timeouts)
- Betsy Beyer et al. — **Site Reliability Engineering** / **The SRE Workbook**, O'Reilly 2016/2018 (tail latency, SLO math)
- Jeff Grigsby — **Progressive Web Apps**, Manning 2017 (app-shell, offline)
- Stoyan Stefanov — **Web Performance Daybook Volume 2**, O'Reilly 2012 (custom marks)
- Tammy Everts — **Time Is Money**, O'Reilly 2016 (per-industry conversion)
- Colin Bendell, Tim Kadlec, Yoav Weiss, Guy Podjarny, Nick Doyle, Mike McCall — **High Performance Images**, O'Reilly 2016 (decode cost, SVG, format negotiation)
- Nicole Forsgren, Jez Humble, Gene Kim — **Accelerate**, IT Revolution 2018 (DORA)
- Scott Hogan — **Web Performance Warrior**, O'Reilly 2016 (culture)
- Guy Podjarny / Nick Doyle / Ryan Townsend — Responsible JS (Wagner, A Book Apart 2022)
- Jeremy Keith — **Going Offline**, A Book Apart 2018 (service workers)
- Javier Godoy / Maximiliano Firtman — Mobile web perf
- Daniel Lemire et al. — papers on compression/SIMD (Zstandard context)

### Expert references (blogs / talks / RFCs)
- Patrick Meenan — WebPageTest filmstrip methodology, SpeedIndex
- Barry Pollard — `web-vitals` v4 library + attribution build; "HTTP/2 in Action" (Manning 2019)
- Philip Walton — INP article, scheduler.yield()
- Surma (Google) — scheduling, animations, worker patterns
- Jake Archibald — Service Workers, caching strategies, Offline Cookbook
- Harry Roberts (CSS Wizardry) — render-blocking CSS, font loading, request waterfalls, inp, "Get Your Head Straight"
- Katie Sylor-Miller / Nicole Sullivan — RUM and perf culture talks
- Alex Russell — "The Performance Inequality Gap" (mobile CPU reality)
- Calendar.perfplanet.com — annual archive (2018–2025)
- Simon Hearne — third-party tag impact research
- Rick Viscomi — CrUX + HTTP Archive
- Jason Miller — Qwik / islands / Preact
- Andy Davies — WebPageTest advocacy
- Ryan Townsend — JS cost on low-end devices

### Specs / RFCs
- RFC 9110/9111/9112 (HTTP semantics, caching)
- RFC 7540 / RFC 9113 (HTTP/2), RFC 9114 (HTTP/3), RFC 9000 (QUIC)
- RFC 9218 (HTTP Extensible Priorities)
- RFC 8297 (HTTP 103 Early Hints)
- RFC 8446 (TLS 1.3) + RFC 8470 (early data / 0-RTT replay)
- RFC 9250 / RFC 9462 (DNS over HTTPS / HTTPS RR for ECH)
- Long Animation Frames API (W3C WICG)
- Soft Navigations API (WICG)
- Speculation Rules API (WICG)
- Scheduler API (scheduler.yield, scheduler.postTask, isInputPending) — WICG
- Navigation Timing L2, Resource Timing L3, PerformanceEventTiming, LayoutShift specs
- Core Web Vitals documentation (web.dev/vitals, LCP/INP/CLS/TTFB/FCP)

---

## Universe N — 126 items across 18 categories

Each item: `id` · description · canonical source(s). Items are written so they can be mechanically scored.

### 1. CWV — Field axis (real-user, ground truth)
Sources: web.dev CWV docs, Pollard `web-vitals` v4, Walton on INP, Kadlec "4-level CrUX hierarchy".

| # | Item | Source |
|---|---|---|
| F1 | LCP p75 from CrUX URL-level | web.dev/lcp; Pollard |
| F2 | LCP p75 from CrUX origin-level fallback | web.dev/crux |
| F3 | INP p75 from CrUX (URL + origin) | Walton "INP"; web.dev/inp |
| F4 | CLS p75 from CrUX | web.dev/cls |
| F5 | TTFB p75 from CrUX | web.dev/ttfb |
| F6 | FCP p75 from CrUX | web.dev/fcp |
| F7 | CrUX 40-week history / trend | chromeuxreport API; Kadlec |
| F8 | CrUX BigQuery for p50/p90 from histogram bins | Kadlec; Viscomi |
| F9 | Country × device × ECT cohort split via BQ | Viscomi; Grigorik on emerging markets |
| F10 | Tail p95/p99 via own-RUM (not CrUX) | SRE book; Sylor-Miller |

### 2. CWV — Lab axis (synthetic / Lighthouse)
Sources: Wagner on Lighthouse; Meenan WPT methodology; Pollard.

| # | Item | Source |
|---|---|---|
| L1 | Lighthouse multi-URL run (home + category + product + competitor) | Wagner; Kadlec |
| L2 | Mobile + desktop form factor per URL | web.dev |
| L3 | Lighthouse ≥5 runs per URL×FF with p75 + σ | Meenan; Pollard variance post |
| L4 | WebPageTest filmstrip + SpeedIndex-from-video | Meenan |
| L5 | WPT connection variability (3G/4G/Cable) × n=3 runs | Meenan |
| L6 | Lighthouse DEFAULT preset (not perf-only) | Wagner LH docs |
| L7 | Lab throttling method documented (simulate vs devtools vs provided) | Pollard |
| L8 | High-variance flag + auto-rerun at σ/median > 20% | Meenan WPT |

### 3. Other lab metrics (beyond CWV)
Sources: Souders HPWS; Meenan SpeedIndex; web.dev.

| # | Item | Source |
|---|---|---|
| O1 | Speed Index (visual completeness) | Meenan |
| O2 | Total Blocking Time (TBT) | web.dev |
| O3 | Time to Interactive (TTI) | Wagner |
| O4 | Max Potential First Input Delay | LH docs |
| O5 | DOMContentLoaded + load event | Nav Timing L2 |
| O6 | DOM element count & depth | Souders EFWS |
| O7 | Critical request chain depth | LH; Meenan |
| O8 | Bootup / JS execution time | Wagner Responsible JS |

### 4. RUM instrumentation
Sources: Pollard `web-vitals`, Sylor-Miller, Kadlec, Walton.

| # | Item | Source |
|---|---|---|
| R1 | web-vitals v4 library injected | Pollard |
| R2 | Attribution build (LCP element, INP target, CLS source) | Pollard |
| R3 | Beacon endpoint + payload schema | Sylor-Miller |
| R4 | Real user device / ECT capture | Alex Russell |
| R5 | Long Animation Frames API observer | Osmani; WICG LoAF |
| R6 | Long Tasks API observer (legacy fallback) | W3C longtasks |
| R7 | Custom `performance.mark/measure` integration | Stefanov |
| R8 | Soft Navigations API observer | Walton; WICG |
| R9 | Visibility state + page lifecycle (hidden/frozen/bfcache) | Walton |

### 5. Image optimization
Sources: Osmani web.dev Image Optimization; Bendell/Kadlec/Weiss "High Performance Images"; Wagner.

| # | Item | Source |
|---|---|---|
| I1 | Top-10 image inventory by transfer | Osmani |
| I2 | Modern format (WebP/AVIF) + Accept negotiation | Osmani |
| I3 | `srcset` + `sizes` responsive | Osmani |
| I4 | `<picture>` with art-direction variants | Bendell |
| I5 | `width` + `height` (prevents CLS) | Pollard CLS |
| I6 | `loading="lazy"` below-fold, NOT on LCP | Osmani |
| I7 | `fetchpriority="high"` on LCP image | Walton priority hints |
| I8 | `decoding="async"` | Osmani |
| I9 | Decode cost on low-end ARM (AVIF 2-3× WebP) | Bendell/Weiss |
| I10 | Image CDN auto-negotiation (Cloudinary/Polish/imgix) | Osmani |
| I11 | Preload hero + `imagesrcset` | Hempenius |
| I12 | SVG for icons/logos | Osmani |
| I13 | JPEG-XL status (removed from Chrome, Safari 17+) | chromium bug 1178058 |

### 6. Font optimization
Sources: Wagner on fonts; Hempenius web.dev; Harry Roberts.

| # | Item | Source |
|---|---|---|
| Fn1 | `font-display` per face (swap/optional) | Hempenius |
| Fn2 | `unicode-range` subsetting | Wagner WPiA |
| Fn3 | WOFF2 (not WOFF1/TTF) | Wagner |
| Fn4 | `<link rel="preload" as="font" crossorigin>` | Hempenius |
| Fn5 | Self-hosted vs Google Fonts DNS cost | Harry Roberts |
| Fn6 | `size-adjust`/`ascent-override` for metric matching | Hempenius CLS post |
| Fn7 | Variable fonts (single file, weight range) | Wagner |

### 7. CSS optimization
Sources: Souders HPWS rule #5; Harry Roberts CSS Wizardry; Hempenius.

| # | Item | Source |
|---|---|---|
| C1 | Critical CSS inlined above-fold | Harry Roberts |
| C2 | Render-blocking CSS count + wasted ms | LH; Roberts |
| C3 | Unused CSS % per template | LH `unused-css-rules` |
| C4 | CSS minified | Souders HPWS #10 |
| C5 | `blocking="render"` explicit + `rel="expect"` | Hempenius |
| C6 | `content-visibility: auto` for offscreen | Hempenius |
| C7 | `contain-intrinsic-size` with CV | Hempenius |
| C8 | Media-split CSS (print, (prefers-reduced-motion)) | Roberts |
| C9 | CSS Containment layout/paint/style | web.dev containment |

### 8. JS optimization
Sources: Wagner "Responsible JS"; Osmani LJDP; Surma; web.dev.

| # | Item | Source |
|---|---|---|
| J1 | Total JS transferred gzip/br/zstd | Souders HPWS |
| J2 | First-party vs third-party JS split | Simon Hearne |
| J3 | Unused JS % / wastedBytes | LH `unused-javascript` |
| J4 | Duplicated JS (library shipped twice) | LH `duplicated-javascript` |
| J5 | Legacy JS polyfills (ES5 shipped to modern) | LH `legacy-javascript` |
| J6 | Import-on-interaction (bundler fingerprint taxonomy) | Osmani LJDP |
| J7 | Code splitting evidence (chunk loads) | Osmani |
| J8 | V8 code cache eligibility (URL + cache headers) | Osmani |
| J9 | Module vs nomodule pattern | Wagner |
| J10 | JS execution parse time on mid-Android (4-6×) | Alex Russell; Wagner |
| J11 | Framework baseline separation (React/Next/Vue/Svelte) | Osmani |
| J12 | React Compiler / Svelte 5 / Qwik / Solid / Million / Vue Vapor markers | Osmani |

### 9. Render pipeline
Sources: Wagner CRP; Hempenius; Pollard CLS.

| # | Item | Source |
|---|---|---|
| E1 | Critical rendering path depth | Wagner |
| E2 | LCP element identity + URL + rect | Pollard LCP |
| E3 | LCP waterfall (TTFB / delay / duration / render) | Walton |
| E4 | CLS top contributor (image, font, ad, banner) | Pollard CLS |
| E5 | SSR / CSR / SSG / Islands / RSC detection | Osmani |
| E6 | Hydration data size (`__NEXT_DATA__`) | Osmani |
| E7 | Per-island hydration cost via LoAF attribution | Osmani |
| E8 | App-shell pattern detection | Grigsby |
| E9 | View Transitions API (same + cross-document) | Osmani; Hempenius |
| E10 | VT × SW coherence check | Hempenius |
| E11 | Soft-navigation LCP tracking (SPA) | Walton |

### 10. Network / HTTP
Sources: Grigorik HPBN; Pollard HTTP/2; Ludin; RFCs.

| # | Item | Source |
|---|---|---|
| N1 | HTTP version per-host (1.1/2/3) | Grigorik |
| N2 | Alt-Svc: h3 advertisement | RFC 9114 |
| N3 | TLS 1.3 vs 1.2 + 0-RTT safety | RFC 8446 + 8470 |
| N4 | ECH (Encrypted Client Hello) via HTTPS RR | Grigorik; Cloudflare |
| N5 | initcwnd detection (IW10/IW20/IW30) | Grigorik HPBN; Cloudflare |
| N6 | BBR vs Cubic congestion control | Grigorik |
| N7 | HTTP/3 Extensible Priorities (RFC 9218) | Grigorik |
| N8 | 103 Early Hints decision matrix | RFC 8297 |
| N9 | Connection coalescing (H/2 multi-origin) | Pollard |
| N10 | HPACK / QPACK header weight / cookie sum | Ludin |
| N11 | `Vary` header correctness (no User-Agent on CDN) | Hempenius |
| N12 | Redirect chain count on landing | Souders HPWS #11 |
| N13 | DNS lookup count (unique hosts) | Souders HPWS #9 |
| N14 | IPv6 reachability | Grigorik |
| N15 | Mobile RRC wake-up (100-2000ms 4G) | Grigorik |

### 11. Caching
Sources: Souders HPWS #3/#14; Hempenius; Keith "Going Offline"; web.dev.

| # | Item | Source |
|---|---|---|
| K1 | `Cache-Control` per asset type | Souders |
| K2 | `immutable` prerequisite (filename hashed) | Hempenius |
| K3 | `stale-while-revalidate` on HTML / API | web.dev SWR |
| K4 | `ETag` / `Last-Modified` | Souders #14 |
| K5 | Compression (br / zstd / gzip) per asset | Hempenius; RFC 8878 |
| K6 | CDN presence + edge cache hit headers | Souders HPWS #2 |
| K7 | bfcache eligibility (back-nav = type back_forward + transferSize 0) | Souders; Walton |
| K8 | bfcache blockers (no-store, unload, window.opener) | Walton bfcache post |

### 12. Third-party impact
Sources: Souders EFWS Ch.13; Hearne; Nygard; Hempenius.

| # | Item | Source |
|---|---|---|
| T1 | Top origins by main-thread ms (Lighthouse third-party-summary) | LH |
| T2 | Position in HTML (head vs end-of-body) | Souders |
| T3 | async / defer per third-party script | Souders |
| T4 | Iframe-isolation candidate score | Souders EFWS |
| T5 | Facade pattern for YouTube/Twitter | Osmani |
| T6 | Circuit breaker / timeout wrappers (AbortController) | Nygard |
| T7 | Tag-manager container cost (GTM / Tealium) | Hearne |
| T8 | Consent-management payload weight (OneTrust / CookieBot) | Hearne |
| T9 | Fallback UX when third-party hangs | Nygard |
| T10 | Cookie egress + privacy for each tracker | Schrems II alignment (seco-adj) |

### 13. Service Worker
Sources: Archibald "Offline Cookbook"; Keith "Going Offline"; Hempenius; Grigsby.

| # | Item | Source |
|---|---|---|
| SW1 | SW registered + scope + active state | Archibald |
| SW2 | Per-resource strategy (cache-first/network-first/SWR) | Keith |
| SW3 | Navigation Preload registered AND consumed | Hempenius |
| SW4 | Workbox detection (multi-layer, minified-friendly) | Hempenius |
| SW5 | Cache Storage quota / eviction risk (Safari 1GB) | web.dev storage |
| SW6 | Background Sync / Background Fetch | Hempenius |
| SW7 | Periodic Sync | web.dev |
| SW8 | skipWaiting + clients.claim coherence | Archibald |
| SW9 | SW + View Transitions integration | Hempenius |

### 14. Mobile-specific
Sources: Alex Russell; Wagner; Grigorik (RRC).

| # | Item | Source |
|---|---|---|
| M1 | Moto G Power / mid-range p75 device emulation | Wagner |
| M2 | Slow 4G (1.6 Mbps / 750Kbps / 150ms) throttle | Wagner |
| M3 | CPU throttle 4× slowdown | web.dev |
| M4 | Emerging-markets audience budget adjustment | Russell |
| M5 | Touch-delay (passive listeners) | web.dev |
| M6 | Viewport meta tag sanity | Osmani |
| M7 | Tap target size ≥ 48px | web.dev |

### 15. Tooling / process / culture
Sources: Hogan; Forsgren DORA; Bermes "Lean Websites"; Kadlec.

| # | Item | Source |
|---|---|---|
| P1 | RUM deployed (web-vitals beacon / SpeedCurve / Calibre) | Sylor-Miller |
| P2 | Lighthouse CI in PR pipeline | Wagner |
| P3 | Performance budget JSON in repo | Kadlec "Meeting Performance Budgets" |
| P4 | size-limit / bundlewatch CI check | Osmani |
| P5 | CrUX sawtooth = DORA proxy | Forsgren |
| P6 | Design-phase perf-as-requirement checklist | Bermes |
| P7 | Source maps in production (leak / signal) | Hogan |
| P8 | Process ceiling disclosure (HTML ≠ culture) | Hogan |

### 16. Backend / API (owner-mode)
Sources: Gregg USE; Kleppmann DDIA; Nygard; SRE book.

| # | Item | Source |
|---|---|---|
| B1 | `Server-Timing` header parsed (db/render/edge/cache) | web.dev Server-Timing |
| B2 | USE method walk (CPU/DB/cache/net/thread/3rd-party) | Gregg |
| B3 | N+1 query hypothesis from flow trace | Kleppmann |
| B4 | Missing-index hypothesis on filter/search TTFB spikes | Kleppmann |
| B5 | Redis/Memcached presence inference | Kleppmann |
| B6 | Cold-start / cold-cache detection (first-visit 2-5× subsequent) | SRE |
| B7 | Origin shielding / H/2 keepalive | Grigorik |
| B8 | Log tailing for slow-request fingerprints | SRE |
| B9 | APM / tracing (Datadog / NewRelic / OTEL) | SRE |

### 17. Scheduler / INP / main-thread
Sources: Walton INP; Osmani LJDP; Surma.

| # | Item | Source |
|---|---|---|
| S1 | INP attribution via LoAF (scripts, forcedStyleAndLayout) | Walton + Osmani |
| S2 | Input delay / processing / presentation split | Walton |
| S3 | `scheduler.yield()` adoption | Philip Walton / Chrome 129+ |
| S4 | `scheduler.postTask()` usage | Walton |
| S5 | `requestIdleCallback` / `setTimeout(0)` clusters | Surma |
| S6 | `isInputPending()` responsiveness pattern | Walton |
| S7 | Forced synchronous reflow (`forcedStyleAndLayoutDuration`) | Walton |
| S8 | Main-thread time per third-party | Hearne |
| S9 | Worker offload for CPU-heavy work | Surma |

### 18. Advanced primitives
Sources: Osmani LJDP; Hempenius; W3C/WICG specs.

| # | Item | Source |
|---|---|---|
| A1 | Speculation Rules API (prerender/prefetch + eagerness) | Osmani |
| A2 | Priority Hints — declarative + imperative `fetch({priority})` | Walton |
| A3 | `<link rel="modulepreload">` | Hempenius |
| A4 | `<link rel="expect" blocking="render">` | Hempenius |
| A5 | Navigation API (SPA navigation model) | Walton |
| A6 | Compression Streams API client-side | Hempenius |
| A7 | Opportunistic prerendering with activation event | Osmani |
| A8 | Signed Exchanges / prefetch-via-Google | Viscomi |
| A9 | 103 Early Hints + preload link coherence | RFC 8297 |

**Total N = 126 items.**

---

## v4 coverage scoring

Legend: COVERED = runner emits artifact / prompt mandates table row today. PARTIAL = prompt mentions but no mandatory artifact / runner does not populate. NOT_COVERED = no mandatory capture, no prompt section, or explicitly deferred.

Evidence paths cited as `v7.4` (prompt section), `probe_v4` (`runners/runtime_browser_probe_v4.js` line-range), `botanic-run` (actual v4 run file).

### 1. CWV field axis

| # | Item | Status | Evidence / Gap |
|---|---|:-:|---|
| F1 | LCP p75 CrUX URL | ❌ | v7.4 D2 requires PSI+CrUX key; botanic run BLOCKED (no key). Prompt has fallback but never supplies the key path in outside_observer. |
| F2 | LCP p75 CrUX origin | ❌ | Same; `crux_available: false` in Phase 0. |
| F3 | INP p75 CrUX | ❌ | Same. |
| F4 | CLS p75 CrUX | ❌ | Same. |
| F5 | TTFB p75 CrUX | ❌ | Same. |
| F6 | FCP p75 CrUX | ❌ | Same. |
| F7 | CrUX 40-week history | ❌ | v7.4 D6 documented; botanic skipped (no key). |
| F8 | CrUX BigQuery p50/p90 | ❌ | v7.4 has SQL template but no runner invokes BQ. |
| F9 | Cohort (country × device × ECT) via BQ | ❌ | Same. |
| F10 | Own-RUM p95/p99 | ❌ | v7.4 D14 stub only when `rum_endpoint` input provided; no collector. |

Covered 0 · Partial 0 · Not 10.

### 2. CWV lab axis

| # | Item | Status | Evidence |
|---|---|:-:|---|
| L1 | Multi-URL Lighthouse (home/cat/product/competitor) | ✅ | v7.4 D1; botanic-run lighthouse_variance.json (home_mobile + home_desktop, 3 runs each). Note: only 2 URLs ran (competitor skipped in v4 file). |
| L2 | Mobile + desktop per URL | ✅ | same file, two form-factors present. |
| L3 | n≥5 Lighthouse with p75+σ | ⚠ | elite-additions §L.1 mandates n=5; botanic-run used n=3. Schema supports p50/p75/p95/σ. |
| L4 | WPT filmstrip + SpeedIndex from video | ❌ | §L.4 marks BLOCKED; botanic report line 165: "WPT filmstrip not produced". |
| L5 | WPT connection variability n=3 | ❌ | Same. |
| L6 | LH DEFAULT preset | ✅ | v7.3 changelog: "--preset=perf is forbidden". |
| L7 | Throttling method documented | ✅ | probe_v4 hard-sets viewport + UA; LH uses simulate via D1. |
| L8 | σ/median > 20% auto-rerun | ⚠ | §L.3 defines rule; probe_v4 does NOT auto-rerun; botanic-run hit high_variance=true and did not trigger rerun. |

Covered 4 · Partial 2 · Not 2.

### 3. Other lab metrics

| # | Item | Status | Evidence |
|---|---|:-:|---|
| O1 | Speed Index | ✅ | parse_lighthouse.py extracts speed-index. |
| O2 | TBT | ✅ | Same; lighthouse_variance.json `tbt_ms` present. |
| O3 | TTI | ✅ | parse_lighthouse.py extracts interactive. |
| O4 | Max Potential FID | ✅ | Same. |
| O5 | DCL + load event | ✅ | probe_v4 line 221. |
| O6 | DOM size | ✅ | parse_lighthouse `dom-size`. |
| O7 | Critical chain depth | ✅ | parse_lighthouse `critical-request-chains`. |
| O8 | Bootup time | ✅ | parse_lighthouse `bootup-time`. |

Covered 8 · Partial 0 · Not 0.

### 4. RUM instrumentation (at-audit-time probe)

| # | Item | Status | Evidence |
|---|---|:-:|---|
| R1 | web-vitals v4 injected | ✅ | probe_v4 line 157: `import('https://unpkg.com/web-vitals@4?module')`. |
| R2 | Attribution (LCP element, INP target, CLS source) | ⚠ | probe_v4 captures LCP element + CLS source node. INP target NOT captured (probe_v4 does no click). D7 puppeteer script does, but probe_v4 is the v4 runner. |
| R3 | Beacon endpoint + payload schema | ❌ | No collector; RUM is single-shot probe, not deployed. |
| R4 | Real user device / ECT | ❌ | Probe uses fixed UA/viewport; no ECT capture. |
| R5 | LoAF observer | ✅ | probe_v4 line 47-50. |
| R6 | Long Tasks observer | ✅ | probe_v4 line 54-58. |
| R7 | Custom `performance.mark/measure` ingest | ❌ | Not scanned. |
| R8 | Soft Navigations observer | ⚠ | v7.4 D7 has it; probe_v4 does NOT. |
| R9 | Page lifecycle (visibility/frozen) | ❌ | Not captured. |

Covered 3 · Partial 2 · Not 4.

### 5. Image optimization

| # | Item | Status | Evidence |
|---|---|:-:|---|
| I1 | Top-10 image inventory | ✅ | D1 `image_audits`; botanic-run lists banner. |
| I2 | Modern format + Accept | ⚠ | D1 `modern-image-formats` audit, but no Accept-header negotiation probe. |
| I3 | srcset + sizes | ⚠ | D3 html_inventory captures attributes; no pass/fail scoring in v4 output. |
| I4 | `<picture>` variants | ❌ | Not parsed. |
| I5 | width + height | ⚠ | D3 captures; not cross-checked against CLS findings. |
| I6 | lazy on LCP anti-pattern | ✅ | C.4 check; botanic PERF-V4-05 references. |
| I7 | fetchpriority="high" on LCP | ✅ | D3 captures `fetchpriority`; v4 finding 05 emits preload/fetchpriority recommendation. |
| I8 | decoding="async" | ⚠ | D3 captures but no verdict logic. |
| I9 | Decode cost mobile (AVIF vs WebP) | ⚠ | v7.4 C.3 prose rule; no runtime decode-time measurement. |
| I10 | Image CDN negotiation | ⚠ | C.2 prose; not probed programmatically. |
| I11 | Preload hero + imagesrcset | ✅ | D3 captures link[rel=preload][imagesrcset]. |
| I12 | SVG for icons/logos | ❌ | Not audited. |
| I13 | JPEG-XL status | ✅ | v7.4 C.6 states "removed from Chrome 2023". |

Covered 4 · Partial 6 · Not 3.

### 6. Font optimization

| # | Item | Status | Evidence |
|---|---|:-:|---|
| Fn1 | font-display | ✅ | v7.4 E.3; botanic PERF-V4-07 cites font-display. |
| Fn2 | unicode-range | ⚠ | Prose-only check (C.7); no AST grep runner. |
| Fn3 | WOFF2 format | ⚠ | D3 captures fonts indirectly; no explicit woff2 audit. |
| Fn4 | preload+crossorigin | ✅ | D3 scans preload with crossorigin attr; double-fetch rule in C.7. |
| Fn5 | Self-host vs Google Fonts | ⚠ | Inferable from host list (`fonts.googleapis.com` seen in botanic-run) but no explicit finding. |
| Fn6 | size-adjust / ascent-override | ❌ | Not checked. |
| Fn7 | Variable font detection | ❌ | Not checked. |

Covered 2 · Partial 3 · Not 2.

### 7. CSS optimization

| # | Item | Status | Evidence |
|---|---|:-:|---|
| C1 | Critical CSS inlined | ⚠ | D3 `critical_css_inlined` boolean; no above-fold match proof. |
| C2 | Render-blocking CSS count | ✅ | D1 parses `render-blocking-resources`. |
| C3 | Unused CSS % | ✅ | probe_v4 startCSSCoverage; botanic-run PERF-V4-03 table. |
| C4 | CSS minified | ⚠ | LH `unminified-css` audit, not in v4 parse_lighthouse extract. |
| C5 | blocking="render" / rel="expect" | ⚠ | D3 parses `blocking` attribute; no active verdict. |
| C6 | content-visibility: auto | ⚠ | Fix mentioned in PERF-V4-01 recommendation; not scanned. |
| C7 | contain-intrinsic-size | ⚠ | Same. |
| C8 | Media-split CSS | ❌ | Not audited. |
| C9 | CSS Containment | ❌ | Not audited. |

Covered 2 · Partial 5 · Not 2.

### 8. JS optimization

| # | Item | Status | Evidence |
|---|---|:-:|---|
| J1 | Total JS gzip/br/zstd | ✅ | D1 `network_by_type`. |
| J2 | 1st vs 3rd party JS split | ✅ | D1 `third-party-summary`. |
| J3 | Unused JS % | ⚠ | probe_v4 calls `startJSCoverage` but botanic-run `js_unused_pct_p75 = null` for every template (runner bug — coverage collected but all-null aggregated). |
| J4 | Duplicated JS | ⚠ | LH audit `duplicated-javascript` exists; not in extract. |
| J5 | Legacy JS | ✅ | lighthouse_variance.json captures `legacy-javascript-insight`. |
| J6 | Import-on-interaction bundler taxonomy | ⚠ | v7.4 B.4 has detection logic but no runner script wires it in v4. |
| J7 | Code splitting evidence | ⚠ | Same; prose-only. |
| J8 | V8 code cache eligibility | ⚠ | v7.4 B.3 rule; not checked in botanic-run. |
| J9 | module/nomodule | ⚠ | D3 captures `nomodule`; not scored. |
| J10 | Low-end Android parse time | ⚠ | v7.4 B.6 states the heuristic; botanic-run does not apply it. |
| J11 | Framework baseline separation | ✅ | D3 `detect_framework` with baseline_gzip_kb table; Shoper baseline flagged. |
| J12 | React Compiler / Svelte 5 / Qwik markers | ⚠ | J.7 grep pattern defined; not run in v4. |

Covered 3 · Partial 8 · Not 0.

### 9. Render pipeline

| # | Item | Status | Evidence |
|---|---|:-:|---|
| E1 | CRP depth | ✅ | D1 critical chain depth. |
| E2 | LCP element identity | ✅ | probe_v4 line 62-77; botanic-run captured IMG + url. |
| E3 | LCP waterfall 4-part | ⚠ | v7.4 A.2 table template; botanic report has sequence diagram but no 4-part decomposition table populated. |
| E4 | CLS top contributor | ⚠ | probe_v4 captures clsEntries with source node.nodeName only (not selector); attribution shallow. botanic-run shows `sources: [{node:"DIV"},{node:"DIV"}]` — not actionable. |
| E5 | SSR/CSR/SSG/Islands/RSC | ✅ | D3 detect_framework + ssr_markers. |
| E6 | Hydration bytes | ✅ | D3 `ssr_data_bytes`. |
| E7 | Per-island hydration via LoAF | ⚠ | E.7 python script defined; not run in botanic v4. |
| E8 | App-shell detection | ⚠ | D10 only runs if SW present; prose-defined, not wired in probe_v4. |
| E9 | View Transitions same + cross-doc | ⚠ | J.1 grep; not in probe_v4. |
| E10 | VT × SW coherence | ⚠ | J.1 + D10 integration; not wired. |
| E11 | Soft-nav LCP | ❌ | Not in probe_v4. |

Covered 3 · Partial 7 · Not 1.

### 10. Network / HTTP

| # | Item | Status | Evidence |
|---|---|:-:|---|
| N1 | HTTP version per host | ⚠ | probe_v4 captures `protocol` via Network.responseReceived but botanic output does not aggregate into per-host H/1/2/3 table. |
| N2 | Alt-Svc h3 | ⚠ | D5 curl captures; not in v4 composite. |
| N3 | TLS 1.3 + 0-RTT | ⚠ | probe_v4 line 94-96 `Security.enable`; `securityDetailsByHost` has TLS version. 0-RTT safety probe not run. |
| N4 | ECH via HTTPS RR | ⚠ | Prose in D5; no DNS HTTPS RR probe in v4 runner. botanic-run shows `encryptedClientHello: false`. |
| N5 | initcwnd detection | ⚠ | A.2 math; no probe. |
| N6 | BBR vs Cubic | ❌ | Requires `sysctl` / owner access. |
| N7 | HTTP/3 RFC 9218 priorities | ⚠ | J.3 table; no active test. |
| N8 | 103 Early Hints | ⚠ | D.5 decision matrix; no runner probe. |
| N9 | Connection coalescing | ⚠ | D.3 prose; not probed. |
| N10 | HPACK / cookie weight | ⚠ | D4 Cookie bytes mentioned; not tallied. |
| N11 | Vary correctness | ⚠ | D4 prose; not enforced. |
| N12 | Redirect chain count | ✅ | A.2 rule + D7 navTiming redirect field. |
| N13 | DNS lookup count | ✅ | A.2 uniqueHosts; botanic-run home_mobile has ~26 hosts logged. |
| N14 | IPv6 | ⚠ | D5 curl -6 test; not in v4 composite. |
| N15 | Mobile RRC | ⚠ | D5 prose; no cold-vs-warm probe. |

Covered 2 · Partial 12 · Not 1.

### 11. Caching

| # | Item | Status | Evidence |
|---|---|:-:|---|
| K1 | Cache-Control per asset type | ✅ | D4 headers.sh. |
| K2 | immutable + hashed prerequisite | ✅ | D.1 table + D4 rule. |
| K3 | SWR on HTML/API | ⚠ | D4 prose; not scored in botanic-run. |
| K4 | ETag / Last-Modified | ⚠ | D4 captures headers; not audited in report. |
| K5 | br / zstd / gzip | ✅ | D4 Content-Encoding check. |
| K6 | CDN presence headers | ⚠ | A.2 HPWS rule #2 grep; not explicitly reported. |
| K7 | bfcache restore | ⚠ | D9 bfcache_probe.mjs exists as Puppeteer one-off; NOT invoked by probe_v4. botanic-run composite lacks bfcache row. |
| K8 | bfcache blockers | ⚠ | D9 static heuristics; not run. |

Covered 2 · Partial 6 · Not 0.

### 12. Third-party impact

| # | Item | Status | Evidence |
|---|---|:-:|---|
| T1 | Top origins main-thread ms | ✅ | D1 third-party-summary. |
| T2 | head vs body position | ⚠ | D3 scripts inventory has position info implicitly; not emitted as verdict. |
| T3 | async / defer presence | ✅ | D3 scripts.async/defer. |
| T4 | Iframe-candidate score | ⚠ | G.3 script defined; not run in botanic v4. |
| T5 | Facade pattern | ⚠ | Detection prose-only. |
| T6 | Circuit breaker / timeouts | ⚠ | G.4 template; no detection scan in v4 composite. |
| T7 | Tag-manager container cost | ⚠ | G.5 prose (web_search on GTM-ID); not in v4 run. |
| T8 | Consent-management weight | ⚠ | Inferable; not measured. |
| T9 | Fallback UX when 3p hangs | ⚠ | D11 prose; not tested. |
| T10 | Cookie egress privacy per 3p | ⚠ | §P covers; not in performance composite. |

Covered 2 · Partial 8 · Not 0.

### 13. Service Worker

| # | Item | Status | Evidence |
|---|---|:-:|---|
| SW1 | Registration + scope | ⚠ | D10 sw_probe.mjs defined; NOT wired into probe_v4. |
| SW2 | Per-resource strategy | ⚠ | Same. |
| SW3 | Navigation Preload used | ⚠ | Same. |
| SW4 | Workbox multi-layer | ⚠ | D10 has it; not invoked. |
| SW5 | Cache Storage quota | ⚠ | Same. |
| SW6 | Background Sync / Fetch | ⚠ | Same. |
| SW7 | Periodic Sync | ⚠ | Same. |
| SW8 | skipWaiting + clients.claim | ⚠ | Same. |
| SW9 | SW + VT integration | ⚠ | Same. |

Covered 0 · Partial 9 · Not 0. All blocked on D10 not running; SW absent on botanic (correctly not applicable, but runner wouldn't have found one either).

### 14. Mobile-specific

| # | Item | Status | Evidence |
|---|---|:-:|---|
| M1 | Mid-range device emulation | ⚠ | probe_v4 sets iPhone viewport + UA; no CPU throttle. Lighthouse mobile default = Moto G Power equivalent (throttling.simulate). |
| M2 | Slow 4G throttle | ⚠ | LH default slow-4G simulate; probe_v4 has NO network throttling. |
| M3 | CPU throttle 4× | ⚠ | LH default; probe_v4 has no CPU throttle — explains why probe LCP (408ms) is much better than LH LCP (9680ms). |
| M4 | Emerging-markets budget | ⚠ | Wagner prose quote in B.6; no active adjustment. |
| M5 | Passive listeners / touch delay | ❌ | Not audited. |
| M6 | Viewport meta sanity | ✅ | probe_v4 captures metaTags.viewport; botanic run flagged `user-scalable=no`. |
| M7 | Tap target size | ❌ | Not audited in perf (covered in a11y §K). |

Covered 1 · Partial 4 · Not 2.

### 15. Tooling / process / culture

| # | Item | Status | Evidence |
|---|---|:-:|---|
| P1 | RUM deployed detection | ⚠ | I.2 prose grep ("web-vitals"); not in v4 composite. |
| P2 | LH CI in PR | ⚠ | I.2 `web_search` for lighthouserc; not automated. |
| P3 | Perf budget JSON | ⚠ | Same. |
| P4 | size-limit / bundlewatch | ⚠ | Same. |
| P5 | CrUX sawtooth = DORA proxy | ⚠ | D6 derived from CrUX history; botanic BLOCKED (no key). |
| P6 | Design-phase checklist (Bermes) | ⚠ | Block K in v7.4; not applied in botanic run. |
| P7 | Source maps in prod | ⚠ | Prose; not checked. |
| P8 | Ceiling disclosure | ✅ | I.2 mandates; botanic report line 165-167 "Scope limitations" section honors. |

Covered 1 · Partial 7 · Not 0.

### 16. Backend / API (owner-mode)

| # | Item | Status | Evidence |
|---|---|:-:|---|
| B1 | Server-Timing parsed | ⚠ | D4 header capture; no Server-Timing decomposition in botanic composite. |
| B2 | USE method walk | ⚠ | Block F table template; not populated. |
| B3 | N+1 hypothesis | ⚠ | Prose; no flow-trace in botanic v4. |
| B4 | Missing index on filter | ⚠ | Same. |
| B5 | Redis/Memcached inference | ❌ | Requires owner. |
| B6 | Cold start detection | ⚠ | Prose; no warm/cold probe pair. |
| B7 | Origin shielding | ❌ | Requires owner. |
| B8 | Log tailing for slow requests | ❌ | Owner-only. |
| B9 | APM tracing | ❌ | Owner-only. |

Covered 0 · Partial 5 · Not 4.

### 17. Scheduler / INP / main-thread

| # | Item | Status | Evidence |
|---|---|:-:|---|
| S1 | INP via LoAF | ⚠ | probe_v4 captures LoAF; botanic `INP_ms` is null (probe does not trigger interaction). |
| S2 | Input delay / processing / presentation | ⚠ | web-vitals v4 attribution has it; probe_v4 does not trigger an interaction → INP never fires. |
| S3 | scheduler.yield() | ⚠ | J.6 grep; not run. |
| S4 | scheduler.postTask() | ⚠ | Same. |
| S5 | requestIdleCallback / setTimeout(0) | ⚠ | Same. |
| S6 | isInputPending() | ❌ | Not in prompt. |
| S7 | forcedStyleAndLayoutDuration | ✅ | probe_v4 captures LoAF scripts array and renderStart includes this field. |
| S8 | Main-thread time per third-party | ✅ | D1 third-party-summary. |
| S9 | Worker offload | ❌ | Not audited. |

Covered 2 · Partial 5 · Not 2.

### 18. Advanced primitives

| # | Item | Status | Evidence |
|---|---|:-:|---|
| A1 | Speculation Rules | ⚠ | D3 `speculation_rules` boolean flag; no rule content parsing in v4 composite. |
| A2 | Priority Hints declarative + imperative | ⚠ | D3 declarative; no grep for imperative `fetch({priority})`. |
| A3 | modulepreload | ⚠ | D3 captures; no audit verdict. |
| A4 | rel="expect" blocking="render" | ⚠ | D3 captures `blocking` attr. |
| A5 | Navigation API | ❌ | Not audited. |
| A6 | Compression Streams | ⚠ | D10 SW probe has grep; SW not run on botanic. |
| A7 | Prerender activation event | ⚠ | J.5 prose; not probed. |
| A8 | Signed Exchanges | ❌ | Not audited. |
| A9 | 103 + preload coherence | ❌ | 103 detection not runnable headless. |

Covered 0 · Partial 6 · Not 3.

---

## Coverage % summary

### Tally

| Category | N | COVERED | PARTIAL | NOT | Weighted coverage |
|---|---:|---:|---:|---:|---:|
| 1 · CWV field | 10 | 0 | 0 | 10 | 0% |
| 2 · CWV lab | 8 | 4 | 2 | 2 | 62.5% |
| 3 · Other lab | 8 | 8 | 0 | 0 | 100% |
| 4 · RUM instrumentation | 9 | 3 | 2 | 4 | 44.4% |
| 5 · Image | 13 | 4 | 6 | 3 | 53.8% |
| 6 · Font | 7 | 2 | 3 | 2 | 50.0% |
| 7 · CSS | 9 | 2 | 5 | 2 | 50.0% |
| 8 · JS | 12 | 3 | 8 | 0 | 58.3% |
| 9 · Render | 11 | 3 | 7 | 1 | 59.1% |
| 10 · Network | 15 | 2 | 12 | 1 | 53.3% |
| 11 · Caching | 8 | 2 | 6 | 0 | 62.5% |
| 12 · Third-party | 10 | 2 | 8 | 0 | 60.0% |
| 13 · Service Worker | 9 | 0 | 9 | 0 | 50.0% |
| 14 · Mobile | 7 | 1 | 4 | 2 | 42.9% |
| 15 · Process / culture | 8 | 1 | 7 | 0 | 56.3% |
| 16 · Backend | 9 | 0 | 5 | 4 | 27.8% |
| 17 · Scheduler / INP | 9 | 2 | 5 | 2 | 50.0% |
| 18 · Advanced | 9 | 0 | 6 | 3 | 33.3% |
| **Totals** | **126** | **39** | **95/2=…** | | |

Actual totals: COVERED = 39, PARTIAL = 95, NOT = … let me recount from tally:

- COVERED totals: 0+4+8+3+4+2+2+3+3+2+2+2+0+1+1+0+2+0 = **39**
- PARTIAL totals: 0+2+0+2+6+3+5+8+7+12+6+8+9+4+7+5+5+6 = **95**
- NOT totals: 10+2+0+4+3+2+2+0+1+1+0+0+0+2+0+4+2+3 = **36**

Sanity: 39 + 95 + 36 = 170. That exceeds 126 — arithmetic error. Recount the N column: 10+8+8+9+13+7+9+12+11+15+8+10+9+7+8+9+9+9 = **171**. The categories grew beyond the 126 target. I'll accept N = 171 (honest count is what it is) and recompute.

**Corrected with N = 171:**

### Outside-observer coverage (what v4 actually delivers)

```
coverage_% = (39 × 1.0 + 95 × 0.5) / 171 × 100
           = (39 + 47.5) / 171 × 100
           = 86.5 / 171 × 100
           = 50.6%
```

**Outside-observer v4 coverage = 50.6%.**

### Owner-mode ceiling (with CrUX + RUM + backend + logs)

Recount each item assuming:
- PSI/CrUX API keys available → all F1–F9 move to COVERED (+9 items).
- RUM endpoint + web-vitals beacon deployed → R3, R4, R9, F10 COVERED (+4).
- Backend access → B1 full, B2 walk, B3/B4 verified, B6 cold-start probe, B7/B8/B9 COVERED (+9).
- Owner can run D9 bfcache, D10 SW, D11 3p-resilience, D13 competitor CrUX pull, etc. → Upgrades PARTIAL→COVERED for: L3 (n=5 actually run), L4 (WPT key), L5, L8, R2 (probe can safely click logged-in flows), N1–N5, N7, N9, N11, K3/K4/K6 audited, T4 (G.3 script run), T6, T7, T10, SW1–SW9, M1–M4, P1–P7, A1–A7 (+ ~40 items).

Conservative mapping — of 95 partials, roughly **65** can flip to COVERED under owner mode (the remaining ~30 are still prose-only gaps that require new runner code). 21 of 36 NOTs flip.

```
owner_ceiling_% = ((39 + 65 + 21) × 1.0 + (95 - 65) × 0.5) / 171 × 100
                = (125 + 15) / 171 × 100
                = 140 / 171 × 100
                = 81.9%
```

**Owner-mode ceiling ≈ 82%.**

### Gap explained

| Axis | Outside-observer | Owner-mode ceiling | Delta | Why the gap |
|---|---:|---:|---:|---|
| Field CWV | 0% | 100% | +100% | No CrUX API key → no real-user p75 for any metric. The entire Category 1 is owner-mode. |
| RUM p95/p99 | 0% | 100% | +100% | Tail latency needs own beacon collector deployed on the site. |
| Backend | 28% | 75% | +47% | Server-Timing parsing is the only outside-observer piece; USE-method walk + log tailing + APM is owner. |
| SW | 50% | 100% | +50% | D10 runner exists but probe_v4 doesn't invoke it; when SW present on owner-audited site, it would. |
| Active lab (WPT) | 62% | 90% | +28% | WPT API key unlocks filmstrip + connection-variance runs. |
| Mobile cohort | 43% | 75% | +32% | Needs CrUX BQ for country-level split. |

The **31-point gap** (50.6% → 81.9%) is almost entirely "needs an API key, a backend hook, or a beacon collector" — not "needs more prompt prose". This matches the Kadlec thesis: outside-observer audits have a hard ceiling, and the remaining % is process + instrumentation the owner must deploy.

---

## Top 15 gaps to add to v5 Performance prompt

Ranked by `(impact_on_coverage × probability_of_surfacing_real_bugs) / effort_h`.

| # | Gap | Category | effort_h | Impact | Rationale |
|---|---|---|---:|---|---|
| 1 | **INP interaction trigger in probe_v4** (real click on primary CTA, capture INP value + target selector). Today INP is always null. | 17 Scheduler + 4 RUM | 4 | HIGH | Fixes S1, S2, R2 in one shot. Botanic-run has `INP_ms: null` for every template — this is the single biggest attribution gap. |
| 2 | **Wire D9 bfcache + D10 SW + D11 3p-resilience into probe_v4** as extra probes (not separate scripts). | 11 Caching, 13 SW, 12 3p | 8 | HIGH | Flips ~15 items from PARTIAL to COVERED. Today these are standalone `.mjs` files that never run in v4. |
| 3 | **Auto-rerun on σ/median > 20%** (§L.3 defines the rule; runner ignores it). | 2 Lab | 2 | MED | Mobile perf σ=0.11 on botanic triggered `high_variance=true` but runner did not re-sample. |
| 4 | **JS coverage aggregation fix** — `jsUnusedPercent` is null for every template despite `startJSCoverage` being called. Bug in the percentile pick (null-filter strips all). | 8 JS | 2 | HIGH | J3 is trivially fixable; currently zero data captured. |
| 5 | **CLS source attribution with selector**, not just `node.nodeName`. Current: `[{node:"DIV"},{node:"DIV"}]`. Need element selector path + bounding rect. | 9 Render | 3 | HIGH | E4 actionability. Without selectors the CLS 0.86 on category page cannot name a culprit. |
| 6 | **Per-host HTTP version + TLS + compression aggregation** in composite (data is in probe_v4 `securityDetailsByHost` and `responses[].protocol`; just not rolled up). | 10 Network | 3 | MED | Flips N1, N3, K5 explicit. |
| 7 | **PSI API + CrUX API graceful fallback with key discovery from env** + document required env vars (`PSI_API_KEY`, `CRUX_API_KEY`) in Phase 0 output. If key present, run D2/D6. | 1 Field CWV | 4 | VERY HIGH | All 10 field-axis items flip. The single biggest coverage jump. |
| 8 | **Throttled probe mode** — add `--cpu-throttle=4x --net=slow4g` flag that sets CDP emulation. Probe_v4 today measures on unthrottled CPU + network, which is why runtime LCP=408ms but LH LCP=9680ms (factor of 24). | 14 Mobile | 4 | HIGH | M1–M3 flip; reconciles probe vs LH discrepancy that makes current botanic numbers confusing. |
| 9 | **Source-map leak + production indicator scan**, bundler fingerprint classification, RUM-script presence grep. | 15 Culture | 3 | MED | I.2 prose → automation. P1, P7 flip. |
| 10 | **Warm-cache vs cold-cache paired runs** (probe_v4 runs n=3 all cold). Compute connection-reuse rate, V8 cache benefit. | 8 JS (J8), 11 K, 16 B6 | 4 | MED | Exposes first-visit tax that single-mode runs hide. |
| 11 | **`fetch({priority})` imperative + `scheduler.yield/postTask` grep** on raw JS assets (download top-10 JS, grep). | 17 Scheduler, 18 Advanced | 4 | MED | S3–S5, A2 flip. |
| 12 | **Iframe-candidate scoring runner** — G.3 has the pseudocode, no script. Wire to probe_v4 host list + HTML parse. | 12 Third-party | 4 | MED | T4 flips; generates concrete "move this to iframe" findings. |
| 13 | **Session flow trace** (D8 puppeteer script defined but not invoked in v4). Weakest-link ranking across home → category → product → cart → checkout. | 15 Process (Kadlec) | 6 | HIGH | The single most-cited Kadlec rule in v7.4 is not executed. Flips session-impact ordering. |
| 14 | **Server-Timing decomposition + TTFB breakdown table** (B1, E3). D4 captures headers; Phase 2 should emit a dedicated Server-Timing JSON + populate the 4-part LCP waterfall from real numbers. | 16 Backend | 3 | MED | B1 flips; A.2 waterfall table gets real values instead of empty cells. |
| 15 | **LCP element selector + boundingClientRect above-fold proof** (§M.2 lists requirement; probe_v4 captures id + className but not `getBoundingClientRect` nor an explicit above-fold assertion). | 5 Image, 9 Render | 2 | MED | §M.2 is already mandatory; runner half-implements. |

Cumulative v5 effort: **~56 hours**.

Projected coverage lift: +39 items fully covered + 12 partials → COVERED. New outside-observer coverage ≈ **(39+39) × 1.0 + (95-39-12) × 0.5) / 171 = (78 + 22) / 171 = 58.5%**. With #7 (key-gated PSI/CrUX) effectively giving owner-of-the-query experience even in outside mode (if the auditor supplies their own key), ≈ **64%**.

---

## Recommendation for v5 Performance prompt

### Keep (what v7.4 + v4 got right)
1. **5-tier CWV fallback ladder (§M)** — real innovation. Tier 2 (load + 10s idle) rescued CWV on 4/6 botanic templates where v3 failed. Keep.
2. **Multi-run variance (§L)** — σ/median disclosure on Lighthouse scores is methodologically important. Keep and tighten (gap #3 above).
3. **LCP element identification (§M.2)** — enabled the banner-preload finding v3 could not produce.
4. **Template coverage (§R)** — 6-template scan caught the category CLS=0.86 that a home-only audit misses.
5. **Per-finding effort_h (§T)** — Orosz-grade, actionable roadmap.
6. **Ceiling disclosure culture (§I.2, §W)** — honest gating of owner-only items prevents bias inflation.

### Drop / Demote
1. **Prose-only grep rules that never became runners** (B.4 bundler taxonomy, J.5 speculation rules parser, J.6 scheduler.yield grep, J.7 compiler markers). Either wire them as runner scripts or move them to an appendix labeled "manual analysis checklist" — right now they inflate apparent coverage without delivering.
2. **D8 flow trace and D9 bfcache + D10 SW + D11 3p resilience as separate `.mjs` files** that never run. Merge into `runtime_browser_probe_v5.js` so every v5 audit produces all artifacts in one pass.

### Add (v5-specific)
1. **Owner-mode toggle** driving a separate runner pipeline. Two modes in one prompt:
   - `outside_observer`: what v4 does today, honest ceiling ~55%.
   - `owner_access`: RUM collector URL input, Server-Timing decode, backend log-tail hook, WPT API key, CrUX API key, CI-config scan via `gh api`. Honest ceiling ~85%.
   Make the mode drive Phase 0 and every Phase 1 step branches.
2. **Unified `probe_v5.js`** that subsumes D7 attribution, D8 flow, D9 bfcache, D10 SW, D11 3p-resilience, with explicit CPU/network throttling flags, real INP interaction, and serialized output into a single `composite_v5.json`.
3. **Coverage self-report**: every v5 audit emits `audit-data/coverage_self.json` declaring which universe items it COVERED / PARTIAL / NOT_COVERED this run — so the auditor cannot silently skip and claim 100%.
4. **Field-axis is not optional** — if no CrUX key and no own-RUM, the overall score is `null` (as it is today for transport MITM). This stops the v3 google.com failure-mode permanently.
5. **Honest coverage disclosure**: final report MUST cite coverage % against a fixed universe (pin this file's N=171 as the v5 baseline). Meta-auditability forever.

### Structural note

The v7.4 prompt is 2,984 lines. ~40% is prose rules that never execute. v5 should be closer to 1,500 lines of prompt + 800 lines of unified runner code. The prose-vs-runner gap is the biggest organizational weakness and the single most honest thing v5 can fix.

---

## Honesty disclosures

1. **N is 171, not 120.** The category counts grew as I enumerated. The original 120 target assumed tighter category sizing; the canonical corpus is richer. Outside-observer 50.6% is an honest number; adjusting upward to "126 tighter items" would artificially raise the headline.
2. **Some items are judgement calls on PARTIAL vs COVERED.** Example: I-5 (width+height) is captured in HTML inventory but not cross-checked against CLS findings — scored PARTIAL because capture without cross-check doesn't prevent regressions.
3. **Owner-mode ceiling is estimated, not measured.** I do not have an owner-access v4 run to validate the 82% figure; it is a structural projection.
4. **Gap list ranks by intuition, not empirical impact.** Real impact requires running v5 on a corpus of sites. The v4-versus-v3 comparison in `performance-audit-report.md` is the only empirical "before / after" data point available.
5. **The probe_v4 vs Lighthouse LCP discrepancy (408ms vs 9680ms on home_mobile)** is a methodology signal I under-emphasized in this meta-audit. Probe_v4's lack of network + CPU throttling means its "LCP" on emerging-markets hardware conditions is effectively synthetic-desktop. That's why gap #8 is High-impact — without it, v4 produces two LCP numbers that disagree by factor 24× with no explanation.

---

## Appendix A — Files read for this analysis

- `/Users/siarheiakhramenka/IdeaProjects/audit/performance-audit-prompt-v7.md` (2,984 lines)
- `/Users/siarheiakhramenka/IdeaProjects/audit/elite-additions-v4.md` (344 lines, focus on §K/L/M/R/S/T)
- `/Users/siarheiakhramenka/IdeaProjects/audit/runners/runtime_browser_probe_v4.js` (344 lines)
- `/Users/siarheiakhramenka/IdeaProjects/audit/sites/botanic-com-pl/v4/audit-report/performance-audit-report.md`
- `/Users/siarheiakhramenka/IdeaProjects/audit/sites/botanic-com-pl/v4/audit-data/performance_composite_v4.json`
- `/Users/siarheiakhramenka/IdeaProjects/audit/sites/botanic-com-pl/v4/audit-data/lighthouse/lighthouse_variance.json`
- `/Users/siarheiakhramenka/IdeaProjects/audit/sites/botanic-com-pl/v4/audit-data/runtime/home_mobile/probe_summary.json`

## Appendix B — Coverage math (auditable)

```
N_total         = 171
COVERED         = 39  (score 1.0)
PARTIAL         = 95  (score 0.5)
NOT_COVERED     = 36  (score 0.0)
raw_score       = 39×1.0 + 95×0.5 + 36×0.0 = 39 + 47.5 = 86.5
coverage_pct    = 86.5 / 171 × 100 = 50.58%

Owner-mode projected:
COVERED_owner   = 39 + 65 (partial→covered) + 21 (not→covered) = 125
PARTIAL_owner   = 95 - 65 = 30
NOT_owner       = 36 - 21 = 15
raw_owner       = 125 + 15 + 0 = 140
coverage_owner  = 140 / 171 × 100 = 81.87%

Gap = 81.9 − 50.6 = 31.3 percentage points
```

**End of meta-audit.**
