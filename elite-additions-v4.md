# Elite-Grade Additions v4 (2026-04-21, post-strict-30-expert review of botanic.com.pl v3 run)

> This file extends `global-review-criteria-v1.md` (→ v1.4),
> `seo-audit-prompt-v3.md` (→ v3.4), `performance-audit-prompt-v7.md` (→ v7.4),
> `security-audit-prompt-v6.md` (→ v6.4), plus new `accessibility-audit-prompt-v1.md` (v1.0).
>
> **Why v4 exists.** The v3 pipeline reached **median 7.5 on a strict 30-expert
> panel** (Meenan, Ormandy, Sutton, Ray, Valsorda, Schrems, Shostack, Luu, Evans,
> Splitt, Pickering, Nielsen, Weiss, Osmani et al.). Seven recurring pushbacks
> capped the ceiling:
>
> 1. **Accessibility is formal.** Lighthouse a11y 0.94 was accepted as "audit".
>    No axe-core per-template, no WCAG 2.2 matrix, no screen-reader walkthrough,
>    no heuristic evaluation, no inclusive-design pattern check.
> 2. **Passive-only.** Zero active testing — no input fuzzing, no endpoint
>    enumeration, no payload capture, no auth-flow exercise. Ormandy: "amateur-hour".
> 3. **n=1 measurement.** Single-run Playwright produces point estimates with
>    no variance. p50/p75/p95 and CI bands absent. Meenan: "not WPT-grade".
> 4. **CWV attribution lost.** networkidle 45s timeout left LCP/CLS/INP null,
>    blocking fix prioritization. No fallback wait strategy tried.
> 5. **E-E-A-T not audited** — the biggest ecommerce-SEO zone since 2022.
>    Author bios, trust signals, reviews schema, return policy, credentials.
> 6. **Threat model = STRIDE checklist, not model.** No DFD, no trust
>    boundaries, no data-at-rest/in-transit split.
> 7. **Template coverage shallow.** Home + 1 product. No category pages, no
>    filtered listings (IAI-Shop infinite-URL trap), no cart, no checkout flow.
>
> v4 closes these. Each section below makes the fix **mandatory** for an
> applicable target unless the run mode (`outside_observer` vs `owner_access`)
> makes it infeasible — in which case the artifact MUST record `BLOCKED`
> with cause, not silently omit.

---

## Section K — Accessibility audit (mandatory, standalone)

### K.1 Mandatory artifacts

Per URL × form-factor (template coverage per §R):

```
audit-data/a11y/<slug>_<ff>/
  axe_core_violations.json      # axe-core 4.x serious+critical+moderate
  wcag22_matrix.json            # 86 WCAG 2.2 SC × pass/fail/not-tested
  heuristic_eval.json           # Nielsen 10 heuristics, scored 1-5
  inclusive_patterns.json       # Heydon Pickering checklist (motion, color-scheme, focus-visible, skip-links)
  screen_reader_trace.json      # heading outline + landmark order + first-10-announcements (from aria-live snapshot)
  contrast_report.json          # per-element computed contrast ratios
```

### K.2 axe-core execution

Inject axe-core 4.10+ into Playwright context, run with ruleset `wcag21a,wcag21aa,wcag22aa,best-practice`. Record every `impact=serious|critical` as a P0/P1 finding respectively. `moderate` rolls up to a category count.

**Threshold:** ≥ 1 serious = audit FAILS the a11y gate regardless of Lighthouse a11y score.

### K.3 WCAG 2.2 coverage matrix

For every Success Criterion in WCAG 2.2 (A + AA, 86 SCs total) emit one of: `PASS | FAIL | NOT_TESTED | NOT_APPLICABLE`, with evidence path. **No SC may be silently `NOT_TESTED` without cause recorded.**

### K.4 Nielsen 10 heuristics (NN/g)

For each heuristic (visibility of status, match-real-world, user control, consistency, error prevention, recognition, flexibility, minimalist design, error recovery, help/documentation) emit a 1-5 score with 1-sentence rationale. Zero-scored heuristics block the gate.

