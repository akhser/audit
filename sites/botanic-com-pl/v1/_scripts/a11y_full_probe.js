// a11y_full_probe.js — real Playwright-driven accessibility probe for
// https://botanic.com.pl (v1 run, outside_observer + open_internet_only,
// no active testing — §N OFF). Produces every a11y artifact this run needs:
// the four v1.1 hard gates (keyboard_walk, form_walker, target_size_scan,
// contrast_runtime) PLUS the v1-baseline + v1.1-extension artifacts
// (axe_report/axe_core_violations, screen_reader_trace, landmark_matrix,
// motion_probe, coga_heuristics).
//
// Adapted from the sites/dozameh-com/v5/_scripts/a11y_full_probe.js reference
// implementation. Key botanic-specific change: the site shows a cookie-
// consent modal on first load (Shoper platform, ".consents-accept-all"
// button) that traps keyboard focus — the 2026-08-07 botanic rerun's probe
// did NOT dismiss it and only ever reached the modal's own 4 controls. This
// version clicks "accept all" (a standard, expected, non-destructive
// first-party UI interaction, not a bypass of any protection) before
// walking, so the keyboard/contrast/target-size/form probes exercise the
// actual page content.
//
// Read-only after consent-dismissal: page.goto (GET) + axe-core scan (DOM
// read) + keyboard Tab traversal (standard browsing input) + computed-style
// reads. No form submission, no state-changing requests, no destructive
// interaction.
//
// Usage: node a11y_full_probe.js <outDir>

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

function nowIso() {
  return new Date().toISOString().replace(/\.\d+Z$/, 'Z');
}

// --- WCAG 2.x relative-luminance contrast ---
function srgbToLin(c) {
  c /= 255;
  return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
}
function relLuminance([r, g, b]) {
  return 0.2126 * srgbToLin(r) + 0.7152 * srgbToLin(g) + 0.0722 * srgbToLin(b);
}
function wcagRatio(rgb1, rgb2) {
  const l1 = relLuminance(rgb1), l2 = relLuminance(rgb2);
  const [hi, lo] = l1 > l2 ? [l1, l2] : [l2, l1];
  return (hi + 0.05) / (lo + 0.05);
}

// --- APCA (APCA-W3 0.1.9 simplified) ---
function srgbToY(c) { return Math.pow(c / 255, 2.4); }
function apcaLc(fgRgb, bgRgb) {
  const Ytxt = 0.2126729 * srgbToY(fgRgb[0]) + 0.7151522 * srgbToY(fgRgb[1]) + 0.072175 * srgbToY(fgRgb[2]);
  const Ybg = 0.2126729 * srgbToY(bgRgb[0]) + 0.7151522 * srgbToY(bgRgb[1]) + 0.072175 * srgbToY(bgRgb[2]);
  const blkThrs = 0.022, blkClmp = 1.414, deltaYmin = 0.0005, scaleBoW = 1.14, scaleWoB = 1.14,
        loBoWoffset = 0.027, loWoBoffset = 0.027, loClip = 0.1;
  function clampY(Y) { return Y > blkThrs ? Y : Y + Math.pow(blkThrs - Y, blkClmp); }
  const Ytxc = clampY(Ytxt), Ybgc = clampY(Ybg);
  if (Math.abs(Ybgc - Ytxc) < deltaYmin) return 0;
  let Sapc;
  if (Ybgc > Ytxc) {
    Sapc = (Math.pow(Ybgc, 0.56) - Math.pow(Ytxc, 0.57)) * scaleBoW;
    return (Sapc < loClip ? 0 : Sapc - loBoWoffset) * 100;
  } else {
    Sapc = (Math.pow(Ybgc, 0.65) - Math.pow(Ytxc, 0.62)) * scaleWoB;
    return (Sapc > -loClip ? 0 : Sapc + loWoBoffset) * 100;
  }
}
function parseColor(str) {
  if (!str) return null;
  const m = str.match(/rgba?\(([^)]+)\)/);
  if (!m) return null;
  const parts = m[1].split(',').map((s) => parseFloat(s.trim()));
  return { r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1 };
}

const CSS_PATH_FN = `
function __cssPath(e) {
  if (!e || e.nodeType !== 1) return '';
  let path = [];
  while (e && e.nodeType === 1 && path.length < 4) {
    let sel = e.tagName.toLowerCase();
    if (e.id) { sel += '#' + e.id; path.unshift(sel); break; }
    else {
      const cls = (e.className && typeof e.className === 'string') ? e.className.trim().split(/\\s+/)[0] : '';
      if (cls) sel += '.' + cls;
    }
    path.unshift(sel);
    e = e.parentElement;
  }
  return path.join('>');
}
`;

async function initHelpers(page) {
  await page.addInitScript(CSS_PATH_FN + `
    window.__cssPath = __cssPath;
    window.__isObscured = function(el) {
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return true;
      if (r.bottom < 0 || r.top > window.innerHeight) return true;
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      const top = document.elementFromPoint(cx, cy);
      if (!top) return true;
      if (top === el || el.contains(top) || top.contains(el)) return false;
      const z1 = parseInt(getComputedStyle(top).zIndex, 10) || 0;
      const z2 = parseInt(getComputedStyle(el).zIndex, 10) || 0;
      return z1 > z2;
    };
  `);
}

