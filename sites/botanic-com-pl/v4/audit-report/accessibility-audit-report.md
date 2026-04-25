# Accessibility Audit v4 — botanic.com.pl

**Prompt version:** `accessibility-audit-prompt-v1.md` (new standalone prompt shipped with v4)
**Scan date:** 2026-04-22
**Run mode:** `outside_observer`
**Scope-fit:** PASS
**Method:** (K) axe-core 4.10.2 injected at runtime on 6 templates (WCAG 2.0 A/AA + 2.1 A/AA + 2.2 AA + best-practice tags) + heading-outline + landmark counts + viewport zoom check + (R) 6-template coverage.

---

## Executive summary

Lighthouse reports a11y **0.94** on mobile and desktop — the score v3 quoted. **This score is misleading**: it averages many heuristic passes against a single blocker (`meta-viewport`) which fails **on every one of 6 templates** we probed. axe-core, running a broader ruleset than Lighthouse's accessibility category, confirms **1 critical violation per template, 6/6**. Heading outline **fails on 4 of 6 templates (h1 = 0)**. The gate in `a11y_gate.json` reads **FAIL (global)**.

v3 reported this as "one failing Lighthouse audit (meta-viewport)". That was technically accurate and practically understated. v4 treats a11y as its own audit, not a by-catch of the SEO/Perf Lighthouse run, and scores it against the axe+WCAG matrix.

**Headline findings:**
1. **A11Y-V4-01 — CRITICAL · `user-scalable=no` on every template.** WCAG 1.4.4 (Resize Text). Motor/vision users who need pinch-zoom cannot use any page.
2. **A11Y-V4-02 — HIGH · No `<h1>` on 4 of 6 templates.** WCAG 1.3.1 + 2.4.6. Screen-reader users cannot navigate top-level.
3. **A11Y-V4-03 — MEDIUM · 18% of images missing `alt`.** WCAG 1.1.1 (carried from v3 SEO side, now scored against a11y).
4. **A11Y-V4-04 — UNKNOWN · Contrast audit NOT performed from outside.** axe caught none, but we have not done owner-mode CSS contrast verification. (v1 §K2 requirement; outside_observer can only sample.)

---

## axe-core results (§K, per template)

| Template | Critical | Serious | Moderate | Minor | Passes | Incomplete | Violation IDs |
|---|---:|---:|---:|---:|---:|---:|---|
| home_mobile | **1** | 0 | 0 | 0 | 26 | (many) | `meta-viewport` |
| home_desktop | **1** | 0 | 0 | 0 | 26 | (many) | `meta-viewport` |
| category_mobile | **1** | 0 | 0 | 0 | 27 | (many) | `meta-viewport` |
| filtered_category_mobile | **1** | 0 | 0 | 0 | 25 | (many) | `meta-viewport` |
| product_mobile | **1** | 0 | 0 | 0 | 26 | (many) | `meta-viewport` |
| cart_mobile | **1** | 0 | 0 | 0 | 25 | (many) | `meta-viewport` |

**Gate:** axe-core serious+critical must be 0 → **FAIL (1 × 6 = 6 critical violations across the template family)**.

Ruleset: `wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa, best-practice`. Result types: `violations, incomplete, passes`. (v3 used `wcag21aa + best-practice` only — missing base `wcag2aa`, which is why v3 found zero violations on smoke test.)

---

## Heading outline (§K5, per template)

| Template | h1 | first heading | depth (total) | WCAG 1.3.1 / 2.4.6 |
|---|:-:|---|:-:|:-:|
| home_mobile | 0 | H3 (empty) | 33 | ❌ |
| home_desktop | 0 | H3 | 33 | ❌ |
| category_mobile | 1 | (OK) | normal | ✅ |
| filtered_category_mobile | 0 | — | (thin) | ❌ |
| product_mobile | 1 | (OK) | normal | ✅ |
| cart_mobile | 0 | — | — | ❌ (cart is less critical but still fails the rule) |

**4/6 templates fail** heading structure. Same root cause identified in the SEO report — the shared layout doesn't emit an h1 slot.

---

## Landmarks (§K5)

axe's `landmark-one-main` audit is passing on all templates (the template has a `<main>`), but the absence of an h1 means assistive tech lands in a region it cannot title. No banner / contentinfo issues flagged. A full landmark structure scoring would require owner-mode inspection of the CMS-rendered DOM.

---

## Viewport zoom — the systemic blocker (§K4 § 1.4.4)

Every template emits:

```
<meta name="viewport" content="width=device-width, user-scalable=no, initial-scale=1.0, maximum-scale=1.0">
```

- Blocks pinch-zoom on mobile (`user-scalable=no`).
- Caps max zoom at 1.0 (`maximum-scale=1.0`).
- Combined: a low-vision user on a 4.7" phone cannot enlarge product photos or specs text.

**Peer comparison (unchanged from v3):** Botanic is the **only** site in the PL-garden-retail peer set (4 tested) that does this.

**Fix:**
```html
<meta name="viewport" content="width=device-width, initial-scale=1.0">
```
One template edit across the layout. Effort: 1 hour. Risk: low. Removes the single critical across all pages.

---

## Lighthouse a11y — why the 0.94 is misleading (§K1)