### K.5 Screen-reader walkthrough (automated approximation)

- Heading outline extraction (Runtime DOM `h1..h6` order)
- Landmark role enumeration (`main`, `nav`, `banner`, `contentinfo`, `complementary`, `form`)
- First-10 announcements simulation (aria-live, aria-label, alt text of first 10 focusable elements in DOM order)

Full screen-reader (NVDA/JAWS/VoiceOver) manual pass is `owner_access`-tier; `outside_observer` MAY accept the automated approximation but MUST label it as such.

### K.6 Inclusive-design pattern check (Pickering)

Boolean matrix for:
- `prefers-reduced-motion` honored
- `prefers-color-scheme` supported
- `focus-visible` styled (not `outline: none`)
- skip-links present + target exists
- motion / autoplay / parallax respects preference
- text-resize to 200% without horizontal scroll
- captions / transcripts for video (esp. YouTube facades)

### K.7 Contrast audit

For every visible text node: computed foreground/background → contrast ratio → WCAG 1.4.3 / 1.4.11 pass/fail. Any fail on body copy is P0.

---

## Section L — Measurement variance and p75 (mandatory for lab + runtime)

### L.1 Minimum run count

| Artifact | Min runs | Reported metric |
|---|---:|---|
| Lighthouse per URL × form-factor | **5** | p75 perf + p75 CWV subset |
| Playwright runtime probe | **3** | median + IQR for each CWV, coverage, navTiming |
| WebPageTest (when reachable) | **3** | median + p75 over 9 runs (WPT default = 3 first-view×3 reps) |

### L.2 Reported statistics

Every metric in `performance_composite.json` gains sibling fields:
```json
"FCP": { "value": 848, "unit": "ms", "p50": 848, "p75": 962, "p95": 1120, "n": 3, "sigma_pct": 6.8 }
```

### L.3 Variance thresholds

- σ/median > 20% → flag `high_variance=true`, re-run with +2 samples
- range > 3× median → reject, investigate (probable cold-cache vs warm-cache mix)

### L.4 WebPageTest filmstrip

When WPT is reachable (anonymous API or owner key), produce `filmstrip.png` + `speedindex_from_video` (Meenan-grade). Otherwise record `BLOCKED: wpt_unreachable`.

---

## Section M — networkidle fallback strategy (CWV rescue)

### M.1 Escalation ladder

The runtime probe MUST attempt CWV capture via this ladder and record which tier succeeded:

| Tier | Strategy | Timeout |
|---|---|---|
| 1 | `networkidle` | 45 s |
| 2 | `load` + 10 s idle via `requestIdleCallback` | +15 s |
| 3 | `domcontentloaded` + 25 s hard wait | +25 s |
| 4 | PerformanceObserver with `buffered: true` read at 30 s post-DCL | +30 s |
| 5 | Explicit LCP-candidate polling (`PerformanceObserver('largest-contentful-paint')` snapshots every 2 s) | +30 s |

`probe_summary.cwv_capture_tier` records the highest tier reached. **`null` CWV is acceptable only after all 5 tiers fail** — and that itself is P0 finding `PERF-NETIDLE-UNREACHABLE`.

### M.2 LCP element identification

When LCP fires, capture:
- `element.tagName`, `element.src` or `element.textContent.slice(0,80)`
- `element.getBoundingClientRect()` (for above-fold verification)
- `resourceTiming.initiatorType`

Without this, priority-hints / preload recommendations are unsupported and MUST NOT be emitted.

---

## Section N — Active security testing (opt-in, scoped)

### N.1 Authorization gate

Active testing requires one of:
- `run_mode = owner_access` with written authorization in `audit-data/scope_authorization.md`
- Explicit `--allow-active-testing` flag + `OUT_OF_SCOPE_EXCLUSIONS.md` listing untouchable endpoints

Without authorization: security audit runs **passive-only** and `expert_review.json` MUST flag Ormandy/Zalewski ceilings at ≤ 7.5 with cause.

