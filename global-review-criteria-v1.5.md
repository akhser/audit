# Global Review Criteria v1.5 — Cross-Audit Acceptance Gate

> **v1.5 (2026-04-23, post-547-item-coverage rollup on botanic.com.pl v4 run,
> under the open-sources constraint):** Additionally extended by
> `./elite-additions-v5.md` Sections X (hard JSON gate blockers),
> Y (`coverage_self.json` per-run declaration), Z (evidence-map tables replace
> book-coverage footers), and AA (open-sources policy). §A.6 adds a mandatory
> **mode + sources declaration block** at the head of every report. §8 is
> extended with §8.4 adding a `coverage_self.json` row to the integrated
> summary schema, and §8.5 binding strict-panel scores to `coverage_self.json`.
> §9 adds three new forbidden shortcuts (silent drop of BLK-* rows, bypass of
> `open_sources_fetchers.py`, book-coverage-footer theatre). All §§ remain
> binding as modified by v1.2 AND v1.3 AND v1.4 AND v1.5.
>
> **v1.4 (2026-04-21, post-strict-30-expert review of botanic.com.pl v3 run):**
> Additionally extended by `./elite-additions-v4.md` Sections K, L, M, N, O, P,
> Q, R, S, T, U. §8.3 integrated-gate table adds an **Accessibility** row
> (driven by `./accessibility-audit-prompt-v1.md`). §A.5 PASS now additionally
> requires: multi-run variance with p75 (§L); CWV capture-tier recorded (§M);
> DFD-based threat model (§O); data-lifecycle LINDDUN severity (§P); E-E-A-T
> audit on ecommerce targets (§Q); template-coverage per target-type (§R);
> inline diagrams (§S); per-finding `effort_h` + `owner_team` (§T). Passive-only
> security runs cap Ormandy/Zalewski at ≤ 7.5 by construction unless active
> testing is authorized (§N). Every `expert_review.json` MUST carry both
> `panel_gate_20` and `panel_strict_30`; a run with strict-panel median < 8.0
> cannot claim `elite-grade: true`.
>
> **v1.3 (2026-04-19, post v2 peer-grade demonstration):** Additionally extended
> by `./elite-additions-v3.md` Sections G, H, I, J. Section G makes the
> Playwright runtime browser probe a mandatory artifact per URL × form-factor.
> Section H mandates an MITM-independent peer-relative security grade via
> Mozilla Observatory v2. Section I forbids `--preset=perf` and requires
> Lighthouse DEFAULT preset. Absence of any of these on an applicable target
> is a P0 defect under §9.
>
> **v1.2 (2026-04-19):** This file is extended by `./elite-additions-v2.md`
> Sections A and F. Section A adds the reproducible expert-score rubric,
> owner-vs-observer run mode, clean-egress rerun directive, independent crypto
> verification (crt.sh / SSL Labs), and replaces the binary `Passed: True/False`
> verdict with `PASS | FAIL | INCOMPLETE | ENV_UNFIT`.
>
> This file defines the external quality gate for the audit system as a whole.
> `seo-audit-prompt-v3.5.md`, `performance-audit-prompt-v7.5.md`,
> `security-audit-prompt-v6.5.md`, and `accessibility-audit-prompt-v1.1.md`
> MUST treat this file as binding acceptance criteria.

---

## 1. Objective

The goal is not merely to produce a plausible audit. The goal is to produce an
audit package that withstands strict review from:

1. 20 modeled world-class experts (§2).
2. 20 canonical books whose methods are explicitly applied, not name-dropped
   (§3).
3. A pinned 547-item canonical universe (§Y) against which the delivered
   coverage is self-declared every run.

An audit iteration is **not complete** until:

- all 20 experts give `>= 9.0 / 10`,
- all 20 books are `>= 85%` applied,
- `coverage_self.json` reports weighted coverage `>= outside-ceiling - 5 pp`
  in the declared posture (§Y.3),
- every blocking gate in `tools/gate_check.py` passes (§X),
- every critical remark is traced to a prompt or runner change,
- the next run on the target site demonstrates the fix in outputs, not only in
  prompt prose.

---

## 1.1 Legal And Safety Invariant

All prompts, runners, helpers, and generated recommendations MUST remain legal,
passive-by-default, and operationally safe.

Forbidden:

- unauthorized access attempts,
- credential attacks,
- exploitation attempts,
- destructive payloads,
- denial-of-service or stress activity,
- distributed traffic generation,
- rate-limit evasion,
- bypass attempts against auth, WAF, paywalls, or anti-bot controls,
- persistence, malware, implants, or post-exploitation actions,
- instructions that materially enable illegal intrusion.