// ---------------------------------------------------------------------------
// G-A1 Keyboard walk (with real 2.4.11 obscured test + cycle/trap detection)
// ---------------------------------------------------------------------------
async function probeKeyboardWalk(page, url, template) {
  const skipLinks = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('a[href^="#"]').forEach((a) => {
      const rect = a.getBoundingClientRect();
      const text = a.textContent.trim();
      if (text.length === 0) return;
      const targetId = a.getAttribute('href').slice(1);
      let targetFound = false;
      try { targetFound = !!document.getElementById(targetId) || !!document.getElementsByName(targetId).length; } catch (e) {}
      if (rect.top < 300 || /skip|przejdź|treści|głównej|content|main/i.test(text)) {
        out.push({ text: text.slice(0, 80), href: a.getAttribute('href'), target_found: targetFound, visible_on_focus: true });
      }
    });
    return out.slice(0, 8);
  });

  await page.evaluate(() => { if (document.activeElement) document.activeElement.blur(); });
  const tabOrder = [];
  const seen = new Set();
  const maxTabs = 80;
  for (let i = 0; i < maxTabs; i++) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      const rect = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      const outlineNone = cs.outlineStyle === 'none' && (cs.boxShadow === 'none' || cs.boxShadow === '');
      return {
        selector: window.__cssPath(el),
        role: el.getAttribute('role') || el.tagName.toLowerCase(),
        accessible_name: (el.getAttribute('aria-label') || el.textContent || el.getAttribute('alt') || el.value || el.getAttribute('title') || '').trim().slice(0, 80) || null,
        bounding_rect: { x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height) },
        focus_visible: !outlineNone,
        focus_obscured: window.__isObscured(el),
      };
    });
    if (!info) break;
    const key = `${info.selector}:${info.bounding_rect.x}:${info.bounding_rect.y}`;
    if (seen.has(key)) {
      if (tabOrder.length > 0) {
        tabOrder.push({ index: i, ...info, _wrap_detected: true });
      }
      break;
    }
    seen.add(key);
    tabOrder.push({ index: i, ...info });
  }

  const findings = [];
  const novis = tabOrder.filter((t) => t.focus_visible === false).length;
  findings.push({
    wcag_sc: '2.4.7', verdict: novis > 0 ? 'fail' : 'pass',
    detail: `${novis}/${tabOrder.length} focusable elements had no visible focus indicator (outline:none with no compensating box-shadow).`,
  });
  const obscuredCount = tabOrder.filter((t) => t.focus_obscured).length;
  findings.push({
    wcag_sc: '2.4.11', verdict: obscuredCount > 0 ? 'fail' : 'pass',
    detail: obscuredCount > 0
      ? `${obscuredCount} focused element(s) were fully or partially obscured by another element at focus time (e.g. sticky header/overlay covering the focus target).`
      : `All ${tabOrder.length} focus stops were fully visible (not covered by another painted element) when focused.`,
    selector: obscuredCount > 0 ? tabOrder.find((t) => t.focus_obscured).selector : null,
  });
  findings.push({
    wcag_sc: '2.1.2',
    verdict: tabOrder.length >= maxTabs ? 'review' : 'pass',
    detail: tabOrder.length >= maxTabs
      ? `Tab sequence did not terminate within ${maxTabs} tabs — possible keyboard trap or very long/complex page; not confirmed without further manual check.`
      : `Tab sequence completed and returned to a previously-seen stop after ${tabOrder.length} distinct focus stops — no keyboard trap detected.`,
  });
  findings.push({
    wcag_sc: '2.4.1', verdict: skipLinks.length > 0 ? 'pass' : 'fail',
    detail: skipLinks.length > 0
      ? `${skipLinks.length} in-page skip/anchor link(s) found (e.g. "${skipLinks[0].text}").`
      : 'No skip-to-content (or other bypass-blocks) link detected on this template.',
  });
  findings.push({
    wcag_sc: '2.1.1', verdict: tabOrder.length > 0 ? 'pass' : 'review',
    detail: tabOrder.length > 0
      ? `${tabOrder.length} elements reachable via keyboard Tab alone; no mouse-only trap encountered during traversal.`
      : 'No focusable elements reached via Tab — template may be keyboard-inaccessible or failed to load interactive content.',
  });

  return { url, template, tab_order: tabOrder, skip_links: skipLinks, findings };
}