### N.2 Minimum active suite (when authorized)

```
audit-data/active/
  zap_baseline.json             # OWASP ZAP baseline (passive + spider, no attack)
  zap_full.json                 # ZAP full scan (authorized only)
  input_fuzz.json               # Public forms: XSS/SQLi/SSTI/path-traversal primitives
  endpoint_enum.json            # From HTML + JS + sitemap + robots + common paths
  auth_flow_trace.json          # Session cookie scope, CSRF, logout, privesc
  payload_capture.json          # Raw request bodies sent to 3rd-party analytics (Schrems-grade)
```

### N.3 Payload capture for privacy (Schrems II grade)

For each 3rd-party tracking request, capture:
- Full URL with query string
- Request body (POST) decoded
- Cookie values sent
- Identifier categorization (stable-id / session-id / hashed-pii / clear-pii)

This feeds GDPR Art.44 cross-border transfer analysis with real data, not host-name assertions.

### N.4 SBOM + CVE scan

Runtime-probe asset list → `sbom.json` (script src + CSS src + inline script hashes). Cross-reference against OSV.dev / GHSA / npmjs advisory db → `cve_exposure.json`. Every known-vulnerable dep is a named finding.

---

## Section O — Threat model (DFD-based, not checklist)

### O.1 Mandatory artifacts (replaces v6.2's flat `stride_model.json`)

```
audit-data/threat_model/
  dfd.mermaid                   # Data Flow Diagram in Mermaid
  trust_boundaries.json         # Each boundary named, crossing flows enumerated
  asset_inventory.json          # Data at rest + in transit + in process, per asset
  stride_per_element.json       # STRIDE applied per DFD element, not per category
  attack_trees.json             # Top 5 attacks as trees (per Shostack)
  mitigations.json              # Per threat: mitigation + residual-risk score
```

### O.2 DFD rigor

- External entities, processes, data stores, data flows (distinct shapes)
- Every flow crosses ≥ 0 trust boundaries, each boundary explicitly named
- `dfd.mermaid` MUST render — validated in CI

### O.3 Asset inventory

For each identified asset (customer PII, session tokens, product catalog, CMS creds):
- storage location (browser cookie / localStorage / backend DB — inferred OK, marked inferred)
- transit encryption (TLS version on observed flows)
- processing location (1st-party / 3rd-party host)
- regulatory class (PII / SPI / payment / health / none)

---

## Section P — Privacy data-lifecycle and LINDDUN severity weighting

### P.1 Cookie / storage lifecycle

For every cookie + localStorage + sessionStorage key observed:
```json
{
  "name": "_ga",
  "first_set_at": "pre_consent | post_consent | post_interaction",
  "max_age_s": 63072000,
  "scope_domain": ".botanic.com.pl",
  "purpose_declared": "analytics",
  "purpose_observed": "analytics + retargeting",
  "deletion_path_tested": false,
  "dsr_mechanism": "unknown",
  "cross_border_destination": "US"
}
```

`deletion_path_tested` and `dsr_mechanism` require owner access (log in, trigger "delete my account", verify cookie + backend state). `outside_observer` may set them to `"unknown"` but MUST emit a finding naming the gap.

### P.2 LINDDUN harm-weighted

Each of 7 LINDDUN categories gets a harm tree with leaves scored 1-5 (probability × impact). `linddun_severity.json` replaces the flat `linddun_mapping.json` from v6.2. Composite severity per category drives fix priority.

---

## Section Q — E-E-A-T audit for ecommerce (SEO, mandatory on `ecommerce_*` targets)

### Q.1 Mandatory artifacts

```
audit-data/eeat/
  author_bios.json              # Per content page: author declared? bio link? credentials?
  trust_signals.json            # Return policy / warranty / contact / business address / VAT ID / regulatory reg#
  reviews_schema.json           # Product + AggregateRating present? Fake-review guardrails?
  credentials_evidence.json     # Manufacturer certs / ISO / industry association membership
  about_page_depth.json         # About-us structure: team / history / mission / physical presence
  ymyl_risk.json                # Is niche YMYL-adjacent? (e.g., greenhouses = construction safety)
  competitor_eeat_matrix.json   # Same table across ≥ 3 peer ecommerce targets
```