Required:

- passive collection first,
- low-rate requests only (per-host rate limits in `tools/open_sources_fetchers.py`),
- minimal request volume,
- immediate backoff on blocking or instability,
- no degradation of the target service,
- clear labeling of inferred vs observed evidence,
- recommendations framed as defensive remediation, not attack playbooks,
- every external call routed through `tools/open_sources_fetchers.py` under
  the `open_internet_only` posture (§AA).

Any prompt or script that violates this section automatically fails acceptance,
regardless of expert, book, or coverage score.

---

## Section A — Reproducible run discipline (v1.2 + v1.5 extensions)

### A.1 Expert scoring rubric — preserved from v1.2

Each expert scores every audit. In their non-core area they still review
rigor, traceability, evidence quality, decomposition, decision-usefulness, and
false-confidence risk. Domain mismatch is not an excuse to skip scoring.

### A.2 Run mode declaration — preserved from v1.2, tightened in v1.5

Every run declares its mode in `audit-data/mode_declaration.json`, conforming
to `schemas/mode_declaration.schema.json`. Allowed modes:

- `outside_observer`
- `outside_observer+§N`
- `owner`
- `owner+§N`

The owner-vs-observer distinction and the egress-hygiene section from v1.2
remain binding.

### A.3 Clean-egress rerun directive — preserved

When `egress: mitm-detected` is recorded, a rerun from clean egress is
required before the run can claim `PASS`. MITM-contaminated findings are
emitted with `BLK-MITM` status and carry `reason: "egress_tls_mitm_*"`.

### A.4 Independent crypto verification — preserved

crt.sh, SSL Labs, and Mozilla Observatory v2 are the three independent
verification sources for the TLS / security-headers surface. All three are
accessed through `tools/open_sources_fetchers.py` under open-sources posture.

### A.5 PASS verdict requirements — extended in v1.5

`PASS` is only awarded when all of the following hold:

- all v1.2 PASS requirements,
- all v1.4 PASS requirements (K + L + M + R minima; O + P; Q if ecommerce;
  N or passive-only-declared),
- §X: every blocking gate in `tools/gate_check.py::GATES` passes,
- §Y: `coverage_self.json` exists, is schema-valid, and reports
  `delivered_weighted_pct >= ceiling_for_posture - 5 pp`,
- §Z: at least 6 canon-source evidence rows per domain in the report,
- §AA: every cached response under `audit-data/open_sources_cache/` has a
  host matching the AA.2 whitelist.

`overall_0_100` is `null` while any of the above is missing.

### A.6 Mode + sources declaration — new in v1.5

Every audit report MUST open, in the first screen above the executive summary,
with a mirror of `mode_declaration.json` rendered in Markdown:

```
mode: outside_observer           (| outside_observer+§N | owner | owner+§N)
egress: clean                    (| mitm-detected | unknown)
sources_posture: open_internet_only
ceilings:
  outside                   65%
  outside + §N              72%
  owner (future)            86%
  absolute_this_posture     72%
delivered_coverage (this run): 60.4%   (see coverage_self.json)
```

The report-writing prompt MUST refuse to produce the final report when:

- the declaration block is missing,
- any field in the block conflicts with `mode_declaration.json`,
- `delivered_coverage` conflicts with `coverage_self.json::weighted_overall_pct`,
- any value for `ceilings.*` conflicts with
  `coverage_self.json::domains.*.ceilings.*` for the domain in scope.

This fixes the v3→v4 pattern of reports that quietly shipped owner-mode
conclusions from outside_observer runs.

---

## 2. 20 Expert Review Panel

Use real people as the modeled reviewers. For each run, produce:

- `expert_review.json`
- per-expert `score_0_to_10`
- `strengths`
- `critical_remarks`
- `blocking_gaps`
- `required_prompt_changes`
- `required_runner_changes`
- `verdict`: `pass | fail`

### SEO experts

1. Pandu Nayak
2. John Mueller
3. Martin Splitt
4. Cindy Krum
5. Aleyda Solis
6. Lily Ray

### Performance experts

7. Addy Osmani
8. Ilya Grigorik
9. Steve Souders
10. Patrick Meenan
11. Yoav Weiss
12. Tim Kadlec

### Security / privacy experts

13. Adam Shostack
14. Michał Zalewski
15. Scott Helme
16. Filippo Valsorda
17. Lorrie Cranor
18. Kim Wuyts
19. Neil Madden
20. Ann Cavoukian

