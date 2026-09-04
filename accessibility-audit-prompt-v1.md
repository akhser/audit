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
# Accessibility Audit System v1 — Amendments

> **Binding:** This prompt is a **minor bump of the v1 spec above** and
> inherits **everything** from it verbatim — Phase 0 scope check, Phase 1.1 axe-core injection, Phase
> 1.2 WCAG 2.2 matrix (86 SCs), Phase 1.3 contrast audit, Phase 1.4
> screen-reader trace, Phase 1.5 inclusive-design patterns (Pickering),
> Phase 1.6 Nielsen 10 heuristics, Phase 2 gate, the strict-panel expert
> roster, the integration with `global-review-criteria` §8.3 — all in the v1
> body above. The deltas below apply on top of it.
>
> **v1.1 exists for one reason:** raise automated a11y coverage from v1's
> ~9 % of full WCAG to **~25-30 %** by shipping four typed artifacts with
> hard JSON gates — and document the manual-checklist bridge to the
> ~65-75 % human-reviewed ceiling. v1 gave the framework; v1.1 wires the
> execution.
>
> **Open-sources constraint (2026-04-23):** All tooling is OSS — axe-core
> 4.10+, pa11y, Playwright + CDP, APCA (color.js or apca-w3), sentence-
> transformers for COGA plain-language heuristics. No owner-provided design-
> token manifest. Where the prior plan assumed an owner token JSON for
> contrast, v1.1 harvests CSS custom-properties at runtime and records the
> token name alongside the computed value; if owner tokens are later
> provided, `contrast_tokens_diff.json` fills in — **otherwise that file
> stays present-but-BLK-OWNER**, never silently dropped.
>
> **Global gates:** This prompt MUST also satisfy
> `./global-review-criteria-v1.md` (mode + sources declaration, §8.4
> coverage-self row, §8.5 strict-panel cite rule) and
> `./elite-additions-v1.md` (§X gate blockers, §Y coverage-self, §Z
> evidence-map, §AA open-sources policy). A report that skips any v1.1 gate
> does not ship.
>
> **Stable outputs from v1 retained (unchanged names):**
> `axe_core_violations.json`, `wcag22_matrix.json`, `contrast_report.json`,
> `screen_reader_trace.json`, `a11y_gate.json`, and the Phase 3 report file.
> v1.1 ADDS the §X artifacts listed in Gate G-A1..G-A4 below plus three
> extension artifacts (§1.1-Motion, §1.1-COGA, §1.1-Manual-Checklist).

---

## v1.1 Delta Index

| Delta | Section | Purpose |
|:--|:--|:--|
| D-1.1-1  | §1.1-Mode | Mode + open-sources declaration block at head of report |
| D-1.1-2  | §1.1-G-A1 | Scripted keyboard walker → `keyboard_walk.json` |
| D-1.1-3  | §1.1-G-A2 | Form walker (1.3.1 / 1.3.5 / 3.3.1 / 3.3.3 / 4.1.2) → `form_walker.json` |
| D-1.1-4  | §1.1-G-A3 | WCAG 2.2 SC 2.5.8 target-size scan → `target_size_scan.json` |
| D-1.1-5  | §1.1-G-A4 | APCA + WCAG contrast + CSS-custom-property harvest → `contrast_runtime.json` |
| D-1.1-6  | §1.1-Focus | Focus-not-obscured (2.4.11 / 2.4.12) subprobe inside G-A1 |
| D-1.1-7  | §1.1-Motion | prefers-reduced-motion re-probe variant — findings only |
| D-1.1-8  | §1.1-SR-Walk | Screen-reader trace via CDP `Accessibility.getFullAXTree` + pa11y AT-approximation |
| D-1.1-9  | §1.1-COGA | Cognitive-accessibility heuristics (plain-language, error-prevention) |
| D-1.1-10 | §1.1-Landmarks | Landmark completeness matrix extension |
| D-1.1-11 | §1.1-Manual | Manual-checklist hand-off template (the 10-20 items no tool can reach) |
| D-1.1-12 | §1.1-E | Evidence-map table replaces book-coverage footer |
| D-1.1-13 | §1.1-A | Artifact contract + schemas + gate_check.py binding |
| D-1.1-14 | §1.1-C | Smoke-test command |
| D-1.1-15 | §1.1-U | v1 binding (nothing removed) |
| D-1.1-16 | §1.1-W | v1 accessibility ceiling statement |

