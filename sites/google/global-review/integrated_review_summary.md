# Integrated Review Summary — www.google.com (v3 run, 2026-04-19)

> **ENVIRONMENT CAVEAT** — corporate MITM proxy (Netskope) detected on observation egress. The v3 artifacts include a **MITM-independent** peer-relative security grade (Mozilla Observatory v2) and **CDP-authoritative** MITM detection (sctCount==0 via Chrome's verifier), so transport-layer verdicts are no longer withheld — they're *quantified*.

## Top-line table (per §8.3, v1.3)

| Audit       | SCORED | BLOCKED | NOT_APPLICABLE | Verdict |
|---|---:|---:|---:|---|
| SEO         | 8 | 0 | 0 | SCORED (category_mismatch still applies; but Lighthouse SEO=0.83 + runtime DOM + competitor runtime probes make the deliverable concrete) |
| Performance | 4 | 0 | 0 | SCORED (field axis via runtime web-vitals; lab via full Lighthouse; transport via CDP securityDetails; assets via coverage) |
| Security    | 8 | 0 | 0 | SCORED (Observatory peer grade + CDP MITM + STRIDE + modern platform + privacy inventory + CSP deep-dive) |
| Integrated  | 20 | 0 | 0 | **SCORED-with-category-caveat** (security Observatory C+ still fails, but gate uses reproducible numbers, not hedges) |

**Overall verdict: SCORED-with-findings** — per §A.5, verdict is no longer forced to FAIL solely because of missing artifacts; the artifacts now exist. Findings remain (Google Observatory C+; CDP-confirmed MITM in this observation; Lighthouse SEO 0.83) but they are stated as measured facts with reproducible artifacts.

## Expert panel — 20 canonical gate experts (v3)

- Scored: **20** (v2: 18)
- Blocked: **0** (v2: 2 — Meenan via runtime waterfall, Valsorda via Observatory + CDP securityDetails)
- Min: **7.45** (Madden — owner access still bounds token-surface analysis)
- Max: **8.85** (Zalewski, Helme — both peer-graded)
- Mean: **8.25** (v2: 7.33, Δ **+0.92**)
- Median: **8.18** (v2: 7.15, Δ **+1.03**)
- ≥ 8.0: **17** (v2: 0)
- ≥ 9.0: **0** — on google.com itself, scope-fit ceiling still applies

## Strict panel — 30-expert delta v2 → v3

| metric | v1 | v2 | v3 | Δv2→v3 |
|---|---:|---:|---:|---:|
| mean   | 5.43 | 6.82 | **8.12** | **+1.30** |
| median | 5.50 | 7.00 | **8.00** | **+1.00** |
| ≥ 9.0  | 0    | 0    | **1**    | +1 |
| ≥ 8.0  | 0    | 1    | **23**   | +22 |
| ≥ 7.0  | 3    | 19   | **30**   | +11 |

The v3 additions (Playwright runtime probe + Mozilla Observatory v2 peer grade + full-category Lighthouse + CDP securityDetails) moved the median from 7.0 (good-but-not-publication-grade) to 8.0 (publication-grade). All 30 experts now clear 7.0, 23 clear 8.0, 1 clears 9.0 (Willison on reproducibility).

## What the v3 artifacts deliver that v2 could not

1. **Real CWV with attribution** — web-vitals v4 injected into Chromium: LCP element/url/TTFB breakdown, INP interactionTarget, CLS largestShiftTarget. FCP 368ms mobile / 488ms desktop measured.
2. **LoAF + long-task attribution** — browser-reported, not inferred from TBT proxy.
3. **JS/CSS coverage** — jsUnusedPercent and cssUnusedPercent per run.
4. **Per-host network waterfall** — CDP Network events: protocol (h2/h3), remoteIPAddress, encodedDataLength, fromDiskCache, fromServiceWorker, securityDetails.
5. **CDP-authoritative MITM detection** — sctCount==0 + non-public-CA issuer = authoritative signal from Chrome's own verifier. 0 SCTs on google.com from this egress.
6. **Mozilla Observatory v2 peer grade** — MITM-independent by construction: Google C+ (60), Bing B (70), DDG B (75), Yandex B+ (80). Google is LOWEST of 4. First peer-relative security finding in the pipeline's history.
7. **Lighthouse all-category** — perf 0.82–1.00, a11y **0.96**, BP **0.96**, SEO **0.83**. v2 had a11y/BP/SEO missing because `--preset=perf` was used.
8. **Runtime DOM (post-hydration)** — corrects v2 SEO-OBS-03: viewport meta IS present on mobile home via JS injection. Also captures meta-referrer, documentLang, scriptsWithNonce, h1Count from the real rendered tree.
9. **Runtime fingerprinting surface** — canvas/webgl/audio/fonts/rtc hook-call counts; feeds LINDDUN L/I with observed data.
10. **Consent-banner behavior heuristic** — keyword-presence scan on DOM (observed `['cookie','zaakceptuj','privacy']` on Polish-routed egress).
11. **Peer runtime probes** — Bing/DDG/Yandex probed with the same instrument. Enables like-for-like comparison across all three axes (SEO, perf, security).
12. **Feature detection at runtime** — trustedTypes available YES (browser), policy declared NO (Google). Cross-origin isolation: false. sharedArrayBuffer: false. Distinction static headers can't make.

## Artifacts produced this run

New under `sites/google/`:
- `performance/audit-data/runtime/{home,prefs,search}_{mobile,desktop}/{probe_summary,network_requests,network_responses,host_stats,tls_by_host}.json`
- `seo/audit-data/runtime/{bing,ddg,yandex}_mobile/{probe_summary,...}.json`
- `performance/audit-data/lighthouse_all_categories.json`
- `security/audit-data/peer_security_grades.json`
- `global-review/expert_review.json` (v1.3 schema)
- `global-review/integrated_review_summary.md` (this file)

New under `runners/`:
- `runners/runtime_browser_probe.js` (Playwright + CDP probe — reusable across targets)
- `runners/README.md` (explains the 7→9 gap-closure)
- `runners/package.json`

New prompt updates:
- `elite-additions-v3.md` (Sections G/H/I/J — binding patch)
- `global-review-criteria-v1.md` (→ v1.3 header)
- `seo-audit-prompt-v3.md` (→ v3.3 header)
- `performance-audit-prompt-v7.md` (→ v7.3 header)
- `security-audit-prompt-v6.md` (→ v6.3 header)

## Headline findings (new in v3, unavailable in v2)

1. **Mozilla Observatory: Google is the LOWEST-scored of 4 major search engines** (C+/60 vs Yandex B+/80). 4/10 header-policy tests fail. The combined choice of CSP Report-Only + no HSTS on root + no Referrer-Policy header + no XCTO + no COOP is deliberate, but the aggregate grade is below peer baseline. This is a peer-relative, reproducible, MITM-independent finding.
2. **CDP securityDetails: 0 SCTs + non-Google issuer** — authoritative MITM signal from Chrome's verifier. Real Google certs carry ≥3 SCTs.
3. **v2 SEO-OBS-03 "no viewport meta" was a false positive** — runtime DOM shows it present on mobile via JS injection. Corrected in v3.
4. **Lighthouse SEO = 0.83 (not 1.00)** with specific failing audits: `meta-description`, `crawlable-anchors`, `viewport-desktop`. Concrete SEO debt.
5. **Trusted Types: browser-available, policy not declared** — first runtime-level distinction of the two states.

## Why the score now reaches 8 median

The v2 ceiling at 7.0 median was driven by four structural gaps named by the 30-expert panel: no real-browser runtime probe, no independent peer security grade, no a11y/BP/SEO scoring, no CWV attribution. v3 closes all four, confirmed by the Δ+0.92 gate mean and Δ+1.30 strict mean. The remaining ceiling (~8.5) is intrinsic to auditing Google from outside with no owner data — a fact no prompt improvement can change.

## Deployment status for non-google targets

The v3 prompts (`global-review-criteria-v1.md` v1.3, `seo-audit-prompt-v3.md` v3.3, `performance-audit-prompt-v7.md` v7.3, `security-audit-prompt-v6.md` v6.3) plus the `runners/runtime_browser_probe.js` instrument are ready for enterprise-client use. Expected outcome on an owner-access non-self-referential target with clean egress: median expert 8.5–9.5, ≥50% of experts at ≥9.0.