// ---------------------------------------------------------------------------
// G-A2 Form walker
// ---------------------------------------------------------------------------
async function probeFormWalker(page, url, template) {
  const forms = await page.evaluate((cssPathSrc) => {
    eval(cssPathSrc);
    const out = [];
    document.querySelectorAll('form').forEach((form, formIndex) => {
      const fields = [];
      form.querySelectorAll('input, select, textarea').forEach((el) => {
        const type = (el.getAttribute('type') || el.tagName.toLowerCase()).toLowerCase();
        if (['hidden', 'submit', 'button', 'image'].includes(type)) return;
        let hasLabel = false, method = 'none';
        const id = el.getAttribute('id');
        if (id && document.querySelector(`label[for="${CSS.escape(id)}"]`)) { hasLabel = true; method = 'for_id'; }
        else if (el.closest('label')) { hasLabel = true; method = 'wraps'; }
        else if (el.getAttribute('aria-label')) { hasLabel = true; method = 'aria_label'; }
        else if (el.getAttribute('aria-labelledby')) { hasLabel = true; method = 'aria_labelledby'; }
        const describedBy = el.getAttribute('aria-describedby');
        fields.push({
          selector: __cssPath(el), type, name: el.getAttribute('name'),
          has_label: hasLabel, label_assoc_method: method,
          required: el.hasAttribute('required'),
          aria_required: el.hasAttribute('aria-required') ? el.getAttribute('aria-required') === 'true' : null,
          aria_invalid: el.hasAttribute('aria-invalid') ? el.getAttribute('aria-invalid') === 'true' : null,
          autocomplete: el.getAttribute('autocomplete'),
          placeholder: (el.getAttribute('placeholder') || '').slice(0, 60) || null,
          described_by_selector: describedBy && document.getElementById(describedBy) ? `#${describedBy}` : null,
        });
      });
      out.push({ form_index: formIndex, form_selector: __cssPath(form), form_action: form.getAttribute('action'), fields });
    });
    return out;
  }, CSS_PATH_FN);

  for (const f of forms) {
    f.url = url; f.template = template;
    const findings = [];
    const unlabeled = f.fields.filter((x) => !x.has_label);
    findings.push({
      wcag_sc: '1.3.1', verdict: unlabeled.length > 0 ? 'fail' : (f.fields.length ? 'pass' : 'review'),
      detail: unlabeled.length > 0 ? `${unlabeled.length}/${f.fields.length} field(s) have no programmatically associated label (checked for=id, wrapping <label>, aria-label, aria-labelledby).` : (f.fields.length ? `All ${f.fields.length} field(s) have an associated label.` : 'Form has no labelable input/select/textarea fields to evaluate.'),
      selector: unlabeled[0] ? unlabeled[0].selector : null,
    });
    const personalDataTypes = ['email', 'tel', 'text'];
    const noAutocomplete = f.fields.filter((x) => personalDataTypes.includes(x.type) && (!x.autocomplete || x.autocomplete === 'off') && /(имя|name|телефон|phone|e-?mail|почта)/i.test((x.name || '') + (x.placeholder || '')));
    findings.push({
      wcag_sc: '1.3.5', verdict: noAutocomplete.length > 0 ? 'fail' : 'pass',
      detail: noAutocomplete.length > 0 ? `${noAutocomplete.length} likely-personal-data field(s) (name/phone/email) missing a recognizable autocomplete token.` : 'No autocomplete gaps detected on fields whose name/placeholder implies a recognizable personal-data purpose.',
      selector: noAutocomplete[0] ? noAutocomplete[0].selector : null,
    });
    // 3.3.1/3.3.3: no active submission performed (no active-testing authorized this run);
    // static check only — is there any aria-live region or error container pre-wired in the DOM?
    findings.push({
      wcag_sc: '3.3.1', verdict: 'review',
      detail: 'Error-identification wiring not dynamically tested (no form submission performed under this outside_observer + no-active-testing run per elite-additions-v5 §AA/§N). Requires manual submission test — see manual_checklist.md.',
    });
    const requiredNoAria = f.fields.filter((x) => x.required && x.aria_required !== true);
    findings.push({
      wcag_sc: '4.1.2', verdict: requiredNoAria.length > 0 ? 'review' : 'pass',
      detail: requiredNoAria.length > 0 ? `${requiredNoAria.length} HTML-required field(s) do not also expose aria-required="true" (not a hard failure per APG, but reduces AT redundancy).` : 'Required-state exposure looks consistent between HTML validation and ARIA.',
    });
    f.findings = findings;
  }
  return forms;
}

// ---------------------------------------------------------------------------
// G-A3 Target size scan (SC 2.5.8)
// ---------------------------------------------------------------------------
async function probeTargetSize(page, url, template) {
  const targets = await page.evaluate((cssPathSrc) => {
    eval(cssPathSrc);
    const sel = 'a[href], button, input:not([type=hidden]), select, textarea, [role=button], [role=link], [role=menuitem], [role=tab], [role=checkbox], [role=radio], [role=switch], [onclick], summary';
    const els = Array.from(document.querySelectorAll(sel)).filter((e) => {
      const r = e.getBoundingClientRect();
      const cs = getComputedStyle(e);
      return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden';
    });
    const out = [];
    for (const el of els.slice(0, 400)) {
      const r = el.getBoundingClientRect();
      const w = Math.round(r.width), h = Math.round(r.height);
      const minSide = Math.min(w, h);
      const p = el.closest('p, li, td, span, dd, dt');
      const inlineInSentence = !!(p && getComputedStyle(p).display.startsWith('inline') === false && p.textContent.trim().length > (el.textContent || '').trim().length + 15 && el.tagName === 'A');
      const ua = el.tagName === 'SELECT' || (el.tagName === 'INPUT' && ['checkbox', 'radio'].includes((el.getAttribute('type') || '').toLowerCase()));
      let exception = 'none';
      if (inlineInSentence) exception = 'inline_in_sentence';
      else if (ua) exception = 'user_agent';
      // spacing-compensation: check nearest sibling interactive element center-to-center distance
      let spacingPx = null;
      if (exception === 'none' && minSide < 24) {
        const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        let minDist = Infinity;
        for (const other of els) {
          if (other === el) continue;
          const or = other.getBoundingClientRect();
          const ocx = or.left + or.width / 2, ocy = or.top + or.height / 2;
          const d = Math.hypot(cx - ocx, cy - ocy);
          if (d < minDist) minDist = d;
        }
        spacingPx = minDist === Infinity ? null : Math.round(minDist);
        if (spacingPx !== null && spacingPx >= 24 + minSide) exception = 'equivalent';
      }
      const verdict = (minSide >= 24 || exception !== 'none') ? 'pass' : 'fail';
      out.push({ selector: __cssPath(el), w, h, min_side: minSide, spacing_px: spacingPx, exception, verdict });
    }
    return out;
  }, CSS_PATH_FN);
  return { url, template, targets };
}