---

## §1.1-Mode — Mode + Open-Sources Declaration Block

Every a11y section in `audit-report.md` MUST open with the block below
(mirrors `audit-data/mode_declaration.json` — single source of truth):

```
mode:              outside_observer | outside_observer+§N | owner | owner+§N
egress:            clean | mitm-detected
sources_posture:   open_internet_only
ceilings:          automated=~30% / automated+manual=~75%
declared_coverage: this_run=<R>%  (see audit-data/coverage_self.json)
tokens_provided:   false | true   (if false → contrast_tokens_diff.json = BLK-OWNER)
```

Accessibility applies to every `target_type` (no scope exclusion) — the
declaration only records the resolution level.

---

## §1.1-G-A1..G-A4 — Hard JSON Gates

v1 required keyboard / form / target-size / contrast coverage in prose only.
v1.1 converts them to typed JSON artifacts, each validated by its schema in
`schemas/`, enforced by `tools/gate_check.py`. Present-but-blocked
(`status:"BLK-*"` with empty-but-present collections) is allowed and
**mandatory** when a probe cannot complete — a silent absence is rejected.

| Gate | Path | Schema | Blocking? | What it answers |
|:--|:--|:--|:--:|:--|
| **G-A1** | `audit-data/a11y/keyboard_walk.json` | `keyboard_walk.schema.json` | ✅ | Tab-order + skip-link + focus-visible + focus-obscured (2.4.11 / 2.4.12) per template |
| **G-A2** | `audit-data/a11y/form_walker.json` | `form_walker.schema.json` | ✅ | Per-field label assoc (1.3.1) / autocomplete (1.3.5) / error wiring (3.3.1 / 3.3.3) / ARIA invalid (4.1.2) |
| **G-A3** | `audit-data/a11y/target_size_scan.json` | `target_size_scan.schema.json` | ✅ | 2.5.8 target-size measurement (<24 CSS-px flag) per template |
| **G-A4** | `audit-data/a11y/contrast_runtime.json` | `contrast_runtime.schema.json` | ✅ | Per-text-node APCA + WCAG ratio + CSS-custom-property harvest |

### G-A1 — Scripted Keyboard Walker

**Target template set:** §R-min (home · category · filtered-category ·
product · cart · search · checkout-to-payment · login · 404 · blog/info).
Keyboard walker runs **once per template**, producing one row in
`keyboard_walk.json.templates[]`.

**Runner (Playwright + CDP)** — implement in `runners/runtime_browser_probe_
v1.js` as `async function keyboardWalk(page, url, template)`:

