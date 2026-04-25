# Global Review Criteria v1 — Cross-Audit Acceptance Gate

> **v1.4 (2026-04-21, post-strict-30-expert review of botanic.com.pl v3 run):**
> Additionally extended by `./elite-additions-v4.md` Sections K, L, M, N, O, P,
> Q, R, S, T, U. §8.3 integrated-gate table adds an **Accessibility** row
> (driven by new `./accessibility-audit-prompt-v1.md`). §A.5 PASS now additionally
> requires: multi-run variance with p75 (§L); CWV capture-tier recorded (§M);
> DFD-based threat model (§O); data-lifecycle LINDDUN severity (§P); E-E-A-T
> audit on ecommerce targets (§Q); template-coverage per target-type (§R);
> inline diagrams (§S); per-finding `effort_h` + `owner_team` (§T). Passive-only
> security runs cap Ormandy/Zalewski at ≤ 7.5 by construction unless active
> testing is authorized (§N). Every `expert_review.json` MUST carry both
> `panel_gate_20` and `panel_strict_30`; a run with strict-panel median < 8.0
> cannot claim `elite-grade: true`. All §§ remain binding as modified by v1.2
> AND v1.3 AND v1.4.
>
> **v1.3 (2026-04-19, post v2 peer-grade demonstration):** Additionally extended
> by `./elite-additions-v3.md` Sections G, H, I, J. Section G makes the
> Playwright runtime browser probe (`./runners/runtime_browser_probe.js`)
> a mandatory artifact per URL × form-factor. Section H mandates an
> MITM-independent peer-relative security grade via Mozilla Observatory v2
> (`peer_security_grades.json`). Section I forbids `--preset=perf` and requires
> Lighthouse DEFAULT preset so accessibility + best-practices + SEO categories
> are captured. Absence of any of these on an applicable target is a P0 defect
> under §9. All §§ remain binding as modified by v1.2 AND v1.3.
>
> **v1.2 (2026-04-19):** This file is extended by `./elite-additions-v2.md`
> Sections A and F. Section A adds the reproducible expert-score rubric,
> owner-vs-observer run mode, clean-egress rerun directive, independent crypto
> verification (crt.sh / SSL Labs), and replaces the binary `Passed: True/False`
> verdict with `PASS | FAIL | INCOMPLETE | ENV_UNFIT`. All §§ below are binding
> as modified by that file.
>
> This file defines the external quality gate for the audit system as a whole.
> `seo-audit-prompt-v3.md`, `performance-audit-prompt-v7.md`, and
> `security-audit-prompt-v6.md` MUST treat this file as binding acceptance criteria.

---

## 1. Objective

The goal is not merely to produce a plausible audit. The goal is to produce an
audit package that withstands strict review from:

1. 20 modeled world-class experts.
2. 20 canonical books whose methods are explicitly applied, not name-dropped.

An audit iteration is **not complete** until:

- all 20 experts give `>= 9.0 / 10`,
- all 20 books are `>= 85%` applied,
- every critical remark is traced to a prompt or runner change,
- the next run on the target site demonstrates the fix in outputs, not only in prompt prose.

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
- low-rate requests only,
- minimal request volume,
- immediate backoff on blocking or instability,
- no degradation of the target service,
- clear labeling of inferred vs observed evidence,
- recommendations framed as defensive remediation, not attack playbooks.

Any prompt or script that violates this section automatically fails acceptance,
regardless of expert or book score.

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

Each expert scores every audit. In their non-core area they still review rigor,
traceability, evidence quality, decomposition, decision-usefulness, and false-confidence risk.
Domain mismatch is **not** an excuse to skip scoring.

Score guidance:

- `9.5-10.0`: world-class; little or no material gap.
- `9.0-9.4`: strong enough for publication; minor refinements only.
- `8.0-8.9`: good but still missing important depth, precision, or evidence.
- `<8.0`: not acceptable.

### Application rule

- `seo-audit-prompt-v3.md` must pass **all 20 experts at `>= 9.0`**.
- `performance-audit-prompt-v7.md` must pass **all 20 experts at `>= 9.0`**.
- `security-audit-prompt-v6.md` must pass **all 20 experts at `>= 9.0`**.
- The integrated target-site audit package must also pass **all 20 experts at `>= 9.0`**.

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
12. Addy Osmani — *Learning JavaScript Design Patterns* (apply only relevant loading / architecture discipline patterns)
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

- Each of the three prompt families must show **all 20 books at `>= 85%` applied**.
- The integrated audit package must also show **all 20 books at `>= 85%` applied**.
- Any book with `gap_severity = high` blocks acceptance.
- Any method claimed as applied must point to explicit output evidence.

### Cross-domain interpretation rule

Not every book contributes equally to every prompt, but every book must contribute
materially somewhere in the method. When a book is outside the prompt's core domain,
it must still be mapped to one or more of:

- evidence quality,
- prioritization discipline,
- validation design,
- decomposition quality,
- uncertainty handling,
- abuse or failure-mode analysis,
- report decision-utility.

If such a mapping cannot be shown in outputs, the book is not applied.

---

## 4. What Counts As “Applied”