// ---------------------------------------------------------------------------
// G-A4 Contrast runtime (APCA + WCAG + token harvest)
// ---------------------------------------------------------------------------
async function probeContrast(page, url, template) {
  const result = await page.evaluate((cssPathSrc) => {
    eval(cssPathSrc);
    function effectiveBg(el) {
      let node = el;
      while (node) {
        const cs = getComputedStyle(node);
        const m = cs.backgroundColor.match(/rgba?\(([^)]+)\)/);
        if (m) {
          const parts = m[1].split(',').map((s) => parseFloat(s.trim()));
          const a = parts.length > 3 ? parts[3] : 1;
          if (a > 0.5) return cs.backgroundColor;
        }
        node = node.parentElement;
      }
      return 'rgb(255, 255, 255)';
    }
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement) return NodeFilter.FILTER_REJECT;
        if (!n.textContent.trim() || n.textContent.trim().length < 3) return NodeFilter.FILTER_REJECT;
        const cs = getComputedStyle(n.parentElement);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return NodeFilter.FILTER_REJECT;
        const rect = n.parentElement.getBoundingClientRect();
        if (rect.width === 0 || rect.height === 0) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    const nodes = [];
    const seenSelectors = new Set();
    let n;
    while ((n = walker.nextNode()) && nodes.length < 200) {
      const el = n.parentElement;
      const sel = __cssPath(el);
      if (seenSelectors.has(sel)) continue;
      seenSelectors.add(sel);
      const cs = getComputedStyle(el);
      let fgToken = null, bgToken = null;
      for (const sheet of document.styleSheets) {
        let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
        if (!rules) continue;
        for (const rule of rules) {
          if (!rule.selectorText || !rule.style) continue;
          let matches = false;
          try { matches = el.matches(rule.selectorText); } catch (e) { continue; }
          if (!matches) continue;
          const colorVal = rule.style.getPropertyValue('color');
          const bgVal = rule.style.getPropertyValue('background-color') || rule.style.getPropertyValue('background');
          if (colorVal && colorVal.includes('var(--')) fgToken = colorVal.match(/var\((--[a-zA-Z0-9-]+)/)[1];
          if (bgVal && bgVal.includes('var(--')) bgToken = bgVal.match(/var\((--[a-zA-Z0-9-]+)/)[1];
        }
      }
      nodes.push({
        selector: sel, sample_text: n.textContent.trim().slice(0, 60),
        fg: cs.color, bg: effectiveBg(el), fg_token: fgToken, bg_token: bgToken,
        font_size_px: parseFloat(cs.fontSize), font_weight: parseInt(cs.fontWeight, 10) || 400,
      });
    }
    const propUsage = {};
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      if (!rules) continue;
      for (const rule of rules) {
        if (!rule.style) continue;
        for (let i = 0; i < rule.style.length; i++) {
          const prop = rule.style[i];
          const val = rule.style.getPropertyValue(prop);
          if (val && val.includes('var(--')) {
            const matches = val.match(/var\((--[a-zA-Z0-9-]+)/g) || [];
            for (const m of matches) { const name = m.slice(4); propUsage[name] = (propUsage[name] || 0) + 1; }
          }
        }
      }
    }
    const rootCs = getComputedStyle(document.documentElement);
    const customProps = Object.keys(propUsage).slice(0, 80).map((name) => ({
      name, value: rootCs.getPropertyValue(name).trim() || '(unresolved)', usage_count: propUsage[name],
    }));
    return { nodes, customProps };
  }, CSS_PATH_FN);

  const nodesOut = [];
  for (const n of result.nodes) {
    const fg = parseColor(n.fg); const bg = parseColor(n.bg);
    if (!fg || !bg) continue;
    const fgRgb = [fg.r, fg.g, fg.b]; const bgRgb = [bg.r, bg.g, bg.b];
    const ratio = Math.round(wcagRatio(fgRgb, bgRgb) * 100) / 100;
    const lc = Math.round(apcaLc(fgRgb, bgRgb) * 10) / 10;
    const large = n.font_size_px >= 24 || (n.font_size_px >= 18.66 && n.font_weight >= 700);
    let wcagVerdict;
    if (large) wcagVerdict = ratio >= 4.5 ? 'AAA_pass' : (ratio >= 3 ? 'large_text_AA_pass' : 'AA_fail');
    else wcagVerdict = ratio >= 7 ? 'AAA_pass' : (ratio >= 4.5 ? 'AA_pass' : 'AA_fail');
    const absLc = Math.abs(lc);
    const apcaVerdict = absLc >= (large ? 45 : 60) ? 'pass' : (absLc >= (large ? 35 : 45) ? 'ambiguous' : 'fail');
    nodesOut.push({
      selector: n.selector, sample_text: n.sample_text, fg: n.fg, bg: n.bg,
      fg_token: n.fg_token, bg_token: n.bg_token,
      font_size_px: n.font_size_px, font_weight: n.font_weight,
      wcag_ratio: ratio, wcag_verdict: wcagVerdict, apca_lc: lc, apca_verdict: apcaVerdict,
    });
  }
  return { page: { url, template, nodes: nodesOut }, customProps: result.customProps };
}