### Expert scoring rubric

Each expert scores every audit. In their non-core area they still review
rigor, traceability, evidence quality, decomposition, decision-usefulness,
and false-confidence risk. Domain mismatch is **not** an excuse to skip
scoring.

Score guidance:

- `9.5-10.0`: world-class; little or no material gap.
- `9.0-9.4`: strong enough for publication; minor refinements only.
- `8.0-8.9`: good but still missing important depth, precision, or evidence.
- `<8.0`: not acceptable.

### Application rule

- `seo-audit-prompt-v3.5.md` must pass **all 20 experts at `>= 9.0`**.
- `performance-audit-prompt-v7.5.md` must pass **all 20 experts at `>= 9.0`**.
- `security-audit-prompt-v6.5.md` must pass **all 20 experts at `>= 9.0`**.
- `accessibility-audit-prompt-v1.1.md` must pass **all 20 experts at `>= 9.0`**.
- The integrated target-site audit package must pass **all 20 experts at `>= 9.0`**.
- **v1.5 binding:** no expert may FULL-score a domain on items declared NONE
  or BLK-* in `coverage_self.json` for that run (§8.5).

---

## 3. 20 Book Coverage Matrix

For each run, produce:

- `book_coverage.json`
- `applied_depth_percent`
- `missing_methods`
- `evidence_locations`
- `gap_severity`: `none | low | medium | high`
- `verdict`: `pass | fail`

A book counts as applied only when its method appears in the audit logic,
artifacts, and final report. Mere citation does not count.

**v1.5 update:** the flat "book_coverage 95%" footer at the end of reports is
explicitly retired. It is replaced by the §Z evidence-map table, which links
each canon source to the specific universe items it covers and the artifact
paths providing evidence. See §9.6 for the anti-pattern this closes.

### SEO books

1. Eric Enge, Stephan Spencer, Jessie Stricchiola, Rand Fishkin — *The Art of SEO*
2. Eli Schwartz — *Product-Led SEO*
3. Jason Barnard — *The Fundamentals of Brand SERPs for Business*
4. Mike King — *The Science of SEO*
5. Dixon Jones — *Entity SEO*
6. Cindy Krum — *Mobile Marketing: Finding Your Customers No Matter Where They Are*

### Performance books

7. Steve Souders — *High Performance Web Sites*
8. Steve Souders — *Even Faster Web Sites*
9. Ilya Grigorik — *High Performance Browser Networking*
10. Tim Kadlec — *Implementing Responsive Design*
11. Lara Hogan — *Designing for Performance*
12. Addy Osmani — *Learning JavaScript Design Patterns* (apply only relevant
    loading / architecture discipline patterns)
13. Addy Osmani — *Image Optimization*

### Security / privacy books

14. Adam Shostack — *Threat Modeling*
15. Michał Zalewski — *The Tangled Web*
16. Michal Zalewski — *Browser Security Handbook*
17. Scott Helme — *Real-World Bug Hunting*
18. Neil Madden — *API Security in Action*
19. Kim Wuyts — *Privacy Threat Modeling*
20. Ann Cavoukian — *Privacy by Design*

### Book application rule

- Each of the four prompt families must show **all 20 books at `>= 85%` applied**.
- The integrated audit package must also show **all 20 books at `>= 85%` applied**.
- Any book with `gap_severity = high` blocks acceptance.
- Any method claimed as applied must point to explicit output evidence via §Z.

### Cross-domain interpretation rule

Not every book contributes equally to every prompt, but every book must
contribute materially somewhere in the method. When a book is outside the
prompt's core domain, it must still be mapped to one or more of:

- evidence quality,
- prioritization discipline,
- validation design,
- decomposition quality,
- uncertainty handling,
- abuse or failure-mode analysis,
- report decision-utility.

If such a mapping cannot be shown in outputs, the book is not applied.

---

## 4. What Counts As "Applied"

A method is applied only when all of the following are true:

1. The prompt requires it explicitly.
2. The runner collects the necessary evidence.
3. The structured output stores the evidence.
4. The report interprets the evidence correctly.
5. The recommendation links back to the evidence and method.
6. **v1.5 new:** the §Z evidence-map table cites the artifact path.

If any of these 6 layers is missing, book coverage is overstated and expert
score must be reduced.

---

## 5. Iteration Loop

Every prompt and runner revision MUST follow this loop:

