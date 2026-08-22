# Manual Review Checklist — dozameh.com v5 accessibility run

Generated per accessibility-audit-prompt-v1.1.md §1.1-Manual. Automation under
`outside_observer + open_internet_only + no-active-testing` reaches roughly the
~25-30% ceiling documented in v1.1 §1.1-W. Everything below needs **one human
reviewer** (ideally with a screen reader — NVDA/JAWS/VoiceOver — and a physical
mobile device) to close the gap toward the ~65-75% combined ceiling. Each item
keeps the evidence path/selector already captured by the automated probes so the
reviewer does not have to re-discover the location.

## 1. `verdict: review` items from G-A1..G-A4

### Keyboard walk (G-A1)

### Form walker (G-A2)
- [ ] SC 3.3.1  URL: https://dozameh.com/  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/home_mobile_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/home_mobile_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/home_mobile_1.md
- [ ] SC 3.3.1  URL: https://dozameh.com/products/  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/category_mobile_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/products/  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/category_mobile_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/products/  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/category_mobile_1.md
- [ ] SC 3.3.1  URL: https://dozameh.com/products/drobilki/  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/filtered_category_mobile_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/products/drobilki/  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/filtered_category_mobile_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/products/drobilki/  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/filtered_category_mobile_1.md
- [ ] SC 3.3.1  URL: https://dozameh.com/products/drobilka-dlya-sena-n119-sn.html  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/product_mobile_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/products/drobilka-dlya-sena-n119-sn.html  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/product_mobile_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/products/drobilka-dlya-sena-n119-sn.html  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/product_mobile_1.md
- [ ] SC 3.3.1  URL: https://dozameh.com/contacts.html  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/contacts.html  form: div.col-md-6>div.row>div.col-md-12>form.ajax_form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/contacts.html  form: div.col-md-6>div.row>div.col-md-12>form.ajax_form
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/other_1.md
- [ ] SC 3.3.1  URL: https://dozameh.com/contacts.html  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_2.md
- [ ] SC 4.1.2  URL: https://dozameh.com/contacts.html  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/other_2.md
- [ ] SC 3.3.1  URL: https://dozameh.com/news/  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/news/  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/news/  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/other_1.md
- [ ] SC 3.3.1  URL: https://dozameh.com/this-page-does-not-exist-a11y-audit-404test  form: div#bs-example-navbar-collapse-1>form.navbar-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_0.md
- [ ] SC 3.3.1  URL: https://dozameh.com/this-page-does-not-exist-a11y-audit-404test  form: form#orderCall
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_1.md
- [ ] SC 4.1.2  URL: https://dozameh.com/this-page-does-not-exist-a11y-audit-404test  form: form#orderCall
  Question to answer: "3 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/other_1.md

### Target size scan (G-A3)
- None — target-size verdicts resolved to pass/fail deterministically (no `review` rows).

### Contrast runtime (G-A4)
- [ ] 23 text node(s) landed in the APCA "ambiguous" band (Lc between the pass/fail thresholds). Manually verify against real rendering with a squint test.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.4.3/apca_ambiguous.md

**23 review-verdict item(s) from G-A1/G-A2 above.**

## 2. `NOT_TESTED` cells from the WCAG 2.2 matrix (with cause)

- [ ] SC 1.3.2 (A) — Meaningful Sequence
  Cause: Requires manual comparison of visual reading order vs DOM/AT reading order per template; automated DOM-order extraction alone cannot confirm semantic equivalence.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.3.2/notes.md
- [ ] SC 1.3.3 (A) — Sensory Characteristics
  Cause: Requires manual content review for instructions that rely solely on shape/position/sound (e.g. "click the round button"); not automatable from DOM alone.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.3.3/notes.md
- [ ] SC 1.3.4 (AA) — Orientation
  Cause: Requires device-rotation emulation (portrait vs landscape) and visual comparison; not run this cycle.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.3.4/notes.md
- [ ] SC 1.4.5 (AA) — Images of Text
  Cause: Requires OCR/visual classification of raster images to detect text-as-image; not run this cycle (listed as automation-unreachable in v1.1 §1.1-Manual item 5).
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.4.5/notes.md
- [ ] SC 1.4.12 (AA) — Text Spacing
  Cause: Requires injecting the WCAG text-spacing bookmarklet CSS overrides and checking for clipped/overlapping content; not run this cycle.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.4.12/notes.md
- [ ] SC 1.4.13 (AA) — Content on Hover or Focus
  Cause: Requires interactive hover/focus-triggered tooltip detection and dismissibility testing per instance; not automated this cycle.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.4.13/notes.md
- [ ] SC 2.1.4 (A) — Character Key Shortcuts
  Cause: Requires manual keypress-handler enumeration (keydown listeners bound to single printable characters); not statically detectable via DOM inspection.
  Evidence path when resolved: audit-data/a11y/manual_resolved/2.1.4/notes.md
- [ ] SC 2.3.1 (A) — Three Flashes or Below Threshold
  Cause: Requires frame-by-frame flash-rate analysis of animated content; not run this cycle.
  Evidence path when resolved: audit-data/a11y/manual_resolved/2.3.1/notes.md