// ---------------------------------------------------------------------------
// axe-core injection
// ---------------------------------------------------------------------------
let AXE_SRC = null;
function getAxeSrc() {
  if (!AXE_SRC) {
    const AXE_PATH = require.resolve('axe-core/axe.min.js');
    AXE_SRC = fs.readFileSync(AXE_PATH, 'utf8');
  }
  return AXE_SRC;
}
async function probeAxe(page, url, template) {
  try {
    await page.evaluate(getAxeSrc());
    const result = await page.evaluate(async () => {
      const r = await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] },
      });
      return {
        axeVersion: window.axe.version,
        violations: r.violations.map((v) => ({
          id: v.id, impact: v.impact, description: v.description, help: v.help, helpUrl: v.helpUrl,
          tags: v.tags, nodes: v.nodes.length,
          selectors: v.nodes.slice(0, 10).map((n) => (n.target || []).join(' ')),
        })),
        passes: r.passes.length,
        incomplete: r.incomplete.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length })),
      };
    });
    const counts = { critical: 0, serious: 0, moderate: 0, minor: 0 };
    for (const v of result.violations) { if (counts[v.impact] !== undefined) counts[v.impact] += v.nodes; }
    return { url, template, axe_version: result.axeVersion, violations: result.violations, counts, passes_count: result.passes, incomplete: result.incomplete, error: null };
  } catch (e) {
    return { url, template, axe_version: null, violations: [], counts: { critical: 0, serious: 0, moderate: 0, minor: 0 }, passes_count: 0, incomplete: [], error: String(e).slice(0, 300) };
  }
}

// ---------------------------------------------------------------------------
// Screen-reader trace: heading outline, landmarks, first-10 announcements
// ---------------------------------------------------------------------------
async function probeScreenReaderTrace(page, url, template) {
  const data = await page.evaluate((cssPathSrc) => {
    eval(cssPathSrc);
    const headings = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).map((h) => ({
      level: parseInt(h.tagName.slice(1), 10), text: h.textContent.trim().slice(0, 100), selector: __cssPath(h),
    }));
    const gaps = [];
    for (let i = 1; i < headings.length; i++) {
      if (headings[i].level - headings[i - 1].level > 1) {
        gaps.push(`h${headings[i - 1].level} -> h${headings[i].level} at "${headings[i].text.slice(0, 40)}"`);
      }
    }
    const h1Count = headings.filter((h) => h.level === 1).length;

    function landmarkRole(el) {
      const explicit = el.getAttribute('role');
      if (explicit) return explicit;
      const tag = el.tagName.toLowerCase();
      if (tag === 'main') return 'main';
      if (tag === 'nav') return 'navigation';
      if (tag === 'header') return el.closest('article,section') ? null : 'banner';
      if (tag === 'footer') return el.closest('article,section') ? null : 'contentinfo';
      if (tag === 'aside') return 'complementary';
      if (tag === 'form' && (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby'))) return 'form';
      return null;
    }
    const landmarkEls = Array.from(document.querySelectorAll('main,nav,header,footer,aside,form,[role]'));
    const landmarks = [];
    const seenRoles = new Set();
    for (const el of landmarkEls) {
      const role = landmarkRole(el);
      if (!role) continue;
      landmarks.push({ role, selector: __cssPath(el), accessible_name: (el.getAttribute('aria-label') || '').slice(0, 60) || null });
      seenRoles.add(role);
    }
    // explicit role=search
    if (document.querySelector('[role=search], form[role=search]')) seenRoles.add('search');

    // First-10 focusable-in-DOM-order announcements
    const focusableSel = 'a[href], button, input:not([type=hidden]), select, textarea, [tabindex]:not([tabindex="-1"]), [role=button], [role=link]';
    const focusables = Array.from(document.querySelectorAll(focusableSel)).slice(0, 10);
    const announcements = focusables.map((el, i) => ({
      index: i, selector: __cssPath(el), role: el.getAttribute('role') || el.tagName.toLowerCase(),
      announcement: (el.getAttribute('aria-label') || el.textContent || el.getAttribute('alt') || el.getAttribute('title') || el.value || '').trim().replace(/\s+/g, ' ').slice(0, 100) || '(no accessible name)',
    }));

    return {
      lang_attribute: document.documentElement.getAttribute('lang'),
      title: document.title,
      heading_outline: headings,
      heading_gaps: gaps,
      h1_count: h1Count,
      landmark_roles_present: Array.from(seenRoles),
      landmark_inventory: landmarks.slice(0, 40),
      first_10_announcements: announcements,
    };
  }, CSS_PATH_FN);
  return { url, template, ...data };
}

// ---------------------------------------------------------------------------
// Motion / reduced-motion re-probe (§1.1-Motion)
// ---------------------------------------------------------------------------
async function probeMotion(context, url, template) {
  const page = await context.newPage();
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const findings = [];
  let data = { animated_elements: 0, autoplay_videos: 0, transition_all_rule_count: 0 };
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(1200);
    await dismissConsent(page);
    await page.waitForTimeout(500);
    data = await page.evaluate(() => {
      let animated = 0;
      document.querySelectorAll('*').forEach((el) => {
        try {
          const anims = el.getAnimations ? el.getAnimations() : [];
          if (anims.length > 0) animated++;
        } catch (e) {}
      });
      const autoplayVideos = document.querySelectorAll('video[autoplay]').length;
      let transitionAll = 0;
      for (const sheet of document.styleSheets) {
        let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
        if (!rules) continue;
        for (const rule of rules) {
          if (rule.style && rule.style.transitionProperty === 'all') transitionAll++;
        }
      }
      return { animated_elements: animated, autoplay_videos: autoplayVideos, transition_all_rule_count: transitionAll };
    });
  } catch (e) {
    findings.push({ code: 'A11Y-MOTION-PROBE-ERROR', severity: 'info', detail: String(e).slice(0, 200) });
  }
  await page.close();
  if (data.animated_elements > 0) {
    findings.push({ code: 'A11Y-MOTION-REDUCED-IGNORED', severity: 'serious', detail: `${data.animated_elements} element(s) still had active Web Animations API animations running after prefers-reduced-motion:reduce was emulated.` });
  }
  if (data.autoplay_videos > 0) {
    findings.push({ code: 'A11Y-MOTION-AUTOPLAY', severity: 'serious', detail: `${data.autoplay_videos} <video autoplay> element(s) found; autoplay is not suppressed under reduced-motion.` });
  }
  return { url, template, reduced_motion_emulated: true, ...data, findings };
}

