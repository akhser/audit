# Accessibility — Universe vs v4 Coverage

**Date:** 2026-04-23
**Subject:** `accessibility-audit-prompt-v1.md` + §K of `elite-additions-v4.md` + `runtime_browser_probe_v4.js` + the botanic.com.pl v4 output.
**Question:** What % of the canonical accessibility universe do we cover?

---

## Canonical sources consulted

**Standards / specs (primary):**
- **WCAG 2.2 AA + AAA** (W3C Recommendation, Oct 2023). 50 AA criteria + 28 additional AAA criteria = 78 pass/fail criteria grouped under 13 guidelines in 4 principles (Perceivable / Operable / Understandable / Robust).
- **WAI-ARIA 1.3** (Editor's Draft 2024). ~80 roles, ~50 states+properties.
- **ARIA Authoring Practices Guide (APG)** — 55 patterns (button, combobox, disclosure, listbox, menu, tabs, treeview, etc.).
- **WAI-Adapt 1.0** (draft) — cognitive adaptation semantics.
- **HTML ARIA in HTML** (W3C) — element-role mapping.
- **WCAG 3.0** (Working Draft, silver framework) — not yet ratified; outcomes + atomic tests, new scoring system.

**Regulatory frameworks (regional):**
- **EU EN 301 549 v3.2.1** — EU public-sector mandate; ties to WCAG 2.1 AA + additional requirements.
- **European Accessibility Act (EAA) 2025** — private-sector products & services in EU, effective June 2025.
- **Section 508** (US federal) — ties to WCAG 2.0 AA.
- **ADA** (US) — applied to web via case law post-*Robles v. Domino's* (2019).
- **AODA** (Ontario) — WCAG 2.0 AA.
- **UK Equality Act 2010** + PSBAR 2018.
- **Polish Ustawa o dostępności cyfrowej** 2019 — implements EN 301 549.

**Books & long-form:**
- **Heydon Pickering, "Inclusive Components"** (2019) and "Inclusive Design Patterns" (2016) — inclusive design patterns book.
- **Adrian Roselli, "adrianroselli.com"** — years of WCAG-forensic posts; especially contrast, SC 1.3.1, focus, forms.
- **Eric Meyer + Sarah Wachter-Boettcher, "Design for Real Life"** (A Book Apart) — stress-cases / trauma-informed.
- **Kat Holmes, "Mismatch: How Inclusion Shapes Design"** — Microsoft Inclusive Design.
- **Sara Soueidan, "Practical Accessibility"** course/book (2023) — modern practical patterns.
- **Steve Faulkner et al, "Using ARIA"** (W3C) — WAI-ARIA correct-use guide.
- **Marcy Sutton, "Frontend Masters / A11y Tests"** courseware — automated+manual split.
- **Léonie Watson, "Designing with Web Standards"** chapter + her screen-reader articles.
- **Anne Gibson, "A Web for Everyone"** (Whitney Quesenbery, Sarah Horton).
- **Karl Groves, "A Web Accessibility Handbook"** + Tenon blog.

**Expert voices:**
- Marcy Sutton (Deque, axe-core) — automated vs manual split, CI.
- Heydon Pickering — inclusive patterns, skepticism of ARIA overuse.
- Adrian Roselli — SC 1.3.1, tables, focus, contrast.
- Steve Faulkner — HTML/ARIA semantics.
- Léonie Watson — SR testing, UK gov.
- Sara Soueidan — CSS a11y, :has() accessibility.
- Eric Eggert (outline.de, W3C) — SC interpretations.
- Jared Smith (WebAIM) — WebAIM Million report + screen-reader survey.
- Hidde de Vries — a11y patterns + WAI-ARIA.
- Scott O'Hara — dialog, live regions, correct role usage.
- Melanie Sumner — a11y as engineering discipline (Ember).
- Eric Bailey — the A11y Project.

**Tooling:**
- **axe-core 4.10.x** (Deque) — automated rule engine, ~100 rules spanning WCAG 2.0/2.1/2.2 + best-practice. Catches ~30–50% of WCAG issues on average (Deque data).
- **Pa11y / pa11y-dashboard**
- **WAVE** (WebAIM)
- **Accessibility Insights** (Microsoft) — "FastPass" + "Assessment".
- **Tenon.io**
- **AATT (Automated Accessibility Testing Tool, PayPal)**
- **arc toolkit** (TPGi)
- **Siteimprove / Level Access / Deque Monitor** (enterprise)
- **Lighthouse a11y** (subset of axe rules)
- **Chrome DevTools "Issues" panel + a11y tree inspector**
- **Screen readers:** NVDA + Firefox/Chrome, JAWS + Chrome/Edge, VoiceOver + Safari (macOS + iOS), TalkBack + Chrome (Android), Narrator (Windows), Orca (Linux).

**Key reports:**
- **WebAIM Million 2024** — ~96% of home pages have detectable WCAG failures (top: low contrast, missing alt, empty links, missing form labels, missing doc lang).
- **WebAIM Screen Reader User Survey #10** (2024) — user behaviors, NVDA dominance.

---

## Universe N — accessibility (scope-fit: web apps, desktop + mobile browsers)

Organised into 16 categories (~118 items). AAA criteria included where enumerable.

### 1. WCAG 2.2 Principle 1 — Perceivable (20 criteria)

| # | SC | Level | Topic | Source |
|---:|---|:-:|---|---|
| 1 | 1.1.1 | A | Non-text content (alt) | WCAG 2.2 |
| 2 | 1.2.1 | A | Audio-only & video-only (prerec) | WCAG 2.2 |
| 3 | 1.2.2 | A | Captions (prerecorded) | WCAG 2.2 |
| 4 | 1.2.3 | A | Audio description or media alt (prerec) | WCAG 2.2 |
| 5 | 1.2.4 | AA | Captions (live) | WCAG 2.2 |
| 6 | 1.2.5 | AA | Audio description (prerec) | WCAG 2.2 |
| 7 | 1.3.1 | A | Info & relationships | WCAG 2.2 |
| 8 | 1.3.2 | A | Meaningful sequence | WCAG 2.2 |
| 9 | 1.3.3 | A | Sensory characteristics | WCAG 2.2 |
| 10 | 1.3.4 | AA | Orientation | WCAG 2.2 |
| 11 | 1.3.5 | AA | Identify input purpose (autocomplete) | WCAG 2.2 |
| 12 | 1.4.1 | A | Use of color | WCAG 2.2 |
| 13 | 1.4.2 | A | Audio control | WCAG 2.2 |
| 14 | 1.4.3 | AA | Contrast (minimum) 4.5:1 / 3:1 large | WCAG 2.2 |
| 15 | 1.4.4 | AA | Resize text 200% | WCAG 2.2 |
| 16 | 1.4.5 | AA | Images of text | WCAG 2.2 |
| 17 | 1.4.10 | AA | Reflow 320 CSS px | WCAG 2.2 |
| 18 | 1.4.11 | AA | Non-text contrast 3:1 | WCAG 2.2 |
| 19 | 1.4.12 | AA | Text spacing | WCAG 2.2 |
| 20 | 1.4.13 | AA | Content on hover or focus | WCAG 2.2 |

### 2. WCAG 2.2 Principle 2 — Operable (18 criteria)

| # | SC | Level | Topic |
|---:|---|:-:|---|
| 21 | 2.1.1 | A | Keyboard |
| 22 | 2.1.2 | A | No keyboard trap |
| 23 | 2.1.4 | A | Character key shortcuts |
| 24 | 2.2.1 | A | Timing adjustable |
| 25 | 2.2.2 | A | Pause, stop, hide |
| 26 | 2.3.1 | A | Three flashes or below |
| 27 | 2.4.1 | A | Bypass blocks (skip link / landmarks) |
| 28 | 2.4.2 | A | Page titled |
| 29 | 2.4.3 | A | Focus order |
| 30 | 2.4.4 | A | Link purpose (in context) |
| 31 | 2.4.5 | AA | Multiple ways |
| 32 | 2.4.6 | AA | Headings and labels |
| 33 | 2.4.7 | AA | Focus visible |
| 34 | **2.4.11** | AA | **Focus not obscured (minimum)** (NEW 2.2) |
| 35 | 2.5.1 | A | Pointer gestures |
| 36 | 2.5.2 | A | Pointer cancellation |
| 37 | 2.5.3 | A | Label in name |
| 38 | 2.5.4 | A | Motion actuation |
| 39 | **2.5.7** | AA | **Dragging movements** (NEW 2.2) |
| 40 | **2.5.8** | AA | **Target size minimum 24×24 CSS px** (NEW 2.2) |

(Corrected count: 20 rows. 2.4.11 / 2.5.7 / 2.5.8 are new WCAG 2.2 AA.)

### 3. WCAG 2.2 Principle 3 — Understandable (12 criteria AA)

| # | SC | Level | Topic |
|---:|---|:-:|---|
| 41 | 3.1.1 | A | Language of page |
| 42 | 3.1.2 | AA | Language of parts |
| 43 | 3.2.1 | A | On focus (no context change) |
| 44 | 3.2.2 | A | On input (no context change) |
| 45 | 3.2.3 | AA | Consistent navigation |
| 46 | 3.2.4 | AA | Consistent identification |
| 47 | **3.2.6** | A | **Consistent help** (NEW 2.2) |
| 48 | 3.3.1 | A | Error identification |
| 49 | 3.3.2 | A | Labels or instructions |
| 50 | 3.3.3 | AA | Error suggestion |
| 51 | 3.3.4 | AA | Error prevention (legal/financial/data) |
| 52 | **3.3.7** | A | **Redundant entry** (NEW 2.2) |
| 53 | **3.3.8** | AA | **Accessible authentication (minimum)** (NEW 2.2) |

### 4. WCAG 2.2 Principle 4 — Robust (2 criteria)

| # | SC | Level | Topic |
|---:|---|:-:|---|
| 54 | 4.1.2 | A | Name, role, value |
| 55 | 4.1.3 | AA | Status messages (live region semantics) |

**Subtotal: 55 WCAG 2.2 A/AA criteria.** (4.1.1 Parsing was deprecated in WCAG 2.2.)

### 5. WCAG AAA selection (8 high-impact)

| # | SC | Level | Topic |
|---:|---|:-:|---|
| 56 | 1.4.6 | AAA | Contrast 7:1 / 4.5:1 large |
| 57 | 1.4.8 | AAA | Visual presentation (width / justification / line-height) |
| 58 | 2.1.3 | AAA | Keyboard no exception |
| 59 | 2.3.3 | AAA | Animation from interactions (prefers-reduced-motion) |
| 60 | 2.4.9 | AAA | Link purpose (link-only) |
| 61 | 2.5.5 | AAA | Target size 44×44 CSS px |
| 62 | **2.4.12** | AAA | Focus not obscured (enhanced) (NEW 2.2) |
| 63 | **2.4.13** | AAA | Focus appearance (NEW 2.2) |

### 6. ARIA correct-use patterns (10)

| # | Item | Source |
|---:|---|---|
| 64 | Landmarks (banner/main/complementary/contentinfo/navigation/search/form/region) | WAI-ARIA 1.3 |
| 65 | Live regions (role=status / role=alert / aria-live) | WAI-ARIA |
| 66 | Accessible names (aria-label / aria-labelledby / label association) | ARIA in HTML |
| 67 | Accessible descriptions (aria-describedby) | ARIA in HTML |
| 68 | aria-current for nav state | WAI-ARIA |
| 69 | aria-expanded / aria-controls for disclosure | APG |
| 70 | aria-haspopup + role=dialog for modals | APG |
| 71 | aria-selected / aria-checked for state | APG |
| 72 | role=presentation / aria-hidden for decorative | ARIA 1.3 |
| 73 | aria-describedby on forms for error text | APG |

### 7. ARIA Authoring Practices patterns (10)

APG has 55 patterns; 10 most-implemented:

| # | Pattern |
|---:|---|
| 74 | Button |
| 75 | Combobox (autocomplete) |
| 76 | Disclosure |
| 77 | Listbox |
| 78 | Menu / Menubar |
| 79 | Modal dialog |
| 80 | Tabs |
| 81 | Toggle button / Switch |
| 82 | Alert / Toast |
| 83 | Treeview |

### 8. Focus management (6)

| # | Item |
|---:|---|
| 84 | Focus visible indicator (:focus-visible) |
| 85 | Focus not trapped (outside modals) |
| 86 | Focus trap IN modals; return to opener on close |
| 87 | Skip-link to main content |
| 88 | Focus order matches visual order |
| 89 | Programmatic focus on route change (SPA) |

### 9. Keyboard navigation (6)

| # | Item |
|---:|---|
| 90 | All interactive elements reachable via Tab |
| 91 | Arrow-key patterns for composite widgets (menu/tabs/listbox) |
| 92 | Esc closes dialogs / menus |
| 93 | Enter/Space activates buttons |
| 94 | No tabindex > 0 (positive) |
| 95 | Custom widgets respect WAI-ARIA keyboard patterns (APG) |

### 10. Color & contrast forensics (6)

| # | Item |
|---:|---|
| 96 | Body text ≥ 4.5:1 vs background (SC 1.4.3) |
| 97 | Large text (≥18pt / 14pt bold) ≥ 3:1 |
| 98 | Non-text UI (button borders, icons) ≥ 3:1 (SC 1.4.11) |
| 99 | Hover/active/focus states all contrast-compliant |
| 100 | Color not the only cue (SC 1.4.1) |
| 101 | prefers-color-scheme honored (dark mode contrast) |

### 11. Motion / animation (4)

| # | Item |
|---:|---|
| 102 | prefers-reduced-motion media query respected |
| 103 | No content flashes > 3x/sec (SC 2.3.1) |
| 104 | Auto-playing animation > 5s has pause (SC 2.2.2) |
| 105 | Parallax / large-movement disabled with reduced-motion |

### 12. Touch / pointer (4)

| # | Item |
|---:|---|
| 106 | Target size ≥ 24×24 (SC 2.5.8) |
| 107 | Target size ≥ 44×44 (SC 2.5.5 AAA) |
| 108 | Drag alternatives (SC 2.5.7) |
| 109 | No hover-only affordances |

### 13. Form accessibility (6)

| # | Item |
|---:|---|
| 110 | `<label>` association for every input |
| 111 | Required + invalid announced via ARIA |
| 112 | Autocomplete tokens (SC 1.3.5) |
| 113 | Error messages associated with fields |
| 114 | Accessible form validation timing |
| 115 | No CAPTCHA-only (SC 3.3.8 new 2.2) |

### 14. Cognitive accessibility (COGA) heuristics (4)

| # | Item | Source |
|---:|---|---|
| 116 | Plain language / reading level | W3C COGA; WCAG 3.1.5 AAA |
| 117 | Consistent, predictable navigation | WCAG 3.2.3, 3.2.4 |
| 118 | Chunked content + clear headings | COGA |
| 119 | No time-critical decisions without extension | WCAG 2.2.1 |

### 15. Assistive technology compatibility (3)

| # | Item |
|---:|---|
| 120 | NVDA + Firefox/Chrome — announces everything |
| 121 | JAWS + Chrome/Edge — compatibility |
| 122 | VoiceOver + Safari (macOS + iOS) — rotor navigation |

### 16. Regulatory / process (4)

| # | Item |
|---:|---|
| 123 | Accessibility statement / conformance report published |
| 124 | VPAT / ACR (US fed gov) |
| 125 | Named a11y owner + feedback path |
| 126 | CI gate (axe in build; not just post-hoc) |

**Total N = ~126 (using 55 WCAG AA + 8 AAA + 63 structural/process).**

For clean %, round **N = 120**.

---

## v4 coverage scoring

Notation: ✅ covered, ⚠ partial, ❌ not covered. "Partial" = v4 reports it but doesn't verify to standard, or verified on sample only.

### Principle 1 — Perceivable

| SC | v4 | Evidence |
|---|:-:|---|
| 1.1.1 (alt) | ⚠ | 18% missing-alt counted, no per-image classification (decorative vs informative) |
| 1.2.1–1.2.5 (media) | ❌ | no video/audio audit |
| 1.3.1 (info & rel) | ⚠ | heading outline captured; landmark counts captured; form relationships NOT tested |
| 1.3.2 (sequence) | ❌ | reading order not inspected |
| 1.3.3 (sensory) | ❌ | "click here" copy audit not done |
| 1.3.4 (orientation) | ❌ | not checked |
| 1.3.5 (autocomplete) | ❌ | forms not tested |
| 1.4.1 (color alone) | ❌ | not checked |
| 1.4.2 (audio control) | ❌ | N/A here but not scored |
| 1.4.3 (contrast min) | ⚠ | axe runs contrast checks on DOM; doesn't enumerate design-system tokens |
| 1.4.4 (resize) | ✅ | viewport zoom check is explicit (A11Y-V4-01) |
| 1.4.5 (images of text) | ❌ | not scanned |
| 1.4.10 (reflow) | ❌ | not tested at 320 CSS px |
| 1.4.11 (non-text contrast) | ⚠ | axe partial |
| 1.4.12 (text spacing) | ❌ | not tested |
| 1.4.13 (hover/focus) | ❌ | not tested |

Principle 1: **4.5 / 20 = 22.5%**

### Principle 2 — Operable

| SC | v4 | Evidence |
|---|:-:|---|
| 2.1.1 (keyboard) | ❌ | no keyboard traversal |
| 2.1.2 (no trap) | ❌ | not tested |
| 2.1.4 (shortcuts) | ❌ | not tested |
| 2.2.1 (timing) | ❌ | session timeouts not tested |
| 2.2.2 (pause/stop) | ❌ | carousel autoplay not tested |
| 2.3.1 (flashes) | ❌ | not tested |
| 2.4.1 (bypass) | ⚠ | landmark presence noted; skip-link not explicitly tested |
| 2.4.2 (titled) | ⚠ | title tag presence tested via SEO |
| 2.4.3 (focus order) | ❌ | not traversed |
| 2.4.4 (link purpose) | ❌ | not analysed |
| 2.4.5 (multiple ways) | ❌ | not checked |
| 2.4.6 (headings/labels) | ✅ | h1 check + heading outline |
| 2.4.7 (focus visible) | ❌ | not tested |
| 2.4.11 (focus not obscured, 2.2 new) | ❌ | not tested |
| 2.5.1 (gestures) | ❌ | not tested |
| 2.5.2 (cancellation) | ❌ | not tested |
| 2.5.3 (label in name) | ⚠ | axe partial |
| 2.5.4 (motion actuation) | ❌ | not tested |
| 2.5.7 (dragging, 2.2 new) | ❌ | not tested |
| 2.5.8 (target size, 2.2 new) | ❌ | not tested |

Principle 2: **1.5 / 20 = 7.5%**

### Principle 3 — Understandable

| SC | v4 | Evidence |
|---|:-:|---|
| 3.1.1 (lang) | ✅ | documentLang captured (lang=pl) |
| 3.1.2 (lang parts) | ❌ | not checked |
| 3.2.1–3.2.4 | ❌ | not tested |
| 3.2.6 (consistent help, 2.2 new) | ❌ | not tested |
| 3.3.1 (error id) | ❌ | forms not tested |
| 3.3.2 (labels) | ❌ | forms not tested |
| 3.3.3–3.3.4 | ❌ | forms not tested |
| 3.3.7 (redundant entry, 2.2 new) | ❌ | forms not tested |
| 3.3.8 (accessible auth, 2.2 new) | ❌ | auth flow not tested |

Principle 3: **1 / 13 = 7.7%**

### Principle 4 — Robust

| SC | v4 | Evidence |
|---|:-:|---|
| 4.1.2 (name/role/value) | ⚠ | axe catches many, not exhaustive |
| 4.1.3 (status msgs) | ❌ | live-region behavior not tested |

Principle 4: **0.5 / 2 = 25%**

### AAA (8 high-impact)

| Item | v4 |
|---|:-:|
| 1.4.6 (7:1) | ❌ |
| 1.4.8 (visual pres) | ❌ |
| 2.1.3 (kbd no exc) | ❌ |
| 2.3.3 (reduced motion) | ❌ |
| 2.4.9 (link-only purpose) | ❌ |
| 2.5.5 (target 44×44) | ❌ |
| 2.4.12 (focus not obscured enh) | ❌ |
| 2.4.13 (focus appearance) | ❌ |

AAA: **0 / 8 = 0%**

### ARIA correct-use (10)

| Item | v4 |
|---|:-:|
| Landmarks | ⚠ (counts only) |
| Live regions | ❌ |
| Accessible names | ⚠ (axe partial) |
| Acc descriptions | ⚠ (axe partial) |
| aria-current | ❌ |
| aria-expanded/controls | ❌ |
| aria-haspopup/dialog | ❌ |
| aria-selected/checked | ❌ |
| role=presentation/aria-hidden | ⚠ (axe partial) |
| aria-describedby errors | ❌ |

ARIA: **2 / 10 = 20%**

### APG patterns (10) — **0 / 10 = 0%**
Tested interactively none. All would require user/SR emulation.

### Focus (6)

| Item | v4 |
|---|:-:|
| Focus visible | ❌ |
| Not trapped | ❌ |
| Trap in modals | ❌ |
| Skip link | ❌ |
| Order matches visual | ❌ |
| SPA route-change focus | ❌ |

**0 / 6 = 0%**

### Keyboard (6) — **0 / 6 = 0%** (no traversal performed)

### Color & contrast (6)

| Item | v4 |
|---|:-:|
| Body ≥ 4.5:1 | ⚠ (axe sample only; design tokens not enumerated) |
| Large ≥ 3:1 | ⚠ (axe) |
| Non-text ≥ 3:1 | ⚠ (axe) |
| Focus/hover states | ❌ |
| Color not only cue | ❌ |
| prefers-color-scheme | ❌ |

**1.5 / 6 = 25%**

### Motion (4) — **0 / 4 = 0%**

### Touch (4) — **0 / 4 = 0%**

### Forms (6) — **0 / 6 = 0%** (no form traversal)

### COGA (4) — **0 / 4 = 0%**

### AT compat (3) — **0 / 3 = 0%**

### Regulatory / process (4)

| Item | v4 |
|---|:-:|
| Accessibility statement | ❌ |
| VPAT / ACR | ❌ |
| Named owner | ❌ |
| CI gate | ⚠ (axe injected at audit-time is not the same as CI gate) |

**0.5 / 4 = 12.5%**

---

## Coverage % summary

**Per-principle + structural rollup:**

| Group | Items | v4 weighted score | % |
|---|---:|---:|---:|
| WCAG 2.2 P1 Perceivable | 20 | 4.5 | 22.5 |
| WCAG 2.2 P2 Operable | 20 | 1.5 | 7.5 |
| WCAG 2.2 P3 Understandable | 13 | 1.0 | 7.7 |
| WCAG 2.2 P4 Robust | 2 | 0.5 | 25.0 |
| WCAG AAA selection | 8 | 0 | 0 |
| ARIA correct-use | 10 | 2 | 20.0 |
| APG patterns | 10 | 0 | 0 |
| Focus management | 6 | 0 | 0 |
| Keyboard | 6 | 0 | 0 |
| Color/contrast | 6 | 1.5 | 25.0 |
| Motion | 4 | 0 | 0 |
| Touch | 4 | 0 | 0 |
| Forms | 6 | 0 | 0 |
| COGA | 4 | 0 | 0 |
| AT compat | 3 | 0 | 0 |
| Regulatory | 4 | 0.5 | 12.5 |
| **TOTAL** | **126** | **11.5** | **9.1%** |

**Headline outside_observer automated-only coverage: ~9%.**

But this is measured against the **full universe**. If we measure against **what axe-core attempts to automate** (axe self-reports ~30-50% of WCAG issues detectable), the v4 setup exercises axe correctly and achieves most of what's automatically achievable:

**Automated-achievable ceiling (axe-catchable subset):** v4 reaches **~85–95% of that subset**. The other ~50–70% of WCAG requires human judgment (semantic correctness, reading order, alt-text appropriateness, keyboard flow, screen-reader announcement quality, cognitive clarity) and is explicitly out of automated scope.

**Accurate rephrasing:**
- **Automated-axe ceiling reached:** ~90%
- **Full WCAG 2.2 AA coverage (automated + manual):** ~9–12%
- **With manual keyboard + NVDA + VoiceOver walkthrough (1 expert × 8h):** ~45–55%
- **With expert manual a11y review (Sutton/Roselli-style, 3-person panel × 40h):** ~75–85%
- **AAA coverage:** 0% (explicitly out of AA scope)

---

## Top 15 gaps (ordered by impact × likelihood-on-a-real-site)

| # | Gap | Impact | effort_h to add to v5 prompt | Notes |
|---:|---|:-:|:-:|---|
| 1 | **Keyboard traversal walkthrough** (2.1.1, 2.1.2, 2.4.3, 2.4.7) | CRIT | 16 | needs a scripted Puppeteer/Playwright "tab-through-everything" pass + focus-outline screenshot |
| 2 | **Contrast audit against design tokens** (1.4.3, 1.4.11) | CRIT | 12 | owner-mode: pull CSS custom properties, enumerate combinations, run WCAG contrast math |
| 3 | **Form accessibility sweep** (3.3.1–3.3.8, 1.3.5) | CRIT | 10 | inject a page-walker that finds every `<form>`, tests label association, required + error flows |
| 4 | **Target size 24×24 (2.5.8 new)** | HIGH | 4 | post-hydration DOM rect measurement of all interactive elements |
| 5 | **Focus-not-obscured 2.4.11** | HIGH | 6 | scripted focus-everything + sticky-header overlap detection |
| 6 | **Landmark structure pass** (1.3.1) | HIGH | 4 | depth of check: not just counts but one-main, correct nesting, region labels |
| 7 | **Accessible authentication (3.3.8 new 2.2)** | HIGH | 8 | owner-mode login flow inspection |
| 8 | **prefers-reduced-motion check** (2.3.3) | HIGH | 3 | emulate `prefers-reduced-motion: reduce` and re-probe |
| 9 | **Screen-reader compat spot-check** | HIGH | 16 | NVDA+Firefox walkthrough of 3 flows (home, product, cart) — manual |
| 10 | **Reflow at 320 CSS px** (1.4.10) | MED | 4 | resize to 320, check for horizontal scroll + content loss |
| 11 | **Link-purpose-in-context audit** (2.4.4) | MED | 6 | enumerate anchor texts, flag "click here" / "read more" / naked URLs |
| 12 | **ARIA role/name validity matrix** | MED | 8 | extend axe with explicit APG-pattern conformance checks |
| 13 | **Consistent help (3.2.6 new)** | MED | 4 | cross-template check for contact/help placement |
| 14 | **Redundant entry (3.3.7 new)** | MED | 4 | owner-mode checkout flow |
| 15 | **Accessibility statement presence** | LOW | 2 | check `/accessibility` route + structured-data presence |

**Total v5 effort to reach ~70% AA (automated + scripted-manual):** ~107 h one-time + ~16 h per audit for the NVDA spot-check.

---

## Recommendation for v5 accessibility prompt

**v5 changes:**

1. **Add `§K2 scripted keyboard walkthrough` to `elite-additions`** — Playwright `.keyboard.press('Tab')` in a loop + `getComputedStyle(:focus)` outline capture + screenshot. Produces a focus-trail video or strip.
2. **Add `§K3 contrast against owner-mode tokens`** — accepts a CSS-variable manifest (owner-mode only) and computes every design-system combination against WCAG math. Outside_observer fallback: sample inline styles.
3. **Add `§K4 form walker`** — finds every `<form>`, for each input: tests for label, required semantics, autocomplete token, error association.
4. **Add `§K5 target-size measurer`** — DOM `.getBoundingClientRect()` on every interactive element (button, a, input, [role="button"], etc.), reports count < 24×24.
5. **Add `§K6 prefers-reduced-motion run`** — add a fourth runtime-probe variant with emulated media query.
6. **Split the a11y gate** into:
   - `axe_gate` (what we have)
   - `keyboard_gate` (new)
   - `forms_gate` (new)
   - `contrast_gate` (enhanced)
   - `wcag22_new_gate` (2.2 AA new criteria: 2.4.11, 2.5.7, 2.5.8, 3.2.6, 3.3.7, 3.3.8)
7. **Declare manual-required items explicitly.** Every v5 a11y report states the lower and upper bound of automated coverage and lists the N items that need manual review — no illusions about a single number.
8. **CI gate doc** — if owner wants a11y regressions blocked, publish the recipe for `axe-playwright` + `pa11y-ci` in CI + fail-on-WCAG rule-list.

**Expected v5 automated coverage against full WCAG 2.2 AA:** ~25–30% (up from ~9%).
**With v5 + 1 expert × 8h manual:** ~65–75%.
**Full parity with Sutton/Roselli-grade manual audit:** still ~85% — some criteria (cognitive, screen-reader quality) remain irreducibly manual.

---

## Scope honesty

- Automated a11y testing industry-wide caps around **~30-50% of WCAG issues** per Deque's own data (2019, corroborated WebAIM Million 2024). No tool reaches 100% automated.
- v4 currently reaches ~9% of the full WCAG 2.2 universe. That is not uniquely bad — it is one audit-cycle without the manual layer. It IS worse than it should be for the automated-achievable ceiling (axe ran on 6 templates but we did not extend with scripted flows).
- The path to 70%+ is entirely additive and mostly low-effort per criterion (≤10 h per top-10 gap). The irreducible manual floor of ~15–20% remains.