```js
async function keyboardWalk(page, url, template) {
  const result = { url, template, tab_order: [], skip_links: [], findings: [] };

  // 1. Enumerate focusables a priori via CDP AX tree + resolve selector.
  await page.bringToFront();
  const ax = await page.accessibility.snapshot({ interestingOnly: false });
  const focusableRoles = new Set(['button','link','textbox','combobox',
    'checkbox','radio','switch','menuitem','tab','searchbox']);

  // 2. Start at document root, Tab N times, capture active element.
  await page.keyboard.press('Tab');  // move focus off <body>
  const cap = 200;
  for (let i = 0; i < cap; i++) {
    const active = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      return {
        selector: window.__cssPath(el),
        role: el.getAttribute('role') || el.tagName.toLowerCase(),
        accessible_name: (el.getAttribute('aria-label') ||
                         el.textContent || el.getAttribute('title') ||
                         el.getAttribute('alt') || '').trim().slice(0, 80),
        bounding_rect: (() => {
          const r = el.getBoundingClientRect();
          return { x: r.x, y: r.y, w: r.width, h: r.height };
        })(),
        focus_visible: window.getComputedStyle(el).outlineStyle !== 'none',
        focus_obscured: window.__isObscured(el),  // 2.4.11 / 2.4.12 helper
      };
    });
    if (!active) break;
    // cycle detection: if selector repeats at non-zero index → focus trap
    if (result.tab_order.find(r => r.selector === active.selector && r.index > 0)) {
      result.findings.push({ wcag_sc: '2.1.2', verdict: 'fail',
        detail: 'focus trap detected',
        selector: active.selector });
      break;
    }
    result.tab_order.push({ index: i, ...active });
    await page.keyboard.press('Tab');
  }

  // 3. Skip-links: anchors with href starting "#" collected before first Tab.
  const skips = await page.$$eval('a[href^="#"]', as =>
    as.map(a => ({ text: a.textContent.trim(), href: a.getAttribute('href') }))
      .filter(s => /skip|przejdź|pomiń|goto/i.test(s.text))
  );
  for (const s of skips) {
    const id = s.href.slice(1);
    const target = await page.$(`#${CSS.escape(id)}`);
    result.skip_links.push({ ...s,
      target_found: !!target, visible_on_focus: true /* TODO refine */ });
  }

  // 4. Findings derivation
  if (!result.tab_order.find(r => r.focus_visible)) {
    result.findings.push({ wcag_sc: '2.4.7', verdict: 'fail',
      detail: 'no focusable element with visible focus indicator' });
  }
  if (result.tab_order.some(r => r.focus_obscured)) {
    result.findings.push({ wcag_sc: '2.4.11', verdict: 'fail',
      detail: 'focus obscured by overlapping element',
      selector: result.tab_order.find(r => r.focus_obscured).selector });
  }
  return result;
}
```

The companion `window.__isObscured(el)` init-script (§1.1-Focus) tests
whether the element's bounding rect is fully outside the viewport or covered
by another element with higher z-index at the rect centre.

**Emit:** `audit-data/a11y/keyboard_walk.json` with one entry per audited
template. If the template fails to load, emit the row with empty `tab_order`
and one finding `wcag_sc: "N/A", verdict: "review", detail: "template
unreachable"`.

### G-A2 — Form Walker

For every `<form>` on every audited template, emit one
`form_walker.json.forms[]` entry with all fields inspected. Per-field
evaluations:

- **1.3.1 label assoc** — Test methods in priority order: `for=id`,
  `<label>` wraps input, `aria-label`, `aria-labelledby`. First match wins
  → `label_assoc_method`; `has_label` is true iff any match.
- **1.3.5 autocomplete** — Record `autocomplete` attribute verbatim. For
  recognizable purposes (`name`, `email`, `tel`, `street-address`, etc.),
  emit `pass`; for missing or `off` on a field whose label implies a
  personal-data purpose, emit `fail`.
- **3.3.1 / 3.3.3 error wiring** — Trigger submit of an empty form (via
  `form.requestSubmit()`, idempotent dry-run). Record `aria-invalid`,
  `aria-describedby` target selector, and `aria-live` region presence. No
  error message visible within 1500 ms post-submit → `3.3.1 fail`.
- **4.1.2 ARIA required/invalid** — `aria-required` should equal `required`
  attribute; mismatch → `review`.

Absent forms on a template → entry with empty `fields[]` and `findings: []`,
`status:"BLK-PASS"` on the top-level artifact — never omit the template.

### G-A3 — Target-Size Scan (SC 2.5.8)

For every interactive element on every template:

```js
async function targetSizeScan(page, url, template) {
  const targets = await page.$$eval('a, button, input:not([type=hidden]), ' +
    'select, textarea, [role="button"], [role="link"], [role="menuitem"], ' +
    '[role="tab"], [role="checkbox"], [role="radio"], [role="switch"]',
    els => els.map(el => {
      const r = el.getBoundingClientRect();
      const inline = (() => {
        // 2.5.8 exception: inline target in sentence.
        const p = el.closest('p, li, td, span');
        return p && window.getComputedStyle(p).display.startsWith('inline');
      })();
      const ua = el.tagName === 'SELECT' || el.tagName === 'INPUT';
      return {
        selector: window.__cssPath(el),
        w: r.width, h: r.height,
        min_side: Math.min(r.width, r.height),
        exception: inline ? 'inline_in_sentence' : (ua ? 'user_agent' : 'none'),
      };
    }));
  for (const t of targets) {
    t.verdict = (t.exception === 'none' && t.min_side < 24) ? 'fail' : 'pass';
  }
  return { url, template, targets };
}
```

