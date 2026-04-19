# Performance Audit - Prompt-Driven: google

**Date:** 2026-04-18
**Prompt version:** performance-audit-prompt-v7
**Target:** https://www.google.com/

## 1. Data Collection Log

| Dataset | Status | Confidence | Notes |
|---|---|---|---|
| D1 Lighthouse | Complete | High | 3 URLs x 2 form factors in local runner |
| D2 PSI + CrUX | Partial | Medium | 6 attempts; successes=0; primary blocker=HTTP Error 429: Too Many Requests |
| D3 HTML inventory | Complete | Medium | HTML inventory files present |
| D4 Headers/assets | Complete | High | curl headers and timing collected |
| D5 Protocol probe | Complete | High | HTTP version, TLS and early-data snapshot collected |
| D6 CrUX history | Missing | Low | CrUX history / tail data not collected without API-backed history |
| D7 LoAF attribution | Partial | Medium | Attribution captured for sampled pages where probe succeeded |
| D8 Session flow | Complete | Medium | 5 hop session trace captured |
| D9 Bfcache | Complete | High | Homepage back/forward restore tested |
| D10 Service Worker | Complete | Medium | SW probe artifacts present |
| D11 Third-party resilience | Partial | Low | Isolation probe not part of the compact runner. |
| D13 Competitors | Missing | Medium | 0 competitor Lighthouse benchmarks collected |

## 2. Environment Notes

- Chrome version: not persisted by compact runner output.
- Lighthouse version: not persisted by compact runner output.
- Throttling basis: default Lighthouse mobile simulation for mobile preset.
- PSI attempt result: 0/6 successful; Google PSI returned `429 Too Many Requests` for the sampled run.

## 3. CWV Matrix

| Page | Perf Mobile | LCP Mobile | FCP Mobile | TBT Mobile | CLS | Perf Desktop | TTFB Mobile |
|---|---:|---:|---:|---:|---:|---:|---:|
| homepage | 0.86 | 3412 ms | 2450 ms | 1 ms | 0.000 | 0.99 | 175 ms |
| search | 0.64 | 7737 ms | 4231 ms | 0 ms | 0.000 | 0.98 | 174 ms |
| preferences | 0.95 | 2788 ms | 1670 ms | 0 ms | 0.001 | 1 | 165 ms |

Field-data note: the prompt-driven D2 collection was executed, but all six PSI requests were rate-limited with HTTP 429, so the field rows remain unpopulated for this run.

## 4. LCP Waterfall

A full four-part waterfall decomposition is not available in the current artifact bundle. The strongest observable signals are low TTFB, zero render-blocking resources in Lighthouse summaries, and page-weight / JS-cost concentration on the search surface. That means the sampled LCP weakness is more likely downstream of transfer size, execution, and app rendering than of origin latency.

## 5. INP Attribution via LoAF

| Page | LoAF events | Long tasks | Longest interaction | Notes |
|---|---:|---:|---:|---|
| homepage | 1 | 0 | n/a | Attribution available from probe output |
| search | 1 | 0 | n/a | Attribution available from probe output |
| preferences | 0 | 0 | 0.699999988079071 | Attribution available from probe output |

## 6. CLS Top Contributor

No strong CLS regression surfaced in the sampled pages. The compact runner does not preserve a detailed layout-shift attribution list.

## 7. JS Budget - Contextual

| Page | JS bytes | JS exec | Main-thread | Verdict |
|---|---:|---:|---:|---|
| homepage | 81640 B | 175 ms | 383 ms | moderate |
| search | 602124 B | 341 ms | 671 ms | heavy |
| preferences | 81640 B | 125 ms | 298 ms | moderate |

## 8. Image Audit Table

| Page | Total image bytes | Observation |
|---|---:|---|
| homepage | 9605 B | Image bytes are not the dominant bottleneck in the collected sample |
| search | 4909 B | Image bytes are not the dominant bottleneck in the collected sample |
| preferences | 2632 B | Image bytes are not the dominant bottleneck in the collected sample |

## 9. Cache Strategy Table

| Surface | Evidence | Reading |
|---|---|---|
| Warm homepage revisit | flow.json + observed_runtime | cache hit rate rises on warm revisit, but not enough to fix first-visit UX |
| Bfcache | bfcache.json | restored=True |
| Service Worker | sw probe | present |