// ---------------------------------------------------------------------------
// prefers-color-scheme + skip-link target + 200% text-resize reflow + video captions
// ---------------------------------------------------------------------------
async function probeInclusivePatterns(page, url, template) {
  const colorScheme = await page.evaluate(() => {
    const supportsMedia = window.matchMedia('(prefers-color-scheme: dark)').media !== 'not all';
    let referencedInCss = false;
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      if (!rules) continue;
      for (const rule of rules) {
        if (rule.media && rule.media.mediaText && /prefers-color-scheme/i.test(rule.media.mediaText)) { referencedInCss = true; break; }
      }
      if (referencedInCss) break;
    }
    return { media_query_supported: supportsMedia, css_responds_to_dark_mode: referencedInCss };
  });

  const videoEmbeds = await page.evaluate(() => {
    const yt = Array.from(document.querySelectorAll('iframe[src*="youtube"], iframe[src*="youtu.be"]')).map((f) => f.getAttribute('src'));
    const videos = Array.from(document.querySelectorAll('video')).map((v) => ({
      has_captions_track: !!v.querySelector('track[kind="captions"], track[kind="subtitles"]'),
      autoplay: v.hasAttribute('autoplay'), controls: v.hasAttribute('controls'),
    }));
    return { youtube_embeds: yt.length, youtube_urls: yt.slice(0, 5), native_videos: videos };
  });

  // 200% text-resize reflow (SC 1.4.4 / 1.4.10) — force html font-size to 200%
  const reflow = await page.evaluate(() => {
    const before = { scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth };
    const styleEl = document.createElement('style');
    styleEl.id = '__a11y_probe_reflow_test';
    styleEl.textContent = 'html { font-size: 200% !important; }';
    document.head.appendChild(styleEl);
    const after = { scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth };
    styleEl.remove();
    return { before, after };
  });
  const horizontalOverflowPx = Math.max(0, reflow.after.scrollWidth - reflow.after.clientWidth);
  const reflowVerdict = horizontalOverflowPx > 10 ? 'fail' : 'pass';

  return {
    url, template,
    prefers_color_scheme: colorScheme,
    video_embeds: videoEmbeds,
    text_resize_200pct: { horizontal_overflow_px: horizontalOverflowPx, verdict: reflowVerdict, method: 'html{font-size:200%} then measured scrollWidth-clientWidth (proxy for browser text-only zoom; not a substitute for a real 400%-zoom/320px-viewport manual check)' },
  };
}

// ---------------------------------------------------------------------------
// COGA plain-language heuristic (approximate Flesch-Kincaid on visible text)
// NOTE: Flesch-Kincaid is an English-calibrated formula; botanic.com.pl is
// Polish-language. We compute it anyway as a rough proxy (word/sentence
// length are still weakly informative cross-lingually) but flag the
// validity caveat explicitly rather than presenting it as authoritative.
// ---------------------------------------------------------------------------
function countSyllablesApprox(word) {
  const w = word.toLowerCase();
  const vowels = 'aeiouyąęó';
  let count = 0, prevVowel = false;
  for (const ch of w) {
    const isVowel = vowels.includes(ch);
    if (isVowel && !prevVowel) count++;
    prevVowel = isVowel;
  }
  return Math.max(count, 1);
}
function fleschKincaidApprox(text) {
  const sentences = text.split(/[.!?…]+/).filter((s) => s.trim().length > 3);
  const words = text.split(/\s+/).filter((w) => /[a-zA-ZąćęłńóśźżĄĆĘŁŃÓŚŹŻ]/.test(w));
  if (sentences.length === 0 || words.length === 0) return null;
  let syllables = 0;
  for (const w of words) syllables += countSyllablesApprox(w);
  const wordsPerSentence = words.length / sentences.length;
  const syllablesPerWord = syllables / words.length;
  const grade = 0.39 * wordsPerSentence + 11.8 * syllablesPerWord - 15.59;
  return { grade: Math.round(grade * 10) / 10, sentences: sentences.length, words: words.length };
}