### Q.2 Threshold

Any ecommerce target without: (declared manufacturer OR vendor VAT ID) AND (return policy page) AND (Product + AggregateRating schema) AND (physical business address) → P1 finding `SEO-EEAT-TRUST-THIN`.

### Q.3 Niche YMYL gradient

Greenhouses, DIY construction, child equipment, supplements → adjacent to YMYL even if not classic YMYL. Document the gradient.

---

## Section R — Template coverage (replaces v3.3's "home + 1 product")

### R.1 Minimum template set per audit

| Target type | Required templates |
|---|---|
| `ecommerce_*` | home · category · **filtered category** (≥2 filters applied) · product · cart · search-results · checkout (up to payment, no submit) · login · 404 · blog-or-info |
| `news_media` | home · section · article · tag · author · archive · 404 |
| `corporate` | home · services · about · contact · legal · 404 |
| `search_engine` | home · SERP · preferences · knowledge-panel if present · 404 |

Outside_observer may omit checkout body if account creation required, but MUST probe up to the login wall.

### R.2 Filtered-listing canonicalization (IAI-Shop / Shopify / Magento trap)

On the filtered template: check canonical, check robots meta, check parameter-handling signals. Emit `SEO-FACET-DUP` when faceted URLs are self-canonical + indexable.

---

## Section S — Diagrams mandatory (Evans-grade)

Every audit-report.md MUST include, inline or linked:

1. **Waterfall screenshot / Mermaid sequence** for the primary URL (performance)
2. **DFD diagram** (security, from §O)
3. **Heading outline** visualization (a11y, nested list)
4. **Cookie timeline** gantt-style (privacy, showing pre-consent vs post-consent drops)
5. **Peer-comparison chart** (bar or radar, ≥ 3 peers)

All must be reproducible from JSON + a single script. No hand-drawn screenshots unless marked as such.

---

## Section T — Implementation cost estimates (Orosz-grade)

Every finding emitted to `audit-report.md` MUST carry:

```yaml
effort_h: 2            # dev-hours, p75 estimate
risk_rollback: low     # low|medium|high
blocked_by: []         # list of other findings that must ship first
owner_team: frontend   # frontend | backend | devops | legal | content
```

The executive summary aggregates `effort_h` into a 30/60/90-day capacity plan, not an unordered wishlist.

---

## Section U — Binding update to existing sections

- §A.1 rubric unchanged; panels re-run against v4 artifacts.
- §A.5 PASS verdict now requires K + L + M + R minima, plus (N OR passive-only-declared) + (O + P) + (Q if ecommerce).
- `overall_0_100` remains `null` if any of the above are BLOCKED without recorded cause.
- `expert_review.json` schema adds `panel_strict_30` alongside `panel_gate_20`; a run whose strict panel median < 8.0 cannot claim `elite-grade: true`.

---

## Section V — Regression guardrails

Three things v3 did RIGHT that v4 must not lose:

1. **CDP sctCount-based MITM detection** (authoritative for observer-side).
2. **Mozilla Observatory v2 peer-relative grade** (MITM-independent by construction).
3. **Playwright + web-vitals v4 injection** (real-user-attribution envelope).

v4 adds rigor on top, does not replace these.

---

## Section W — Expected ceiling on v4

| Target profile | Strict-30 median projection |
|---|---:|
| `outside_observer` + MITM egress | 7.8 – 8.3 |
| `outside_observer` + clean egress | 8.2 – 8.6 |
| `owner_access` + clean egress | 8.7 – 9.3 |
| `owner_access` + clean egress + active-testing authorized | 9.1 – 9.5 |

The v3 botanic run landed at strict-30 median 7.5. v4 targets 8.5+ on the same target with the same run mode.