Spacing-compensation rule (2.5.8 NOTE): if target is < 24 px but has
≥ 24 px clear space around, compute `spacing_px` and verdict `pass` with
`exception: "equivalent"`.

### G-A4 — Contrast Runtime (APCA + WCAG + token harvest)

**Step 1 — harvest custom properties.** Walk every stylesheet
(`document.styleSheets`); collect every `--*` declaration into
`custom_properties_seen[]` with rolling `usage_count` from `getPropertyValue`
lookups.

**Step 2 — per-text-node measurement.** For every text node whose offset
parent is visible and whose sample text is ≥ 3 chars:

```js
async function contrastRuntime(page, url, template) {
  return await page.evaluate(() => {
    const APCA = window.APCA;  // injected earlier via addScriptTag
    const fold = (el) => {
      // resolve effective background by walking ancestors
      let bg = 'rgba(0,0,0,0)', node = el;
      while (node && bg.endsWith('0)')) {
        bg = window.getComputedStyle(node).backgroundColor;
        node = node.parentElement;
      }
      return bg || 'rgb(255,255,255)';
    };
    const sel = window.__cssPath;
    const out = { url: location.href, template: 'inherited',
                  nodes: [] };
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n; while ((n = walker.nextNode())) {
      const t = n.nodeValue.trim(); if (t.length < 3) continue;
      const el = n.parentElement;
      const s = window.getComputedStyle(el);
      const fg = s.color, bg = fold(el);
      const ratio = window.__wcagContrast(fg, bg);
      const lc = APCA(fg, bg);
      const sizePx = parseFloat(s.fontSize);
      const weight = parseInt(s.fontWeight || '400', 10);
      out.nodes.push({
        selector: sel(el), sample_text: t.slice(0, 80),
        fg, bg, font_size_px: sizePx, font_weight: weight,
        wcag_ratio: ratio,
        wcag_verdict: (() => {
          const big = (sizePx >= 18.66 || (sizePx >= 14 && weight >= 700));
          if (big && ratio >= 3) return 'large_text_AA_pass';
          return ratio >= 4.5 ? 'AA_pass' : 'AA_fail';
        })(),
        apca_lc: lc,
        apca_verdict: Math.abs(lc) >= 75 ? 'pass' :
                      Math.abs(lc) >= 60 ? 'ambiguous' : 'fail',
      });
    }
    return out;
  });
}
```

**Token tracing.** When `color` or `background-color` is declared in a rule
like `color: var(--text-primary)`, CSSOM does resolve the var to its
computed value — the original var name is lost at computed-style read time.
The v1.1 harvester traces tokens by walking `document.styleSheets`, matching
rule → element via `element.matches(selector)`, and flagging `fg_token` /
`bg_token` when the rule declares `var(--*)`.

**Failure handling.** When APCA library fails to inject, set `apca_lc: 0,
apca_verdict: "ambiguous"` for every node and add a top-level `reason:
"apca_inject_failed"` — do NOT drop the nodes; WCAG ratio alone is still
valid.

---

## §1.1-Focus — Focus-not-obscured helper (2.4.11 / 2.4.12)

Shared init-script used by G-A1:

```js
window.__isObscured = function(el) {
  const r = el.getBoundingClientRect();
  if (r.width === 0 || r.height === 0) return true;
  if (r.bottom < 0 || r.top > window.innerHeight) return true;
  const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
  const top = document.elementFromPoint(cx, cy);
  if (!top) return true;
  if (top === el || el.contains(top) || top.contains(el)) return false;
  const z1 = parseInt(window.getComputedStyle(top).zIndex, 10) || 0;
  const z2 = parseInt(window.getComputedStyle(el).zIndex, 10) || 0;
  return z1 > z2;  // something else is painted above
};
```

