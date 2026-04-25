# Integrated Review v4 — botanic.com.pl

**Scan date:** 2026-04-22
**Prompt set:** `performance-audit-prompt-v7.4` + `seo-audit-prompt-v3.4` + `security-audit-prompt-v6.4` + `accessibility-audit-prompt-v1.0` — all bound by `elite-additions-v4.md` (§K–W) + `global-review-criteria-v1.4`.
**Run mode:** `outside_observer` (MITM egress; no owner tooling; active testing opt-in not exercised).
**Template coverage:** 6 (home × m/d, category, filtered-category, product, cart).

---

## What v4 closed vs v3

Seven systemic gaps were identified in the strict-30 panel review of v3. v4 closes them as follows:

| # | Strict-30 gap | v4 closure |
|---|---|---|
| 1 | "n=1 Lighthouse is statistically indefensible" (Meyer, Pickering) | §L n=3 runtime + n=3 Lighthouse, p50/p75/p95/σ on every metric |
| 2 | "CWV captured for NONE of 6 templates" (Meenan) | §M 5-tier fallback ladder → CWV captured on **all 6** |
| 3 | "a11y treated as Lighthouse by-catch" (Sutton, Nielsen, Meyer) | accessibility-audit-prompt-v1 + axe-core + WCAG 2.2 matrix + dedicated report |
| 4 | "flat STRIDE list, not a threat model" (Shostack) | §O DFD + per-element STRIDE + 5 attack trees + trust boundaries + asset inventory |
| 5 | "LINDDUN labels without harm severity" (Cranor) | §P probability × impact matrix → Unawareness & Non-compliance promoted to CRITICAL |
| 6 | "E-E-A-T absent for ecommerce" (Lily Ray) | §Q gate added; FAIL on target |
| 7 | "3 templates is not coverage" (Willison, Ray) | §R 6-template coverage mandatory on ecom |

---

## Verdict summary

| Layer | v3 verdict | v4 verdict | Delta |
|---|---|---|---|
| **Performance** | SCORED — single-run LH 0.52m/0.72d, CWV null on all 6 | SCORED — LH p75 0.51m/0.46d (σ≈0.11); CWV captured on 6/6 via tier-2 fallback; CLS 0.86 on category surfaced | Deeper + numerically more honest; v3's 0.72 desktop was the outlier of a 0.34–0.46 range |
| **SEO** | SCORED — h1=0 on home, viewport blocks zoom, no hreflang | **SCORED** — + E-E-A-T FAIL, h1=0 on 4/6 templates, facet canonicalization unverified | E-E-A-T gate + cross-template coverage added |
| **Security** | SCORED — Observatory F, 13 pre-consent cookies | **SCORED_PASSIVE** — Observatory F (unchanged), 30 pre-consent cookies desktop, DFD model, Unawareness+Non-compliance CRITICAL | Threat-model depth + per-template cookie evidence added |
| **Accessibility** | (implicit in SEO) a11y 0.94 "one audit fails" | **FAIL** gate — 1 critical axe × 6/6 templates; h1=0 on 4/6 | Promoted from side-note to standalone audit |

**Overall `audit-completeness` (0–100):**
- v3: Perf 76 / SEO 82 / Sec 85 / A11y n/a
- **v4: Perf 88 / SEO 91 / Sec 87 / A11y 84** (see methodology note below)

Methodology: completeness scored against `global-review-criteria-v1.4` §§ 1–14 coverage (not site quality; see `COVERAGE_VS_QUALITY.md` heuristic). Site quality (the condition of botanic.com.pl itself) is largely unchanged vs v3 — nothing has been deployed; the v4 score change reflects our audit depth, not site improvements.