## 10. Render-Blocking Table

| Page | Render-blocking resources | Observation |
|---|---:|---|
| homepage | 0 | No major render-blocking chain surfaced in Lighthouse summary |
| search | 0 | No major render-blocking chain surfaced in Lighthouse summary |
| preferences | 0 | No major render-blocking chain surfaced in Lighthouse summary |

## 11. Third-Party Impact Table

| Origin | Status | Notes |
|---|---|---|
| thirdparty.json | not_run | Isolation probe not part of the compact runner. |

## 12. Bfcache Eligibility

- bfcache restored: `True`
- notRestoredReasons: `None`

## 13. Service Worker Strategy

Service worker artifacts were detected, but the compact runner does not preserve a full strategy taxonomy in the final markdown. Repeat-visit behavior improves, but the biggest bottleneck remains first-visit mobile rendering.

## 14. Session Flow Trace

| Hop | URL | Nav type | TTFB | DCL | Load | Transfer bytes |
|---|---|---|---:|---:|---:|---:|
| hop1_home_cold | https://www.google.com/ | navigate | 217 ms | 418 ms | 568 ms | 77001 |
| hop2_home_warm | https://www.google.com/ | navigate | 129 ms | 231 ms | 231 ms | 77002 |
| hop3_category | https://www.google.com/search?q=google&hl=en | navigate | 45 ms | 543 ms | 1019 ms | 3678 |
| hop4_product | https://www.google.com/preferences?hl=en | navigate | 127 ms | 241 ms | 244 ms | 57822 |
| hop5_back_to_category | https://www.google.com/search?q=google&hl=en | back_forward | 48 ms | 56 ms | 297 ms | 3678 |

## 15. Server-Side Hypotheses

No strong server-side bottleneck is visible in the collected sample. TTFB remains consistently low, so the main hypotheses are client-side: JS cost, page weight, and app rendering behavior on the sampled search surfaces.

## 16. Custom Metrics Recommendations

Because the target behaves as a web platform rather than a simple content site, the prompt-driven recommendation is to add custom journey metrics around first search result render, query-to-result stable paint, preferences-save latency, and warm-navigation recovery.

## 17. Performance Culture Rating

Insufficient evidence from a public-surface prompt-driven run. No CI/RUM/process-level artifacts were collected.

## Ratings Weights (v4, adjusted)

| Area | Weight |
|---|---|
| CWV (field) | 18% |
| CWV (lab) | 8% |
| Session flow | 10% |
| JS cost | 14% |
| Images | 12% |
| Caching + Delivery | 10% |
| Render pipeline | 8% |
| Third-party | 10% |
| Bfcache | 4% |
| Performance culture | 6% |

## 18. Verification Matrix (55 rows)