- [ ] SC 2.5.2 (A) — Pointer Cancellation
  Cause: Requires pointerdown/pointerup event-handler inspection per interactive widget; not run this cycle.
  Evidence path when resolved: audit-data/a11y/manual_resolved/2.5.2/notes.md
- [ ] SC 3.1.2 (AA) — Language of Parts
  Cause: Requires per-fragment lang-attribute audit for any foreign-language embedded text (e.g. brand names); not run this cycle.
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.1.2/notes.md
- [ ] SC 3.2.2 (A) — On Input
  Cause: Requires exercising each form control's on-change behaviour; not performed under the no-active-testing posture this run (would require interacting with/submitting forms).
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.2.2/notes.md
- [ ] SC 3.3.1 (A) — Error Identification
  Cause: No live form submission was performed (no-active-testing posture this run, §N off); error-message wiring inspected statically only. See manual_checklist.md.
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/notes.md
- [ ] SC 3.3.3 (AA) — Error Suggestion
  Cause: Requires live invalid-input submission to observe suggestion text; not performed this run.
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.3/notes.md
- [ ] SC 4.1.3 (AA) — Status Messages
  Cause: Requires triggering a live status update (e.g. async form-submit confirmation) and checking aria-live wiring; not performed under the no-active-testing posture.
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.3/notes.md

**14 NOT_TESTED SC(s).**

## 3. Pickering inclusive-design patterns flagged `honored_partial` or not honored

- [ ] `prefers-color-scheme: dark` — NOT honored on any of 7 templates (no CSS media-query response detected). Confirm no dark theme exists anywhere in the CSS bundle before filing as a gap (spot-checked at the stylesheet level, not visually).
  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/dark-mode.md
- [ ] SC 2.2.2 Pause/Stop/Hide — owl-carousel widget on the homepage: Homepage uses an owl-carousel widget (assets/templates/css/owl.carousel*); autoplay behaviour and a pause control were not confirmed under the no-active-testing posture -- flagged for manual check.
  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/carousel-autoplay.md
- [ ] `:focus-visible` — automated check only inspected `outline`/`box-shadow` computed style; confirm no custom `:focus` CSS trick (e.g. transparent outline swapped visually) slips past the heuristic on the 1-2 flagged elements per template.
  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/focus-visible.md

## 4. COGA heuristics with ambiguous outcome

- [ ] Flesch-Kincaid readability grade: Flesch-Kincaid grade is an English-calibrated readability formula; dozameh.com content is Russian. The grade below is a rough cross-lingual proxy (sentence/word length), NOT a validated Russian readability score. Treated as directional only.
  Action: have a native Russian-speaking reviewer plain-language-review the top 3 templates by traffic (home, category, product) using a Russian-calibrated readability heuristic (e.g. the Flesch-Oborneva or Solnyshkina formula), not the English Flesch-Kincaid figure in coga_heuristics.json.
  Evidence path when resolved: audit-data/a11y/manual_resolved/coga/readability-ru.md
- [ ] CTA-clarity heuristic flagged 33 button/link text instance(s) as "vague" across 7 templates — many are utility controls ("Toggle navigation", "×" close icon) rather than true marketing CTAs; a human reviewer should separate genuine vague-CTA findings (e.g. repeated "Подробнее"/"Читать далее" without item context) from correctly-generic utility-control labels before this becomes a filed finding.
  Evidence path when resolved: audit-data/a11y/manual_resolved/coga/cta-clarity.md

## 5. SCs automation structurally cannot touch under this posture

- [ ] SC 1.4.5 — Images of Text: Requires OCR/visual classification of raster images.
- [ ] SC 2.2.2 — Pause, Stop, Hide: Requires observing live carousel autoplay + presence/absence of a pause control.
- [ ] SC 3.3.4 — Error Prevention (Legal, Financial, Data): Not applicable on this site (no transactional forms) but re-check if a payment/quote-checkout flow is added later.
- [ ] SC 4.1.3 — Status Messages: Requires triggering a live async status update and inspecting aria-live wiring — no active-testing this run.
- [ ] SC 2.1.4 — Character Key Shortcuts: Requires enumerating keydown handlers bound to single printable characters — not statically visible in the DOM.
- [ ] SC 1.4.12 — Text Spacing: Requires injecting the WCAG text-spacing bookmarklet CSS overrides and checking for clipped content.
- [ ] SC 1.4.13 — Content on Hover or Focus: Requires interactive hover/focus-triggered tooltip dismissibility testing per instance.

These overlap with the NOT_TESTED rows in §2 above and are repeated here per the
v1.1 §1.1-Manual template's explicit "10-20 SCs automation cannot touch" requirement.

## 6. Screen-reader spot check (not substituted by the CDP AX-tree dump)

- [ ] Run NVDA (Windows) or VoiceOver (macOS/iOS) through the home → category →
  product → contact-form flow and confirm the automated first-10-announcements
  list in `screen_reader_trace.json` actually reads sensibly aloud (accessible-name
  text extraction is a DOM-level proxy, not a live AT recording).
  Evidence path when resolved: audit-data/a11y/manual_resolved/sr-walk/nvda-trace.md
