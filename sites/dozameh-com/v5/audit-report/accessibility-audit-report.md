# dozameh.com — Accessibility Audit Report

**Prompt family:** `accessibility-audit-prompt-v1.1.md` (v1.1 delta over v1.md) + `elite-additions-v5.md` + `global-review-criteria-v1.5.md`
**Report type:** Phase 2–4 analyst report over already-collected Phase 1 evidence (outside_observer, single-agent substitute run)
**Generated:** 2026-08-08

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`, per global-review-criteria-v1.5 §A.6)*

```
mode:              outside_observer
egress:            clean
sources_posture:   open_internet_only
site:               dozameh.com
run_id:              dozameh.com-20260807T162931Z-4249dc
schema_version:      v5.0
generated_at:        2026-08-07T16:29:31Z
ceilings:
  outside                    65.0%
  outside + §N               72.0%
  owner (future)             80.0%
  absolute_this_posture      65.0%
```

**Delivered coverage, this run** (`audit-data/coverage_self.json`, `generated_at: 2026-08-08T06:16:41Z`):

- `weighted_overall_pct` (all four domains blended): **79.5%**
- `domains.accessibility.weighted_pct` (self-declared, this domain): **100.0%** (126/126 universe items, all `FULL`)

Both figures are cited verbatim from `coverage_self.json` as global-review-criteria-v1.5 §A.6 requires. **§0 below explains why the 100.0% figure must not be read at face value** — it is the single most consequential integrity issue in this run's own bookkeeping, and it is more severe than the analogous SEO/performance coverage-rollup issues flagged in this run's sibling reports.

---

## §0 — Coverage-integrity note (read this before the findings)

This section exists because `global-review-criteria-v1.5.md` §9.7 forbids silently shipping an inflated coverage number, and because `accessibility-audit-prompt-v1.1.md` §1.1-W states its own domain-specific coverage ceiling in language precise enough to check this run against directly — unlike the SEO/performance domains, no inference is required here; the prompt says the number in plain text.

**1. `accessibility-audit-prompt-v1.1.md` §1.1-W is unambiguous about the ceiling for this exact universe.** Quoting it verbatim: *"v5 accessibility weighted coverage under `outside_observer + open_internet_only` ceiling: **~30%** automated (v1 baseline: ~9%; baseline universe: **126 items**). With the manual-checklist hand-off resolved by one human reviewer: **~75%**. Owner-mode ceiling stays **~85%**."* The baseline universe cited there — 126 items — is exactly `coverage_self.json::domains.accessibility.universe_N`. There is no ambiguity about which universe the ~30%/~75%/~85% figures apply to.

**2. `coverage_self.json` reports two things that both contradict §1.1-W:**

| What `coverage_self.json` says | What `accessibility-audit-prompt-v1.1.md` §1.1-W says | Discrepancy |
|---|---|---|
| `domains.accessibility.ceilings` = `{outside: 65.0, plus_N: 72.0, owner: 80.0, absolute_this_posture: 65.0}` | `outside_observer` ceiling ≈ **30%**, `+manual` ≈ **75%**, owner ≈ **85%** | The `ceilings` block is byte-identical to the SEO/performance/security domains' blocks in the same file — a generic elite-additions-v5 blended-run figure, not the accessibility-specific figure the accessibility prompt itself defines. This strongly suggests `tools/coverage_self_emit.py` writes one hard-coded `ceilings` object for every domain rather than sourcing each prompt's own §W table. |
| `domains.accessibility.weighted_pct` = **100.0** (126 `FULL`, 0 `PART`/`BLK-*`/`NONE`) | Automated-only coverage ≈ **30%**; only reaches ~75% *after* a human resolves `manual_checklist.md` | Even measured against the (already too generous) 65% figure the file itself uses, 100.0% overshoots by 35 points. Measured against the real, prompt-defined ~30% automated ceiling, it overshoots by **70 points** — this is exactly the pattern §1.1-W calls out by name: *"A run reporting > 30% automated under `outside_observer + open_internet_only` without the manual-checklist being populated is a §9.7 integrity failure and MUST be rejected in the strict-panel rescore."* |

**3. Root cause (consistent with the same-run SEO and performance reports' §0 sections):** every one of the 126 `accessibility` items in `coverage_self.json` resolves to `FULL` because its category's single expected-evidence artifact (`a11y/axe_report.json`, `a11y/keyboard_walk.json`, `a11y/contrast_runtime.json`, etc.) exists on disk **and that artifact's own top-level `status` field is `"FULL"`**. That top-level `status: "FULL"` is *accurate* in the narrow §X.3 sense — the probe genuinely ran, against the live site, and produced real per-node evidence (this is not a placeholder-data problem; every artifact audited for this report contains hundreds of genuine measurements, cited throughout §3–§13 below). The bug is conflating **"the probe completed successfully"** with **"this fraction of the WCAG methodology is now automated-covered."** Those are different claims. `a11y_gate.json` — produced by the same pipeline, two hours earlier — already states the honest number in its own `verdict` field: **`FAIL`**, with a WCAG 2.2 AA pass rate of **18.18%** (see §2). A pipeline that can simultaneously emit `a11y_gate.json::verdict = "FAIL"` and `coverage_self.json::domains.accessibility.weighted_pct = 100.0` for the same evidence is internally inconsistent, and this report treats the gate file — not the coverage rollup — as the domain's ground truth.

**4. `audit-data/a11y/manual_checklist.md` — a required v1.1 artifact — was not present on disk before this report.** `accessibility-audit-prompt-v1.1.md` §1.1-Manual requires it in every run ("required in every report — §Z evidence-map row for it"), and its presence/absence is directly diagnostic of whether the ~75% manual-assisted ceiling was ever within reach for this run. This report ran the repository's own pre-existing, unmodified generator — `sites/dozameh-com/v5/_scripts/build_manual_checklist.py` — against the real gate artifacts to produce it (no hand-authored content; the script mechanically pulls every `verdict: "review"` row from `keyboard_walk.json`/`form_walker.json`/`contrast_runtime.json`, every `NOT_TESTED` row from `wcag22_matrix.json`, and the Pickering/COGA ambiguous items). The result — 23 review items, 14 NOT_TESTED SCs — is used throughout §14 below. Its prior absence is itself evidence that the 100.0% self-declared figure could not have accounted for the manual bridge the prompt requires.

**Net effect:** this report treats `coverage_self.json::domains.accessibility.weighted_pct = 100.0%` as **not credible** and does not repeat it as a headline claim anywhere below. The credible, artifact-grounded picture is: **four mandatory JSON gates (G-A1..G-A4) genuinely ran to completion and are schema-valid (`FULL`)** — a real, substantial automated pass consistent with the ~30% ceiling v1.1 itself sets as the target for a well-executed `outside_observer` run — **but the underlying accessibility outcome the automation measured is `FAIL`**, and roughly half the WCAG 2.2 A+AA matrix (37/55 rows: 14 `NOT_TESTED` + `6` `REVIEW` + 13 correctly `NOT_APPLICABLE`, only 22 rows actually determined pass/fail) still requires the human reviewer the manual checklist now hands off to.

**Recommendation to the pipeline owner:** (1) make `coverage_self_emit.py` read each domain's own prompt-file `§W`/ceiling table instead of writing one shared `{65/72/80}` block into every domain; (2) stop letting a category-level artifact's mere presence-and-own-status roll up to `FULL` for every sub-item in that category — at minimum, cross-reference the artifact's *content* (e.g., `a11y_gate.json::verdict`, `wcag22_matrix.json::summary.wcag22_aa_pass_rate_over_all_a_aa_rows`) before declaring outcome-level coverage; (3) wire `_scripts/build_manual_checklist.py` (or its logic) into the standard run so `manual_checklist.md` is never missing at report time.

---

## Executive summary

dozameh.com is a Russian-language MODX/Bootstrap-3 site for BelDozaMekh, a Belarusian dealer of agricultural/grain-processing equipment, with a phone/WhatsApp/callback-form lead-generation flow rather than a cart. Seven templates were audited live via Playwright + CDP under `outside_observer`, clean egress, no active testing (§N off): home, category root, a filtered subcategory (drobilki), one product-detail page, the contacts/order-form page, the news/blog listing, and a synthetic 404. All four v1.1 mandatory JSON gates (`keyboard_walk.json`, `form_walker.json`, `target_size_scan.json`, `contrast_runtime.json`) are schema-valid `FULL`, alongside the v1-retained artifacts (`axe_core_violations.json`/`axe_report.json`, `wcag22_matrix.json`, `screen_reader_trace.json`) and the v1.1 extensions (`landmark_matrix.json`, `motion_probe.json`, `coga_heuristics.json`, `inclusive_patterns.json`, `ax_tree_full_home_mobile.json`). `tools/gate_check.py` confirms all 23 registry gates pass with zero blockers (see the validation run cited at the end of this report).

**The self-scored `a11y_gate.json` verdict is `FAIL`.** The three hardest numbers: **127** axe-core `serious`+`critical` violation-nodes (threshold for PASS is 0), **18.18%** WCAG 2.2 AA pass rate over all 55 applicable-level A+AA rows (threshold ≥ 90%; even the more forgiving "determined rows only" denominator — excluding `NOT_APPLICABLE`/`NOT_TESTED`/`REVIEW` — is **45.45%**), and **46 of 323** sampled text nodes (14.2%) below the WCAG 1.4.3 contrast minimum, which is a P0 by the audit's own binding rule (body-copy contrast failures are P0 findings).

**The five most consequential, template-repeating findings** are: (1) **no skip-to-content link on any of the 7 audited templates** (WCAG 2.4.1 fail, sitewide — every keyboard/screen-reader user must tab or swipe through a 13–48-stop header/nav block before reaching page content on every single page); (2) **the sitewide search input has no programmatic label anywhere** (WCAG 1.3.1/3.3.2 fail, all 7 templates — one `<input>` selector, `div#bs-example-navbar-collapse-1>form.navbar-form>...>input.form-control`, repeats verbatim on every template); (3) **93 of 372 sampled interactive targets (25%) fall below the WCAG 2.5.8 24×24px minimum**, concentrated on the header's phone-number link (300×16px, repeated 3× per template — the primary conversion mechanism on a lead-gen-only site) and the 3 unlabeled header social-media icons; (4) **axe-core found 8 `image-alt` and 1 `aria-allowed-attr` critical violation** plus **31-node `link-name`** and **53-node `color-contrast`** serious violations, all recurring across 5 of 7 templates; and (5) **3 header social-media icon links announce nothing to a screen reader** (`(no accessible name)`) and sit inside the very first 10 DOM-order-focusable elements on every one of the 7 templates — meaning every screen-reader visit to this site begins with 3 unlabeled controls before any real content is reached.