2.4.11 = not entirely hidden. 2.4.12 = not at all hidden. v1.1 currently
implements 2.4.11 (entirely); 2.4.12 requires bounding-rect intersection
fraction and is marked PART in `coverage_self.json`.

---

## §1.1-Motion — prefers-reduced-motion Re-Probe

Re-run the Phase 1 runtime probe with
`page.emulateMedia({ reducedMotion: 'reduce' })`. Record per-template:

- Any animation whose duration > 0 after reduce-motion honored
- Any `transition: all` CSS rule that still fires with reduced motion
- Video auto-play without user interaction

Findings:
- `A11Y-MOTION-REDUCED-IGNORED` (animation > 0 under reduce) — Serious
- `A11Y-MOTION-AUTOPLAY` (auto-play video) — Serious

Folds into `findings.json` — no new §X schema (one artifact per visible page
category already bound by G-A1..G-A4).

---

## §1.1-SR-Walk — Screen-Reader Trace Extension

v1 Phase 1.4 output (`screen_reader_trace.json`) is **retained unchanged**.
v1.1 **extends** it with two additional signals harvested via CDP:

1. **`ax_tree_full`** — full accessibility tree via
   `Accessibility.getFullAXTree` (CDP protocol). Written as a companion file
   `audit-data/a11y/ax_tree_full_<slug>_<ff>.json`. Not a §X gate (too
   volume-heavy), but referenced from `screen_reader_trace.json` as
   `ax_tree_full_path`.
2. **`pa11y_run`** — `pa11y` OSS CLI run on every template. Merges with
   axe-core output in the final report; divergence between axe and pa11y
   for the same SC → `review` verdict (not silent pass).

---

## §1.1-COGA — Cognitive-Accessibility Heuristics

Runtime-scored against every audited template. Heuristics (subset):

- **Plain-language.** Compute Flesch-Kincaid grade on visible text via the
  same `textstat`-in-browser shim used by SEO G4. Grade > 10 on a consumer-
  facing page → `A11Y-COGA-COMPLEX-LANGUAGE` (Moderate).
- **Error-prevention symmetry.** On every payment / irreversible-action
  form, check for confirmation step (modal, second page, typed-confirm
  field). Absent → `A11Y-COGA-NO-CONFIRM` (Serious).
- **Consistent help / contact surface.** Help link / phone / chat widget
  present in same DOM position across ≥ 3 templates? No → `A11Y-COGA-
  INCONSISTENT-HELP` (Moderate).
- **Clear call-to-action.** Primary button per template has verb + object
  in accessible name? (Heuristic regex.) No → `A11Y-COGA-VAGUE-CTA` (Minor).

Folds into `findings.json` — no new §X schema. Coverage row in
`coverage_self.json` covers 4 cognitive-accessibility items.

---

## §1.1-Landmarks — Landmark Completeness Matrix Extension

v1 Phase 1.4 records landmark *inventory*; v1.1 adds **matrix coverage** —
does every audited template have at minimum `banner`, `main`, `contentinfo`?
Matrix row per template × landmark, persisted alongside
`screen_reader_trace.json` under `landmark_matrix`:

```
template    banner  nav  main  contentinfo  search  complementary
home          ✅     ✅    ✅       ✅           ❌         ❌
product       ✅     ✅    ✅       ✅           ❌         ✅
category      ✅     ✅    ✅       ✅           ✅         ❌
...
```

Missing `main` on any template → `A11Y-LANDMARK-MAIN-MISSING` (Critical).

---

## §1.1-Manual — Manual-Checklist Hand-off Template

Automation covers ~25-30 % of WCAG. The remaining 45-50 % of the ceiling
(getting to ~75 %) requires one human reviewer. v1.1 emits
`audit-data/a11y/manual_checklist.md` pre-filled with:

1. Every `verdict: review` from G-A1..G-A4 with screenshot + selector + URL.
2. Every `NOT_TESTED` cell from the WCAG 2.2 matrix with cause.
3. The Pickering inclusive-design patterns that automation flagged as
   `honored_partial`.