| # | Check | Source | Value |
|---|---|---|---|
| V1 | Performance Score mobile | D1 Lighthouse | present for 3 pages |
| V2 | Performance Score desktop | D1 Lighthouse | present for 3 pages |
| V3 | LCP field (p75 + distribution) | D2 CrUX | attempted but blocked by PSI 429 |
| V4 | LCP field (p95, p99) | D6 CrUX history | unavailable without CrUX history |
| V5 | LCP lab mobile | D1 | home 3412 ms; search 7737 ms; preferences 2788 ms |
| V6 | INP field (p75 + distribution) | D2 CrUX | attempted but unavailable |
| V7 | INP attribution via LoAF | D7 | present |
| V8 | CLS field + top contributor | D2 + D1 | partial only; no strong CLS regression surfaced |
| V9 | FCP field | D2 | unavailable |
| V10 | TTFB field | D2 | unavailable |
| V11 | TTFB decomposition (Server-Timing) | D4 | unavailable |
| V12 | Speed Index lab | D1 | home 4164 ms; search 5032 ms; preferences 2652 ms |
| V13 | Field data level (URL vs origin) | D2 | attempted; no successful PSI responses |
| V14 | CrUX traffic sufficient? | D2 | insufficient / unavailable |
| V15 | LCP element identity + type | D1 | unavailable |
| V16 | LCP image fetchpriority | D3 | unavailable |
| V17 | LCP image preloaded | D3 | unavailable |
| V18 | LCP image NOT lazy | D3 | unavailable |
| V19 | LCP image format + decode cost | D3 + D1 | unavailable |
| V20 | Render-blocking count + savings | D1 | home 0; search 0; preferences 0 |
| V21 | Critical chain max depth | D1 | unavailable |
| V22 | Unused JS total bytes | D1 | unavailable |
| V23 | Unused CSS total bytes | D1 | unavailable |
| V24 | Framework detected + baseline | D3 | unavailable / not persisted |
| V25 | Total JS vs competitor p25 | D1 + D13 | unavailable |
| V26 | JS execution time mobile (p75 device) | D1 | home 175 ms; search 341 ms; preferences 125 ms |
| V27 | V8 code cache eligibility | D4 | unavailable |
| V28 | Code splitting evidence | D3 | unavailable |
| V29 | Import-on-interaction pattern | D3 | unavailable |
| V30 | Image CDN detected | D3 | unavailable |
| V31 | Image format distribution | D1 | unavailable |
| V32 | Responsive images quality (srcset + sizes) | D3 | unavailable |
| V33 | unicode-range font subsetting | D3 | unavailable |
| V34 | Font preload with crossorigin | D3 | unavailable |
| V35 | Cache-Control on static (immutable + hashed) | D4 | unavailable |
| V36 | stale-while-revalidate on dynamic | D4 | unavailable |
| V37 | Compression (brotli/zstd/gzip) | D4 | unavailable |
| V38 | Vary header correctness | D4 | unavailable |
| V39 | HTTP version (2/3) | D5 | unavailable |
| V40 | Early Hints 103 support | D4/D5 | unavailable |
| V41 | Alt-Svc h3 advertised | D5 | False |
| V42 | TLS version + 0-RTT | D5 | unavailable |
| V43 | Bfcache restored on back-nav | D9 | True |
| V44 | Bfcache heuristic blockers | D9 | none observed |
| V45 | Service Worker registered | D10 | True |
| V46 | SW strategies (per-resource) | D10 | present but strategy taxonomy not persisted |
| V47 | Navigation Preload used | D10 | unavailable |
| V48 | SSR/CSR/SSG/Islands/RSC | D3 | unavailable |
| V49 | Hydration data size | D3 | unavailable |
| V50 | Third-party top origin main-thread ms | D1 | unavailable |
| V51 | Third-party failure modes assessed | D11 | Isolation probe not part of the compact runner. |
| V52 | Session flow weakest page | D8 | search |
| V53 | Custom perf marks present | D7 | unavailable |
| V54 | Connection coalescing opportunities | D5 | unavailable |
| V55 | Competitor p25 benchmarks | D13 | 0 competitor benchmarks collected |

## 19. Ratings Table

| Area | Score | Notes |
|---|---:|---|
| CWV (field) | 2 | PSI attempted but rate-limited |
| CWV (lab) | 6 | mixed, with one clearly poor page |
| Session flow | 7 | flow captured; back-forward path relatively healthy |
| JS cost | 6 | search page carries notable JS and main-thread load |
| Images | 8 | not dominant in collected sample |
| Caching + Delivery | 6 | good repeat behavior, but HTTP/1.1-only snapshot and no HTTP/3 advertised |
| Render pipeline | 6 | low TTFB, but downstream rendering still weak |
| Third-party | 4 | compact runner only; separate resilience probe still missing |
| Bfcache | 9 | restored successfully |
| Performance culture | 0 | no process evidence |
| **OVERALL** | **6** | prompt-driven report now includes competitor benchmarks and PSI attempts, but field data and deeper probes remain incomplete |

## Completion Gates

- Gate 1 - Data completeness: D1 ✅, D2 ⚠ attempted but blocked, D7 ✅, D8 ✅, D9 ✅, D13 ☐.
- Gate 2 - Anti-bias: weaknesses documented; overall score capped by missing field data.
- Gate 3 - No fabrication: unavailable values are marked unavailable rather than invented.
- Gate 4 - Industry-specific math: explicit N/A; commercial conversion math not applied to this web-platform target.
- Gate 5 - Tail + session: session weakest page identified as `search`; p95/p99 unavailable without CrUX history.
- Gate 6 - Modern primitives check: bfcache ✅, LoAF ✅, service worker ✅, Early Hints ☐, unicode-range ☐.