A method is applied only when all of the following are true:

1. The prompt requires it explicitly.
2. The runner collects the necessary evidence.
3. The structured output stores the evidence.
4. The report interprets the evidence correctly.
5. The recommendation links back to the evidence and method.

If any of these 5 layers is missing, book coverage is overstated and expert score
must be reduced.

---

## 5. Iteration Loop

Every prompt and runner revision MUST follow this loop:

1. Run the prompt on the target site.
2. Generate structured outputs.
3. Score outputs against the 20 experts and 20 books.
4. Convert every score `< 9.0` and every book gap into a concrete defect list.
5. Classify each defect:
   - `prompt-gap`
   - `runner-gap`
   - `analysis-gap`
   - `report-gap`
   - `false-positive`
   - `overclaim`
6. Patch only the smallest set of files that closes the defect.
7. Re-run on the same target site.
8. Repeat until all acceptance gates pass.

### Defect prioritization

- `P0`: false claim, methodological hole, wrong risk framing, broken evidence chain.
- `P1`: important missing method, weak decomposition, missing validation.
- `P2`: clarity or completeness issue without material decision risk.

### Stop rule

Stop only when:

- all 20 expert scores are `>= 9.0`,
- all 20 books are `>= 85%` applied,
- no blocking gap remains in outputs,
- no report section relies on unsupported inference without labeling it as inference.

---

## 6. Required Output Files

Each prompt family should emit or be able to derive:

- `expert_review.json`
- `book_coverage.json`
- `gap_register.json`
- `iteration_log.json`

The integrated target-site pack should also emit:

- `integrated_review_summary.md`

---

## 7. Anti-Cheating Rule

Do not raise scores by softening the rubric.
Do not mark a book as covered because the prompt mentions its name.
Do not mark an expert as satisfied because the report sounds sophisticated.
The audit passes only when the collected evidence and resulting analysis justify the score.

---

## 8. BLOCKED state — required schema (v1.1, added 2026-04-19)

The prior google.com run produced `passed=True, min_expert=9.1` while the
underlying prompt-execution was `FAIL` on all three audits. Root cause: the
gate JSONs (`expert_review.json`, `book_coverage.json`, `gap_register.json`,
`iteration_log.json`) had no representation for "evidence unavailable", so
missing evidence defaulted to implicit PASS. v1.1 fixes this.

### 8.1 Required fields on every scored entry

Every entry in `expert_review.json` and `book_coverage.json` MUST have:

```json
{
  "id": "expert_pandu_nayak" | "book_art_of_seo",
  "status": "SCORED" | "BLOCKED" | "NOT_APPLICABLE",
  "score": 7.5 | null,
  "score_max": 10.0 | 100,
  "blocker_reason": null | "no_psi_key" | "no_gsc_access" | "mitm_egress" | "bot_gated_surface" | "category_mismatch" | "not_site_owner" | "not_project_owner",
  "evidence_paths": ["audit-data/..."],
  "required_before_score": ["clean_egress_rerun" | "obtain_psi_key" | "..."]
}
```

`status: "BLOCKED"` entries MUST carry `score: null`. They are NOT counted as
PASS and NOT counted as FAIL. The gate verdict logic is:

### 8.2 Gate verdict logic

```
let scored     = entries where status = "SCORED"
let blocked    = entries where status = "BLOCKED"
let applicable = entries where status ∈ {"SCORED", "BLOCKED"}

IF blocked/applicable > 30%:
    verdict = "INCOMPLETE"   # too many blockers to grade; fix environment, re-run
ELIF any(entry.score < threshold for entry in scored):
    verdict = "FAIL"
ELSE:
    verdict = "PASS"
```

`INCOMPLETE` is a distinct outcome from `PASS` and `FAIL`. A run that is ≥30%
BLOCKED is neither — it is a prompt/environment fitness problem that must be
resolved before a PASS or FAIL verdict is meaningful.

### 8.3 Integrated summary schema

`integrated_review_summary.md` must include a top-line table:

| Audit | scored | blocked | not_applicable | verdict |
|---|---:|---:|---:|---|
| SEO | n | n | n | PASS / FAIL / INCOMPLETE |
| Performance | n | n | n | ... |
| Security | n | n | n | ... |
| Integrated | n | n | n | ... |

Inflating score by hiding BLOCKED rows is a P0 violation of §7.

---

## 9. Forbidden gate-level shortcuts (v1.1)

The following patterns, observed in the prior google.com run, are now explicit
anti-patterns and any runner/tool that produces them fails acceptance:

- Computing `min_expert_score` only over entries that have a numeric score,
  silently dropping BLOCKED rows.
- Aggregating `book_coverage_percent` without naming which methods were not
  attempted vs not applicable vs attempted-but-blocked.
- Emitting `integrated_review_summary.md` with `Passed: True` when any
  sub-audit has `status: INCOMPLETE` or when any Phase-0 blocker is active.
- Assigning `10.0/100` as a "default" when the verification matrix is
  materially incomplete.
- Using prompt-file name-drops (e.g. "Applied [SOUDERS] framework") as book-
  coverage evidence without linking to the specific output row where the
  method was executed.
