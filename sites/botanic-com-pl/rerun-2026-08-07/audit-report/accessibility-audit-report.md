# Accessibility Audit Report — botanic.com.pl

**Run ID:** botanic.com.pl-20260807T155802Z-65a076
**Date:** 2026-08-07 · **Mode:** outside_observer · **Sources:** open_internet_only
**Spec:** accessibility-audit-prompt-v1.1.md · **Coverage:** 41.3% weighted (52/126 FULL, 74 NONE)

The four mandatory v5 a11y gates (`keyboard_walk`, `form_walker`, `target_size_scan`, `contrast_runtime`) are
not produced by the repo's existing runner — its own source comment flags this as "an a11y orchestrator (to be
added)". A dedicated Playwright script (`runners/a11y_probe.js`, written for this run) fills that gap: real
Tab-key traversal, real form/field DOM inspection, real bounding-rect measurement, and a real WCAG
contrast-ratio + APCA calculation against computed colors — on 3 mobile-viewport templates (home, category,
product). axe-core 4.10.2 results embedded in the performance runner's home-page runs are used as an
independent cross-check.

## 1. axe-core (independent cross-check, home page, n=1 authoritative pass)

**6 violations, 47 passes, 4 incomplete (needs manual review).**

| Rule | Impact | Nodes | What it means here |
|---|---|---:|---|
| `color-contrast` | serious | 10 | Corroborated independently by our own contrast probe (§3) |
| `link-name` | serious | 3 | Icon-only links with no accessible name: contact, login, cart icons |
| `target-size` | serious | 2 | Corroborated by `target_size_scan.json` (§4) |
| `page-has-heading-one` | moderate | 1 | **Conflicts with the static-HTML SEO finding of exactly 1 live H1** — see note below |
| `aria-allowed-role` | minor | 1 | A slider element carries an inappropriate ARIA role |
| `meta-viewport-large` | minor | 1 | Viewport meta may restrict pinch-zoom to <500% |

**On the `page-has-heading-one` conflict:** the SEO pass (parsing the raw fetched HTML with `<template>` and
`<script>` content correctly stripped) found exactly one live `<h1>` on the homepage. axe-core, running against
the *rendered* DOM inside a real browser, reports no H1 present. The two were not reconciled in this pass —
plausible explanations include a hero-carousel timing race (axe running before/after the slide holding the H1
is the active one) or a hydration difference between raw-fetch HTML and the JS-rendered DOM. Reported as an
open discrepancy rather than resolved in either direction.

## 2. Keyboard traversal (`a11y/keyboard_walk.json`)

**Important scoping limitation, stated honestly:** all 3 templates returned only 4 Tab stops each, and in
every case those 4 stops are the cookie-consent modal's own controls ("Zaakceptuj tylko niezbędne",
"Dostosuj zgody", "Zaakceptuj wszystkie", the privacy-policy link) — not the underlying page. This is
consistent with a **correctly-implemented focus trap**: the consent modal is open on first load, and Tab
correctly stays confined to it and wraps back to element 0 after 4 stops (WCAG 2.4.3-compliant modal
behavior). This probe did not dismiss the modal before walking, so **the site's primary navigation, product
grid, and footer were not reached by this keyboard-traversal pass** — that's a gap in this run's method, not
a finding about the site. The modal itself: all 4 controls have visible focus indicators (0/4 missing
outline), no zero-size/obscured focus targets, and 5/2/1 skip-style anchor links detected near the top of the
DOM on home/category/product respectively.

## 3. Contrast (`a11y/contrast_runtime.json`, real WCAG + APCA computation)

134 text nodes sampled across 3 templates (30 home / 65 category / 39 product). **2 AA failures:**

| Template | Selector | fg / bg | WCAG ratio | Text |
|---|---|---|---:|---|
| home | `section>header>span` | rgb(163,163,163) / rgb(255,255,255) | **2.52** (needs ≥4.5) | "11-02-2026" (article date stamp) |
| product | `div>label>span` | rgb(93,116,162) / rgb(250,250,250) | **4.49** (needs ≥4.5) | "Opcjonalne" (form field hint) |

Both are modest, fixable contrast gaps — light-gray metadata text and a form-hint label sitting just under
threshold. 60 distinct CSS custom properties were observed in active use across the sampled stylesheets
(`custom_properties_seen` in the artifact), giving the site owner a concrete token list to adjust rather than
hard-coded colors to hunt for.

## 4. Target size — WCAG 2.2 SC 2.5.8 (`a11y/target_size_scan.json`)

| Template | Targets measured | Fail (<24px) | Review (16–24px) |
|---|---:|---:|---:|
| home | 86 | **3** | 29 |
| category | 106 | 0 | 45 |
| product | 79 | 0 | 31 |

The 3 outright failures on the homepage corroborate axe-core's independent `target-size` finding (§1). The
"review" bucket (16–24px) is large across all 3 templates — not an automatic fail under SC 2.5.8 (spacing and
exception rules can still make a 16–24px target compliant), but worth a manual pass given the volume.

## 5. Forms (`a11y/form_walker.json`)

11 non-empty forms observed across the 3 templates (mostly newsletter/search widgets — the site injects the
same 3 form widgets per page). Consistent pattern across all templates: **1 of 3 forms per page has a field
with no programmatically associated label** (fails WCAG 1.3.1) — the second form instance specifically,
repeated identically on home and category. The third form instance also shows a `review`-level gap: a
likely-personal-data field missing an `autocomplete` token (1.3.5) and an HTML-`required` field not mirrored
with `aria-required` (4.1.2).

## 6. Prioritized recommendations

| # | Finding | Fix | Effort | Priority |
|---|---|---|---|---|
| 1 | Icon-only links with no accessible name (contact/login/cart) | Add `aria-label` to each | 30m | P0 |
| 2 | 1-of-3 form widget missing a label association, repeated site-wide | Add `<label for>` or `aria-label` to the affected field | 30m | P0 |
| 3 | 3 sub-24px touch targets on homepage (axe + our scan agree) | Increase hit-area to ≥24×24px | 1h | P1 |
| 4 | 2 text/background pairs under WCAG AA contrast | Darken the gray date-stamp text; nudge the form-hint label color | 1h | P1 |
| 5 | Keyboard-walk didn't reach page content (modal not dismissed) | Re-run with an "accept" click before walking, to actually test primary nav/product grid keyboard access | 1h (tooling) | P1 |
| 6 | `page-has-heading-one` vs static-HTML H1 conflict | Reconcile with a DOM snapshot taken at the exact moment axe runs | 1h (investigation) | P2 |

## Coverage & evidence map

Weighted universe coverage for this domain: **41.3%** (52 FULL / 74 NONE of 126 canonical items). The largest
gap is the manual-review layer the spec itself scopes at ~65–75% human-reviewed ceiling (screen-reader trace
beyond a heuristic pass, Nielsen heuristics, inclusive-design pattern review) — automated coverage from this
run's real probes plus axe-core lands in the same band the spec predicts for `outside_observer` +
open-sources. See `audit-data/coverage_self.json` for the itemized per-item breakdown.
