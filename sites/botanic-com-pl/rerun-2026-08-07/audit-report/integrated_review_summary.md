# Integrated Review Summary — botanic.com.pl

**Run ID:** botanic.com.pl-20260807T155802Z-65a076 · **Date:** 2026-08-07
**Mode:** outside_observer · **Sources:** open_internet_only · **Egress:** clean (no MITM detected this run)

This is a full re-run of all four v5 audit domains — performance, SEO, security, accessibility — driven
end-to-end through the repo's actual tooling: a real Playwright/Chromium browser (`runners/runtime_browser_probe_v5.js`
+ a purpose-built `runners/a11y_probe.js` and `runners/consent_probe.js` to fill two gaps the existing runner
didn't cover), the open-internet API fetchers (`tools/open_sources_fetchers.py` — Mozilla Observatory, SSL
Labs, schema.org validator, Wayback CDX, Common Crawl, PSI), and direct fetches of the live site itself. All
23 mandatory v5 gates pass `tools/gate_check.py` against their JSON schemas. Results are saved separately from
the existing `v4/` and `v5/` runs under `sites/botanic-com-pl/rerun-2026-08-07/` so nothing prior is
overwritten.

## Top-line coverage

| Domain | Weighted coverage | FULL | PART | BLK-OWNER | NONE | / universe N |
|---|---:|---:|---:|---:|---:|---:|
| Performance | **90.4%** | 150 | 9 | 0 | 12 | 171 |
| SEO | 45.0% | 41 | 8 | 15 | 36 | 100 |
| Security | 16.7% | 25 | 0 | 51 | 74 | 150 |
| Accessibility | 41.3% | 52 | 0 | 0 | 74 | 126 |
| **Overall (weighted)** | **50.5%** | — | — | — | — | 547 |

For reference, the prior v5 run (2026-04-24, under a corporate-MITM egress) landed at ~60% overall. This run's
50.5% is in the same band; the gap is mostly in security (many BLK-OWNER items require server-side/log access
that no `outside_observer` run can reach) rather than a regression in what was actually measurable.

## The five findings that matter most

1. **Performance — CLS 0.008 → 0.592 under real-network throttling.** Same code, same page; only shows up
   once you throttle. This is the highest-severity, highest-confidence finding in the whole run because it's a
   direct, reproducible measurement, not an inference.
2. **Security — Mozilla Observatory F(0), unchanged since the 2026-04-21 baseline.** Three and a half months,
   zero movement on CSP/Permissions-Policy/X-Frame-Options. TLS itself is strong (SSL Labs A/A), so this is
   specifically an application-header gap, not a general security posture problem.
3. **Accessibility — icon-only nav links (contact/login/cart) have no accessible name**, confirmed
   independently by both axe-core and manual DOM inspection. Trivial fix, real screen-reader-blocking impact.
4. **SEO — a false-positive trap avoided, not a real bug:** naive regex scanning finds "multiple H1s"; the
   real, `<template>`-aware parse confirms every page has exactly one live H1. Worth knowing before trusting a
   cheaper SEO tool's report on this site.
5. **Security — GA4/Ads network activity observed before Consent Mode `update`,** despite correct `denied`
   defaults. Flagged as `review`, not confirmed non-compliant — needs a payload-level check this pass didn't
   do to distinguish a compliant "cookieless ping" from a real tracking hit.

## What this run could not do (stated once, not buried per-domain)

- **INP** was never captured in 10/10 performance runs (a probe-tooling gap).
- **Field CWV (PSI)** hit its unkeyed daily quota (HTTP 429) — real response preserved, re-run in ~24h.
- **Keyboard-walk** only exercised the cookie-consent modal (correctly focus-trapped) because the probe never
  dismissed it — primary nav/product-grid keyboard access was not tested this run.
- **crt.sh** returned HTTP 404 at request time; not retried.
- **51 security universe items** are BLK-OWNER (server logs, WAF config, active-testing probes not enabled)
  — structurally out of reach for an `outside_observer` + open-internet-only run, not a tooling failure.
- **Embedding-based topical clustering** is BLK-PASS (`sentence-transformers` not installed) — the 24-URL
  sitemap corpus itself is real, the cluster assignment is not.

None of these are silently dropped — every one has a `status` + `reason` in its JSON artifact and is counted
as NONE/BLK-* rather than FULL in `coverage_self.json`, per the framework's present-but-blocked discipline.

## Cross-domain corroboration (where two independent probes agree)

- **Target size:** axe-core (`target-size`, serious, 2 nodes) and the dedicated `target_size_scan.json` probe
  (3 sub-24px targets on the homepage) independently agree there's a real, small set of undersized touch
  targets on the homepage specifically.
- **Contrast:** axe-core (`color-contrast`, serious, 10 nodes, aggregate) and the dedicated
  `contrast_runtime.json` probe (2 specific AA-failing text/background pairs, computed via both WCAG ratio and
  APCA) independently agree contrast is a real, if modest, issue — the dedicated probe narrows it to specific
  selectors and colors.
- **Unused CSS:** this run's 82–90% matches the direction (not the exact number) of the prior v5 cycle's
  94.5% finding — the underlying CSS-delivery problem has not been addressed between cycles.

## Files in this run

```
rerun-2026-08-07/
├── audit-data/
│   ├── mode_declaration.json, coverage_self.json
│   ├── perf/        (field_cwv, runtime_fast, runtime_throttled, throttle_parity, run_*.json ×10)
│   ├── seo/         (big5_table, cannibalization, qrg_ratings, writing_quality, topical_coverage,
│   │                 schema_id_graph, rich_results_eligibility, wayback_history, cc_crawl_snapshot)
│   ├── security/    (sbom_probe, cve_exposure, waf_fingerprint, consent_mode_trace,
│   │                 minimization_audit, art13_completeness)
│   ├── a11y/        (keyboard_walk, form_walker, target_size_scan, contrast_runtime)
│   └── _raw/        (fetched HTML, headers, and every open-source API response, for audit trail)
└── audit-report/
    ├── performance-audit-report.md
    ├── seo-audit-report.md
    ├── security-audit-report.md
    ├── accessibility-audit-report.md
    └── integrated_review_summary.md   (this file)
```

**Gate status:** `tools/gate_check.py --mode outside_observer` → **23/23 passed, 0 blocking failures.**
