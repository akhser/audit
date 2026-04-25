# v3 → v4 Delta — botanic.com.pl

**Same target. Same outside_observer mode. Same MITM egress.** Nothing was deployed on the site between runs. All deltas below reflect **audit methodology** change, not site change — unless explicitly called out as a site-state delta.

Scan dates: v3 = 2026-04-21, v4 = 2026-04-22.

---

## Headline numbers

| Axis | v3 | v4 | Delta kind |
|---|---|---|---|
| Lighthouse perf mobile | 0.52 (n=1) | **p75 0.51**, range 0.30–0.51, σ≈0.11 (n=3) | method — v3's 0.52 was top of range |
| Lighthouse perf desktop | 0.72 (n=1) | **p75 0.46**, range 0.34–0.46, σ≈0.07 (n=3) | method — v3's 0.72 not reproducible today |
| CWV LCP / CLS / INP | `null` on 6/6 | captured on 6/6 via tier-2 fallback | method — §M ladder works |
| Category CLS | unknown | **0.864** (3.4× poor threshold) | new finding |
| LCP element identified | no | yes — `<img>` banner 162 KB WebP | new capability |
| Pre-consent cookies | 13 (home_m, n=1) | **30 (home_d), 24 (product), 15 (home_m), 14 (cart)** | site-state OR v3 undersample |
| Templates probed | 3 | **6** | method |
| E-E-A-T gate | not evaluated | **FAIL** (no NIP / AggregateRating / trust badges) | new finding category |
| a11y axe violations | Lighthouse-only (0.94) | **1 critical × 6/6 templates** (axe native) | method — axe > LH ruleset |
| Threat model | flat `stride_model.json` | DFD + per-element STRIDE + 5 attack trees + trust boundaries + asset inventory | method |
| LINDDUN | 7 categories, labels | **harm-severity matrix, 2 × CRITICAL** (Unawareness, Non-compliance) | method |
| Observatory grade | F / 0 | F / 0 | **unchanged** (site state identical) |
| Templates with h1=0 | 1 reported (home) | 4 of 6 observed (home m+d, filtered, cart) | method — undersampled in v3 |
| Strict-30 median | 6.50 | **8.25** | method + artifact depth |

---

## Numeric variance revealed (§L impact)

v3 quoted single numbers. Per `elite-additions-v4.md §L`, v4 runs n=3 minimum. The distribution that came out:

| Metric | n=1 v3 | n=3 v4 min | p50 | **p75** | max | σ | "v3 was..." |
|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| LH perf mobile | 0.52 | 0.30 | 0.43 | **0.51** | 0.51 | 0.11 | top of range |
| LH perf desktop | 0.72 | 0.34 | 0.37 | **0.46** | 0.46 | 0.07 | not reproducible |
| LH a11y mobile | 0.94 | 0.94 | 0.94 | 0.94 | 0.94 | 0.00 | stable — n=1 OK |
| LH SEO mobile | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.00 | stable — n=1 OK |
| LH BP mobile | 0.65 | 0.65 | 0.65 | 0.65 | 0.65 | 0.00 | stable — n=1 OK |

**Takeaway:** Perf score demands n ≥ 3 on this target; all other LH categories are stable enough for n=1. This is new-in-v4 because `§L` requires the variance analysis before any single-number is permitted.

---

## Methodology deltas (prompt layer)