Lighthouse averages ~50 heuristic audits into one score. With one audit failing and ~49 passing, the score floors at ~0.94 regardless of how systemic the failing audit is. That's exactly what happens here: one fail (`meta-viewport`), but it fires on **every page**, **every form factor**, affecting **every mobile user who needs to zoom**.

Lighthouse a11y 0.94 is **not** "A / 94% accessible". It is "the one audit that fails, fails everywhere". The axe-core verdict (1 critical / page on 6/6 templates) represents the user-facing reality more accurately.

---

## WCAG 2.2 AA coverage matrix (§K3)

Selected criteria (full matrix in `a11y/wcag22_matrix.md` — not generated for v4 outside_observer; owner-mode required for full matrix).

| Criterion | Status | Evidence |
|---|:-:|---|
| 1.1.1 Non-text Content | ⚠ partial | 18% imgs missing alt (SEO-V4-06 / A11Y-V4-03) |
| 1.3.1 Info and Relationships | ❌ | h1 missing on 4/6 templates |
| 1.4.3 Contrast (Minimum) | ⚠ unverified | no failing axe contrast hits on sampled pages, but contrast audit against owner-mode designs not performed |
| 1.4.4 Resize Text | ❌ | `user-scalable=no` on every template |
| 1.4.10 Reflow | ⚠ unverified (owner-mode) | |
| 2.1.1 Keyboard | ⚠ unverified (needs manual) | |
| 2.4.4 Link Purpose | ⚠ unverified | |
| 2.4.6 Headings and Labels | ❌ | heading outline flat, no h1 |
| 2.4.11 Focus Not Obscured (Minimum) | ⚠ unverified | WCAG 2.2 new criterion |
| 3.3.8 Accessible Authentication | ⚠ unverified (owner-mode needed — login flow) | WCAG 2.2 new criterion |
| 4.1.2 Name, Role, Value | ⚠ unverified | |

**Scored criteria verdict: FAIL (3 criteria fail).** Unverified criteria are NOT PASS — they require manual / owner-mode testing.

---

## Findings v4

### A11Y-V4-01 — **CRITICAL** · `user-scalable=no` on every template (6/6)

WCAG 1.4.4 fail. axe critical × 6 templates. Motor + low-vision users cannot zoom.

- `effort_h`: 1
- `owner_team`: frontend
- `risk_rollback`: minimal (removing zoom restriction never degrades)
- Fix: `<meta name="viewport" content="width=device-width, initial-scale=1.0">`. One line in the shared layout.

### A11Y-V4-02 — **HIGH** · No `<h1>` on 4 of 6 templates

WCAG 1.3.1 + 2.4.6 fail. Screen-reader users lose top-level navigation landmark.

- `effort_h`: 4 (shared with SEO-V4-02)
- `owner_team`: frontend
- Fix: add h1 slot to layout; per-template override. See SEO report for copy.

### A11Y-V4-03 — **MEDIUM** · 18% of images missing `alt`

WCAG 1.1.1. 27 images without alt text out of 148 on home static HTML (unchanged from v3 SEO-03; re-scored here against a11y).

- `effort_h`: 8
- Fix: template-level alt-text audit. Decorative images → `alt=""`.

### A11Y-V4-04 — **UNKNOWN** · Contrast audit not performed outside-mode

axe detected no contrast failures on the sampled DOM, but outside_observer cannot enumerate the full design-system palette. Owner-mode audit of Figma/CSS tokens + axe full-page scans with DOM interactions recommended.

- `effort_h`: 16 (owner-mode workshop + design-system pass)
- Fix: run `pa11y-dashboard` or `Accessibility Insights` on logged-in and interactive flows.

### A11Y-V4-05 — **UNKNOWN** · Keyboard traps, focus management, ARIA patterns

Not tested outside-mode. The PWA shell likely has complex interactive widgets (dropdowns, filters, cookie banner) that need manual keyboard traversal + screen-reader verification.

- `effort_h`: 24
- Fix: manual keyboard + NVDA/VoiceOver walkthrough on 6 flows (nav, search, filter, add-to-cart, cart, checkout).

---

## 90-day priority

**Week 1 (5 h):**
- A11Y-V4-01 viewport fix (1 h)
- A11Y-V4-02 h1 on shared layout (4 h, shared with SEO)

**Week 2–3 (8 h):**
- A11Y-V4-03 alt-text sweep (8 h, shared with SEO)

**Month 2 (40 h):**
- A11Y-V4-04 contrast audit owner-mode (16 h) · A11Y-V4-05 keyboard + SR manual (24 h)

**Target after all above:** axe critical+serious = 0 on every template; WCAG 2.2 AA sampled criteria all PASS; Lighthouse a11y ≥ 0.97; peer-comparison parity on viewport.

---

## Scope / method limitations

- Keyboard-only traversal and screen-reader walkthrough NOT performed (requires manual session).
- Color-contrast audit limited to what axe detects in the rendered DOM; designer-token audit requires owner-mode.
- WCAG 2.2 new criteria (2.4.11 Focus Not Obscured, 3.3.8 Accessible Authentication) require interactive / owner-mode testing.
- Cognitive-accessibility heuristics (§K6 Nielsen overlap) not formally scored in v4 outside_observer; planned for v4.1 owner-mode extension.