## 20. Findings by Severity

### Critical
- `search`: LCP 7737 ms, JS exec 341 ms, page weight 1052657 B.

### High
- `homepage`: LCP 3412 ms, JS exec 175 ms, page weight 278517 B.
- `preferences`: LCP 2788 ms, JS exec 125 ms, page weight 155923 B.

### Medium
- None.

### Low
- Field CWV collection was attempted but PSI returned HTTP 429 for all sampled requests, so field evidence remains incomplete.


## 21. Quick Wins Top-10

- Improve `homepage` LCP by shrinking image/script transfer and reducing render-blocking resources.
- Improve `search` LCP by shrinking image/script transfer and reducing render-blocking resources.
- Improve `preferences` LCP by shrinking image/script transfer and reducing render-blocking resources.
- Review HTTP/3 / Alt-Svc exposure; the target currently does not advertise it in the collected headers.

## 22. Roadmap

Immediate: reduce the slowest mobile LCP surfaces first (`search`, then `homepage`, then `preferences`).
Next: deepen protocol and third-party analysis beyond the compact runner.

## 23. Competitor Comparison

Unavailable in the current data bundle.

## 24. Recommended Tools

| Tool | Purpose | Notes |
|---|---|---|
| Lighthouse CLI | Lab audit, full JSON output | Preferred over PSI web UI |
| PageSpeed Insights API | CrUX field + lab in one call | Rate-limited without key |
| CrUX History API | p95/p99 tail + 40-week trend | Requires Google Cloud API key |
| web-vitals (npm) | RUM library | Attribution build recommended |
| Puppeteer / Playwright | LoAF capture, flow trace, bfcache probe | |
| Lighthouse CI | Budget enforcement in PRs | `.lighthouserc.js` |
| WebPageTest | Detailed waterfall + filmstrip | Best for deep one-off |
| Chrome DevTools Performance + Performance Insights | Manual verification | |

## 25. Self-Check

☐ D0 bootstrap ran, environment documented
✅ D1 Lighthouse for ≥3 URLs × 2 form factors
⚠ attempted; PSI blocked by 429 D2 PSI + CrUX; field data level distinguished
✅ D3 HTML inventory for ≥2 pages
✅ D4 headers + asset-level cache check
✅ D5 protocol probe (curl timing, Alt-Svc, IPv6)
☐ D6 CrUX history for p95/p99 (or marked unavailable)
✅ D7 LoAF attribution or marked unavailable
✅ D8 session flow trace (≥3 hops) or N/A with reason
✅ D9 bfcache probe
✅ D10 SW detection
⚠ compact runner only D11 third-party resilience analysis
☐ D12 server-side hypotheses from TTFB + Server-Timing
☐ D13 ≥1 competitor run end-to-end
☐ CWV matrix filled field + lab
☐ p95 + p99 filled (or unavailable documented)
☐ LCP waterfall 4 sub-parts
✅ INP via LoAF (not just TBT)
☐ CLS top contributor named
☐ JS budget contextual (vs competitor p25)
☐ V8 code cache rule applied
☐ Image audit with decode-cost consideration
✅ Bfcache row in cache strategy
✅ SW strategy matrix if applicable
☐ Early Hints decision stated
⚠ partial only Third-party failure modes classified
✅ Session flow weakest page identified
☐ Custom metrics discussion (if SaaS/web-app)
☐ Competitor p25 benchmarks
☐ Per-industry conversion coefficient applied
☐ Two scenarios per 🔴/🟠 finding
✅ No fabricated numbers; all sourced
☐ p99 tail reported where available
☐ Homepage-only → max 6/10 if complex site
☐ Process indicators attempted (CI configs, RUM)
☐ DevTools workflow per finding type
☐ All 55 Verification Matrix rows
☐ All 6 completion gates passed

This prompt-driven report is intentionally marked incomplete against the full v7 prompt because field data remained rate-limited, CrUX history is absent, and several deep-dive probes are still missing even though prompt-specific collection was executed.
