# Elite-Grade Additions v1 (2026-04-23, post-547-item-coverage rollup on botanic.com.pl v4 run)

> This file supersedes `elite-additions-v4.md` and extends
> `global-review-criteria-v1.md` (→ v1.5),
> `seo-audit-prompt-v3.md` (→ v3.5),
> `performance-audit-prompt-v7.md` (→ v7.5),
> `security-audit-prompt-v6.md` (→ v6.5),
> `accessibility-audit-prompt-v1.md` (→ v1.1).
>
> **Why v1 exists.** The v4 pipeline raised strict-30 median from 6.50 (v3) to
> 8.25, but a meta-audit against a pinned 547-item canonical universe (SEO 100 +
> Perf 171 + Sec 150 + A11y 126) showed v4 as-run on botanic.com.pl covered
> **~43% weighted** in outside_observer + passive mode. Three root causes capped
> delivered coverage below the prompt-ceiling:
>
> 1. **Delivery-fidelity drift (~9 pp on SEO).** The v4 prose-only prompt
>    mentioned gates (§K, §M, §O, §P, §Q, §R, Big-5, cannibalization, QRG,
>    writing quality, topical coverage, schema @id graph) that the LLM
>    silently dropped at build time because they were advisory prose, not
>    machine-enforced blockers.
> 2. **Book-coverage-footer theatre.** "Applied Zalewski 95%, HPBN 92%,
>    Art of SEO 92%" reduced under scrutiny to 1-2 regex rules per book.
> 3. **Probe-vs-Lighthouse throttling mismatch.** Probe LCP 408 ms vs LH LCP
>    9 680 ms on the same URL = 24-30× gap, because the probe ran unthrottled.
>
> v1 fixes all three with machine-enforced gates (§X), a single per-run
> coverage-declaration artifact (§Y), evidence-map tables that replace
> book-coverage footers everywhere (§Z), and a policy that **every external
> call must go through `tools/open_sources_fetchers.py` using open-internet
> data only** (§AA).
>
> **User constraint (2026-04-23 — binding for all v1 runs):**
> Implement everything using only **open internet data and sources**. No
> owner-private inputs. No paid API keys. No keys the public cannot obtain.
> Anything the v4 rollup classed as owner- or paid-only is either replaced
> with an open equivalent or transparently declared BLK-OWNER in
> `coverage_self.json` — never silently dropped.
>
> **Mode ceilings under the open-sources constraint:**
>
> | Mode | Weighted-coverage ceiling |
> |---|---:|
> | v4 as-run on botanic (outside_observer + passive) | ~43% |
> | v1 outside_observer + open-sources | **~65%** |
> | v1 outside_observer + §N active-testing opt-in | ~72% |
> | v1 owner-mode (future, BLK-OWNER items unblocked) | ~86% |
>
> v1 targets delivered coverage **~60% weighted** on botanic (vs v4's 43%)
> and strict-30 median **≥ 8.6** (vs v4's 8.25). Delivery-fidelity ratio
> (delivered ÷ prompt-ceiling) **0.85 → ~0.97** via §X.

---

## Section X — Hard JSON gate blockers (the biggest lever in v1)

### X.1 Principle

In v4 every gated section was described in prose. A single prompt could ship a
report that silently skipped Big-5, cannibalization, or QRG without the LLM
refusing. v1 inverts this: **every gated section declares a typed JSON artifact
path, and `tools/gate_check.py` refuses to let the runner emit the final report
while any mandatory artifact is missing, unparseable, or schema-invalid.**

### X.2 The gate registry

The authoritative list of mandatory artifacts lives in
`tools/gate_check.py::GATES`. For v1, the blocking gates are:

| Domain | Artifact (under `audit-data/`) | Schema (under `schemas/`) | Blocking in |
|---|---|---|---|
| cross | `mode_declaration.json` | `mode_declaration.schema.json` | all modes |
| cross | `coverage_self.json` | `coverage_self.schema.json` | all modes |
| perf | `perf/field_cwv.json` | `field_cwv.schema.json` | all modes |
| seo | `seo/big5_table.json` | `big5_table.schema.json` | all modes |
| seo | `seo/cannibalization.json` | `cannibalization.schema.json` | all modes |
| seo | `seo/qrg_ratings.json` | `qrg_ratings.schema.json` | all modes |
| seo | `seo/writing_quality.json` | `writing_quality.schema.json` | all modes |
| seo | `seo/topical_coverage.json` | `topical_coverage.schema.json` | all modes |
| seo | `seo/schema_id_graph.json` | `schema_id_graph.schema.json` | all modes |
| seo | `seo/rich_results_eligibility.json` | `rich_results_eligibility.schema.json` | all modes |
| seo | `seo/wayback_history.json` | `wayback_history.schema.json` | advisory |
| seo | `seo/cc_crawl_snapshot.json` | `cc_crawl_snapshot.schema.json` | advisory |
| security | `security/sbom_probe.json` | `sbom_probe.schema.json` | all modes |
| security | `security/cve_exposure.json` | `cve_exposure.schema.json` | all modes |
| security | `security/waf_fingerprint.json` | `waf_fingerprint.schema.json` | all modes |
| security | `security/consent_mode_trace.json` | `consent_mode_trace.schema.json` | all modes |
| security | `security/minimization_audit.json` | `minimization_audit.schema.json` | all modes |
| security | `security/art13_completeness.json` | `art13_completeness.schema.json` | all modes |
| a11y | `a11y/keyboard_walk.json` | `keyboard_walk.schema.json` | all modes |
| a11y | `a11y/form_walker.json` | `form_walker.schema.json` | all modes |
| a11y | `a11y/target_size_scan.json` | `target_size_scan.schema.json` | all modes |
| a11y | `a11y/contrast_runtime.json` | `contrast_runtime.schema.json` | all modes |

Advisory gates emit a warning but do not block the report.

### X.3 Present-but-blocked discipline

An artifact is considered **present** when it exists on disk AND parses as JSON
AND conforms to its schema. "Present" is NOT the same as "measurement was
possible." If a probe could not run (egress MITM, owner-input required, quota
exhausted), the artifact still MUST exist; its top-level `status` field records
one of the values below, with `reason` populated:

| `status` | Meaning | `reason` required |
|---|---|---|
| `ok` | Probe ran, result available | optional |
| `BLK-PASS` | Probe ran, target not applicable (e.g. no forms on page → form_walker BLK-PASS) | yes |
| `BLK-OWNER` | Requires owner input; not available under open-sources posture | yes |
| `BLK-MITM` | Observer-side TLS MITM prevents measurement | yes |
| `NONE` | Probe never ran this cycle | yes + task-ticket reference |

`gate_check.py` treats schema-valid BLK-* / NONE artifacts as **present** and
`coverage_self_emit.py` counts them in the per-domain coverage totals. Silent
omission is the thing v1 is built to prevent.

### X.4 How a prompt declares a new gated artifact

1. Write the JSON-Schema in `schemas/<name>.schema.json`.
2. Add a line to `tools/gate_check.py::GATES` with the target artifact path and
   the modes in which it is mandatory.
3. Add a row to §Z (evidence-map table) in the prompt that produces it.
4. Add at least one detection rule for it in `universe/detection_rules.json`
   (or leave the category-default rule in place if the item is category-wide).
5. Re-run the v1 smoke test — `gate_check.py` + `coverage_self_emit.py` must
   both exit 0 on the `sites/botanic-com-pl/v1/` run.

A gated artifact that is not on this registry does not count. A registry entry
without a schema is rejected by `gate_check.py`.

---

## Section Y — Per-run coverage self-declaration (`coverage_self.json`)

### Y.1 Contract

Every v1 run emits exactly one `audit-data/coverage_self.json`, produced by
`tools/coverage_self_emit.py`, conforming to
`schemas/coverage_self.schema.json`. Every universe item (all 547) gets a
status ∈ {FULL, PART, BLK-PASS, BLK-OWNER, BLK-MITM, NONE} and, when
FULL/PART, an `evidence_path` pointing at the artifact supplying the evidence.

### Y.2 Weighted coverage formula

Per domain: `weighted_pct = (FULL * 1.0 + PART * 0.5 + BLK_PASS * 0.5) / N * 100`.

BLK-OWNER, BLK-MITM, and NONE count as zero weight but DO NOT shrink `N`.
This is deliberate: it keeps us honest about what the constraint blocks
vs. what we actually covered. A v1 run that would score 90% if owner data
were available but only 60% under open-sources posture reports 60% — and the
delta is visible in the BLK-OWNER count.

### Y.3 The three-ceiling header

Every report must cite, in the first screen, four numbers:

- `delivered` — this run's weighted overall %
- `outside` — the ceiling under outside_observer + open-sources
- `plus_N` — the ceiling with §N active-testing opt-in
- `absolute_this_posture` — the ceiling the prompt would reach with perfect
  execution of every runnable probe under the current posture

If `delivered ÷ absolute_this_posture < 0.85`, the report flags itself as
`delivery-fidelity-drift-detected` in §AA.3 and cites the specific universe
items with status NONE that have no reason recorded.

### Y.4 Strict-panel binding

§V (regression guardrails, from v4) is extended: no strict-panel expert may
score a domain FULL-aligned on items declared NONE or BLK-* in
`coverage_self.json`. The rescoring tool `tools/rescore_strict_panel.py`
(built in P7) reads `coverage_self.json` and caps expert sub-scores
accordingly.

---

## Section Z — Evidence-map tables (replace book-coverage footers)

### Z.1 The old pattern we are killing

v3 and v4 reports ended with prose like:

> Applied: Zalewski "Tangled Web" 95%, Grigorik HPBN 92%, Enge "Art of SEO" 92%.

Under scrutiny this reduced to 1-2 regex rules per book — i.e., book-coverage
theatre. v1 replaces this pattern everywhere.

### Z.2 The v1 replacement

Each prompt ends with a table:

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|---|---|---|---|
| Enge, Art of SEO, ch. 6 (on-page) | S2.1 .. S2.8 | `seo/big5_table.json` | FULL |
| Zalewski, Tangled Web, ch. 4 (XSS) | C17.1 .. C17.8 | `security/csp_analyze.json` + `security/retire_js.json` | PART |
| WCAG 2.2, Principle 2 | A2.1 .. A2.18 | `a11y/keyboard_walk.json` | FULL |
| Walton, INP explainer | P4.1 .. P4.8 | `perf/runtime_throttled.json` | FULL |

Each row cites a canon source that is either an item in the universe or a
category the universe rolls up into. "Canon source" must be a named author,
standard, or RFC — not a vendor blog post. When the LLM finds itself citing
"web.dev" or "Google search docs", it must pick a specific author and page
URL (Walton / Michal Mocny / Barry Pollard etc.), not a brand-wide hand-wave.

### Z.3 Enforcement

`tools/gate_check.py` emits a warning (not a block) when a report has fewer
than **6 canon-source rows per domain**. This is advisory because
canon-mapping is inherently fuzzy, but a run that produces zero canon rows
will get flagged as "theatre-pattern suspected" and cited in the delivery-
fidelity section.

---

## Section AA — Open-sources policy (the 2026-04-23 constraint)

### AA.1 Binding rule

Every external network call the v1 pipeline makes MUST go through
`tools/open_sources_fetchers.py`. Ad-hoc `fetch()` / `urllib.request` calls
directly from a runner are forbidden — they bypass rate limits, cache, and
the open-sources audit trail.

### AA.2 Whitelist of permitted sources

The fetchers module is the only place that knows how to talk to these hosts:

| Host / service | Purpose | Auth | Rate-limit used |
|---|---|---|---|
| `api.osv.dev` | CVE lookup for dependencies | none | 0.3 s between calls |
| `www.googleapis.com/pagespeedonline/v5/runPagespeed` | CrUX field + lab CWV | none (unkeyed public quota) | 1.5 s |
| `observatory-api.mdn.mozilla.net/api/v2/analyze` | Security-headers grade | none | 1 s |
| `api.ssllabs.com/api/v3/analyze` | TLS posture | none | 5 s (or cached) |
| `crt.sh` | CT-log subdomain enumeration | none | 2 s |
| `web.archive.org/cdx/search/cdx` | Wayback history | none | 1 s |
| `index.commoncrawl.org` | Crawl-graph snapshots (log-file proxy) | none | 1 s |
| `api.cloudflare.com/client/v4/radar` | Population-level baseline | none | 1 s |
| `cloudflare-dns.com/dns-query` (DoH) | DNS | none | 0.5 s |
| `validator.schema.org/` | JSON-LD validation (sole RRT equivalent) | none | 1 s |
| `securityheaders.com` (HTML) | Header grade | none | 1 s |

Previously listed but **removed 2026-04-24** on legality grounds:
`search.google.com/test/rich-results` (Google ToS §automated-access
forbids scraping; we rely solely on `validator.schema.org` instead).

Anything not on this list requires a PR against `open_sources_fetchers.py`
and a note in the `AA.2` table above. Hosts that need a key get rejected —
under the 2026-04-23 constraint, v1 has zero keyed paths.

### AA.3 Delivery-fidelity accounting

A v1 run declares in `coverage_self.json::sources_posture` one of:

- `open_internet_only` — the default for the 2026-04-23 constraint
- `open_plus_keys` — future mode; v1 does not use this
- `owner_inputs` — future mode; v1 does not use this

If any artifact in this run was generated with data from outside the AA.2
whitelist, the posture lies. `tools/gate_check.py` cross-checks by scanning
the `source` field of cached fetches in `audit-data/open_sources_cache/`
against the whitelist; mismatches fail the run.

### AA.4 Cache discipline

`open_sources_fetchers.py` writes every successful response to
`audit-data/open_sources_cache/<sha256>.json` with 24 h TTL. Reruns of the
same audit within 24 h MUST reuse the cache; this respects the published
quotas of every listed service (PSI ~400/day unkeyed, SSL Labs 1 active
assessment per 5 s, etc.) and keeps a run reproducible offline.

### AA.5 Quota-exhausted posture

If a fetcher hits its quota (PSI returns 429, SSL Labs returns IN_PROGRESS
past the retry budget), the artifact gets written with
`status: "BLK-PASS"` and `reason: "<source>_quota_exhausted"`. The run does
NOT silently drop the item — it records "we tried, the open-sources budget
was the limit" and surfaces it in `coverage_self.json`.

---

## Section K..W — Binding updates

v4 §§K..W are preserved with the following tightenings:

### K (Accessibility) — extended

- K.1 expands: axe + WCAG 2.2 matrix + inclusive patterns (v4) PLUS
  `keyboard_walk.json`, `form_walker.json`, `target_size_scan.json`,
  `contrast_runtime.json`, `motion_probe.json`. All under the v1 gate
  registry.
- APCA (OSS implementation) is the v1 contrast algorithm of record; WCAG 2.x
  ratio is reported alongside but no longer used to refuse a finding.
- Design-token diff (v4's `contrast_tokens_diff.json`) is now explicitly
  BLK-OWNER under open-sources posture, with reason
  `"design_tokens_require_owner_input"`.

### L (§L variance harness) — preserved, extended

- n=3 remains the floor; n=5 auto-escalation kicks in when σ or
  |median - p75| / median > 20%.
- `--throttle=lh-mobile|lh-desktop|clean|both` is now a required flag;
  `both` emits `perf/runtime_fast.json` + `perf/runtime_throttled.json` and
  the report MUST cite both.

### M (escalation ladder) — preserved

- `gate_check.py` asserts that at least one of `perf/field_cwv.json` or
  `perf/lab_cwv.json` populates lab/field LCP/CLS/INP.

### N (active-testing opt-in) — simplified + legality-gated

v4's §N fragmented across per-probe flags. v1 collapses this to a single
flag: `--enable-active-testing` on the runner, which requires
`--scope-auth <signed-file>` (owner's written authorisation) to take
effect — absent that file, `scripts/run_audit.sh` exits 3 without
running any active probe.

When BOTH flags are set, the runner may:

- upgrade SBOM probe from HEAD to full GET on discovered paths,
- issue a single GraphQL introspection POST (`{"query":"{__schema{...}}"}`)
  against `/graphql`, `/api/graphql`, `/v1/graphql`,
- run OWASP ZAP baseline (never full-scan) against the owner-scoped surface.

**Removed from v1 entirely (legality cleanup 2026-04-24):**

- Reflected-XSS canary (`--enable-xss-canary`) — injecting any payload
  into a live third-party endpoint is unauthorised access under
  Art. 267 KK (PL), CFAA §1030(a)(5) (US), and EU Dir. 2013/40/EU.
  Belongs in a pen-test engagement with signed rules of engagement,
  not in a public-observer audit.
- OWASP ZAP *full scan* — active injection vectors; same framework.
- Unsolicited config-leak probing of `/.env`, `/.git/HEAD`, `/backup.sql`,
  `/phpinfo.php`, `/.DS_Store` etc. as a *default-on* item. These URLs
  target files the owner demonstrably never intended to serve; probing
  them without explicit scope-auth is in the grey zone of Art. 267 KK
  and CFAA. If owner scope-auth is on file, the operator runs
  `tools/owner_config_leak.py` explicitly — not through the default pipeline.
- Google Rich Results Test HTML scraping — Google Terms of Service
  §automated-access prohibits it. `validator.schema.org` (which IS
  sanctioned for programmatic use) covers the JSON-LD validation need.

Without the flag, every active probe stays passive. With the flag but
without owner authorisation, nothing active runs.

### O (threat-model artifacts) — preserved

v1 only adds schema validation via `gate_check.py` on top of the v4 shape:

#### O.1 Mandatory artifacts (replaces a flat `stride_model.json`)

```
audit-data/threat_model/
  dfd.mermaid                   # Data Flow Diagram in Mermaid
  trust_boundaries.json         # Each boundary named, crossing flows enumerated
  asset_inventory.json          # Data at rest + in transit + in process, per asset
  stride_per_element.json       # STRIDE applied per DFD element, not per category
  attack_trees.json             # Top 5 attacks as trees (per Shostack)
  mitigations.json              # Per threat: mitigation + residual-risk score
```

#### O.2 DFD rigor

- External entities, processes, data stores, data flows (distinct shapes)
- Every flow crosses ≥ 0 trust boundaries, each boundary explicitly named
- `dfd.mermaid` MUST render — validated in CI

#### O.3 Asset inventory

For each identified asset (customer PII, session tokens, product catalog, CMS creds):
- storage location (browser cookie / localStorage / backend DB — inferred OK, marked inferred)
- transit encryption (TLS version on observed flows)
- processing location (1st-party / 3rd-party host)
- regulatory class (PII / SPI / payment / health / none)

### P (LINDDUN privacy matrix) — extended

- `consent_mode_trace.json` and `art13_completeness.json` feed into the
  LINDDUN severity matrix as new rows.
- `minimization_audit.json` populates the Wuyts W4 severity column.

### Q (ecommerce gates) — preserved

Ecommerce sites add Product / Offer / Review / BreadcrumbList to §G.
v1 cross-checks via `rich_results_eligibility.json` (populated by
`validator.schema.org`, which is sanctioned for programmatic use) and
`schema_id_graph.json`.

### R (template coverage) — preserved

Minimum 6 templates: home, category, product, cart, checkout, search. v1
re-uses R as-is; every per-template artifact is keyed by the template slug.

### S (diagrams mandatory) — preserved

v1 adds schema validation on the diagram data files. Every audit-report.md
MUST include, inline or linked, all 5 diagram types:

1. **Waterfall screenshot / Mermaid sequence** for the primary URL (performance)
2. **DFD diagram** (security, from §O)
3. **Heading outline** visualization (a11y, nested list)
4. **Cookie timeline** gantt-style (privacy, showing pre-consent vs post-consent drops)
5. **Peer-comparison chart** (bar or radar, ≥ 3 peers)

All must be reproducible from JSON + a single script. No hand-drawn
screenshots unless marked as such.

### T (implementation cost) — preserved

Every finding emitted to `audit-report.md` MUST carry:

```yaml
effort_h: 2            # dev-hours, p75 estimate
risk_rollback: low     # low|medium|high
blocked_by: []         # list of other findings that must ship first
owner_team: frontend   # frontend | backend | devops | legal | content
```

The executive summary aggregates `effort_h` into a 30/60/90-day capacity plan,
not an unordered wishlist.

### U (binding update) — extended

- §A.5 PASS verdict now requires X (all blocking gates pass) + Y
  (`coverage_self.json` present) + Z (at least 6 canon rows per domain) in
  addition to the v4 K + L + M + R minima.
- `overall_0_100` is `null` while any blocking gate is failing.
- `expert_review.json::panel_strict_30` is unchanged; rescoring now cites
  `coverage_self.json` (see Y.4).

### V (regression guardrails) — extended

The three v3→v4 guardrails remain:

1. CDP sctCount-based MITM detection.
2. Mozilla Observatory v2 peer-relative grade.
3. Playwright + web-vitals v4 injection.

v1 adds two more:

4. **Open-sources posture audit.** `gate_check.py` cross-references the
   cache directory against the AA.2 whitelist; any foreign host aborts the
   run.
5. **Strict-panel coverage binding.** No expert may FULL-score items this
   run declared NONE or BLK-*.

### W (expected ceiling) — revised for open-sources constraint

| Target profile | Weighted coverage | Strict-30 median |
|---|---:|---:|
| v1 `outside_observer` + open-sources + MITM egress | 55 – 62% | 8.3 – 8.6 |
| v1 `outside_observer` + open-sources + clean egress | 60 – 66% | 8.5 – 8.8 |
| v1 `outside_observer+§N` + open-sources + clean egress | 68 – 74% | 8.7 – 9.0 |
| v1 `owner` (future; BLK-OWNER items unblocked) | 82 – 88% | 9.0 – 9.4 |

The v4 botanic run landed at strict-30 median 8.25 and 43% weighted. v1
targets 60% weighted and 8.6 median on the same target with the same run
mode, using only open-internet data.

---

## Section BB — File inventory (what v1 ships)

Every v1 run under `sites/<slug>/v1/audit-data/` produces the file layout
below. A missing file is handled by §X (blocking if in the gate registry,
advisory otherwise).

```
audit-data/
  mode_declaration.json            § X, Y  — blocking
  coverage_self.json               § Y     — blocking
  open_sources_cache/              § AA.4  — populated incrementally
    <sha256>.json ...
  perf/
    field_cwv.json                 § X     — blocking
    lab_cwv.json                   § M     — blocking OR field_cwv required
    runtime_fast.json              § L     — required when --throttle=both
    runtime_throttled.json         § L     — blocking
    lighthouse_variance.json       § L     — required for n>=3
    radar_baseline.json            § AA    — advisory
  seo/
    big5_table.json                § X, G1 — blocking
    cannibalization.json           § X, G2 — blocking
    qrg_ratings.json               § X, G3 — blocking
    writing_quality.json           § X, G4 — blocking
    topical_coverage.json          § X, G5 — blocking
    schema_id_graph.json           § X, G6 — blocking
    rich_results_eligibility.json  § X     — blocking
    wayback_history.json           § AA    — advisory
    cc_crawl_snapshot.json         § AA    — advisory
    on_page_observations.json      § G     — blocking
  security/
    sbom_probe.json                § X, D11 — blocking
    cve_exposure.json              § X, D11 — blocking
    # config_leak_probe.json       — removed (legality 2026-04-24); §N-only
    # graphql_introspection.json   — removed (legality 2026-04-24); §N-only
    waf_fingerprint.json           § X     — blocking
    consent_mode_trace.json        § X, P  — blocking
    minimization_audit.json        § X, P  — blocking
    art13_completeness.json        § X, P  — blocking
    headers.json                   § 15    — blocking
    csp_analyze.json               § 15    — blocking
    tls_observed.json              § 9     — blocking
    cookies.json                   § 3     — blocking
    retire_js.json                 § 10    — blocking
    assumption_log.json            § 19    — blocking
    peer_comparator.json           § 20    — blocking
  a11y/
    axe_report.json                § K.2   — blocking
    keyboard_walk.json             § X     — blocking
    form_walker.json               § X     — blocking
    target_size_scan.json          § X     — blocking
    contrast_runtime.json          § X     — blocking
    contrast_tokens_diff.json      § AA    — BLK-OWNER under open-sources
    motion_probe.json              § K     — blocking
    coga_heuristics.json           § K     — advisory
```

A v1 run that writes every file above and whose every file passes its
schema has reached the open-sources absolute ceiling (§AA) — roughly 65-72%
weighted depending on mode.

---

## Section CC — Smoke-test command (mandatory before a v1 run is considered valid)

```bash
# From the repo root.
SITE=botanic.com.pl
RUN=sites/botanic-com-pl/v1

# 1. Run the pipeline.
bash scripts/run_audit.sh --site "$SITE" \
    --mode outside_observer \
    --sources open_internet_only \
    --throttle both \
    --out "$RUN"

# 2. Emit the coverage declaration.
python3 tools/coverage_self_emit.py \
    --universe universe/v1_universe.json \
    --site-run "$RUN" \
    --detection-rules universe/detection_rules.json

# 3. Gate-check. Must exit 0. --check-evidence-map surfaces §Z
#    shortfalls (< 6 canon-source rows in any domain report) as an
#    advisory warning; the §9.6 theatre penalty is panel-enforced.
python3 tools/gate_check.py \
    --site-run-root "$RUN" \
    --schema-dir schemas \
    --mode outside_observer \
    --check-evidence-map

# 4. Only then: hand the artifact bundle to the report-writing prompt.
```

If step 3 exits non-zero, the report-writing prompt refuses to finalise.
This is the enforcement spine that closes the 9 pp delivery-fidelity drift.