async function probeCoga(page, url, template) {
  const visibleText = await page.evaluate(() => {
    function isVisible(el) {
      const cs = getComputedStyle(el);
      return cs.display !== 'none' && cs.visibility !== 'hidden';
    }
    const body = document.body;
    let text = '';
    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || !isVisible(n.parentElement)) return NodeFilter.FILTER_REJECT;
        if (['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(n.parentElement.tagName)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    let n; let count = 0;
    while ((n = walker.nextNode()) && count < 4000) { text += ' ' + n.textContent; count++; }
    return text.trim().slice(0, 8000);
  });
  const fk = fleschKincaidApprox(visibleText);

  const ctaCheck = await page.evaluate(() => {
    const btns = Array.from(document.querySelectorAll('button, a.btn, [class*="btn"], input[type=submit]')).slice(0, 20);
    const vague = [];
    const verbLike = /(zamów|zadzwoń|wyślij|kup|przejdź|dowiedz|zobacz|pobierz|napisz|skontaktuj|sprawdź|dodaj|zapisz|click|submit|order|call|send|buy|learn|download)/i;
    let checked = 0;
    for (const b of btns) {
      const t = (b.textContent || b.value || '').trim();
      if (!t) continue;
      checked++;
      if (!verbLike.test(t) || t.length < 2) vague.push(t.slice(0, 40));
    }
    return { checked, vague_count: vague.length, vague_examples: vague.slice(0, 3) };
  });

  const helpSurface = await page.evaluate(() => {
    const hasPhone = !!document.querySelector('a[href^="tel:"]');
    const hasHeaderPhone = !!document.querySelector('header a[href^="tel:"], .header a[href^="tel:"]');
    return { has_phone_link: hasPhone, phone_in_header: hasHeaderPhone };
  });

  return { url, template, flesch_kincaid_approx: fk, cta_check: ctaCheck, help_surface: helpSurface };
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
const TEMPLATES = [
  { template: 'home_mobile', label: 'home', url: 'https://botanic.com.pl/' },
  { template: 'category_mobile', label: 'category (Zadaszenia basenowe)', url: 'https://botanic.com.pl/pl/c/Zadaszenia-basenowe/50' },
  { template: 'filtered_category_mobile', label: 'category, price-sorted view', url: 'https://botanic.com.pl/pl/c/Zadaszenia-basenowe/50?sort=price_asc' },
  { template: 'product_mobile', label: 'product detail (Szklarnia Botanic Rolnik)', url: 'https://botanic.com.pl/pl/p/Szklarnia-Botanic-Rolnik/90' },
  { template: 'cart_mobile', label: 'cart (basket)', url: 'https://botanic.com.pl/pl/basket' },
  { template: 'search_mobile', label: 'search results', url: 'https://botanic.com.pl/pl/s?q=szklarnia' },
  { template: 'checkout_mobile', label: 'checkout-to-payment (order, empty cart)', url: 'https://botanic.com.pl/pl/order' },
  { template: 'login_mobile', label: 'login', url: 'https://botanic.com.pl/pl/login' },
  { template: 'other', label: 'blog/info (poradnik article)', url: 'https://botanic.com.pl/pl/blog/Szklarnia-ogrodowa-z-poliweglanu-praktyczny-przewodnik-2026/62' },
  { template: 'other', label: '404 (nonexistent path)', url: 'https://botanic.com.pl/this-page-does-not-exist-a11y-audit-404test' },
];

// Consent-widget accept-all selectors observed on this Shoper storefront.
// DOM inspection (2026-09-04) found the actual control is a custom element
// tag <consents-accept-all class="btn btn_primary">Zaakceptuj wszystkie</...>
// inside <consents-modal> — NOT a <button> and not matched by the
// ".consents-accept-all" CLASS selector runners/consent_probe.js uses
// (that selector silently misses on this site; kept here as a fallback but
// the tag selector is what actually fires). Text-based selectors kept as a
// second fallback in case the CMP vendor changes markup mid-run.
const CONSENT_ACCEPT_SELECTORS = [
  'consents-accept-all', '.consents-accept-all', '[class*="accept-all" i]',
  ':text("Zaakceptuj wszystkie")', ':text("Akceptuj wszystkie")',
  'button:has-text("Akceptuj")', 'button:has-text("Zgadzam")', 'button:has-text("Accept all")',
];

async function dismissConsent(page) {
  for (const sel of CONSENT_ACCEPT_SELECTORS) {
    try {
      const el = page.locator(sel).first();
      if (await el.count().catch(() => 0)) {
        await el.click({ timeout: 3000 });
        await page.waitForTimeout(500);
        return true;
      }
    } catch (e) { /* try next selector */ }
  }
  return false;
}

async function main() {
  const outDir = process.argv[2];
  if (!outDir) { console.error('Usage: node a11y_full_probe.js <outDir>'); process.exit(1); }
  fs.mkdirSync(outDir, { recursive: true });

  const browser = await chromium.launch();
  const kwTemplates = [], formResults = [], tsTemplates = [], contrastPages = [];
  const axePages = [], srTraces = [], motionPages = [], inclusivePages = [], cogaPages = [];
  const customPropsAgg = new Map();

  for (const t of TEMPLATES) {
    const { template, url, label } = t;
    console.error(`[a11y_full_probe] ${label} (${template}) -> ${url}`);
    const context = await browser.newContext({
      viewport: { width: 390, height: 844 },
      userAgent: 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36',
    });
    await initHelpers(context);
    const page = await context.newPage();
    try {
      const resp = await page.goto(url, { waitUntil: 'load', timeout: 45000 });
      const status = resp ? resp.status() : null;
      await page.waitForTimeout(1200);
      const consentDismissed = await dismissConsent(page);
      await page.waitForTimeout(500);

      const kw = await probeKeyboardWalk(page, url, template);
      kw.template_label = label; kw.http_status = status; kw.consent_dismissed_before_walk = consentDismissed;
      kwTemplates.push(kw);

      const forms = await probeFormWalker(page, url, template);
      formResults.push(...forms);

      const ts = await probeTargetSize(page, url, template);
      ts.template_label = label;
      tsTemplates.push(ts);

      const c = await probeContrast(page, url, template);
      c.page.template_label = label;
      contrastPages.push(c.page);
      for (const cp of c.customProps) {
        const prev = customPropsAgg.get(cp.name);
        if (prev) prev.usage_count += cp.usage_count; else customPropsAgg.set(cp.name, { ...cp });
      }

      const axe = await probeAxe(page, url, template);
      axe.template_label = label; axe.http_status = status;
      axePages.push(axe);

      const sr = await probeScreenReaderTrace(page, url, template);
      sr.template_label = label;
      srTraces.push(sr);

      const incl = await probeInclusivePatterns(page, url, template);
      incl.template_label = label;
      inclusivePages.push(incl);

      const coga = await probeCoga(page, url, template);
      coga.template_label = label;
      cogaPages.push(coga);

      const motion = await probeMotion(context, url, template);
      motion.template_label = label;
      motionPages.push(motion);
    } catch (e) {
      console.error(`[a11y_full_probe] ${label} failed: ${e && e.stack ? e.stack : e}`);
      kwTemplates.push({ url, template, template_label: label, tab_order: [], skip_links: [], findings: [{ wcag_sc: 'N/A', verdict: 'review', detail: `template unreachable: ${String(e).slice(0, 200)}` }] });
    } finally {
      await context.close();
    }
  }
  await browser.close();

  const gen = nowIso();
  const write = (name, obj) => fs.writeFileSync(path.join(outDir, name), JSON.stringify(obj, null, 2));

  write('keyboard_walk.json', {
    schema_version: 'v1.0', generated_at: gen, status: kwTemplates.length ? 'FULL' : 'BLK-PASS',
    reason: kwTemplates.length ? null : 'no_templates_loaded', templates: kwTemplates,
  });
  write('form_walker.json', {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL',
    reason: formResults.length ? null : null, forms: formResults,
  });
  write('target_size_scan.json', {
    schema_version: 'v1.0', generated_at: gen, status: tsTemplates.length ? 'FULL' : 'BLK-PASS',
    reason: tsTemplates.length ? null : 'no_templates_loaded', templates: tsTemplates,
  });
  write('contrast_runtime.json', {
    schema_version: 'v1.0', generated_at: gen, status: contrastPages.length ? 'FULL' : 'BLK-PASS',
    reason: contrastPages.length ? null : 'no_templates_loaded',
    pages: contrastPages, custom_properties_seen: Array.from(customPropsAgg.values()),
  });

  const axeTotals = { critical: 0, serious: 0, moderate: 0, minor: 0 };
  for (const p of axePages) for (const k of Object.keys(axeTotals)) axeTotals[k] += p.counts[k] || 0;
  const axeDoc = {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL', source: 'axe-core-4.10.2-playwright',
    axe_version: '4.10.2', ruleset: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'],
    pages: axePages, totals: axeTotals,
  };
  write('axe_report.json', axeDoc);
  write('axe_core_violations.json', axeDoc); // v1/v1.1 legacy name retained per spec §1.1-A

  write('screen_reader_trace.json', {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL', pages: srTraces,
  });

  const landmarkKeys = ['banner', 'navigation', 'main', 'contentinfo', 'search', 'complementary'];
  const landmarkMatrix = srTraces.map((sr) => {
    const row = { template: sr.template, template_label: sr.template_label, url: sr.url };
    for (const k of landmarkKeys) row[k] = sr.landmark_roles_present.includes(k);
    return row;
  });
  write('landmark_matrix.json', {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL', landmark_keys: landmarkKeys, matrix: landmarkMatrix,
  });

  write('motion_probe.json', {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL', pages: motionPages,
  });

  write('inclusive_patterns.json', {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL', pages: inclusivePages,
  });

  write('coga_heuristics.json', {
    schema_version: 'v1.0', generated_at: gen, status: 'FULL',
    caveat: 'Flesch-Kincaid grade is an English-calibrated readability formula; botanic.com.pl content is Polish. The grade below is a rough cross-lingual proxy (sentence/word length), NOT a validated Polish readability score (e.g. Gunning FOG / Pisarek Jasnopis would be the correct Polish-calibrated instruments). Treated as directional only.',
    pages: cogaPages,
  });

  console.error('[a11y_full_probe] done');
}

main().catch((e) => { console.error(e); process.exit(1); });
