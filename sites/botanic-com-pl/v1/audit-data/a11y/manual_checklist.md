# Manual Review Checklist — botanic.com.pl v1 accessibility run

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
- [ ] SC 3.3.1  URL: https://botanic.com.pl/  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/home_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/home_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/  form: section.bn-nl>div.bn-nl__wrap>div.bn-nl__content>form.bn-nl__form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/home_mobile_2.md
- [ ] SC 4.1.2  URL: https://botanic.com.pl/  form: section.bn-nl>div.bn-nl__wrap>div.bn-nl__content>form.bn-nl__form
  Question to answer: "1 HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy)."
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.2/home_mobile_2.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/c/Zadaszenia-basenowe/50  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/category_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/c/Zadaszenia-basenowe/50  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/category_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/c/Zadaszenia-basenowe/50?sort=price_asc  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/filtered_category_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/c/Zadaszenia-basenowe/50?sort=price_asc  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/filtered_category_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/p/Szklarnia-Botanic-Rolnik/90  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/product_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/p/Szklarnia-Botanic-Rolnik/90  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/product_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/p/Szklarnia-Botanic-Rolnik/90  form: form#product-ask-questions-form-4419
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/product_mobile_2.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/p/Szklarnia-Botanic-Rolnik/90  form: form#product-rate-and-review-form-4361
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/product_mobile_3.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/basket  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/cart_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/basket  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/cart_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/s?q=szklarnia  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/search_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/s?q=szklarnia  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/search_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/order  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/checkout_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/order  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/checkout_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/login  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/login_mobile_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/login  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/login_mobile_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/login  form: form#form-56039234-0fc1-4805-89d6-c9a6fd4f346f
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/login_mobile_2.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/blog/Szklarnia-ogrodowa-z-poliweglanu-praktyczny-przewodnik-2026/62  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/pl/blog/Szklarnia-ogrodowa-z-poliweglanu-praktyczny-przewodnik-2026/62  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_1.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/this-page-does-not-exist-a11y-audit-404test  form: div.grid__row>div.grid__col>div.bn-hdr__inner>form.bn-search
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_0.md
- [ ] SC 3.3.1  URL: https://botanic.com.pl/this-page-does-not-exist-a11y-audit-404test  form: h-sheet-body.sheet__body>div.gc__search__modal__body>h-storefront-search.storefront-search>form.search__dropdown-form
  Question to answer: "Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md."
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.1/other_1.md

### Target size scan (G-A3)
- None — target-size verdicts resolved to pass/fail deterministically (no `review` rows).

### Contrast runtime (G-A4)
- [ ] 2 text node(s) landed in the APCA "ambiguous" band (Lc between the pass/fail thresholds). Manually verify against real rendering with a squint test.
  Evidence path when resolved: audit-data/a11y/manual_resolved/1.4.3/apca_ambiguous.md

**25 review-verdict item(s) from G-A1/G-A2 above.**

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
- [ ] SC 3.3.7 (A) — Redundant Entry
  Cause: Requires exercising the multi-step checkout flow (address -> shipping -> payment) with real form state to check for redundant re-entry; not performed under the no-active-testing posture.
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.7/notes.md
- [ ] SC 4.1.3 (AA) — Status Messages
  Cause: Requires triggering a live status update (e.g. async form-submit confirmation, add-to-cart toast) and checking aria-live wiring; not performed under the no-active-testing posture.
  Evidence path when resolved: audit-data/a11y/manual_resolved/4.1.3/notes.md
- [ ] SC 3.3.9 (AAA) — Accessible Authentication (Enhanced)
  Cause: Requires exercising the /pl/login flow (password + social-login options) to confirm no cognitive-function test is the only authentication path; not performed under the no-active-testing posture.
  Evidence path when resolved: audit-data/a11y/manual_resolved/3.3.9/notes.md

**16 NOT_TESTED SC(s).**

## 3. Pickering inclusive-design patterns flagged `honored_partial` or not honored

- [ ] `prefers-color-scheme: dark` — NOT honored on any of 10 templates (no CSS media-query response detected). Confirm no dark theme exists anywhere in the CSS bundle before filing as a gap (spot-checked at the stylesheet level, not visually).
  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/dark-mode.md
- [ ] SC 2.2.2 Pause/Stop/Hide — animated content still running under prefers-reduced-motion: 10/10 templates still had active Web Animations API animations after prefers-reduced-motion:reduce was emulated; a pause/stop/hide control was not independently confirmed for each -- flagged for manual check.
  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/carousel-autoplay.md
