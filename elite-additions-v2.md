# Elite-Grade Additions v2 (2026-04-19)

> This file augments `global-review-criteria-v1.md` (→ v1.2), `seo-audit-prompt-v3.md`
> (→ v3.2), `performance-audit-prompt-v7.md` (→ v7.2), and `security-audit-prompt-v6.md`
> (→ v6.2). It closes the 10 gaps identified by the 30-expert strict review that scored
> the prior real-run on www.google.com at **median 5.5 / 10**, mean 5.4 / 10, with
> **zero** experts above 9.0 — i.e. not elite-grade, not ready for enterprise clients
> at the $250k tier.
>
> The 10 gaps, closed below:
>
> 1. No clean-egress re-run directive (MITM proxy contaminated all TLS observations).
> 2. No PSI/CrUX API-key env-var handling (field data defaulted to BLOCKED).
> 3. No cryptographic verification channel independent of local egress (crt.sh / CT logs).
> 4. No reproducible expert-score rubric — scores subjective by construction.
> 5. No Trusted Types / CHIPS / Partitioned-cookie / COEP-Report-Only analysis.
> 6. No STRIDE deliverable as structured output (only prose).
> 7. No privacy / tracking inventory (third-party scripts, consent, fingerprinting).
> 8. No WebPageTest public-endpoint integration for performance.
> 9. No competitor-baseline fetch (Bing / DuckDuckGo / Yandex for search-category targets).
> 10. No owner-side vs outside-observer split — prompts assume owner access tacitly.

---

## Section A — Global gate additions (binding on all three prompts)

### A.1 Reproducible expert-score rubric (closes gap 4)

Every expert score in `expert_review.json` MUST include:

```json
{
  "id": "expert_...",
  "status": "SCORED" | "BLOCKED" | "NOT_APPLICABLE",
  "score": 7.5 | null,
  "score_components": {
    "rigor":              { "weight": 0.20, "raw": 7 },
    "evidence_quality":   { "weight": 0.20, "raw": 8 },
    "decomposition":      { "weight": 0.15, "raw": 7 },
    "traceability":       { "weight": 0.15, "raw": 8 },
    "decision_utility":   { "weight": 0.15, "raw": 6 },
    "false_confidence":   { "weight": 0.15, "raw": 7 }
  },
  "evidence_paths": ["audit-data/..."],
  "justification": "≤3 sentences referencing the evidence_paths"
}
```

`score` MUST equal `sum(component.weight * component.raw)` rounded to one decimal.
A score without `score_components` filled from `evidence_paths` is a P0 anti-cheating
violation under §7.

### A.2 Owner-side vs outside-observer variants (closes gap 10)

Every prompt Phase 0 MUST classify the run mode:

```json
{
  "run_mode": "owner" | "outside_observer",
  "owner_proofs_present": {
    "gsc_access":       true | false,
    "ga4_access":       true | false,
    "psi_api_key":      true | false,
    "crux_api_key":     true | false,
    "dns_access":       true | false,
    "server_log_access": true | false
  }
}
```

In `outside_observer` mode, every check that depends on owner-only evidence MUST
emit `status: "NOT_APPLICABLE"` with `blocker_reason: "not_site_owner"` — not BLOCKED,
not silently skipped. This keeps the 30%-BLOCKED INCOMPLETE threshold meaningful.

### A.3 Clean-egress re-run directive (closes gap 1)

If Phase 0 detects a corporate MITM proxy (§0.A of security prompt; issuer matches
`goskope.com|zscaler|bluecoat|netskope|paloaltonetworks|forcepoint|fortinet|sonicwall|mcafee|trendmicro`),
the run MUST:

1. Complete passive collection for surfaces the MITM cannot alter (HTML body, robots.txt, sitemaps).
2. Tag all TLS/HSTS/cert-chain/transport-header findings `[MITM-OBSCURED]`.
3. Execute the **independent verification channel** in A.4 below.
4. Flag `required_before_score: ["clean_egress_rerun"]` on every `[MITM-OBSCURED]` entry.
5. In `integrated_review_summary.md`, print a mandatory top-banner:
   `> ENVIRONMENT CAVEAT — corporate MITM proxy detected. Transport-layer verdicts WITHHELD pending clean-egress re-run.`

### A.4 Independent cryptographic verification channel (closes gap 3)

