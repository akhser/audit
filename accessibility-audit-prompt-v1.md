# Accessibility Audit System v1 — Multi-Phase Executable Prompt

> **Created 2026-04-21, post-strict-30-expert review (Sutton 6.0, Meyer 7.5,
> Pickering 6.5, Nielsen 7.0).** A dedicated accessibility prompt was missing
> from the v3 pipeline; Lighthouse a11y category (0.94 on botanic) was being
> mis-used as "the a11y audit". v1 bounds that category to what it actually is
> (a sanity-check subset) and adds the real tools: axe-core, WCAG 2.2 matrix,
> Nielsen heuristics, inclusive-design patterns, screen-reader walkthrough,
> and contrast audit.
>
> **Binding.** Extended by `./elite-additions-v4.md` Section K. All §§ below
> binding as modified by that file.

---

## Phase 0 — Scope check

Inherit `phase0_scope_check.json` from the parent SEO / performance / security
audit. If standalone: populate `run_mode`, `target_type`, `scope_fit`. Accessibility
is applicable to every `target_type` — no scope exclusion exists.

## Phase 1 — Data gathering

### 1.1 Runtime probe extension

The runtime browser probe MUST inject axe-core 4.10+ and emit:

```
audit-data/a11y/<slug>_<ff>/axe_core_violations.json
```

Schema:
```json
{
  "url": "...",
  "form_factor": "mobile",
  "axe_version": "4.10.2",
  "ruleset": ["wcag21a","wcag21aa","wcag22aa","best-practice"],
  "violations": [
    { "id": "color-contrast", "impact": "serious", "nodes": 12, "selectors": ["..."] }
  ],
  "counts": { "critical": 0, "serious": 3, "moderate": 7, "minor": 4 }
}
```

### 1.2 WCAG 2.2 matrix

86 Success Criteria (A + AA). Each:
- `status: PASS | FAIL | NOT_TESTED | NOT_APPLICABLE`
- `evidence_path`
- `tooling` (axe | manual | runtime_probe | lighthouse | heuristic)

Silent `NOT_TESTED` without `cause` is forbidden.

### 1.3 Contrast audit

For every visible text node (Runtime DOM walk):
- computed `color` and `background-color` resolved
- contrast ratio vs WCAG 1.4.3 (4.5:1 body / 3:1 large) and 1.4.11 (3:1 UI)
- store node selector + ratio + verdict in `contrast_report.json`

Body-copy contrast failures are P0 findings.

### 1.4 Screen-reader trace (automated)

From runtime DOM:
- Heading outline: `h1→h6` in document order, with gaps flagged
- Landmark inventory: `main | nav | banner | contentinfo | complementary | form | search`
- First-10 announcements: focusable-in-DOM-order × (aria-label || textContent || alt || title)

`screen_reader_trace.json` emits all three.

### 1.5 Inclusive-design patterns (Pickering)

Runtime probes for:
- `window.matchMedia('(prefers-reduced-motion: reduce)')` honored → check no animation > 3s plays
- `(prefers-color-scheme: dark)` → any CSS custom-property or media-query response
- `:focus-visible` → computed outline on TAB to first 5 focusables
- skip-links: `<a href="#main">`-style anchor present + target exists
- 200% text-resize reflow: rerun probe with `deviceScaleFactor=2` and compare horizontal overflow
- YouTube facades / video embeds: captions track declared

### 1.6 Nielsen 10 heuristics

Manual-scored 1–5 against observed flows (home + primary task, e.g. add-to-cart for ecommerce). Each heuristic gets one sentence of justification. Heuristics scoring 1–2 are P0 findings.

## Phase 2 — Derivation

### 2.1 Gate

```
audit-data/a11y/a11y_gate.json
{
  "axe_serious_critical_count": 3,
  "wcag22_aa_pass_rate": 0.72,
  "heuristic_min_score": 2,
  "contrast_body_fail_count": 0,
  "inclusive_patterns_honored": 4,
  "inclusive_patterns_total": 7,
  "verdict": "FAIL"
}
```

Verdict = `PASS` requires:
- axe serious + critical = 0
- WCAG 2.2 AA pass rate ≥ 0.90
- no heuristic scored < 3
- body-copy contrast failures = 0

### 2.2 Findings

Every finding carries `effort_h`, `risk_rollback`, `owner_team`, `blocked_by`
(per elite-additions-v4 §T).

## Phase 3 — Output

```
audit-report/a11y-audit-report.md
```

Sections:
1. Executive summary (gate verdict + counts + worst 3 findings)
2. axe-core output summary
3. WCAG 2.2 matrix (collapsed: A / AA pass rates + failing SCs enumerated)
4. Contrast report
5. Heading outline + landmark inventory
6. Nielsen heuristics scorecard
7. Inclusive-design patterns matrix
8. Screen-reader announcement trace (first 10)
9. 90-day remediation plan with effort_h rollup

## Integration with global-review

Add to `global-review-criteria-v1.md` §8.3 table:
| Audit | SCORED / BLOCKED | Verdict |
| Accessibility | N / 0 | PASS / FAIL |

A11y BLOCKED counts against the integrated gate same as SEO / perf / security.

## Strict-panel expected experts (v1)

Marcy Sutton · Eric Meyer · Heydon Pickering · Jakob Nielsen · Léonie Watson ·
Karl Groves · Adrian Roselli · Scott O'Hara · Hidde de Vries · Sara Soueidan.

Strict-panel median ≥ 8.0 on the a11y deliverable alone is required before
claiming `elite-grade: true` at the integrated level.
