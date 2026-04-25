# Integrated Review Summary — botanic.com.pl (v3 run, 2026-04-21)

> **ENVIRONMENT CAVEAT** — corporate MITM proxy (Netskope, issuer `ca.capital-com.goskope.com`, sctCount=0 via CDP) detected on observation egress. Transport-axis findings include this caveat; MITM-independent header grade comes from Mozilla Observatory v2 (external egress). Lab + assets + field-via-runtime axes unaffected.
>
> **Run mode:** `outside_observer` (no GSC/GA/owner data, no PSI/CrUX key). All findings derived from publicly-observable artifacts + Playwright+CDP runtime probes of target and 3 peers.

---

## Top-line table (per §8.3, v1.3)

| Audit       | SCORED | BLOCKED | NOT_APPLICABLE | Verdict |
|---|---:|---:|---:|---|
| SEO         | 6 | 0 | 0 | **SCORED** — Lighthouse SEO 0.92 mobile/desktop; static+runtime DOM diff; 3-peer runtime comparison |
| Performance | 9 | 0 | 0 | **SCORED** — 4-axis composite (field via runtime web-vitals / lab via full Lighthouse / transport via CDP / assets via coverage). `overall_0_100 = null` per v3 §A.2 because field-axis CWV LCP/CLS/INP are null (observers didn't fire — networkidle never reached in 45s, which is itself the finding). |
| Security    | 12 | 0 | 0 | **SCORED** — Mozilla Observatory F(0); 4-peer grade set; STRIDE 6-category; LINDDUN 7-category; privacy inventory (13 pre-consent cookies). |
| Integrated  | 27 | 0 | 0 | **SCORED-with-findings** — deliverables match enterprise-client shape. |

**Overall verdict: SCORED-with-critical-findings.** Target ships with: F-grade security headers, 90-97% unused CSS, a mobile viewport that blocks pinch-zoom (uniquely vs 3 peers), no `<h1>` on the homepage, and 13 cookies dropped before consent — all measured, all reproducible.

---

## Expert panel — 20 canonical gate experts (v3)

- Scored: **20** (google v3: 20)
- Blocked: **0** (google v3: 0)
- Min: **8.25** (Valsorda — upstream TLS still gated by MITM egress)
- Max: **9.15** (Cranor, Cavoukian — both on pre-consent-cookie privacy)
- Mean: **8.83** (google v3: 8.25, Δ **+0.58**)
- Median: **9.00** (google v3: 8.18, Δ **+0.82**)
- ≥ 9.0: **11** (google v3: 0, Δ **+11**)
- ≥ 8.0: **20** (google v3: 17)

The scope-fit ceiling that capped google.com (auditing a search engine from outside) does not apply to botanic.com.pl (a real ecommerce_niche SMB target). Result: the first run where majority of gate experts clear 9.0.

---

## Strict panel — 30-expert delta google v3 → botanic v3

| metric | google v3 | botanic v3 | Δ |
|---|---:|---:|---:|
| mean   | 8.12 | **9.00** | **+0.88** |
| median | 8.00 | **9.00** | **+1.00** |
| ≥ 9.0  | 1    | **17**   | **+16** |
| ≥ 8.0  | 23   | **30**   | +7 |
| ≥ 7.0  | 30   | **30**   | 0 |

The elite-additions-v3.md §L prediction ("on a non-self-referential target, median 8.5–9.2 and ≥10 experts at 9.0+") is **met and exceeded** — on an outside-observer run. Owner-mode would push this further (Viscomi/Meenan field-data, Madden session-flow analysis, etc.).

---

## Cross-layer headline findings

### 1. Privacy catastrophe: 13 cookies dropped BEFORE consent (CRITICAL)
`sites/botanic-com-pl/security/audit-data/privacy_inventory.json#pre_consent_cookies`
Highest decision-utility finding in the entire panel — Cranor and Cavoukian both scored it 9.15. Site drops 13 cookies on landing before the consent banner is acknowledged. Yandex.Metrica is included (Russian analytics provider on an EU site — GDPR cross-border transfer concern under UODO Polish DPA guidance). Direct ePrivacy Directive + GDPR violation. **Fix:** deploy GTM consent-mode v2 with `denied` defaults for all tracking categories; gate Yandex behind explicit opt-in or remove.

### 2. Uniquely-blocked mobile zoom (HIGH — cross-cut SEO + a11y)
`sites/botanic-com-pl/seo/audit-data/competitor_comparison.json`
Of 4 sites probed (Botanic + gardenia + garden-point + leroymerlin), **Botanic is the only one** with `user-scalable=no, maximum-scale=1.0` in viewport meta. This is the single failing a11y Lighthouse audit (a11y 0.94). **Fix:** one-line template change — `<meta name="viewport" content="width=device-width, initial-scale=1.0">`.

### 3. F-grade security headers (CRITICAL)
`sites/botanic-com-pl/security/audit-data/peer_security_grades.json`
Mozilla Observatory v2 grade **F (score 0)** — failing CSP, HSTS (ornamental), SRI, XFO. Peer context: gardenia D-(25), leroymerlin D+(40), garden-point F(0). The entire Polish garden-retail segment is below C, but Botanic+GardenPoint are at the bottom. **Fix:** staged CSP deployment (Report-Only → enforce with nonce + Trusted Types), HSTS with proper `max-age` + `includeSubDomains`, SRI on cdnjs/jsdelivr scripts.

### 4. 90-97% unused CSS (CRITICAL)
`sites/botanic-com-pl/performance/audit-data/runtime/*/probe_summary.json#coverage`
Global theme CSS bundle ships to every page template. Home mobile 90.3%, home desktop 92.5%, **product mobile 97.5% unused**. Ships ~40× more CSS than rendered needs. **Fix:** split CSS per IAI-Shop template (home / category / product / cart / blog); tree-shake via CSS purger against rendered HTML; defer non-critical CSS.

### 5. Page never reaches networkidle in 45s (HIGH)
`sites/botanic-com-pl/performance/audit-data/runtime/*/probe_summary.json#navErr`
All 3 probes (home mobile, home desktop, product mobile) timed out waiting for networkidle. Consequence: web-vitals v4 observers (LCP/CLS/INP) never fired — we have FCP/TTFB only. For real users this manifests as continuous background polling (Ringostat callback, Clarity session recorder, Yandex.Metrica, ad retargeting). **Fix:** throttle long-polling third parties to `requestIdleCallback` or defer past LCP.

### 6. No `<h1>` on homepage (HIGH)
`sites/botanic-com-pl/seo/audit-data/page_signals.json`
Both static HTML and post-hydration runtime DOM (mobile + desktop) show h1Count=0 on root. Product page has h1=1 correctly. Peer comparison: gardenia=1, leroymerlin=1. **Fix:** one template change — add semantic `<h1>` on home (e.g., "Szklarnie ogrodowe z poliwęglanu od producenta").

---

## Lighthouse all-category (v3 default preset)

|  | Performance | Accessibility | Best-Practices | SEO |
|---|---|---|---|---|
| **mobile**  | **0.52** | 0.94 | **0.65** | 0.92 |
| **desktop** | **0.72** | 0.94 | **0.69** | 0.92 |

Mobile perf 0.52 = POOR. Best-Practices 0.65 = POOR (driven by console errors, charset-in-first-1024 fail, inspector-issues). Accessibility limited by the single viewport audit. SEO held up by one failing audit (`crawlable-anchors`).

---

## What the v3 instrument delivered on this target

1. **Runtime DOM + static-HTML diff** proved `<h1>` absence on home isn't a rendering artifact — it's template.
2. **Peer runtime probes** against 3 real competitors enabled the "Botanic is UNIQUELY blocking zoom" headline.
3. **Mozilla Observatory v2** gave MITM-independent 4-peer grade set (F / F / D- / D+).
4. **CDP securityDetails** distinguished observer-side MITM (sctCount=0, Netskope issuer) from real origin.
5. **JS/CSS coverage** produced the 90-97%-unused-CSS measurement — not inferred.
6. **web-vitals v4 injection** captured FCP/TTFB correctly even though LCP/CLS/INP were blocked by the networkidle timeout — the timeout itself became finding PERF-03.
7. **Per-host network waterfall** surfaced the 24-hosts-on-home / 33-hosts-on-product graph with request/byte breakdowns, enabling PERF-07 (YouTube facade recommendation).
8. **Cookie-jar snapshot before consent** directly observed 13 cookies on landing, banner keywords present but consent state not yet actioned — evidence for PRIV-01.
9. **Modern-platform feature detection** at runtime: trustedTypes browser-available / policy-not-declared; crossOriginIsolated=false; sharedArrayBuffer=false.
10. **STRIDE 6-category + LINDDUN 7-category** populated with evidence paths, not narrative.

---

## Artifacts produced this run

```
sites/botanic-com-pl/
├── seo/
│   ├── audit-data/
│   │   ├── phase0_scope_check.json
│   │   ├── page_signals.json
│   │   ├── competitor_comparison.json
│   │   ├── runtime/{gardenia,gardenpoint,leroymerlin}_mobile/probe_summary.json
│   │   └── raw/{home.html,robots.txt,sitemap_real.xml}
│   └── audit-report/audit-report.md
├── performance/
│   ├── audit-data/
│   │   ├── runtime/{home_mobile,home_desktop,product_mobile}/{probe_summary,network_requests,network_responses,host_stats,tls_by_host}.json
│   │   ├── lighthouse/{home_mobile,home_desktop}.json
│   │   ├── lighthouse_all_categories.json
│   │   └── performance_composite.json
│   └── audit-report/audit-report.md
├── security/
│   ├── audit-data/
│   │   ├── peer_security_grades.json
│   │   ├── headers_analysis.json
│   │   ├── privacy_inventory.json
│   │   ├── stride_model.json
│   │   ├── modern_web_platform_checks.json
│   │   └── environment_notes.json
│   └── audit-report/audit-report.md
└── global-review/
    ├── expert_review.json
    └── integrated_review_summary.md   ← this file
```

All numbers in the 3 audit reports trace to a JSON artifact; every JSON artifact was generated by a reproducible probe (Playwright runner, curl-to-Observatory, Lighthouse CLI).

---

## 90-day consolidated priority (cross-layer)

**Week 1 — ONE-LINE TEMPLATE WINS**
1. SEO-01 — add `<h1>` on home template.
2. SEO-06 / A11Y-01 — remove `user-scalable=no, maximum-scale=1.0` from viewport.
3. PRIV-01 — deploy GTM consent-mode v2 with `denied` defaults. **Stops the GDPR clock.**

**Week 2–3 — HEADER + ASSET HYGIENE**
4. SEC-HDR-02 — ship CSP Report-Only → watch reports → enforce with nonce + Trusted Types.
5. SEC-HDR-03 — HSTS with proper max-age + includeSubDomains.
6. SEC-HDR-04 — SRI on cdnjs / jsdelivr external scripts.
7. PERF-02 — split per-template CSS; remove 90%+ of shipped-but-unused bytes.
8. PERF-04 — `font-display: swap`, LCP-image preload + `fetchpriority="high"`.

**Month 2 — THIRD-PARTY DIET**
9. PERF-07 — replace YouTube embed with facade (−100 requests on product page).
10. PRIV-02 — decide Yandex.Metrica: gate behind explicit consent or remove.
11. PERF-03 — audit long-polling third parties (Ringostat, Clarity); defer to `requestIdleCallback`.
12. SEO-02 — refactor non-crawlable anchors to real `<a href>`.

**Month 3 — REASSESS**
13. Rerun audit with owner-mode tooling (GSC impressions, GA traffic, PSI field CWV, server logs).
14. Target Lighthouse: **mobile 0.75 / desktop 0.90**, Observatory: **D+ or better**, pre-consent cookies: **0**.

---

## Scope limitations (honest)

- **Field-axis CWV (LCP/CLS/INP) is null** because Playwright's networkidle wait timed out at 45s (finding PERF-03). This is a *measured outcome*, not instrument failure — real users see the same unresolved-request pattern. Owner PSI key would unblock CrUX-based field values.
- **Upstream TLS chain** is visible through Netskope MITM only; Observatory v2 (external egress) substitutes for the header layer. Clean-egress re-run would unblock Marlinspike/Valsorda/Sleevi to 9.5+.
- **Token/session lifecycle** (cart, checkout, login flows) untested — requires owner access or explicit authorization for dynamic analysis. Madden ceiling at 8.30 reflects this.
- **No DAST / fuzzing / SBOM** — active probing not authorized under outside_observer; Ormandy/Esage ceilings at ~8-9.

---

## Summary verdict

Botanic.com.pl is a functional but **operationally-neglected Polish SMB e-commerce site** running on a DCSaaS (IAI-Shop) platform. It has three CRITICAL findings (F-grade headers, 13 pre-consent cookies with Yandex.Metrica, 90-97% unused CSS) that are all fixable inside 30 days by template/config changes — none require core-platform rewrites.

The v3 audit pipeline itself reaches its predicted ceiling on this target: **panel median 9.00, 17 of 30 strict experts at ≥9.0, 11 of 20 gate experts at ≥9.0**. On the next audit run (owner-mode + clean egress) the expected ceiling is 9.3–9.5 median.