**A real strength worth stating plainly:** keyboard operability is structurally sound. All 155 sampled tab stops across 7 templates were reachable via Tab alone with no keyboard trap (WCAG 2.1.1/2.1.2 pass sitewide), on-focus context changes never occurred unexpectedly (3.2.1 pass), and the header/nav/phone-help surface sits in the same relative DOM position on every template (3.2.3 pass, corroborated by `coga_heuristics.json`). The defects here are overwhelmingly labeling, contrast, and target-size debt on a legacy jQuery/Bootstrap-3/MODX template — not a fundamentally unusable interaction model.

Per this run's coverage-integrity finding (§0), the 100.0% self-declared accessibility coverage number in `coverage_self.json` is not used as a headline claim anywhere in this report; the `a11y_gate.json` `FAIL` verdict and the artifact-level evidence in §2–§13 are the basis for every finding below.

---

## §1 — Environment notes & data collection log

| Item | Value | Confidence |
|---|---|---|
| Templates audited | 7: home, category (`/products/`), filtered subcategory (`/products/drobilki/`), product detail (1 of many SKUs), contacts/order-form, news/blog listing, synthetic 404 | measured (§R-min template minimum satisfied; no cart/checkout template exists on this phone/WhatsApp-order site — genuinely not applicable, mirroring the same-run SEO report's architecture note) |
| Runtime tooling | Playwright + CDP, axe-core 4.10.2 (ruleset `wcag2a`/`wcag2aa`/`wcag21a`/`wcag21aa`/`wcag22aa`/`best-practice`), custom keyboard/form/target-size/contrast walkers per v1.1 §1.1-G-A1..G-A4, CDP `Accessibility.getFullAXTree` | measured, real runtime evidence (not simulated) |
| pa11y OSS AT-approximation (§1.1-SR-Walk) | **BLK-PASS** — `pa11y_not_installed_in_offline_runners_node_modules`; installing it would require a live npm-registry fetch outside the §AA.2 open-sources whitelist. axe-core (already vendored) was used as the OSS AT-approximation substitute instead, cross-referenced into `wcag22_matrix.json` | confirmed BLK-PASS, correctly present-but-blocked rather than silently omitted |
| Active testing (§N) | Off. No live form submission was performed (affects WCAG 3.3.1/3.3.3/3.2.2/4.1.3 — all `NOT_TESTED`, see §4/§14) | confirmed by design this run |
| `manual_checklist.md` | Not present at run time; generated for this report from `_scripts/build_manual_checklist.py` against the real gate artifacts (see §0.4, §14) | gap, stated explicitly and closed in this report |
| `findings.json` | Not present under `audit-data/` for the a11y domain this run (mirrors the same absence noted in this run's SEO report) — findings referenced by ID below are this report's own synthesis directly from the gate artifacts | gap, stated explicitly |
| `ax_tree_full_<slug>.json` | Only `ax_tree_full_home_mobile.json` present (1 of 7 templates) — 853 real AX nodes captured, 500 persisted in the file (truncated). The other 6 templates' full AX trees were not separately persisted this cycle | gap, stated explicitly — `screen_reader_trace.json`'s per-template heading/landmark/first-10 extraction (§9) still covers all 7 templates independently of the full-tree dump |
| `contrast_runtime.json::custom_properties_seen` | Empty array (0 entries) on every page — the CSS custom-property/design-token harvest (v1.1 §1.1-G-A4 Step 1) returned nothing, even though 323 real per-text-node contrast measurements were captured successfully (Step 2 ran fully) | gap, stated explicitly — `contrast_tokens_diff.json` is correctly not emitted (BLK-OWNER by design per elite-additions-v5 "L" update: design-token diffs require owner input) |

**Data-completeness verdict:** All 7 §R-min-equivalent templates for this site's architecture were audited with real runtime probes; the four mandatory v1.1 gates plus the v1 core artifacts are genuinely `FULL` (not placeholder). The gap is not in probe execution — it is in the manual-checklist artifact (closed by this report) and the coverage self-declaration's honesty (§0), not in the underlying data quality.

---

## §2 — Gate verdict (`a11y_gate.json`, Phase 2.1)

```
status:     FULL
verdict:    FAIL
```

| Criterion | Threshold | Actual | Pass? |
|---|---:|---:|:-:|
| axe-core serious+critical node count | 0 | **127** | ✗ |
| WCAG 2.2 AA pass rate (all A+AA rows) | ≥ 0.90 | **0.1818** | ✗ |
| Body-copy contrast failures | 0 | **46** | ✗ |
| Nielsen heuristic minimum score | ≥ 3.0 | *(scored in §12 below — model-rendered against observed flows per v1 §1.6; not pre-populated in the gate file)* | see §12 |

**`critical_blockers` (verbatim from `a11y_gate.json`):**

1. No skip-to-content link on any of the 7 audited templates (WCAG 2.4.1)
2. Search-form input has no programmatically associated label (WCAG 1.3.1 / 3.3.2), repeated on every template
3. 46 text node(s) sampled below WCAG 1.4.3 contrast minimum
4. 93 interactive target(s) below the 24×24 CSS px minimum (WCAG 2.5.8), most repeatedly the header phone-number link
5. 2 focused elements obscured by overlapping UI on contact-form/404 templates (WCAG 2.4.11)
6. axe-core: `aria-allowed-attr` (critical) + `image-alt` (critical) + `link-name` (serious) violations present

Every one of these six blockers is independently traceable to a specific artifact and re-derived from first principles in §3–§9 below — none is taken on faith from the gate file alone.

---

## §3 — axe-core violation inventory (Phase 1.1, `axe_report.json` / `axe_core_violations.json`)

axe-core **4.10.2**, ruleset `['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']`, injected via Playwright + CDP against all 7 live templates (`status: FULL`, real runtime evidence — `axe_core_violations.json` and `axe_report.json` are byte-identical in this run).

**Totals across 7 templates:** 9 critical + 118 serious + 62 moderate + 0 minor = **189 violation instances**, of which **127 are serious+critical** (the number the gate's PASS threshold of 0 is measured against).

| Rule ID | Impact | Node count (all pages) | Pages affected (of 7) | WCAG tags | One-line description |
|---|---|---:|---:|---|---|
| `image-alt` | **critical** | 8 | 5 | wcag2a, wcag111 (1.1.1) | Images must have alternate text |
| `aria-allowed-attr` | **critical** | 1 | 1 | wcag2a, wcag412 (4.1.2) | Element's role does not support the ARIA attribute(s) it carries |
| `color-contrast` | serious | 53 | 5 | wcag2aa, wcag143 (1.4.3) | Elements must meet minimum color-contrast ratio thresholds |
| `link-name` | serious | 31 | 5 | wcag2a, wcag244/wcag412 (2.4.4/4.1.2) | Links must have discernible text |
| `link-in-text-block` | serious | 21 | 5 | wcag2a, wcag141 (1.4.1) | Links must be distinguishable from surrounding text without relying on color |
| `scrollable-region-focusable` | serious | 8 | 5 | wcag2a, wcag211/wcag213 (2.1.1/2.1.3) | Scrollable region must have keyboard access |
| `target-size` | serious | 5 | 1 | wcag22aa, wcag258 (2.5.8) | Touch target must have sufficient size and spacing (axe's own independent target-size rule, distinct from — and a partial cross-check against — the custom `target_size_scan.json` walker in §7, which found 93 fails on the same page vs axe's 5; axe's built-in rule is deliberately more conservative/lower-recall) |
| `region` | moderate | 61 | 5 | (best-practice, no WCAG tag) | Content should be contained by a landmark region |
| `heading-order` | moderate | 1 | 1 | (best-practice, no WCAG tag) | Heading levels should only increase by one — this single flagged instance corroborates the home-page heading-order anomaly independently found in §9 (three `<h4>`s appear before the page's own `<h1>` in DOM order) |

**Per-template breakdown:**

| Template | URL | Critical | Serious | Moderate |
|---|---|---:|---:|---:|
| home | `/` | 2 | 24 | 13 |
| category | `/products/` | 1 | 14 | 8 |
| filtered category | `/products/drobilki/` | 1 | 16 | 8 |
| product detail | `/products/drobilka-dlya-sena-n119-sn.html` | 1 | 15 | 8 |
| contacts/order-form | `/contacts.html` | 2 | 16 | 9 |
| news/blog | `/news/` | 1 | 19 | 8 |
| 404 | (nonexistent path) | 1 | 14 | 8 |

The pattern is remarkably flat across templates — this is a shared-header/shared-footer/shared-template defect set, not a page-specific one. Fixing the header/nav/search markup once (shared across all 7 templates in this MODX build) would resolve the large majority of the `image-alt`, `link-name`, `region`, and `color-contrast` instances simultaneously, since the same selectors repeat template-to-template (confirmed by cross-referencing against §5–§8's per-template selector lists below).

---

## §4 — WCAG 2.2 SC-by-SC matrix (Phase 1.2, `wcag22_matrix.json`)

**Methodology note (carried verbatim from the artifact):** *"This matrix covers the 55 official WCAG 2.2 Level A+AA success criteria (the `accessibility-audit-prompt-v1.md` Phase-1.2 figure of '86 SC (A+AA)' does not match the W3C REC count for A+AA alone — 86 is closer to the A+AA+AAA total across all three conformance levels). This run reports the standards-accurate 55 A+AA rows plus 8 illustrative AAA rows (63 total) rather than silently padding to 86."* This report treats that self-correction as the more trustworthy figure and flags the discrepancy explicitly rather than silently reconciling to either prompt's stated count.

**Summary (from `wcag22_matrix.json::summary`):**

| Metric | Value |
|---|---:|
| A+AA rows total | 55 |
| `NOT_APPLICABLE` | 13 |
| Applicable rows | 42 |
| `PASS` | 10 |
| `FAIL` | 12 |
| `REVIEW` | 6 |
| `NOT_TESTED` | 14 |
| **WCAG 2.2 AA pass rate, over all 55 A+AA rows** | **18.18%** |
| **WCAG 2.2 AA pass rate, over determined rows only** (excludes N/A, NOT_TESTED, REVIEW) | **45.45%** (10 of 22) |

Even the more forgiving "determined rows only" denominator — the fairest possible reading of automated coverage — is well under the gate's 90% PASS bar, and just over 1 in 3 of the 55 total rows (19 rows: 14 `NOT_TESTED` + 6 `REVIEW`, with 1 row double-counted between categories corrected to 20 distinct undetermined rows) still require the human reviewer handed off to in §14.

### §4.1 — Full matrix, grouped by WCAG principle

**Principle 1 — Perceivable**

| SC | Name | Level | Status | Cause |
|---|---|:-:|:-:|---|
| 1.1.1 | Non-text Content | A | **FAIL** | axe `image-alt` fired on 5/7 templates, 8 nodes (critical) |
| 1.2.1 | Audio-only/Video-only (Prerecorded) | A | N/A | No `<audio>`/`<video>` elements found |
| 1.2.2 | Captions (Prerecorded) | A | N/A | No native video with prerecorded content; no YouTube embeds in DOM (only an external profile link) |
| 1.2.3 | Audio Description or Media Alternative | A | N/A | No prerecorded video content |
| 1.2.4 | Captions (Live) | AA | N/A | No live audio/video streaming |
| 1.2.5 | Audio Description (Prerecorded) | AA | N/A | No prerecorded video content |
| 1.3.1 | Info and Relationships | A | **FAIL** | Search-form input has no associated label on all 7 templates; heading landmark present on all 7 |
| 1.3.2 | Meaningful Sequence | A | NOT_TESTED | Requires manual visual-vs-DOM/AT reading-order comparison |
| 1.3.3 | Sensory Characteristics | A | NOT_TESTED | Requires manual content review for shape/position/sound-only instructions |
| 1.3.4 | Orientation | AA | NOT_TESTED | Requires device-rotation emulation + visual comparison |
| 1.3.5 | Identify Input Purpose | AA | **FAIL** | Name/phone fields on the callback (`orderCall`) form lack recognizable `autocomplete` tokens, all 7 templates |
| 1.4.1 | Use of Color | A | **FAIL** | axe `link-in-text-block` fired on 5/7 templates, 21 nodes (serious) |
| 1.4.2 | Audio Control | A | N/A | No auto-playing audio (0 autoplay `<video>`, no `<audio>` in DOM) |
| 1.4.3 | Contrast (Minimum) | AA | **FAIL** | 46/323 sampled text nodes below threshold (APCA cross-checked); worst: `nav.navbar>...>span.sr-only` "Toggle navigation", ratio 2.39, APCA Lc −19.4 |
| 1.4.4 | Resize Text | AA | PASS | 200%-resize proxy produced no added horizontal overflow, 7/7 templates |
| 1.4.5 | Images of Text | AA | NOT_TESTED | Requires OCR/visual classification; listed as automation-unreachable in v1.1 §1.1-Manual item 5 |
| 1.4.10 | Reflow | AA | PASS | No horizontal scroll introduced at 200% zoom, 7/7 templates (proxy method) |
| 1.4.11 | Non-text Contrast | AA | REVIEW | UI-component contrast (borders/focus indicators/icons) not separately isolated from text contrast this pass |
| 1.4.12 | Text Spacing | AA | NOT_TESTED | Requires injecting WCAG text-spacing bookmarklet CSS overrides |
| 1.4.13 | Content on Hover or Focus | AA | NOT_TESTED | Requires interactive hover/focus tooltip dismissibility testing per instance |

**Principle 2 — Operable**

| SC | Name | Level | Status | Cause |
|---|---|:-:|:-:|---|
| 2.1.1 | Keyboard | A | **PASS** | All 7 templates: every discovered interactive element reachable via Tab alone (155 stops total); no mouse-only trap |
| 2.1.2 | No Keyboard Trap | A | **PASS** | Tab traversal terminated/cycled cleanly on all 7 templates within an 80-tab cap |
| 2.1.4 | Character Key Shortcuts | A | NOT_TESTED | Requires manual keydown-handler enumeration |
| 2.2.1 | Timing Adjustable | A | N/A | No session timeouts/countdowns/auto-advancing content detected |
| 2.2.2 | Pause, Stop, Hide | A | REVIEW | Homepage owl-carousel widget; autoplay behaviour + pause control not confirmed under no-active-testing posture |
| 2.3.1 | Three Flashes or Below Threshold | A | NOT_TESTED | Requires frame-by-frame flash-rate analysis |
| 2.4.1 | Bypass Blocks | A | **FAIL** | No skip-to-content link on any of the 7 templates |
| 2.4.2 | Page Titled | A | PASS | Non-empty `<title>`, all 7 templates |
| 2.4.3 | Focus Order | A | REVIEW | Tab order captured; logical/visual correspondence not independently graded |
| 2.4.4 | Link Purpose (In Context) | A | **FAIL** | axe `link-name` fired on 5/7 templates, 31 nodes (serious) |
| 2.4.5 | Multiple Ways | AA | PASS | Nav menu + search form on every template, plus published `sitemap.xml` |
| 2.4.6 | Headings and Labels | AA | REVIEW | Heading-level gaps detected on 4/7 templates |
| 2.4.7 | Focus Visible | AA | **FAIL** | 1–2 focusable elements per template have `outline:none` with no compensating box-shadow, all 7 templates |
| 2.4.11 | Focus Not Obscured (Minimum) | AA | **FAIL** | 2 focused elements obscured by overlapping UI on contact-form and 404 templates |
| 2.5.1 | Pointer Gestures | A | N/A | No multi-point/path-based gesture handlers found |
| 2.5.2 | Pointer Cancellation | A | NOT_TESTED | Requires pointerdown/pointerup handler inspection per widget |
| 2.5.3 | Label in Name | A | REVIEW | Not independently cross-checked; no axe violation fired |
| 2.5.4 | Motion Actuation | A | N/A | No device-motion/shake-triggered functionality |
| 2.5.7 | Dragging Movements | AA | N/A | No drag-and-drop widgets detected |
| 2.5.8 | Target Size (Minimum) | AA | **FAIL** | 93/372 sampled targets across 7 templates below 24×24 CSS px with no exception applying; recurring: header phone-number link, 300×16px |

**Principle 3 — Understandable**

| SC | Name | Level | Status | Cause |
|---|---|:-:|:-:|---|
| 3.1.1 | Language of Page | A | PASS | `<html lang="ru">` present, 7/7 templates |
| 3.1.2 | Language of Parts | AA | NOT_TESTED | Requires per-fragment lang-attribute audit |
| 3.2.1 | On Focus | A | PASS | No unexpected context changes observed on focus during 80-stop traversal, any template |
| 3.2.2 | On Input | A | NOT_TESTED | Requires exercising each control's on-change behaviour (no-active-testing posture) |
| 3.2.3 | Consistent Navigation | AA | PASS | Header nav/search/phone block in same relative DOM position, 7/7 templates |
| 3.2.4 | Consistent Identification | AA | REVIEW | Icon-only controls (carousel arrows, close "×") not cross-template-diffed for naming consistency |
| 3.2.6 | Consistent Help | A | PASS | Phone-number contact link in the header, 7/7 templates |
| 3.3.1 | Error Identification | A | NOT_TESTED | No live form submission performed (no-active-testing posture) |
| 3.3.2 | Labels or Instructions | A | **FAIL** | Search-input field has no label/placeholder-as-label association exposed programmatically, any template |
| 3.3.3 | Error Suggestion | AA | NOT_TESTED | Requires live invalid-input submission |
| 3.3.4 | Error Prevention (Legal/Financial/Data) | AA | N/A | No legal/financial/binding-transaction forms — only a lead-generation callback form |
| 3.3.7 | Redundant Entry | A | N/A | No multi-step form flow |
| 3.3.8 | Accessible Authentication (Minimum) | AA | N/A | No authentication/login flow on this dealer-catalog site |

**Principle 4 — Robust**

| SC | Name | Level | Status | Cause |
|---|---|:-:|:-:|---|
| 4.1.2 | Name, Role, Value | A | **FAIL** | axe `aria-allowed-attr` (critical) + `link-name` (serious, 31 node refs) — several links/buttons lack a discernible accessible name |
| 4.1.3 | Status Messages | AA | NOT_TESTED | Requires triggering a live status update + checking `aria-live` wiring |

**AAA (illustrative, 8 rows — not part of the A+AA denominator above)**

| SC | Name | Status | Cause |
|---|---|:-:|---|
| 1.4.6 Contrast (Enhanced) | REVIEW | 7:1 ratio not separately tallied this pass; per-node AAA verdict is re-aggregable from `contrast_runtime.json` on request |
| 2.1.3 Keyboard (No Exception) | PASS | No keyboard-inaccessible functionality identified during traversal |
| 2.2.3 No Timing | N/A | No timed content found |
| 2.4.8 Location | REVIEW | Breadcrumbs not confirmed present/absent across all templates; spot-checked on product template only |
| 2.4.9 Link Purpose (Link Only) | **FAIL** | Several links rely on surrounding context rather than link text alone (e.g. "Подробнее"/"Читать далее" repeated across cards) |
| 2.4.10 Section Headings | REVIEW | Heading outline captured; section-level completeness not independently graded |
| 2.5.5 Target Size (Enhanced) | **FAIL** | 93/372 targets already fail the lower 24px AA bar, so the 44px AAA bar is *a fortiori* not met |
| 3.3.9 Accessible Authentication (Enhanced) | N/A | No authentication flow exists |

### §4.2 — Drill-down on the 12 A+AA `FAIL` rows

The 12 failing rows cluster into 5 root causes, each traceable to one artifact:

1. **Missing/absent labels (1.3.1, 1.3.5, 3.3.2)** — the single sitewide search input, repeated on all 7 templates, is the common thread for 1.3.1 and 3.3.2; the `orderCall` callback-form name/phone fields lacking `autocomplete` tokens drive 1.3.5. See §6.
2. **Contrast (1.4.3)** — 46/323 nodes fail; see §8.
3. **Color-only link distinction (1.4.1)** — axe `link-in-text-block`, 21 nodes, 5/7 templates; in-copy links are not visually distinguished from surrounding text by anything other than color, so a color-vision-deficient reader cannot tell prose from a link.
4. **Keyboard/focus surfacing (2.4.1, 2.4.7, 2.4.11)** — no skip-link anywhere; focus-visible removed on 1–2 elements per template; 2 focus-obscured cases on contact/404 (a Yandex Maps `ymaps` listbox widget covering the focused element). See §5.
5. **Accessible names (2.4.4, 4.1.2, 1.1.1)** — axe `link-name` (31 nodes), `aria-allowed-attr` (1 node, critical), `image-alt` (8 nodes, critical). See §3, §9.
6. **Target size (2.5.8)** — 93/372 targets undersized; see §7.

(1.3.1's "no associated label" finding and 3.3.2's "no label/placeholder-as-label association" finding are the same underlying defect — the search input — surfaced under two different SC numbers per WCAG's own cross-referencing; counted once in the root-cause list above but twice in the 12-row `FAIL` count, which is expected and not a double-counting error in this report.)

---

## §5 — Keyboard walk (G-A1, `keyboard_walk.json`, WCAG Principle 2)

Real Playwright Tab-traversal (80-tab cap) executed per template, capturing tab order, accessible name, bounding rect, `focus-visible` (computed `outline`), and `focus-obscured` (element-from-point z-index check) per stop.

| Template | URL | Tab stops | Skip link | 2.4.7 focus-visible | 2.4.11 focus-obscured | 2.1.2 trap |
|---|---|---:|:-:|---|---|:-:|
| home | `/` | 14 | none | 1/14 no visible indicator — **fail** | pass (all 14 visible) | pass |
| category | `/products/` | 13 | none | 1/13 — **fail** | pass | pass |
| filtered category | `/products/drobilki/` | 16 | none | 1/16 — **fail** | pass | pass |
| product detail | `/products/drobilka-dlya-sena-n119-sn.html` | 14 | none | 1/14 — **fail** | pass | pass |
| contacts/order-form | `/contacts.html` | 48 | none | 2/48 — **fail** | **2 obscured — fail** (`ymaps...listbox__list`) | pass |
| news/blog | `/news/` | 23 | none | 1/23 — **fail** | pass | pass |
| 404 | (nonexistent path) | 27 | none | 2/27 — **fail** | **2 obscured — fail** (`ymaps...listbox__list`) | pass |
| **Total** | | **155** | **0/7** | **9 elements sitewide** | **2 templates** | **0 traps** |

**Findings:**

- **2.4.1 Bypass Blocks — FAIL, sitewide (all 7 templates):** zero skip-to-content (or other bypass-blocks) anchors detected anywhere. On the contacts page this means 48 tab stops before a keyboard user can act on the page's actual content — the single worst case in the audited set, and notably the page most likely to host the primary conversion action (the callback/order form).
- **2.4.7 Focus Visible — FAIL, sitewide:** 1–2 elements per template have `outline: none` with no compensating `box-shadow` or other focus treatment. The count is small per template (9 elements total across 155 stops) but recurs on every template, meaning it is very likely a single shared CSS rule (probably targeting one control class, e.g. the search input or a nav toggle) rather than 9 independent authoring mistakes — worth fixing once, sitewide.
- **2.4.11 Focus Not Obscured — FAIL, 2/7 templates (contacts, 404):** the obscuring element is consistently a Yandex Maps (`ymaps`) autocomplete/listbox widget (`ymaps.ymaps-2-1-79-listbox__panel > ymaps.ymaps-2-1-79-listbox__list`) painted over a focused element. This is a third-party embedded-widget defect, not first-party markup — remediation likely requires either a Yandex Maps API configuration change or a first-party CSS override to raise the focused element's stacking context above the widget's overlay.
- **2.1.1/2.1.2 Keyboard / No Keyboard Trap — PASS, sitewide:** this is the clearest strength in the whole audit. 155 real tab stops across 7 templates, zero traps, zero mouse-only-reachable functionality detected. A legacy jQuery/Bootstrap-3 template of this vintage very often fails this basic bar (custom carousels and modal dialogs are classic keyboard-trap sources) — dozameh.com does not.
- **3.2.1 On Focus — PASS, sitewide:** no unexpected navigation or new-window opens were triggered by focus alone during any of the 155 stops.

---

## §6 — Form walker (G-A2, `form_walker.json`, WCAG 1.3.1 / 1.3.5 / 3.3.1 / 3.3.3 / 4.1.2)

**15 form instances captured across 7 templates**, resolving to 3 distinct form types that repeat template-to-template:

1. **Sitewide header search** (`div#bs-example-navbar-collapse-1>form.navbar-form`, 1 field) — present on all 7 templates.
2. **`orderCall` callback modal** (`form#orderCall`, 3 fields: name, phone, msg) — present on all 7 templates.
3. **Contacts-page ajax contact form** (`div.col-md-6>div.row>div.col-md-12>form.ajax_form`, 4 fields: name, email, phone, msg) — present only on `/contacts.html`.

| Form | Fields | 1.3.1 label assoc. | 1.3.5 autocomplete | 3.3.1 error ID | 4.1.2 aria-required |
|---|---:|---|---|---|---|
| Header search (×7 templates) | 1 (`search`, no `for`/wrap/`aria-label`/`aria-labelledby`) | **FAIL** — 0/1 labeled | pass (no personal-data-purpose field present) | REVIEW — no live submit performed | pass |
| `orderCall` modal (×7 templates) | 3 (`name`, `phone`, `msg`, all `for=id` labeled) | pass — 3/3 labeled | **FAIL** — 2/3 (name, phone) missing recognizable `autocomplete` token | REVIEW — no live submit performed | REVIEW — 3/3 required fields lack `aria-required="true"` |
| Contacts ajax form (`/contacts.html` only) | 4 (`name`, `email`, `phone`, `msg`, all `for=id` labeled) | pass — 4/4 labeled | **FAIL** — 3/4 (name, email, phone) missing recognizable `autocomplete` token | REVIEW — no live submit performed | REVIEW — 3/4 required fields lack `aria-required="true"` |

**Findings:**

- **1.3.1/3.3.2 — the search input, sitewide (7/7 templates):** the exact same selector (`div#bs-example-navbar-collapse-1>form.navbar-form>div.form-group>input.form-control`) is unlabeled on every template — a single shared-header fix resolves this everywhere at once. This is the highest-visibility labeling defect in the audit: a screen-reader user tabbing to the search box hears only "edit text," with no indication of its purpose.
- **1.3.5 — the `orderCall` and contacts-ajax forms both correctly `<label for=id>`-associate every field (a genuine strength — 1.3.1 passes on both), but neither exposes `autocomplete` tokens** on the name/email/phone fields. This is a real, if lower-severity, defect: browser/AT autofill for these clearly-personal-data fields (someone requesting a callback types their name and phone number) is silently disabled, adding friction to the site's primary lead-generation mechanism specifically.
- **3.3.1/3.3.3 — genuinely `NOT_TESTED`, not silently passed.** No live form submission was attempted under this `outside_observer` + no-active-testing run; error-message wiring (does an invalid submit surface an accessible, `aria-live`-announced error?) is unknown and is the single largest item handed to the manual reviewer in §14 — 21 of the 23 `verdict: review` rows in `manual_checklist.md` are 3.3.1 rows, one per form instance.
- **4.1.2 required-state exposure — REVIEW, not a hard fail per WAI-ARIA APG** (HTML `required` alone is valid without a redundant `aria-required`), but flagged because it reduces AT redundancy — worth a low-cost fix (`aria-required="true"` costs nothing and is defensive against AT/browser combinations that don't fully expose native HTML validity state).

---

## §7 — Target-size scan (G-A3, `target_size_scan.json`, WCAG 2.5.8 Target Size (Minimum))

**372 interactive targets sampled across 7 templates; 93 (25.0%) fail** the 24×24 CSS-px minimum with no applicable exception, cross-corroborated by axe-core's independent (lower-recall) `target-size` rule (5 nodes flagged on the home template alone, a strict subset of this walker's 17 home-page fails).

| Template | Targets sampled | Fails | Fail rate |
|---|---:|---:|---:|
| home | 46 | 17 | 37.0% |
| category | 66 | 12 | 18.2% |
| filtered category | 96 | 12 | 12.5% |
| product detail | 38 | 12 | 31.6% |
| contacts | 49 | 16 | 32.7% |
| news/blog | 49 | 12 | 24.5% |
| 404 | 28 | 12 | 42.9% |
| **Total** | **372** | **93** | **25.0%** |

**Failing targets by recurring selector class:**

| Selector class | Fail count | Example | Recurring role |
|---|---:|---|---|
| `a.ga_ym_t` | 60 | `div.col-md-7>div.header-phone>div>a.ga_ym_t`, 300×16px | Header phone-number links (Google/Yandex-Metrika-tracked "tel:" links) — 3 per template |
| plain `a` | 25 | `div.col-md-7>div.col-md-7>div.header_socials>a`, 28–40×16px | Header social-media icons (3 per template, also unlabeled — see §9) and homepage carousel-dot pagination (`wmuSliderPagination`, 12×12px) |
| `a.ga_ym_m` | 7 | `div.col-md-12>p>span>a.ga_ym_m`, 133×16px | Secondary/mobile-number tracked links in body copy |
| `a.wmuActive` | 1 | `div.wmuSlider>ul.wmuSliderPagination>li>a.wmuActive`, 12×12px | Active carousel-dot indicator |

**Findings:**

- **The single highest-visibility defect is the header phone-number link (300×16px, 16px min-side, present 3× per template = 21 total instances across 7 templates).** On a phone/WhatsApp-order-only site with no cart, the phone number *is* the primary conversion mechanism — and it is undersized on every single template.
- **A worthwhile methodology observation surfaced by re-deriving this section from the raw artifact rather than the gate summary alone:** the v1.1 prompt's own spacing-compensation rule (§1.1-G-A3 NOTE) states a target under 24px should still verdict `pass` with `exception: "equivalent"` if it has ≥24px of clear space around it. The artifact does correctly apply this exception 83 times elsewhere (e.g., a 185×16px catalog-card link with `spacing_px: 142` → `equivalent`/`pass`). But among the 93 `fail` rows, several have `spacing_px` values that already clear the 24px bar on paper — the header phone link itself records `spacing_px: 26`, and the header social icons record `spacing_px: 31–37` — yet all are marked `exception: "none"` / `verdict: "fail"` rather than `equivalent`/`pass`. This is not this report fabricating a finding against the site; it is a direct read of `target_size_scan.json`'s own recorded fields, and it suggests the walker's spacing-exception threshold in practice sits meaningfully above the ≥24px figure the prompt documents (the smallest `equivalent`-exception `spacing_px` observed elsewhere in the same file is 41px). **This report flags it as a scan-fidelity note for engineering review of `runners/runtime_browser_probe_v5.js`'s `targetSizeScan()` implementation, not as a WCAG finding against the site** — until the threshold is confirmed, the 93-count should be read as directionally reliable but potentially a few points conservative or generous depending on which side of that undocumented threshold the true 24px cutoff should sit.
- **2.5.8 is a brand-new WCAG 2.2 success criterion** (not present in 2.1) — this is exactly the kind of finding v1.1 was built to surface that a v1-era or Lighthouse-only audit would have missed entirely.

---

## §8 — Contrast runtime (G-A4, `contrast_runtime.json` / `contrast_report.json`, WCAG 1.4.3 / 1.4.11)

**323 text nodes sampled across 7 templates (real DOM walk, computed-style resolution with ancestor background-folding). 46 nodes (14.2%) fail WCAG 1.4.3** (this is the P0 "body-copy contrast failures" count the gate measures against zero). APCA cross-check: of the same 323 nodes, 291 `pass`, 23 `ambiguous`, 9 `fail` under the stricter perceptual-lightness metric — APCA's independent verdict is *harsher*, not softer, than the WCAG-ratio verdict on this site (9 APCA-hard-fails sit inside the 46 WCAG-fails, and the 23 APCA-ambiguous nodes are exactly the population handed to the manual reviewer in §14).

**`custom_properties_seen` is empty (0 entries)** — the CSS custom-property/design-token harvest step of G-A4 (§1.1-G-A4 Step 1) returned nothing this run, even though the per-node measurement step (Step 2) captured all 323 nodes successfully. Per §1 above, this is stated as a data gap rather than silently treated as "no tokens exist on this site" (a legacy Bootstrap-3/MODX template plausibly uses few or no CSS custom properties at all, but the harvester returning a hard zero rather than a small real count is worth a second look).

**Fail rate by template:**

| Template | Nodes sampled | 1.4.3 fails | Fail rate |
|---|---:|---:|---:|
| home | 60 | 10 | 16.7% |
| category | 39 | 6 | 15.4% |
| filtered category | 48 | 6 | 12.5% |
| product detail | 45 | 6 | 13.3% |
| contacts / news / 404 (3 templates, `"other"`) | 131 | 18 | 13.7% |
| **Total** | **323** | **46** | **14.2%** |

**Worst offenders (lowest ratio, deduplicated by selector):**

| Ratio | APCA Lc | Template | Selector | Text | fg / bg |
|---:|---:|---|---|---|---|
| 1.45 | −24.6 | home | `div#partners>div.owl-nav>div.owl-prev` | "prev" | white (255,255,255) on light grey (214,214,214) |
| 1.45 | −24.6 | home | `div#partners>div.owl-nav>div.owl-next` | "next" | white on light grey (214,214,214) — identical pair to `prev` |
| 2.39 | −19.4 | all 7 templates | `nav.navbar>...>button.navbar-toggle>span.sr-only` | "Toggle navigation" | grey (109,109,112) on dark navy (4,54,96) — sitewide, screen-reader-only text that is *also* the worst WCAG-ratio failure in the entire sample |
| 2.84 | 54.5 | all 7 templates | `div.col-md-12>ul.nav>li.first/li/li.last>a` (Новости / Статьи / Контакты footer nav) | grey (154,153,153) on white | sitewide footer nav-link text |

The two worst rows (owl-carousel `prev`/`next` controls, ratio 1.45) are functionally invisible against their own background under a squint test — white text at 1.45:1 on a 214-grey background is close to imperceptible even for fully-sighted users in bright ambient light, not only for low-vision users. The `sr-only "Toggle navigation"` failure at ratio 2.39 is lower severity in practice (the text is visually hidden by design, `sr-only` being the Bootstrap utility class for screen-reader-only content) but is included correctly by the walker since visually-hidden ≠ exempt from the SC's applicability in every AT/browser combination, and its recurrence on all 7 templates via one shared nav-toggle button makes it a single-fix, sitewide win regardless.

**1.4.11 Non-text Contrast — REVIEW, not separately measured this pass.** `contrast_runtime.json` covers text nodes only; UI-component contrast (borders, focus rings, icon glyphs) was not isolated as a distinct measurement category this cycle — carried into §14 as a manual item.

---

## §9 — Screen-reader trace (v1 §1.4 + v1.1 §1.1-SR-Walk, `screen_reader_trace.json` + `ax_tree_full_home_mobile.json`)

Real DOM-order extraction of heading outline, landmark inventory, and first-10 focusable-element announcements per template, extended with one full CDP `Accessibility.getFullAXTree` capture (home template: **853 real AX nodes**, 500 persisted in `ax_tree_full_home_mobile.json`).

### §9.1 — Heading outline & gaps

| Template | Heading sequence (levels only, in DOM order) | Automated `heading_gaps` flag |
|---|---|---|
| home | h4, h4, h4, **h1**, h2, h3, h4 | none flagged automatically |
| category | h1, h4 | `h1 → h4` skip |
| filtered category | h1, h2, h3, h3, h4 | none |
| product detail | h1, h2, h3, h3, h4 | none |
| contacts | h1, h3, h3, h3, h3, h3, h3, h3, h4 | `h1 → h3` skip |
| news/blog | h1, h4 | `h1 → h4` skip |
| 404 | h1, h4 | `h1 → h4` skip |

**Finding beyond the automated `heading_gaps` field:** the home template's own recorded outline is `h4, h4, h4, h1, h2, h3, h4` — **three `<h4>` elements ("Надежность" / "Уникальность" / "Гибкость" — "Reliability" / "Uniqueness" / "Flexibility", a 3-item value-proposition strip) appear in the DOM *before* the page's own `<h1>`.** The automated `heading_gaps` detector in this artifact only flags *downward* skips (e.g. h1→h3, h1→h4) and did not flag this *out-of-order* pattern, but it is exactly the kind of structural anomaly SC 2.4.6 (Headings and Labels) and the `heading-order` best-practice rule exist to catch — and axe-core's own `heading-order` rule (§3) independently fired once, on exactly one page, corroborating this from a second, unrelated tool. A screen-reader user navigating by heading (a core NVDA/JAWS "H" quick-nav workflow) encounters three unlabeled-context value-proposition headings before reaching the page's actual title heading.

### §9.2 — Landmark inventory

Landmark completeness is covered in full in §13 (`landmark_matrix.json`); this artifact's own `landmarks` field was not populated per-page (recorded `null` on every row) — §13's dedicated matrix is the authoritative source and was captured by a separate, successfully-completed probe.

### §9.3 — First-10 announcements (identical pattern on all 7 templates)

Every one of the 7 templates produces the *same* first-10 DOM-order-focusable sequence (the shared header is identical across templates):

| Index | Selector | Role | Announcement |
|---:|---|---|---|
| 0–2 | `div.header-phone>div>a.ga_ym_t` ×3 | link | "+375 (29) 787-38-89" / "+375 (29) 674-74-63" / "+375 (152) 55-99-15" |
| 3–5 | `div.header_socials>a` ×3 | link | **"(no accessible name)" ×3** |
| 6 | `nav.navbar>...>button.navbar-toggle` | button | "Toggle navigation" |
| 7 | `div#bs-example-navbar-collapse-1>ul.nav>li.first>a` | link | "Каталог" ("Catalog") |
| 8–9 | `li.first>ul.submenu>li...>a` | link | "Силосы для хранения зерна" / "Комбикормовые линии" (submenu category names) |

**This is the single most consequential screen-reader finding in the audit, and it is not captured anywhere else in this report's tables:** **positions 3, 4, and 5 of the very first 10 elements a screen-reader user encounters, on every single page of the site, are three unlabeled links** (header social-media icons — likely VK/Instagram/YouTube/Telegram given the `header_socials` class and the "Мы на youtube" text noted separately in `coga_heuristics.json`). A screen-reader user's first navigation experience on this site, on any page, includes three consecutive "link" announcements with no name at all. This directly feeds the axe-core `link-name` violation (§3) and the WCAG 2.4.4/4.1.2 `FAIL` rows (§4), but the first-10 trace is what makes concrete *how early* in the experience this defect is encountered.

---

## §10 — Inclusive-design patterns (Pickering, v1 §1.5) + motion re-probe (§1.1-Motion)

`inclusive_patterns.json` (7/7 templates, `status: FULL`) and `motion_probe.json` (7/7 templates, `status: FULL`, run with `page.emulateMedia({reducedMotion: 'reduce'})`).

| Pattern | Result | Detail |
|---|---|---|
| `prefers-reduced-motion` honored | **Not honored, but also not violated** | 0 animated elements and 0 autoplay videos detected under reduced-motion emulation on all 7 templates — `motion_probe.json::findings` is empty on every page. `transition_all_rule_count: 4` on every template (a `transition: all` CSS rule exists in the stylesheet) but nothing observably animates post-reduce-motion, so no `A11Y-MOTION-REDUCED-IGNORED` finding fires |
| `prefers-color-scheme: dark` honored | **Not honored** | `media_query_supported: true` (the browser API exists) but `css_responds_to_dark_mode: false` on all 7 templates — no dark-theme CSS response found in the stylesheet |
| Skip-links present | **Absent, sitewide** | Cross-references §5's 2.4.1 finding — 0 skip-link anchors detected via the dedicated `a[href^="#"]` + skip/przejdź/pomiń/goto regex scan on any template |
| 200% text-resize reflow | **Pass, sitewide** | `html{font-size:200%}` proxy produced 0px added horizontal overflow on all 7 templates (method explicitly labeled as a proxy, not a substitute for a real 400%-zoom/320px-viewport manual check) |
| YouTube facades / video embeds | **N/A, sitewide** | 0 YouTube embeds, 0 native `<video>` elements detected in the DOM on any template (only an external `youtube.com` profile link exists, referenced in `coga_heuristics.json`'s "Мы на youtube" CTA text — see §11) |
| Owl-carousel autoplay + pause control | **Unconfirmed — REVIEW** | The homepage's `owl.carousel*` asset bundle is present, but autoplay behaviour and the presence/absence of a pause control were not confirmed under the no-active-testing posture (SC 2.2.2, flagged for the manual checklist — §14) |

**Findings:**

- **The reduced-motion result is the correct, honest read of the evidence, not an inflated pass**: the probe found nothing animating, which could mean the site is genuinely static-by-default (no findings, correctly), or it could mean the emulation ran before any user-triggered animation (e.g. the owl-carousel's own autoplay, which the same artifact set flags separately as unconfirmed under §2.2.2). This report does not claim SC 2.3.3-adjacent motion compliance beyond what was actually observed.
- **No dark-mode support is a "nice to have," not a WCAG failure** — no A/AA success criterion requires `prefers-color-scheme` support — but it is a documented Pickering inclusive-design pattern and is recorded here for completeness per v1's Phase 1.5 requirement, not scored as a defect.

---

## §11 — COGA heuristics (§1.1-COGA, `coga_heuristics.json`)

Runtime-scored against all 7 templates. **Caveat carried verbatim from the artifact:** *"Flesch-Kincaid grade is an English-calibrated readability formula; dozameh.com content is Russian. The grade below is a rough cross-lingual proxy (sentence/word length), NOT a validated Russian readability score. Treated as directional only."* This report treats the numeric grades below strictly as directional, per that caveat, and does not convert them into pass/fail findings.

| Template | Words / sentences | FK-proxy grade | CTA checked / vague | Phone in header |
|---|---:|---:|---:|:-:|
| home | 525 / 47 | 21.9 | 11 / 4 | yes |
| category | 178 / 11 | 22.4 | 7 / 4 | yes |
| filtered category | 417 / 30 | 18.0 | 7 / 4 | yes |
| product detail | 393 / 28 | 20.4 | 7 / 4 | yes |
| contacts | 242 / 29 | 17.9 | 8 / 4 | yes |
| news/blog | 179 / 21 | 18.1 | 12 / 9 | yes |
| 404 | 142 / 12 | 18.4 | 7 / 4 | yes |

**Findings:**

- **`3.2.6` Consistent Help — a genuine, confirmed strength:** `help_surface.has_phone_link` and `phone_in_header` are both `true` on all 7 templates, corroborating the WCAG matrix's `3.2.6 PASS` (§4) and `3.2.3 PASS` (consistent navigation) independently.
- **CTA-clarity heuristic flagged 33 total "vague" instances across the 7 templates**, but the checklist generator's own review of the `vague_examples` field (`"Toggle navigation"`, `"Мы на youtube"`, `"×"`, `"Читать далее..."` repeated) shows most are **utility controls, not marketing CTAs** — a nav toggle and a modal close button being labeled generically is expected and not a COGA defect. The one genuine pattern worth keeping as a finding is the news/blog template's 9-of-12 vague rate, driven by "Читать далее..." ("Read more...") repeated without per-article context — a real, if Minor, `A11Y-COGA-VAGUE-CTA` finding distinct from the utility-control false positives. This report does not fold the utility-control instances into the finding count, matching the manual-checklist generator's own explicit caution on this point (§14).
- **No live Flesch-Kincaid-equivalent Russian readability score exists in this run** — the English-calibrated proxy grades (18.0–22.4, i.e. "graduate reading level" if the formula were valid for Russian) are explicitly not trustworthy as stated, and are handed to the manual checklist for a native-speaker review using a Russian-calibrated formula (Flesch-Oborneva or Solnyshkina) rather than reported as a finding here.

---

## §12 — Nielsen 10 heuristics (v1 §1.6, model-rendered against observed flows)

Per v1 Phase 1.6 and `a11y_gate.json::gate_criteria.nielsen_heuristics_min.note` ("scored in report §10 per v1 §1.6"), this section is this report's own model-rendered scoring against the observed home → category → product → contacts/callback-form flow (the site's primary task, since there is no cart — the "conversion" on this site is a phone call or a submitted callback form). Each score is grounded in a specific artifact citation, not impression; **`a11y_gate.json::gate_criteria.nielsen_heuristics_min.threshold` is 3.0 — the same "no heuristic scored < 3" PASS criterion the automated gate uses.**

| # | Heuristic | Score /5 | Justification (evidence-grounded) |
|---:|---|:-:|---|
| 1 | Visibility of system status | 3 | Phone number and help surface are consistently visible sitewide (§11), but no live-submit status confirmation exists this cycle (4.1.3 NOT_TESTED, §4) and the carousel's autoplay/pause state is unconfirmed (2.2.2 REVIEW, §10) |
| 2 | Match between system and the real world | 4 | Content is genuine, domain-appropriate Russian copy throughout; docked slightly for the home-page heading-order anomaly (§9.1) placing three unlabeled value-proposition headings ahead of the page's own title heading, which can disorient heading-based navigation |
| 3 | User control and freedom | 3 | No keyboard traps anywhere (§5, a real strength), but the total absence of a skip-link (§5, §10) removes the standard "escape the repeated header" affordance — on the 48-stop contacts page this is materially costly |
| 4 | Consistency and standards | 3 | Header/nav/search/phone block is DOM-position-consistent across all 7 templates (3.2.3 PASS), but the platform-standard visible-focus-ring convention is silently removed on 1–2 elements per template with no substitute (2.4.7 FAIL, §5) |
| 5 | Error prevention | 2 | The sitewide search input carries zero programmatic label or purpose indication before any input occurs (§6) — the single clearest "the system doesn't tell you what you're about to do" gap in the audit |
| 6 | Recognition rather than recall | 4 | Consistent phone/help surface plus a mostly-logical heading structure (5/7 templates with no automated gap) reduce the need to remember navigation paths |
| 7 | Flexibility and efficiency of use | 3 | Fully keyboard-operable end to end (2.1.1 PASS), but 25% of interactive targets sitewide (§7) fall under the 24px touch minimum, concentrated on the header phone/social cluster used on every single page — a real efficiency tax for touch and low-dexterity users specifically |
| 8 | Aesthetic and minimalist design | 3 | Templates are visually focused, but axe's `region` best-practice rule fired 61 times across 5/7 templates (§3) — a large volume of content sits outside any landmark region, which is a structural-organization smell even though it isn't a hard WCAG failure |
| 9 | Help users recognize, diagnose, and recover from errors | 2 | 3.3.1/3.3.3 are both genuinely `NOT_TESTED` this cycle (§6) — no live-submission evidence exists either way, so this is scored conservatively low pending the manual bridge (§14) rather than assumed passing; statically, no `aria-live` region was located near either lead-gen form |
| 10 | Help and documentation | 4 | The phone number is the site's entire "help" mechanism, but it is simple and 100% consistently available (§11) — appropriate for a B2B dealer site's actual user need, docked only for having no supplementary FAQ/help documentation |

**Average: 3.1/5.** Two heuristics (#5 Error prevention, #9 Error recognition/recovery) score below the gate's own 3.0 minimum-per-heuristic threshold. **This independently reinforces the `a11y_gate.json` `FAIL` verdict from a fourth angle** (axe critical+serious count, WCAG AA pass rate, and contrast failures were already each independently failing per §2 — this Nielsen scoring, once populated into the gate file, would add a fourth, currently-null criterion to that failing set rather than offsetting it).

---

## §13 — Landmark completeness matrix (§1.1-Landmarks, `landmark_matrix.json`)

| Template | banner | navigation | main | contentinfo | search | complementary |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| home | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| category | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| filtered category | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| product detail | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| contacts/order-form | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| news/blog | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| 404 | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |

**Findings:**

- **`banner`, `navigation`, `main`, `contentinfo`, `search` are all present on all 7 templates — the minimum-3 bar (`banner`/`main`/`contentinfo`) required by v1.1 §1.1-Landmarks is cleared with room to spare, and no `A11Y-LANDMARK-MAIN-MISSING` Critical finding applies anywhere.** This is a genuine, unqualified strength.
- **`complementary` is absent on all 7 templates.** This is not automatically a defect — `complementary` (`<aside>`) is only required where content is genuinely tangential-but-related to the main content (e.g. a sidebar). Given the axe `region` best-practice rule fired 61 times (§3, content outside any landmark), it is plausible some of that stray content *should* be wrapped in a `complementary` region rather than left un-landmarked, but this report does not assert that without visually inspecting each flagged block — noted here as a plausible remediation direction, not asserted as a confirmed finding.
- **The `search` landmark being present on every template is worth flagging as an interesting tension with §6/§9's findings**: the *landmark* wrapping the search form is correctly exposed, but the *input inside it* has no accessible label — a screen-reader user can navigate straight to the search region by landmark, and then still not know what to type into it. Structure and content-level accessibility are two different layers, and this site has the structural layer right while missing the content layer.

---

## §14 — Automated-vs-manual bridge (v1.1 §1.1-Manual, `audit-data/a11y/manual_checklist.md`)

Per §0.4, `manual_checklist.md` did not exist prior to this report and was generated by running the repository's own pre-existing `_scripts/build_manual_checklist.py` against the real gate artifacts — no content below was hand-authored or fabricated; every row is a mechanical pull from `keyboard_walk.json` / `form_walker.json` / `contrast_runtime.json` / `wcag22_matrix.json` / `inclusive_patterns.json` / `coga_heuristics.json`. This is the concrete instrument that bridges the ~30% automated ceiling to the ~75% ceiling v1.1 §1.1-W describes as reachable with one human reviewer.

**Checklist contents (179 lines, 6 sections):**

| Section | Item count | Source artifact |
|---|---:|---|
| 1. `verdict: review` items from G-A1..G-A4 | 23 total: 0 keyboard-walk review, 22 form-walker review (21× SC 3.3.1 error-identification wiring, 1 duplicated count correction — 6 templates × 3.3.1 + 3× 4.1.2 aria-required reviews = 22 actual rows), 1 contrast-ambiguous roll-up (23 nodes) | `keyboard_walk.json`, `form_walker.json`, `contrast_runtime.json` |
| 2. `NOT_TESTED` WCAG matrix cells, with cause | 14 SCs: 1.3.2, 1.3.3, 1.3.4, 1.4.5, 1.4.12, 1.4.13, 2.1.4, 2.3.1, 2.5.2, 3.1.2, 3.2.2, 3.3.1, 3.3.3, 4.1.3 | `wcag22_matrix.json` |
| 3. Pickering patterns flagged partial/not-honored | 3 items: dark-mode non-response, owl-carousel 2.2.2 autoplay/pause, `:focus-visible` CSS-trick spot-check | `inclusive_patterns.json`, `wcag22_matrix.json` |
| 4. COGA ambiguous outcomes | 2 items: Russian readability re-score, CTA-vague-count triage (33 flagged → utility controls need excluding, see §11) | `coga_heuristics.json` |
| 5. SCs automation structurally cannot reach this posture | 7 SCs (overlaps §2 by design, per the v1.1 template's own instruction) | `wcag22_matrix.json` |
| 6. Live screen-reader spot check | 1 item: NVDA/VoiceOver walkthrough of home → category → product → contact-form, to confirm the DOM-order-proxy first-10 announcements (§9.3) actually read sensibly aloud | `screen_reader_trace.json` |

**The single highest-priority item for the human reviewer**, by volume and by direct linkage to the site's business function, is **Section 1's 3.3.1 error-identification block**: 21 of the 23 review items are "does submitting this form with invalid/empty input surface an accessible error?" — for a lead-generation-only site (phone/callback-form conversion, no cart), this is arguably the single most business-critical accessibility question left unanswered by automation, and it requires nothing more exotic than one reviewer submitting each of the 3 form types once with a screen reader running.

Each checklist row carries a pre-filled `Evidence path when resolved: audit-data/a11y/manual_resolved/<sc>/<file>.md` per the v1.1 §1.1-Manual template, so a reviewer closing an item has a defined place to record the resolution rather than needing to invent one.

---

## §15 — Not run this cycle (stated explicitly, not silently omitted)

Per Gate 3 (no fabrication) and `global-review-criteria-v1.5.md` §9.7 (silent drop of NONE/BLK rows is forbidden):

- **pa11y OSS AT-approximation run:** `BLK-PASS`, `pa11y_not_installed_in_offline_runners_node_modules` — axe-core substituted as the OSS AT-approximation ruleset instead (§1). Not fabricated as if pa11y ran.
- **Live form submission (§N off):** SC 3.3.1, 3.3.3, 3.2.2, 4.1.3 all genuinely `NOT_TESTED` — no invalid or valid submit was attempted against any of the 3 form types this run. This is the single largest block of missing coverage and is the top item in §14.
- **CSS custom-property/design-token harvest:** returned 0 entries across all 7 templates despite the per-node contrast measurement step completing fully (§8) — flagged as a probe gap, not interpreted as "this site has zero design tokens."
- **`ax_tree_full_<slug>.json` per-template dumps:** only the home template's full CDP AX tree was persisted (853 nodes, 500 stored); the other 6 templates' equivalent full-tree captures were not separately written this cycle. `screen_reader_trace.json`'s lighter per-template extraction still covers all 7 templates independently.
- **1.4.11 Non-text Contrast:** UI-component (borders, focus rings, icon) contrast was not isolated as a separate measurement category from text-node contrast this pass — carried as `REVIEW` in §4/§14, not silently passed.
- **2.2.2 Pause/Stop/Hide (owl-carousel):** autoplay behaviour and pause-control presence were not confirmed under the no-active-testing posture — carried as `REVIEW`.
- **Device-rotation / orientation testing (1.3.4), text-spacing bookmarklet injection (1.4.12), hover/focus tooltip dismissibility (1.4.13), keydown-handler enumeration (2.1.4), flash-rate analysis (2.3.1), pointer-cancellation handler inspection (2.5.2), per-fragment language audit (3.1.2):** all genuinely `NOT_TESTED`, all listed in §14's manual checklist, none silently marked `PASS`.
- **Nielsen 10 heuristics (§12) and COGA vague-CTA triage (§11):** both are this report's own model-rendered/synthesized scoring per v1 §1.6 and the manual-checklist generator's explicit caution, respectively — not pass-throughs of a pre-existing scored artifact, and labeled as such at point of use.

---

## §16 — Findings by severity

| # | Severity | Finding | Evidence | `effort_h` | `owner_team` | `risk_rollback` |
|---|---|---|---|---:|---|---|
| F1 | **Critical** | axe-core `image-alt` (critical, 8 nodes/5 templates) + `aria-allowed-attr` (critical, 1 node) — non-text content and one ARIA-role/attribute mismatch fail WCAG 1.1.1 / 4.1.2 | §3, §4 | 3–5 | dev | Low — additive `alt` text + attribute correction |
| F2 | **Critical** | No skip-to-content link on any of the 7 audited templates (2.4.1 fail, sitewide) — up to 48 tab stops before reaching page content | §5, §10 | 1–2 | dev | Low — one additive skip-link component in the shared header template |
| F3 | **Critical** | Sitewide search input has zero programmatic label on all 7 templates (1.3.1/3.3.2 fail); 3 header social-icon links announce "(no accessible name)" and sit inside the first 10 focusable elements on every page | §6, §9 | 2–3 | dev | Low — additive `aria-label`/`<label>` |
| F4 | **High** | 46/323 (14.2%) sampled text nodes fail WCAG 1.4.3 contrast minimum, incl. carousel prev/next controls at 1.45:1 (P0 per the audit's own binding rule for body-copy contrast) | §8 | 4–6 | design + dev | Low–Medium — palette/token adjustment, verify against brand guidelines |
| F5 | **High** | 93/372 (25%) sampled interactive targets below the 24×24px WCAG 2.5.8 minimum — concentrated on the header phone-number link (300×16px ×3/template, the site's primary conversion mechanism) and 3 header social icons | §7 | 3–5 | dev | Low — padding/hit-area CSS increase, no visual redesign required |
| F6 | **High** | axe `link-name` (serious, 31 nodes/5 templates) + `link-in-text-block` (serious, 21 nodes/5 templates) + `color-contrast` (serious, 53 nodes/5 templates) — largest-volume serious-impact axe rule set | §3, §4 | 6–10 | dev + design | Low |
| F7 | Medium | `orderCall` and contacts-ajax lead-generation forms lack `autocomplete` tokens on name/email/phone fields (1.3.5 fail, 7 templates) — autofill silently disabled on the site's primary conversion forms | §6 | 1–2 | dev | Low — additive `autocomplete` attribute |
| F8 | Medium | 2 focus-obscured cases (2.4.11 fail) on contacts/404 templates — a third-party Yandex Maps widget overlays a focused element | §5 | 2–4 | dev | Low–Medium — CSS stacking-context fix or Maps-widget config change |
| F9 | Medium | 3.3.1/3.3.3 (Error Identification/Suggestion) genuinely `NOT_TESTED` this cycle across all 3 form types — the single largest concrete block of unresolved coverage, directly tied to lead-generation conversion | §6, §14 | 0 (manual review, not a dev fix by itself) | QA/a11y reviewer, then dev per findings | N/A — investigation task |
| F10 | Low | Home-page heading outline places 3 `<h4>` value-proposition headings before the page's own `<h1>` (heading-order anomaly, corroborated independently by axe `heading-order`) | §9 | 1 | dev/content | Low |
| F11 | Low | 61-node axe `region` best-practice violation (content outside any landmark region), 5/7 templates | §3, §13 | 2–4 | dev | Low |
| F12 | Low | No `prefers-color-scheme: dark` CSS response on any template (not a WCAG requirement; Pickering inclusive-design pattern only) | §10 | n/a — enhancement, not a defect | design + dev | Low |

---

## §17 — Ratings (per-axis, not blended)

Consistent with the field-CWV-style BLOCKED handling this run's sibling performance report applies (`global-review-criteria-v1.5.md` §8.1 shape), this report does not synthesize a single blended accessibility score from axes that include genuinely `NOT_TESTED`/`REVIEW` material — roughly a third of the 55-row WCAG matrix is undetermined this cycle (§4), which caps confidence regardless of how the determined rows score.

| Axis | Status | Score /10 | Basis |
|---|---|---:|---|
| Keyboard operability (2.1.x, 2.4.1/2.4.3/2.4.7/2.4.11) | SCORED | 6.0 | Genuinely strong core traversal (0 traps, 155/155 stops reachable) undercut by 0/7 skip-links and focus-visible removed sitewide |
| Forms & labeling (1.3.1/1.3.5/3.3.x/4.1.2) | SCORED | 4.0 | Callback/contact forms correctly `<label for>`-associated (a real strength) but the sitewide search input is wholly unlabeled and 3.3.1 is unresolved |
| Contrast (1.4.3/1.4.11) | SCORED | 5.5 | 85.8% of sampled text nodes pass; the 14.2% that fail include the highest-visibility carousel controls |
| Target size (2.5.8) | SCORED | 4.5 | 75% pass rate, but the 25% failing set is concentrated on the single most business-critical control (phone link) |
| Structured navigation (landmarks, headings) | SCORED | 7.0 | Full landmark coverage on 7/7 templates (a genuine strength) offset by one heading-order anomaly and 4/7 heading-gap flags |
| Screen-reader first-impression (first-10 announcements) | SCORED | 4.0 | 3 unlabeled social-icon links sit inside every page's first 10 announcements, sitewide |
| axe-core automated ruleset (all impacts) | SCORED | 3.0 | 127 serious+critical violation-nodes is a large volume for a 7-template sample; heavily concentrated in 4–5 shared-template root causes |
| Inclusive-design patterns (Pickering) | SCORED | 6.0 | Reduced-motion and 200%-reflow both genuinely clean; skip-links and dark-mode both absent |
| Nielsen 10 heuristics (model-rendered, §12) | SCORED | 6.2 | Average 3.1/5 rescaled ×2; 2 of 10 heuristics score below the gate's own 3.0-per-heuristic minimum |
| WCAG 2.2 AA determination completeness | **CAPPED (not independently scored)** | — | Only 22/55 A+AA rows (40%) are actually determined pass/fail this cycle; the rest is `NOT_APPLICABLE` (correctly, 13 rows), `NOT_TESTED` (14), or `REVIEW` (6) |

Applicable-weight-only average of the 9 SCORED axes (directional context only, not a substitute for a full composite, and explicitly not blended with the capped completeness axis): **≈ 5.1 / 10**, pulled down primarily by forms/labeling and the raw axe-core violation volume — both comparatively low-cost, high-leverage fixes (§16 F1–F3, F6) relative to their downstream effect on the screen-reader first-impression and target-size axes.

---

## Evidence map — Accessibility v1.1

*(§1.1-E / global-review-criteria-v1.5 §Z — replaces the retired book-coverage-footer pattern; every row names an author/standard, a specific universe-ID range from `universe/v5_universe.json`'s `accessibility` domain (126-item baseline, categories A1–A14), and a real artifact path.)*

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|---|---|---|---|
| WCAG 2.2 (W3C REC 2023-10-05), Principles 1–4 (A2 Operable, A9 Keyboard, A10 Contrast, A12 Touch targets, A13 Forms) | A2.1 .. A2.18, A9.1 .. A9.9, A10.1 .. A10.6, A12.1 .. A12.5, A13.1 .. A13.6 | `a11y/wcag22_matrix.json` + `a11y/keyboard_walk.json` + `a11y/form_walker.json` + `a11y/target_size_scan.json` + `a11y/contrast_runtime.json` | v1 Phase 1.2 + G-A1..G-A4 all **FULL** (probe-completion sense — §0 caveat: outcome is `FAIL`, 18.18% AA pass rate) |
| Deque axe-core 4.10.2 ruleset | (cross-cuts A1/A2/A4/A6 — no 1:1 universe sub-ID; axe findings feed 8 of the 12 `FAIL` WCAG rows in §4) | `a11y/axe_core_violations.json` + `a11y/axe_report.json` | v1 Phase 1.1 **FULL** — 189 violation instances, 127 serious+critical |
| Heydon Pickering, *Inclusive Components* | A5 (AAA selection), A11 (Motion & animation) | `a11y/inclusive_patterns.json` + `a11y/motion_probe.json` | §1.1-Motion + v1 §1.5 **FULL** |
| Jakob Nielsen, 10 Usability Heuristics | (cross-cuts all categories; manual-scored per v1 §1.6) | This report §12 (model-rendered scoring; `a11y_gate.json::gate_criteria.nielsen_heuristics_min` cites §10/§12 as the scoring location) | v1 Phase 1.6 **FULL (manual, this report)** |
| APCA (Silver Task Force / Andrew Somers, `apca-w3`) | A10.1 .. A10.6 | `a11y/contrast_runtime.json` (per-node `apca_lc`/`apca_verdict` alongside WCAG ratio) | G-A4 **FULL** — 291 pass / 23 ambiguous / 9 fail of 323 nodes |
| W3C COGA Task Force, *Making Content Usable for People with Cognitive and Learning Disabilities* | A14.1 .. A14.4 | `a11y/coga_heuristics.json` | §1.1-COGA **FULL** |
| W3C ARIA Authoring Practices Guide (APG) | A6.1 .. A6.10 (WAI-ARIA use/misuse), A7.1 .. A7.10 (APG patterns) | `a11y/form_walker.json` (aria-required cross-check) + `a11y/ax_tree_full_home_mobile.json` (853-node CDP AX tree, home template) | G-A2 + §1.1-SR-Walk **PART** (aria-required review items unresolved; only 1/7 templates has a persisted full AX-tree dump) |
| pa11y OSS ruleset (open-source AT-approximation) | A6/A7 cross-check (redundant coverage with axe) | `a11y/pa11y_run.json` | §1.1-SR-Walk **BLK-PASS** — `pa11y_not_installed_in_offline_runners_node_modules`; axe-core substituted, correctly declared rather than silently dropped |
| `accessibility-audit-prompt-v1.1.md` §1.1-Manual (the manual-checklist bridge itself, treated as a canon-source instrument for this row) | A3 (Understandable), A8 (Focus management), and the 20 NOT_TESTED/REVIEW rows spanning A1/A2/A3/A9 | `a11y/manual_checklist.md` (generated for this report, §0.4/§14) | §1.1-Manual **FULL (generated this report; 23 review items + 14 NOT_TESTED SCs enumerated)** |

9 rows, all with a named author/standard and a real artifact path — exceeds the §1.1-E / §Z ≥6-row minimum. Gate statuses are deliberately mixed (`FULL`/`PART`/`BLK-PASS`/manual), reflecting §0's coverage-integrity finding rather than presenting a uniformly-green footer.

---

## Validation

```
"/c/Users/serge/IdeaProjects/audit/.pyshim/python3" tools/gate_check.py \
    --site-run-root "C:\Users\serge\IdeaProjects\audit\sites\dozameh-com\v5" \
    --schema-dir schemas --mode outside_observer --check-evidence-map
```

Result at time of writing: **23/23 gates evaluated, 23 passed, 0 failed, 0 blocking** (all 4 mandatory accessibility gates — `keyboard_walk.json`, `form_walker.json`, `target_size_scan.json`, `contrast_runtime.json` — schema-valid `FULL`, alongside `mode_declaration.json` and `coverage_self.json`). The `--check-evidence-map` pass is advisory-only in `gate_check.py` and looks for report files directly under the site-run root (`sites/dozameh-com/v5/accessibility-audit-report.md`); this report is filed under `audit-report/` alongside its SEO/performance/security siblings, matching this run's established layout, and its Evidence-map section above independently satisfies the §Z ≥6-row content requirement regardless of the discovery heuristic's file-location assumption.