| Prompt | v3 | v4 | What changed |
|---|---|---|---|
| `performance-audit-prompt` | v7.3 | **v7.4** | §L variance + §M CWV ladder + §S waterfall diagram + LCP-element identification |
| `seo-audit-prompt` | v3.3 | **v3.4** | §Q E-E-A-T on ecom + §R 6-template coverage + facet-canonical check |
| `security-audit-prompt` | v6.3 | **v6.4** | §O DFD model + §P lifecycle + LINDDUN harm-severity + §N active-testing opt-in (declared) |
| `accessibility-audit-prompt` | (didn't exist) | **v1.0 (new)** | axe + WCAG 2.2 matrix + heading + landmark + viewport + dedicated report |
| `elite-additions` | v3 | **v4** (new §§ K–W) | shipped all 13 new sections |
| `global-review-criteria` | v1.3 | **v1.4** | A11y row added to §8, §A.5 tightened |

---

## Artifact deltas

Artifacts added in v4 (vs v3):

- `audit-data/runtime/{filtered_category_mobile,cart_mobile,category_mobile}/` (v3 had only home m/d + product)
- `audit-data/lighthouse/{home_mobile_runs,home_desktop_runs}/*.json` (n=3 each) + `lighthouse_variance.json`
- `audit-data/a11y/a11y_gate.json`
- `audit-data/privacy/{lifecycle_inventory.json,linddun_severity.json}`
- `audit-data/threat_model/{dfd.mermaid,trust_boundaries.json,asset_inventory.json,stride_per_element.json,attack_trees.json}`
- `audit-data/eeat/eeat_audit.json`
- `audit-data/diagrams/dfd.mermaid`
- `audit-report/accessibility-audit-report.md` (new)
- `audit-report/strict_panel_30_rescored.md` (new)
- `audit-report/v3_vs_v4_delta.md` (this)

Artifacts unchanged vs v3 (reused):

- Observatory v2 peer grade JSONs
- Runtime-probe TLS_by_host per run (MITM caveat unchanged)
- Robots.txt, sitemap index, raw home HTML

---

## Findings delta

### Promoted

| Finding | v3 severity | **v4 severity** | Reason |
|---|:-:|:-:|---|
| PRIV-01 pre-consent cookies | HIGH | **CRITICAL** | LINDDUN math (5×5=25); cookie count observed 30 on desktop vs 13 in v3 |
| meta-viewport / zoom blocker | MEDIUM (under a11y-in-SEO) | **CRITICAL** (A11Y-V4-01) | scored as its own a11y audit on 6/6 templates |
| h1=0 (home) | HIGH (home only) | **HIGH × 4 templates** (SEO-V4-02 / A11Y-V4-02) | cross-template evidence |

### New in v4

| ID | Category | Severity | Short |
|---|---|:-:|---|
| PERF-V4-01 | Perf | CRITICAL | Category CLS 0.864 |
| PERF-V4-05 | Perf | HIGH | LCP element preload (new because LCP element couldn't be identified in v3) |
| PERF-V4-04 | Perf | HIGH | Product 929 req p75 (vs v3's 430) |
| SEO-V4-01 | SEO | HIGH | E-E-A-T gate FAIL |
| SEO-V4-04 | SEO | MEDIUM | Facet canonical unverified |
| SEO-V4-05 | SEO | MEDIUM | No Rich Results eligibility for AggregateRating |
| A11Y-V4-04 | A11y | UNKNOWN | Contrast audit requires owner-mode |
| A11Y-V4-05 | A11y | UNKNOWN | Keyboard / SR manual pending |

### Unchanged (site state same as v3)

- SEC-HDR-01..09 — all headers same
- PRIV-03 (YouTube privacy-enhanced) — same
- SEO-V4-03 `crawlable-anchors` — same
- SEO-V4-06 alt-text 18% — same
- PERF-V4-07..11 (font-display / cache / third-party / charset / console) — same

---

## Strict-30 panel delta

(Full matrix in `strict_panel_30_rescored.md`.)

| | v3 | **v4** | Δ |
|---|:-:|:-:|:-:|
| Mean | 6.57 | **8.22** | **+1.65** |
| Median | 6.50 | **8.25** | **+1.75** |
| σ | 0.95 | **0.42** | **−0.53** (tighter) |
| ≥ 8.0 | 3/30 | **26/30** | **+23** |

Biggest individual deltas (>= +2.5): Lily Ray (+3.0), Marcy Sutton (+3.0), Cranor (+2.5), Shostack (+2.5), Faulkner (+2.5), Roselli (+2.5), Pickering (+2.5). These are exactly the experts whose critique drove sections K/O/P/Q in v4.

Experts unchanged at 7.5: Helme (headers unchanged), Muffett (MITM unchanged), Ormandy + Zalewski (§N passive declared).

---

## What did NOT improve (and why)

1. **Observatory F / 0.** Nothing was fixed between 2026-04-21 and 2026-04-22. Audit re-measurement does not change site state.
2. **TLS real upstream issuer.** MITM egress unchanged. Needs clean-egress rerun.
3. **Active-testing surface.** §N declared-skipped; caps Ormandy/Zalewski at 7.5 until opt-in.
4. **Manual a11y (keyboard / SR / contrast-against-tokens).** Requires owner-mode / manual session.

---

## Recommendation to the reader

Read these in order:
1. **`integrated_review_summary.md`** — v4 verdicts, top 10 findings, target-state, elite-grade status.
2. **`strict_panel_30_rescored.md`** — if you want to know where the audit itself still has gaps.
3. **`v3_vs_v4_delta.md`** (this file) — if you came from v3.
4. The per-layer reports for depth.

v4 is not "the site is better" — it is "we now know more about the site, and some of what we learned is worse than v3 showed (30 cookies not 13; CLS 0.86 not null; h1 failure is systemic not home-only)."