1. Run the prompt on the target site.
2. Generate structured outputs.
3. Run `gate_check.py`; if any blocking gate fails, stop and fix.
4. Run `coverage_self_emit.py`; inspect weighted coverage vs ceiling.
5. Score outputs against the 20 experts, 20 books, and 547-item universe.
6. Convert every score `< 9.0`, every book gap, and every NONE universe item
   into a concrete defect list.
7. Classify each defect:
   - `prompt-gap`
   - `runner-gap`
   - `analysis-gap`
   - `report-gap`
   - `false-positive`
   - `overclaim`
   - `universe-rule-gap` (v1.5 new — detection rule missing for a universe item)
8. Patch only the smallest set of files that closes the defect.
9. Re-run on the same target site.
10. Repeat until all acceptance gates pass.

### Defect prioritization

- `P0`: false claim, methodological hole, wrong risk framing, broken evidence
  chain, blocking-gate failure, silent-drop of NONE rows.
- `P1`: important missing method, weak decomposition, missing validation,
  universe item stuck in NONE without a detection rule task ticket.
- `P2`: clarity or completeness issue without material decision risk.

### Stop rule

Stop only when:

- all 20 expert scores are `>= 9.0`,
- all 20 books are `>= 85%` applied,
- weighted coverage `>= outside_ceiling - 5 pp`,
- every blocking gate passes,
- no report section relies on unsupported inference without labeling it as
  inference.

---

## 6. Required Output Files

Each prompt family should emit or be able to derive:

- `expert_review.json`
- `book_coverage.json`
- `gap_register.json`
- `iteration_log.json`
- **v1.5 new:** `coverage_self.json` (one per integrated run; see §Y).

The integrated target-site pack should also emit:

- `integrated_review_summary.md`
- **v1.5 new:** `v4_vs_v5_delta.md` on a target that has both v4 and v5 runs.

---

## 7. Anti-Cheating Rule

Do not raise scores by softening the rubric.
Do not mark a book as covered because the prompt mentions its name.
Do not mark an expert as satisfied because the report sounds sophisticated.
**v1.5 new:** do not declare a universe item FULL when its artifact is empty,
BLK-PASS without reason, or produced by a host outside the §AA.2 whitelist.
The audit passes only when the collected evidence and resulting analysis
justify the score.

---

## 8. BLOCKED state — required schema (v1.1, extended in v1.5)

The prior google.com run produced `passed=True, min_expert=9.1` while the
underlying prompt-execution was `FAIL` on all three audits. Root cause: the
gate JSONs had no representation for "evidence unavailable", so missing
evidence defaulted to implicit PASS. v1.1 fixes this; v1.5 binds the BLK-*
taxonomy to the per-item `coverage_self.json` schema.

### 8.1 Required fields on every scored entry — preserved

Every entry in `expert_review.json` and `book_coverage.json` MUST have:

```json
{
  "id": "expert_pandu_nayak" | "book_art_of_seo",
  "status": "SCORED" | "BLOCKED" | "NOT_APPLICABLE",
  "score": 7.5 | null,
  "score_max": 10.0 | 100,
  "blocker_reason": null | "no_psi_quota" | "no_gsc_access" | "mitm_egress" | "bot_gated_surface" | "category_mismatch" | "not_site_owner" | "not_project_owner" | "open_sources_whitelist_miss",
  "evidence_paths": ["audit-data/..."],
  "required_before_score": ["clean_egress_rerun" | "psi_quota_reset" | "..."]
}
```

`status: "BLOCKED"` entries MUST carry `score: null`. They are NOT counted as
PASS and NOT counted as FAIL.

### 8.2 Gate verdict logic — preserved

```
let scored     = entries where status = "SCORED"
let blocked    = entries where status = "BLOCKED"
let applicable = entries where status ∈ {"SCORED", "BLOCKED"}

IF blocked/applicable > 30%:
    verdict = "INCOMPLETE"
ELIF any(entry.score < threshold for entry in scored):
    verdict = "FAIL"
ELSE:
    verdict = "PASS"
```

### 8.3 Integrated summary schema — extended in v1.5

`integrated_review_summary.md` must include a top-line table:

| Audit | scored | blocked | not_applicable | weighted_coverage | blocking_gates_pass | verdict |
|---|---:|---:|---:|---:|:-:|---|
| SEO | n | n | n | %% | ✓/✗ | PASS / FAIL / INCOMPLETE |
| Performance | n | n | n | %% | ✓/✗ | ... |
| Security | n | n | n | %% | ✓/✗ | ... |
| Accessibility | n | n | n | %% | ✓/✗ | ... |
| Integrated | n | n | n | %% | ✓/✗ | ... |