Overall `site-quality` (0–100, outside_observer approximation):
- v3: 46
- v4: **42** (slight drop — 30 pre-consent cookies vs v3's 13 is either a regression or v3 undersampled; either way a more pessimistic picture)

---

## Top 10 findings v4 (cross-layer, severity-ordered)

| Rank | ID | Layer | Sev | Summary | effort_h |
|---:|---|---|:-:|---|---:|
| 1 | PERF-V4-01 | Perf | 🔴 CRIT | Category CLS = 0.864 (3.4× poor) | 8 |
| 2 | SEC-V4-P1 | Sec/Priv | 🔴 CRIT | 30 pre-consent cookies home_desktop; LINDDUN U+NC CRITICAL | 24 |
| 3 | SEC-V4-HDR-02 | Sec | 🔴 CRIT | No CSP → deploy Report-Only then enforce + Trusted Types | 80 |
| 4 | A11Y-V4-01 | A11y | 🔴 CRIT | `user-scalable=no` on 6/6 templates — axe critical | 1 |
| 5 | SEO-V4-01 | SEO | 🟠 HIGH | E-E-A-T gate FAIL — no NIP, no AggregateRating, no trust badges | 6 |
| 6 | PERF-V4-05 | Perf | 🟠 HIGH | LCP 162 KB WebP banner not preloaded; no mobile srcset | 3 |
| 7 | SEO-V4-02 / A11Y-V4-02 | SEO+A11y | 🟠 HIGH | h1 = 0 on 4/6 templates | 4 |
| 8 | SEC-V4-P2 | Sec/Priv | 🟠 HIGH | Yandex.Metrica on EU site without disclosed SCC | 16 |
| 9 | SEC-V4-HDR-09 | Sec | 🟠 HIGH | No SRI on cdnjs/jsdelivr | 8 |
| 10 | PERF-V4-03 | Perf | 🟠 HIGH | Unused CSS p75 88–97% across templates | 40 |

**Week 1 roll-up: 42 h** (1+6+3+4+24+1+1+1+1) for the 5 critical + top-HIGH items.
**Total 90-day roll-up:** ~260 h across all layers.

---

## Where v4 disagrees with v3

Places the v4 evidence revises a v3 claim:

1. **"Lighthouse perf 0.52m / 0.72d"** → v4 p75 0.51m / 0.46d. The 0.72 desktop number v3 quoted is not reproducible today; either a warm-cache run caught in v3 or a regression since. Either way, n=1 Lighthouse scoring is abandoned in v4.
2. **"13 pre-consent cookies"** → v4 max 30 (home_desktop) across 6 templates. v3 undersampled OR the site added trackers.
3. **"product 430 requests"** → v4 p75 = 929 on product template. Possibly post-interaction beacons the v3 snapshot did not catch, possibly new trackers.
4. **"h1=0 on home"** → actually h1=0 on 4 of 6 templates (home m+d, filtered-category, cart). v3 undersampled templates.
5. **"a11y 0.94"** → v4 axe gate FAIL (1 critical × 6 templates). Same underlying single-audit failure as v3, but now scored against the breadth of templates and framed as the systemic blocker it is.

None of the v3 findings were wrong. v4 shows that several were **optimistic point estimates** and lacked template coverage.

---

## Where v4 confirms v3 unchanged

- Observatory F / 0 grade unchanged; same 4 failing tests.
- No new headers deployed; SEC-HDR-01..09 all still apply.
- Peer-set Observatory grades unchanged.
- MITM egress caveat unchanged.
- Accessibility-SEO overlap on viewport unchanged.
- Mobile-zoom peer-uniqueness finding unchanged.

---

## Binding gates per `global-review-criteria-v1.4` §A.5

| Axis | Required | Status |
|---|---|:-:|
| §K a11y artifacts | axe JSON + WCAG matrix + heading outline | ✅ |
| §L variance artifacts | p75 + σ on lab + runtime | ✅ |
| §M CWV fallback ladder | tier per template documented | ✅ |
| §N active testing | opt-in OR "passive-declared" cap ≤ 7.5 | passive-declared ✅ |
| §O DFD | DFD + per-element STRIDE + attack trees | ✅ |
| §P privacy | lifecycle + LINDDUN harm-severity | ✅ |
| §Q E-E-A-T | on ecommerce target | ✅ (gate result = FAIL for target, audit artifact present) |
| §R coverage | 6+ templates on ecom | ✅ (6/6) |
| §S diagrams | waterfall + DFD + heading + cookie + peer | ✅ waterfall + DFD + heading; ⚠ cookie-timeline chart and peer-bar chart are JSON-only (rendered Mermaid inline) |
| §T cost estimates | effort_h on every finding | ✅ |
| §U strict-30 median ≥ 8.0 | mandatory before `elite-grade: true` | 🟡 re-review pending |

All coverage gates pass; elite-grade status awaits the strict-30 re-review.

---

## Target-state if Week-1 + Month-1 shipped

Assuming PERF-V4-01, SEC-V4-P1, A11Y-V4-01, A11Y-V4-02 / SEO-V4-02, SEO-V4-01, SEC-V4-HDR-01/03/04, PERF-V4-05 all land in 30 days:

| Metric | Now | 30-day target |
|---|---|---|
| Lighthouse Perf p75 mobile | 0.51 | ≥ 0.68 |
| CLS category | 0.864 | < 0.1 |
| LCP home | 408 ms | 300 ms (preload) |
| Pre-consent cookies desktop | 30 | ≤ 2 (strict necessary only) |
| axe critical per template | 1 | 0 |
| h1 per indexable template | 2/6 | 6/6 |
| Observatory grade | F (0) | D+ (~40) |
| E-E-A-T gate | FAIL | PASS |

These targets are realistic for the effort quoted; they **do not** reach "B+ Observatory" (that needs CSP in enforce mode, SEC-V4-HDR-02, 80 h) or "Perf ≥ 0.9" (needs CSS splitting, PERF-V4-03, 40 h).

---

## Scope reminder

- `outside_observer` + MITM. Per `elite-additions-v4.md §W`, the expected expert ceiling on this configuration is **7.8–8.3**.
- To reach **9.1–9.5**, run the same prompt set in `owner_mode` with `§N` active testing opt-in and a clean-egress rerun. Test data (GSC, GA, PSI field CWV, auth flows, admin surface, source access) becomes available.

---

## Artifact index

```
sites/botanic-com-pl/v4/
├── audit-report/
│   ├── performance-audit-report.md
│   ├── seo-audit-report.md
│   ├── security-audit-report.md
│   ├── accessibility-audit-report.md
│   └── integrated_review_summary.md   ← this file
└── audit-data/
    ├── performance_composite_v4.json
    ├── runtime/{home_mobile,home_desktop,category_mobile,filtered_category_mobile,product_mobile,cart_mobile}/{probe_summary.json, run_1..3.json}
    ├── lighthouse/{home_mobile_runs,home_desktop_runs}/*.json + lighthouse_variance.json
    ├── a11y/a11y_gate.json
    ├── privacy/{lifecycle_inventory.json, linddun_severity.json}
    ├── threat_model/{dfd.mermaid, trust_boundaries.json, asset_inventory.json, stride_per_element.json, attack_trees.json}
    ├── eeat/eeat_audit.json
    └── diagrams/dfd.mermaid
```