- [ ] `:focus-visible` — automated check only inspected `outline`/`box-shadow` computed style; confirm no custom `:focus` CSS trick (e.g. transparent outline swapped visually) slips past the heuristic on the 1-2 flagged elements per template.
  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/focus-visible.md

## 4. COGA heuristics with ambiguous outcome

- [ ] Flesch-Kincaid readability grade: Flesch-Kincaid grade is an English-calibrated readability formula; botanic.com.pl content is Polish. The grade below is a rough cross-lingual proxy (sentence/word length), NOT a validated Polish readability score (e.g. Gunning FOG / Pisarek Jasnopis would be the correct Polish-calibrated instruments). Treated as directional only.
  Action: have a native Polish-speaking reviewer plain-language-review the top 3 templates by traffic (home, category, product) using a Polish-calibrated readability heuristic (e.g. Gunning FOG adapted for Polish, or the Pisarek Jasnopis / FOG-PL instrument), not the English Flesch-Kincaid figure in coga_heuristics.json.
  Evidence path when resolved: audit-data/a11y/manual_resolved/coga/readability-pl.md
- [ ] CTA-clarity heuristic flagged 60 button/link text instance(s) as "vague" across 10 templates — many are utility controls ("Menu", "×" close icon) rather than true marketing CTAs; a human reviewer should separate genuine vague-CTA findings (e.g. repeated "Zobacz produkt"/"Czytaj całość" without item context) from correctly-generic utility-control labels before this becomes a filed finding.
  Evidence path when resolved: audit-data/a11y/manual_resolved/coga/cta-clarity.md

## 5. SCs automation structurally cannot touch under this posture

- [ ] SC 1.4.5 — Images of Text: Requires OCR/visual classification of raster images.
- [ ] SC 2.2.2 — Pause, Stop, Hide: Requires observing live animated-widget autoplay + presence/absence of a pause control.
- [ ] SC 3.3.4 — Error Prevention (Legal, Financial, Data): botanic.com.pl IS transactional (/pl/basket, /pl/order) — a real checkout run with an order-review/confirm step was not exercised under the no-active-testing posture this run. High priority for the human reviewer given real purchase risk.
- [ ] SC 3.3.7 — Redundant Entry: Requires exercising the multi-step checkout flow (address -> shipping -> payment) with real form state to check for redundant re-entry.
- [ ] SC 3.3.8/3.3.9 — Accessible Authentication: Requires exercising /pl/login (password + Facebook/Google/Shoper SSO options) to confirm no cognitive-function test is the sole authentication path.
- [ ] SC 4.1.3 — Status Messages: Requires triggering a live async status update (e.g. add-to-cart toast) and inspecting aria-live wiring — no active-testing this run.
- [ ] SC 2.1.4 — Character Key Shortcuts: Requires enumerating keydown handlers bound to single printable characters — not statically visible in the DOM.
- [ ] SC 1.4.12 — Text Spacing: Requires injecting the WCAG text-spacing bookmarklet CSS overrides and checking for clipped content.
- [ ] SC 1.4.13 — Content on Hover or Focus: Requires interactive hover/focus-triggered tooltip dismissibility testing per instance.

These overlap with the NOT_TESTED rows in §2 above and are repeated here per the
v1.1 §1.1-Manual template's explicit "10-20 SCs automation cannot touch" requirement.

## 6. Screen-reader spot check (not substituted by the CDP AX-tree dump)

- [ ] Run NVDA (Windows) or VoiceOver (macOS/iOS) through the home → category →
  product → add-to-cart → checkout flow and confirm the automated first-10-announcements
  list in `screen_reader_trace.json` actually reads sensibly aloud (accessible-name
  text extraction is a DOM-level proxy, not a live AT recording).
  Evidence path when resolved: audit-data/a11y/manual_resolved/sr-walk/nvda-trace.md

## 7. Checkout-to-payment flow (could not be reached under a read-only pass)

- [ ] This run's `checkout_mobile` template row (`keyboard_walk.json` / `axe_report.json`) points
  at `https://botanic.com.pl/pl/order`, which returned **HTTP 404** for an unauthenticated,
  empty-cart visitor. Reaching the real payment step requires adding a product to the cart and
  advancing through the Shoper checkout wizard — a state-changing, multi-step interaction that
  was intentionally NOT performed this run (outside_observer, no active testing, §N off). A
  human reviewer (or a future §N-authorized run) should add one item to the cart, proceed to
  the delivery/payment step, and re-run the keyboard-walk / form-walker / contrast / target-size
  probes against the real checkout template.
  Evidence path when resolved: audit-data/a11y/manual_resolved/checkout/real-payment-step.md