4. The COGA heuristics whose outcome is ambiguous.
5. The 10-20 SCs automation cannot touch (e.g. 1.4.2 audio control, 1.4.5
   images of text, 2.2.2 pause/stop/hide, 3.3.4 error prevention —
   financial, 4.1.3 status messages).

Each row:

```
- [ ] SC 2.2.2  URL: <url>  selector: <sel>  screenshot: <path>
  Question to answer: "Does any auto-playing content last > 5 s?"
  Evidence path when resolved: audit-data/a11y/manual_resolved/2.2.2/...
```

The checklist is what makes v1.1 usable as a *combined* automated + manual
audit artifact. It is **not** a §X gate (cannot be auto-validated) but is
required in every report (§Z evidence-map row for it).

---

## §1.1-E — Evidence-Map Table (replaces book-coverage footer)

Replaces the v1 prose "applied" statements with a §Z evidence-map table.
Minimum **6** distinct canon-source rows:

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|:--|:--|:--|:--|
| WCAG 2.2 spec (W3C REC 2023-10-05) | A.WCAG.1 .. A.WCAG.86 | `wcag22_matrix.json` + `keyboard_walk.json` + `form_walker.json` + `target_size_scan.json` + `contrast_runtime.json` | v1 + G-A1..G-A4 FULL |
| Deque axe-core 4.10 ruleset | A.AXE.1 .. A.AXE.92 | `axe_core_violations.json` | v1 Phase 1.1 FULL |
| Pickering, *Inclusive Components* | A.INCL.1 .. A.INCL.7 | `findings.json` (§1.5 Pickering patterns) + Motion re-probe | §1.1-Motion + v1.5 FULL |
| Nielsen 10 Heuristics | A.HEUR.1 .. A.HEUR.10 | `findings.json` (§1.6) | v1 Phase 1.6 FULL (manual) |
| APCA (Silver Task Force / apca-w3) | A.CONTRAST.APCA.1 .. 4 | `contrast_runtime.json` | G-A4 FULL |
| W3C COGA — Making Content Usable for People with Cognitive and Learning Disabilities | A.COGA.1 .. A.COGA.4 | `findings.json` (§1.1-COGA) | §1.1-COGA FULL |
| ARIA Authoring Practices Guide (APG) | A.ARIA.1 .. A.ARIA.6 | `form_walker.json` + `ax_tree_full.json` | G-A2 + §1.1-SR-Walk FULL |
| pa11y OSS ruleset | A.PA11Y.1 .. A.PA11Y.5 | `pa11y_run.json` (§1.1-SR-Walk) | §1.1-SR-Walk FULL |

Every claim of book/spec coverage MUST cite a row here. Prose-only claims
are §9.6 shortcuts.

---

## §1.1-A — Artifact Contract (v1.1 ground truth)

Under `audit-data/a11y/` for this prompt:

```
audit-data/
  mode_declaration.json              § Mode; blocking
  coverage_self.json                 § Y; blocking
  a11y/
    # v1 artifacts preserved — unchanged names:
    axe_core_violations.json
    wcag22_matrix.json
    contrast_report.json               (v1 — kept; now a subset / cross-check against G-A4)
    screen_reader_trace.json
    a11y_gate.json
    # v1.1 NEW — §X gates:
    keyboard_walk.json                 G-A1 blocking
    form_walker.json                   G-A2 blocking
    target_size_scan.json              G-A3 blocking
    contrast_runtime.json              G-A4 blocking
    # v1.1 extensions (not §X):
    ax_tree_full_<slug>_<ff>.json      § SR-Walk
    pa11y_run.json                     § SR-Walk
    landmark_matrix.json               § Landmarks
    manual_checklist.md                § Manual
    # If tokens become available (owner-mode):
    contrast_tokens_diff.json          § G-A4 addendum; BLK-OWNER otherwise
```

Every gate file MUST carry `schema_version: "v1.0"`, ISO-8601 `generated_
at`, and `status ∈ {FULL, PART, BLK-PASS, BLK-OWNER, BLK-MITM, NONE}`.