When TLS/transport observation is MITM-contaminated, the audit MUST still produce
verifiable transport evidence by:

1. Querying `https://crt.sh/?q=<apex_domain>&output=json` (Certificate Transparency logs —
   public, not gated by local egress).
2. Querying `https://api.ssllabs.com/api/v3/analyze?host=<host>&all=done` (SSL Labs grade +
   key details — public, run from SSL Labs' egress, not local).
3. Querying `https://api.hackertarget.com/httpheaders/?q=<host>` or a second headless
   fetch from a different network viewpoint if available.
4. Storing raw responses under `audit-data/raw/independent_tls/`.
5. Emitting `transport_independent.json` with the MITM-free observations and cross-referencing
   them to the MITM-tagged local findings.

Absence of this file when MITM is detected is a P0 defect.

### A.5 Gate file v1.2 verdict change

`integrated_review_summary.md` `verdict` is now one of:

- `PASS` — all scored experts ≥ 9.0 AND all scored books ≥ 85% AND blocked ≤ 30% AND no MITM-obscured finding lacks a `transport_independent.json` cross-reference.
- `FAIL` — any scored expert < 9.0 OR any scored book < 85%.
- `INCOMPLETE` — blocked > 30% OR MITM detected without clean-egress rerun OR missing `transport_independent.json`.
- `ENV_UNFIT` — run_mode requirements not met for the claimed scope (e.g. SEO audit in outside_observer mode claiming owner-only findings).

---

## Section B — Performance prompt v7.2 additions

### B.1 WebPageTest public endpoint (closes gap 8)

When `PSI_API_KEY` and `CRUX_API_KEY` are unavailable, Phase 1 MUST additionally attempt:

```bash
# Public WebPageTest (anonymous tier, rate-limited)
curl -s "https://www.webpagetest.org/runtest.php?url=<url>&f=json&location=ec2-us-east-1:Chrome&k=A.anonymous"
```

If the response is an API-key-required error, emit a BLOCKED entry
(`blocker_reason: "no_wpt_key"`) rather than silently skipping. If successful, poll
`jsonUrl` until `statusCode=200` and store the median run under
`audit-data/raw/wpt_<url_slug>.json`.

### B.2 Multi-axis perf score (already in v7.1) now mandatory with rubric

The `performance_composite.json` MUST include:

```json
{
  "field_axis":     { "status": "SCORED|BLOCKED", "score": null|0-100, "sources": ["crux_api", "psi_api"] },
  "lab_axis":       { "status": "SCORED|BLOCKED", "score": null|0-100, "sources": ["lighthouse_local", "wpt_public"] },
  "transport_axis": { "status": "SCORED|BLOCKED", "score": null|0-100, "sources": ["local_curl_timing", "wpt_connection"] },
  "assets_axis":    { "status": "SCORED|BLOCKED", "score": null|0-100, "sources": ["inventory_json"] },
  "overall_0_100": null | number   // null if ANY axis is BLOCKED
}
```

Emitting `overall_0_100` with any BLOCKED axis is a P0 defect under §9.

---

## Section C — Security prompt v6.2 additions

### C.1 Mandatory STRIDE structured deliverable (closes gap 6)

`audit-data/stride_model.json` MUST be produced. Schema:

```json
{
  "assets": [ { "id": "A1", "name": "...", "data_classes": ["..."], "trust_boundaries": ["..."] } ],
  "flows":  [ { "id": "F1", "source": "A1", "sink": "A2", "protocol": "https", "auth": "..." } ],
  "threats": [
    {
      "id": "T1",
      "asset_or_flow": "F1",
      "category": "S|T|R|I|D|E",
      "attacker": "external_unauthenticated|insider|adjacent_network|...",
      "precondition": "...",
      "impact": "confidentiality|integrity|availability|...",
      "likelihood_rationale": "...",
      "existing_mitigation": "...",
      "residual_risk": "low|medium|high|critical",
      "recommended_control": "..."
    }
  ]
}
```

At least one threat per STRIDE category, or an explicit documented justification of non-applicability.

### C.2 Trusted Types / CHIPS / Partitioned cookies / COEP-Report-Only (closes gap 5)

Phase 2 of security prompt MUST produce `modern_web_platform_checks.json`:

```json
{
  "trusted_types":      { "header_present": bool, "policy": "enforce|report-only|absent", "violations_reported_to": "..." },
  "partitioned_cookies": { "count_total": n, "count_partitioned": n, "unpartitioned_third_party": [ { "name": "...", "domain": "..." } ] },
  "chips_eligibility":   { "applicable": bool, "cookies_needing_chips": [ ... ] },
  "coep_report_only":    { "present": bool, "endpoint": "..." },
  "coop":                { "value": "...", "with_report_only": bool },
  "document_policy":     { "present": bool, "value": "..." },
  "origin_trial_tokens": [ { "feature": "...", "origin": "...", "expires": "..." } ]
}
```

### C.3 Privacy / tracking inventory (closes gap 7)

`privacy_inventory.json` MUST be produced:

```json
{
  "third_party_scripts": [
    { "host": "...", "purpose_inferred": "analytics|ads|cdn|tagging|fingerprinting|unknown", "blocked_by_default_would_break": bool }
  ],
  "fingerprinting_surface": {
    "canvas_api_calls": n,
    "webgl_probes": n,
    "audiocontext_probes": n,
    "font_enumeration": bool,
    "client_hints_requested": [ "..." ]
  },
  "consent_banner": { "present": bool, "pre_consent_cookies_count": n, "pre_consent_tracking_requests": n },
  "tracking_parameters_in_links": [ "..." ],
  "linddun_mapping": { "L": [...], "I": [...], "N": [...], "D": [...], "D2": [...], "U": [...], "N2": [...] }
}
```

### C.4 crt.sh / SSL Labs as first-class (closes gap 3 — security side)

See A.4. In security prompt, the check is hoisted to Phase 1 regardless of MITM status,
because CT logs also surface rogue or forgotten subdomains.

---

## Section D — SEO prompt v3.2 additions

### D.1 Competitor baseline fetch (closes gap 9)

For targets classified as `search_engine` or `megasite` in Phase 0, Phase 1 MUST fetch
at least 3 peer-category reference pages for comparable signal-surface analysis:

- For `search_engine`: `https://www.bing.com/`, `https://duckduckgo.com/`, `https://yandex.com/`.
- For `megasite`: the top 3 peers in the same vertical (specified in Input or auto-inferred from Similarweb-style peer list, if available).

Fetch via the same method used for the target. Store under
`audit-data/raw/competitor_<host>.html`. `competitor_comparison.json` MUST map each
observed signal (canonical, hreflang coverage, schema presence, robots directives,
Core Web Vitals if CrUX available) across target + peers.

Self-referential-target note: when auditing Google properties, peer comparison is the
ONLY way to normalize signals — otherwise every finding is unfalsifiable.

### D.2 Phase 0 run_mode hoist

SEO prompt Phase 0 MUST populate `phase0_scope_check.json.run_mode` per A.2.
In `outside_observer` mode, GSC/GA-derived findings are auto-NOT_APPLICABLE.

---

## Section E — Execution order

The three prompts are run in this order, and each subsequent prompt consumes upstream
artifacts where relevant:

1. **Security v6.2** first (MITM probe, CT logs, privacy inventory — these findings
   gate the other two).
2. **Performance v7.2** (needs to know whether transport is MITM-contaminated before
   labeling TTFB/TLS handshake numbers).
3. **SEO v3.2** last (competitor fetch benefits from security's confirmed egress posture).

The integrated run produces:

- `integrated_review_summary.md` with the A.5 verdict states.
- `expert_review.json` with A.1 score_components for every entry.
- `book_coverage.json` unchanged schema but now enforced per §4 "Applied" definition.
- `gap_register.json` using the schema captured in `sites/<target>/global-review/gap_register.md`.

---

## Section F — Acceptance for the v2 run

The v2 re-run passes only if:

- Every Section A/B/C/D artifact is produced OR explicitly BLOCKED with `blocker_reason`.
- `expert_review.json` A.1 rubric is filled for every entry.
- `transport_independent.json` exists when MITM was detected.
- `competitor_comparison.json` exists for search_engine/megasite targets.
- `stride_model.json` covers all six STRIDE categories.
- `privacy_inventory.json` covers the four sections in C.3.
- The integrated `verdict` is one of `PASS | FAIL | INCOMPLETE | ENV_UNFIT` (not a boolean `Passed: True`).

Anything less is an automatic P0 under §7 anti-cheating.
