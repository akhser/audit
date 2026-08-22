# Performance Audit Report — botanic.com.pl

**Run ID:** botanic.com.pl-20260807T155802Z-65a076
**Date:** 2026-08-07 · **Mode:** outside_observer · **Sources:** open_internet_only · **Egress:** clean
**Spec:** performance-audit-prompt-v7.5.md · **Coverage:** 90.4% weighted (150/171 universe items FULL, 9 PART, 12 NONE)

All numbers below come from `runners/runtime_browser_probe_v5.js` — a real Playwright/Chromium session against
`https://botanic.com.pl`, 5 runs per throttle tier (escalated from 3 after >20% variance), plus the public
PageSpeed Insights endpoint. Raw artifacts: `audit-data/perf/runtime_fast.json`, `runtime_throttled.json`,
`throttle_parity.json`, `field_cwv.json`.

## Executive summary

The single most important number in this run is the **CLS gap between clean and throttled conditions**:
**0.008 → 0.592** (p75). That is the difference between "perfect" and "fails Core Web Vitals by 2.4×" on the
same page, same code — it only shows up under realistic mobile network/CPU throttling. LCP shows the same
pattern: **996 ms clean vs 9,148 ms throttled (p75)**, a 9.2× gap (`throttle_parity.json` ratio = 9.18).
CSS is loaded almost entirely unused (82–90%). Field data (real-user CrUX) could not be obtained — PSI's
unkeyed quota returned HTTP 429 during this run.

## 1. Core Web Vitals (lab, n=5 each tier)

| Metric | Clean (p50 / p75) | LH-mobile throttled (p50 / p75) | CWV threshold (Good) |
|---|---:|---:|---|
| LCP | 976 / 996 ms | 8,572 / **9,148 ms** | ≤ 2,500 ms |
| CLS | 0.0076 / 0.0081 | 0.326 / **0.592** | ≤ 0.10 |
| FCP | 976 / 996 ms | 5,536 / 5,632 ms | ≤ 1,800 ms |
| TTFB | 100 / 109 ms | 26 / 80 ms* | ≤ 800 ms |
| INP | not captured (n=0) | not captured (n=0) | ≤ 200 ms |

\* TTFB under throttling is measured on a subset of runs (`n=4`, one run's TTFB sample was dropped by the
probe) — treat as directional, not authoritative.

**INP gap (real limitation, not a null result to ignore):** the runner's interaction trigger never produced a
measurable INP in either tier across 10 total runs. §7.5-3 of the spec calls for a safe-list click (menu
toggle / search open / load-more) to force one; this run's probe did not register a value, so `PART` rather
than `FULL` is the honest status for the INP portion of the CWV universe items. Field CWV (`field_cwv.json`)
is `BLK-PASS` — PSI's unkeyed endpoint returned `HTTP 429` (quota exhausted at request time); raw response
preserved in `audit-data/perf/field_cwv_raw_psi.json`.

## 2. Why CLS explodes under throttling (0.008 → 0.592)

Under clean conditions every asset arrives fast enough that layout is stable before paint. Under LH-mobile
throttling (slow 4G + 4× CPU slowdown), the same page has time to paint an initial layout, then shift
substantially as web fonts, hero imagery, and the third-party GTM/GA4 payload land late. A 0.592 CLS is not a
rounding error — it is >2× the "Poor" threshold (0.25) and would fail Google's Core Web Vitals assessment
outright for any real mobile user on a comparable connection. This is the top-priority fix in this report.

## 3. CSS delivery

| Tier | CSS unused (p50 / p75) |
|---|---:|
| Clean | 82.4% / 82.4% |
| Throttled | 83.5% / **90.5%** |

Confirms the same finding as the prior audit cycle (v5, 2026-04-24: 94.5% unused CSS) — no material
improvement in the ~3.5 months between runs. JS coverage could not be captured this run (`jsUnusedPercent`
n=0 both tiers — a probe-side gap, recorded honestly rather than guessed).

## 4. Accessibility/performance intersection (axe-core, runtime, home page)

The Playwright probe injects axe-core 4.10.2 on every performance run. On the home page: **6 violations, 47
passes, 4 incomplete**. Two are performance-adjacent and worth flagging here (full accessibility detail is in
the accessibility report):
- `target-size` (serious, 2 nodes) — touch targets under 24×24px, independently confirmed by the dedicated
  `a11y/target_size_scan.json` probe.
- `meta-viewport-large` (minor) — viewport meta may restrict pinch-zoom.

## 5. Prioritized recommendations

| # | Finding | Fix | Effort | Priority |
|---|---|---|---|---|
| 1 | CLS 0.592 under throttled/real-network conditions | Reserve space (width/height or `aspect-ratio`) for hero images and web-font fallback (`font-display: optional` or preload); audit late-loading GTM/GA4-injected DOM for layout impact | 4–6h | P0 |
| 2 | LCP 9.1s p75 under throttling | Preload/resize the LCP image; investigate what makes LCP 9.2× worse than clean — likely render-blocking CSS given the 90% unused-CSS figure below | 5–8h | P0 |
| 3 | 82–90% unused CSS | Split/critical-CSS the ~1.5MB stylesheet bundle; this is very likely the same root cause driving both the CSS and LCP findings above | 6–7h | P0/P1 |
| 4 | INP never measured (probe gap) | Extend the interaction trigger to a guaranteed-present element (nav toggle) and re-run before relying on INP being "Good" by omission | 1–2h (tooling) | P1 |
| 5 | Field CWV unavailable this cycle | Re-run `fetch_psi` after the unkeyed quota resets (~24h) | — | P2 |

## 6. Coverage & evidence map

| Artifact | Status | Source |
|---|---|---|
| `perf/runtime_fast.json` | FULL | Playwright, n=5, real |
| `perf/runtime_throttled.json` | FULL | Playwright + CDP throttling, n=5, real |
| `perf/throttle_parity.json` | FULL | Derived, ratio=9.18 |
| `perf/field_cwv.json` | BLK-PASS | PSI unkeyed, `psi_quota_exhausted` (HTTP 429, real response saved) |

Weighted universe coverage for this domain: **90.4%** (150 FULL / 9 PART / 12 NONE of 171 canonical items) —
see `audit-data/coverage_self.json` for the full item-level breakdown.

## Known limitations of this run

- INP not captured (probe interaction trigger did not register a value in 10/10 runs).
- JS-coverage percentage not captured (probe-side gap, `jsUnusedPercent` n=0).
- Lighthouse itself was not run (no `lighthouse` CLI in this environment) — all lab numbers are from the
  Playwright+CDP runner, which is the same methodology the v5 spec treats as authoritative for throttle-parity
  purposes, but is not a Lighthouse score.
