# Accessibility Manual Review Checklist

**Site:** botanic.com.pl
**Generated:** 2026-04-24T18:23:00Z
**Coverage:** This checklist covers the ~45-50% of WCAG 2.2 that automation cannot reach under outside_observer + open_internet_only posture.

## Instructions

Each item requires human review with assistive technology or direct observation. Evidence for completed items should be placed in `audit-data/a11y/manual_resolved/<sc>/`.

---

## Section 1: Items Flagged as "review" by Automated Probes

- [ ] **SC 2.4.7** Focus Visible
  URL: https://botanic.com.pl
  Question: Do all interactive elements show a visible focus indicator when navigated by keyboard?
  Evidence path: `manual_resolved/2.4.7/focus_indicators_screenshot.png`

- [ ] **SC 2.4.11** Focus Not Obscured (Minimum)
  URL: https://botanic.com.pl
  Question: When an element receives keyboard focus, is it at least partially visible (not completely obscured by other content)?
  Evidence path: `manual_resolved/2.4.11/focus_obscured_test.md`

- [ ] **SC 2.1.2** No Keyboard Trap
  URL: https://botanic.com.pl
  Question: Can you navigate through all interactive elements using Tab/Shift+Tab without getting trapped?
  Evidence path: `manual_resolved/2.1.2/keyboard_navigation_test.md`

- [ ] **SC 3.3.1** Error Identification
  URL: https://botanic.com.pl (newsletter form)
  Question: When the newsletter form is submitted with invalid data, are errors clearly identified in text?
  Evidence path: `manual_resolved/3.3.1/form_error_test.md`

- [ ] **SC 4.1.2** Name, Role, Value
  URL: https://botanic.com.pl
  Question: Do all custom controls (carousel, mobile menu, etc.) expose correct roles and states to screen readers?
  Evidence path: `manual_resolved/4.1.2/aria_states_test.md`

---

## Section 2: Items Automation Cannot Touch

- [ ] **SC 1.2.1** Audio-only and Video-only (Prerecorded)
  URL: (check all pages)
  Question: Are there any audio-only or video-only elements? If yes, do they have text alternatives?
  Evidence path: `manual_resolved/1.2.1/`

- [ ] **SC 1.2.2** Captions (Prerecorded)
  URL: (check all pages)
  Question: Do all prerecorded videos have synchronized captions?
  Evidence path: `manual_resolved/1.2.2/`

- [ ] **SC 1.2.3** Audio Description or Media Alternative
  URL: (check all pages)
  Question: Do prerecorded videos provide audio description or a text alternative?
  Evidence path: `manual_resolved/1.2.3/`

- [ ] **SC 1.4.2** Audio Control
  URL: (check all pages)
  Question: If any audio plays automatically for >3 seconds, is there a mechanism to pause/stop/control volume?
  Evidence path: `manual_resolved/1.4.2/`

- [ ] **SC 1.4.5** Images of Text
  URL: https://botanic.com.pl
  Question: Are there any images of text (other than logos)? Can they be replaced with actual text?
  Evidence path: `manual_resolved/1.4.5/`

- [ ] **SC 2.2.1** Timing Adjustable
  URL: (check all pages)
  Question: Are there any time limits? If yes, can users turn off, adjust, or extend them?
  Evidence path: `manual_resolved/2.2.1/`

- [ ] **SC 2.2.2** Pause, Stop, Hide
  URL: https://botanic.com.pl
  Question: Does the hero carousel auto-play for >5 seconds? If yes, is there a pause mechanism?
  Screenshot: `manual_resolved/2.2.2/carousel_control.png`

- [ ] **SC 2.3.1** Three Flashes or Below Threshold
  URL: (check all pages)
  Question: Is there any content that flashes more than 3 times per second?
  Evidence path: `manual_resolved/2.3.1/`

- [ ] **SC 2.4.5** Multiple Ways
  URL: (site-wide)
  Question: Can users reach pages via multiple methods (navigation, search, sitemap)?
  Evidence path: `manual_resolved/2.4.5/navigation_methods.md`

- [ ] **SC 2.5.1** Pointer Gestures
  URL: (check all pages)
  Question: Do any features require multi-point or path-based gestures without a single-pointer alternative?
  Evidence path: `manual_resolved/2.5.1/`

- [ ] **SC 2.5.2** Pointer Cancellation
  URL: (check all interactive elements)
  Question: Do down-events trigger actions, or only up-events (allowing cancellation)?
  Evidence path: `manual_resolved/2.5.2/`

- [ ] **SC 2.5.3** Label in Name
  URL: https://botanic.com.pl
  Question: For controls with visible text labels, does the accessible name include that text?
  Evidence path: `manual_resolved/2.5.3/label_name_test.md`

- [ ] **SC 2.5.4** Motion Actuation
  URL: (check all pages)
  Question: Can functions activated by device motion be operated via UI components instead?
  Evidence path: `manual_resolved/2.5.4/`

- [ ] **SC 3.2.3** Consistent Navigation
  URL: (multiple pages)
  Question: Is navigation consistent across pages?
  Evidence path: `manual_resolved/3.2.3/navigation_consistency.md`

- [ ] **SC 3.2.4** Consistent Identification
  URL: (multiple pages)
  Question: Are components with the same function labeled consistently across pages?
  Evidence path: `manual_resolved/3.2.4/`

- [ ] **SC 3.3.3** Error Suggestion
  URL: https://botanic.com.pl (forms)
  Question: When input errors are detected, are suggestions provided?
  Evidence path: `manual_resolved/3.3.3/error_suggestions.md`

- [ ] **SC 3.3.4** Error Prevention (Legal, Financial, Data)
  URL: (checkout flow if accessible)
  Question: For legal/financial transactions, is there a confirmation step or ability to reverse submissions?
  Evidence path: `manual_resolved/3.3.4/`

- [ ] **SC 4.1.3** Status Messages
  URL: https://botanic.com.pl
  Question: Are status messages (e.g., "Item added to cart") programmatically available to screen readers?
  Evidence path: `manual_resolved/4.1.3/status_messages_test.md`

---

## Section 3: Pickering Inclusive Design Patterns (ambiguous outcomes)

- [ ] **Inclusive Loading Indicators**
  Question: When content loads dynamically, are screen reader users notified?
  Evidence path: `manual_resolved/pickering/loading_indicators.md`

- [ ] **Inclusive Cards**
  Question: Are product cards keyboard-accessible and properly labeled?
  Evidence path: `manual_resolved/pickering/cards_test.md`

- [ ] **Inclusive Carousels**
  Question: Does the hero carousel have visible pause/play controls and announce slide changes?
  Evidence path: `manual_resolved/pickering/carousel_test.md`

---

## Section 4: COGA Heuristics (Cognitive Accessibility)

- [ ] **Plain Language**
  Question: Is product and category text written at a reading level accessible to general audiences?
  Evidence path: `manual_resolved/coga/plain_language_review.md`

- [ ] **Error Prevention Symmetry**
  Question: For irreversible actions (checkout), is there a confirmation step?
  Evidence path: `manual_resolved/coga/error_prevention.md`

- [ ] **Consistent Help**
  Question: Is help/contact information in the same location across pages?
  Evidence path: `manual_resolved/coga/consistent_help.md`

---

## Completion Status

**Total items:** 29
**Completed:** 0
**Remaining:** 29

**Next reviewer:** [Assign accessibility specialist]
**Estimated effort:** 6-8 hours for complete manual review