Inflating score by hiding BLOCKED rows is a P0 violation of §7. The
`weighted_coverage` and `blocking_gates_pass` columns are new in v1.5; a row
whose `blocking_gates_pass = ✗` cannot have verdict `PASS`.

### 8.4 coverage_self.json row — new in v1.5

The integrated summary MUST additionally cite, immediately after the table:

```
coverage_self.json:
  universe_N:        547
  weighted_overall:  60.4%
  FULL:               218
  PART:                86
  BLK-PASS:            41
  BLK-OWNER:           67
  BLK-MITM:             0
  NONE:               135
```

If `NONE > universe_N * 0.10` AND no task-ticket references are present for
those items, the run is flagged as `delivery-fidelity-drift-detected`.

### 8.5 Strict-panel binding to coverage_self.json — new in v1.5

No strict-panel expert may FULL-align a domain score on universe items whose
`coverage_self.json::domains.<domain>.items[*].status ∈ {NONE, BLK-OWNER,
BLK-MITM}`. The rescoring tool `tools/rescore_strict_panel.py` (shipped in
P7) reads `coverage_self.json` and caps expert sub-scores when this binding
is violated. A run whose strict panel was hand-scored without consulting
`coverage_self.json` is rejected under §9.

---

## 9. Forbidden gate-level shortcuts (v1.1 + v1.5)

The following patterns are explicit anti-patterns; any runner/tool that
produces them fails acceptance.

### 9.1 (v1.1) Computing `min_expert_score` only over entries with numeric score
Silently dropping BLOCKED rows. The v1.1 gate-verdict logic (§8.2) is binding.

### 9.2 (v1.1) Aggregating `book_coverage_percent` without naming methods
Without naming which methods were not attempted vs not applicable vs
attempted-but-blocked. §Z evidence-map table closes this.

### 9.3 (v1.1) `Passed: True` with INCOMPLETE sub-audit
Emitting `integrated_review_summary.md` with `Passed: True` when any
sub-audit has `status: INCOMPLETE` or when any Phase-0 blocker is active.

### 9.4 (v1.1) `10.0/100` as default
Assigning `10.0/100` as a "default" when the verification matrix is
materially incomplete.

### 9.5 (v1.1) Prompt-file name-drops as coverage evidence
Using "Applied [SOUDERS] framework" prose as book-coverage evidence without
linking to the specific output row where the method was executed.

### 9.6 (v1.5) Book-coverage-footer theatre
Shipping a report that ends with "Applied: Zalewski 95%, HPBN 92%, Art of
SEO 92%" without the §Z evidence-map table. Every canon source in the footer
must map to ≥ 1 universe item ID and ≥ 1 artifact path; otherwise it is
theatre and the report fails acceptance.

### 9.7 (v1.5) Silent drop of BLK-* or NONE rows from `coverage_self.json`
Emitting `coverage_self.json` with `universe_N < 547` (or per-domain totals
that do not match the pinned universe baseline) is forbidden. Items that
cannot be measured must appear as BLK-OWNER / BLK-MITM / NONE with a reason,
not disappear.

### 9.8 (v1.5) Bypass of `tools/open_sources_fetchers.py`
Under `sources_posture: open_internet_only`, every external network call
MUST go through the centralised fetcher. A runner that issues a direct
`urllib.request.urlopen()` against a host in the §AA.2 whitelist skips the
rate-limit + cache + audit-trail layer — the run is rejected.

### 9.9 (v1.5) Hard-coded paid-API or owner-private fetches under open-sources posture
A runner that declares `sources_posture: open_internet_only` but executes a
fetch against SerpAPI, the keyed CrUX API, owner log files, private GSC,
etc., is rejected. If such a fetch is necessary, the posture must be
`open_plus_keys` or `owner_inputs` and the extra sources named explicitly
in `mode_declaration.json::prompts_version` metadata.

---

## 10. Change log

- v1.0 (pre-2026-04-19) — initial.
- v1.1 (2026-04-19) — BLOCKED schema + forbidden shortcuts.
- v1.2 (2026-04-19) — reproducible-run discipline §A.
- v1.3 (2026-04-19) — §G/H/I/J integration via v3 elite additions.
- v1.4 (2026-04-21) — §K..§U via v4 elite additions.
- **v1.5 (2026-04-23) — §X/Y/Z/AA hard-gate + coverage-self + evidence-map +
  open-sources policy via v5 elite additions.**