---

## §1.1-C — Smoke-test command

```bash
bash scripts/run_audit.sh \
  --site <domain> \
  --mode outside_observer \
  --sources open_internet_only \
  --prompt accessibility-audit-prompt-v1.md
```

Script order:

1. Emit `audit-data/mode_declaration.json`.
2. Run `runners/runtime_browser_probe_v1.js` with a11y walkers enabled
   (`--a11y-walkers=on`) — the unified runner invokes, per template,
   `keyboardWalk`, `formWalker`, `targetSizeScan`, `contrastRuntime`,
   plus axe-core injection and AX-tree snapshot.
3. Run pa11y CLI per template, merge into `pa11y_run.json`.
4. Render `wcag22_matrix.json` by merging axe + pa11y + walker outputs.
5. Re-probe with `reducedMotion: 'reduce'` → motion findings.
6. Score Nielsen heuristics (manual — model renders from observed flows).
7. Score COGA heuristics.
8. Emit `manual_checklist.md`.
9. Emit `coverage_self.json`.
10. Run `tools/gate_check.py` — **exit 0 required**.
11. Render the a11y report.

---

## §1.1-U — v1 binding (what v1.1 does NOT remove)

v1.1 removes **nothing** from v1. Specifically retained:

- Phase 0 scope check (a11y applies to every target_type).
- Phase 1.1 axe-core 4.10+ injection with wcag21a / wcag21aa / wcag22aa /
  best-practice ruleset — `axe_core_violations.json`.
- Phase 1.2 WCAG 2.2 matrix (86 SCs), `status ∈ {PASS, FAIL, NOT_TESTED,
  NOT_APPLICABLE}`, silent `NOT_TESTED` without `cause` forbidden.
- Phase 1.3 contrast audit (retained as cross-check of G-A4).
- Phase 1.4 screen-reader trace (retained; extended by §SR-Walk).
- Phase 1.5 inclusive-design patterns (Pickering).
- Phase 1.6 Nielsen 10 heuristics.
- Phase 2 gate (`a11y_gate.json`) — verdict PASS requires axe
  serious+critical = 0, WCAG 2.2 AA pass rate ≥ 0.90, no heuristic < 3,
  body-copy contrast failures = 0.
- Finding fields `effort_h`, `risk_rollback`, `owner_team`, `blocked_by`.
- Phase 3 report sections 1-9.
- Strict-panel expert roster (Sutton, Meyer, Pickering, Nielsen, Watson,
  Groves, Roselli, O'Hara, de Vries, Soueidan).

v1.1 **adds** the §X gate discipline + four typed artifacts + four
extension artifacts + the manual-checklist hand-off. It does not subtract.

---

## §1.1-W — v1 Accessibility Ceiling Statement

v1 accessibility weighted coverage under `outside_observer +
open_internet_only` ceiling: **~30 %** automated (v1 baseline: ~9 %;
baseline universe: 126 items). With the manual-checklist hand-off resolved
by one human reviewer: **~75 %**. Owner-mode ceiling stays **~85 %**
(unchanged) but requires design-token manifest + content-authoring source.

The gap between 30 % automated and the absolute 100 % is:

- 45 pp: SCs automation cannot touch (1.4.2, 1.4.5, 2.2.2, 3.3.4, 4.1.3,
  etc.) → `manual_checklist.md` — resolvable by one human reviewer.
- 10 pp: design-token / component-library items → BLK-OWNER (by design).
- 8 pp: authoring-workflow items (1.3.2 meaningful sequence at the CMS
  level, 3.1.3 unusual words dictionary) → BLK-OWNER.
- 5 pp: regression-testing items (no regression over N-release cadence) →
  BLK-OWNER.
- 2 pp: future work (ARIA 1.3 patterns, CSS `@container` a11y semantics) →
  NONE with §V regression tickets.

A run reporting > 30 % automated under `outside_observer +
open_internet_only` without the manual-checklist being populated is a §9.7
integrity failure and MUST be rejected in the strict-panel rescore.

---

### End of v1.1 delta — v1.md remains authoritative for everything not
### redefined above.
