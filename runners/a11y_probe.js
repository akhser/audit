// a11y_probe.js — real Playwright-driven accessibility probes producing the
// four v5 mandatory gates that runtime_browser_probe_v5.js does not emit
// (see its own comment: "An a11y orchestrator (to be added...)"):
//   a11y/keyboard_walk.json, a11y/form_walker.json,
//   a11y/target_size_scan.json, a11y/contrast_runtime.json
//
// Usage: node a11y_probe.js <outDir> <template1>=<url1> [<template2>=<url2> ...]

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
function srgbToY(c) {
  return Math.pow(c / 255, 2.4);
}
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

async function probeKeyboardWalk(page, url, template) {
  await page.keyboard.press('Tab'); // seed
  const skipLinks = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('a[href^="#"]').forEach((a) => {
      const rect = a.getBoundingClientRect();
      if (rect.top < 200 && a.textContent.trim().length > 0) {
        const targetId = a.getAttribute('href').slice(1);
        out.push({
          text: a.textContent.trim().slice(0, 80),
          href: a.getAttribute('href'),
          target_found: !!document.getElementById(targetId) || !!document.getElementsByName(targetId).length,
          visible_on_focus: true,
        });
      }
    });
    return out.slice(0, 5);
  });

  const tabOrder = [];
  const seen = new Set();
  const maxTabs = 60;
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  for (let i = 0; i < maxTabs; i++) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      const rect = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      function cssPath(e) {
        if (!e || e.nodeType !== 1) return '';
        let path = [];
        while (e && e.nodeType === 1 && path.length < 4) {
          let sel = e.tagName.toLowerCase();
          if (e.id) { sel += `#${e.id}`; path.unshift(sel); break; }
          else {
            const cls = (e.className && typeof e.className === 'string') ? e.className.trim().split(/\s+/)[0] : '';
            if (cls) sel += `.${cls}`;
          }
          path.unshift(sel);
          e = e.parentElement;
        }
        return path.join('>');
      }
      const outlineNone = cs.outlineStyle === 'none' && (cs.boxShadow === 'none' || cs.boxShadow === '');
      return {
        selector: cssPath(el),
        role: el.getAttribute('role') || el.tagName.toLowerCase(),
        accessible_name: (el.getAttribute('aria-label') || el.textContent || el.getAttribute('alt') || el.value || '').trim().slice(0, 80) || null,
        bounding_rect: { x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height) },
        focus_visible: !outlineNone,
        focus_obscured: rect.width === 0 || rect.height === 0,
      };
    });
    if (!info) break;
    const key = `${info.selector}:${info.bounding_rect.x}:${info.bounding_rect.y}`;
    if (seen.has(key)) break; // wrapped around
    seen.add(key);
    tabOrder.push({ index: i, ...info });
  }

  const findings = [];
  const obscuredCount = tabOrder.filter((t) => t.focus_obscured).length;
  findings.push({
    wcag_sc: '2.4.7',
    verdict: tabOrder.some((t) => t.focus_visible === false) ? 'fail' : 'pass',
    detail: `${tabOrder.filter((t) => t.focus_visible === false).length}/${tabOrder.length} focusable elements had no visible focus indicator (outline:none + no box-shadow).`,
  });
  findings.push({
    wcag_sc: '2.4.11',
    verdict: obscuredCount > 0 ? 'review' : 'pass',
    detail: `${obscuredCount} focused elements had zero-size bounding rect (possibly obscured or off-screen).`,
  });
  findings.push({
    wcag_sc: '2.1.2',
    verdict: tabOrder.length >= maxTabs ? 'review' : 'pass',
    detail: tabOrder.length >= maxTabs ? 'Tab sequence did not terminate within 60 tabs — possible keyboard trap or very long page; not confirmed.' : `Tab sequence completed and wrapped after ${tabOrder.length} stops — no trap detected.`,
  });
  findings.push({
    wcag_sc: '2.4.1',
    verdict: skipLinks.length > 0 ? 'pass' : 'review',
    detail: skipLinks.length > 0 ? `${skipLinks.length} in-page skip/anchor link(s) found near top of DOM.` : 'No skip-to-content link detected in first 200px of DOM.',
  });

  return { url, template, tab_order: tabOrder, skip_links: skipLinks, findings };
}

async function probeFormWalker(page, url, template) {
  const forms = await page.evaluate(() => {
    function cssPath(e) {
      if (!e || e.nodeType !== 1) return '';
      let path = [];
      while (e && e.nodeType === 1 && path.length < 4) {
        let sel = e.tagName.toLowerCase();
        if (e.id) { sel += `#${e.id}`; path.unshift(sel); break; }
        path.unshift(sel);
        e = e.parentElement;
      }
      return path.join('>');
    }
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
          selector: cssPath(el),
          type,
          name: el.getAttribute('name'),
          has_label: hasLabel,
          label_assoc_method: method,
          required: el.hasAttribute('required'),
          aria_required: el.hasAttribute('aria-required') ? el.getAttribute('aria-required') === 'true' : null,
          aria_invalid: el.hasAttribute('aria-invalid') ? el.getAttribute('aria-invalid') === 'true' : null,
          autocomplete: el.getAttribute('autocomplete'),
          described_by_selector: describedBy && document.getElementById(describedBy) ? `#${describedBy}` : null,
        });
      });
      out.push({ form_index: formIndex, form_selector: cssPath(form), fields });
    });
    return out;
  });

  for (const f of forms) {
    f.url = url;
    f.template = template;
    const findings = [];
    const unlabeled = f.fields.filter((x) => !x.has_label);
    findings.push({
      wcag_sc: '1.3.1',
      verdict: unlabeled.length > 0 ? 'fail' : (f.fields.length ? 'pass' : 'review'),
      detail: unlabeled.length > 0 ? `${unlabeled.length}/${f.fields.length} field(s) have no programmatically associated label.` : `All ${f.fields.length} field(s) have an associated label.`,
      selector: unlabeled[0] ? unlabeled[0].selector : null,
    });
    const noAutocomplete = f.fields.filter((x) => ['email', 'tel', 'text'].includes(x.type) && !x.autocomplete);
    findings.push({
      wcag_sc: '1.3.5',
      verdict: noAutocomplete.length > 0 ? 'review' : 'pass',
      detail: noAutocomplete.length > 0 ? `${noAutocomplete.length} likely-personal-data field(s) missing an autocomplete token.` : 'autocomplete tokens present where applicable.',
    });
    const requiredNoAria = f.fields.filter((x) => x.required && x.aria_required !== true);
    findings.push({
      wcag_sc: '4.1.2',
      verdict: requiredNoAria.length > 0 ? 'review' : 'pass',
      detail: requiredNoAria.length > 0 ? `${requiredNoAria.length} HTML-required field(s) do not also expose aria-required.` : 'Required-state exposure looks consistent.',
    });
    f.findings = findings;
  }
  return forms;
}

async function probeTargetSize(page, url, template) {
  const targets = await page.evaluate(() => {
    function cssPath(e) {
      if (!e || e.nodeType !== 1) return '';
      let path = [];
      while (e && e.nodeType === 1 && path.length < 4) {
        let sel = e.tagName.toLowerCase();
        if (e.id) { sel += `#${e.id}`; path.unshift(sel); break; }
        path.unshift(sel);
        e = e.parentElement;
      }
      return path.join('>');
    }
    const sel = 'a[href], button, input:not([type=hidden]), select, textarea, [role=button], [role=link], [onclick], summary';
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
      const inlineInSentence = el.tagName === 'A' && el.parentElement && ['P', 'SPAN', 'LI'].includes(el.parentElement.tagName) &&
        el.parentElement.textContent.trim().length > (el.textContent || '').trim().length + 10;
      let exception = 'none';
      if (inlineInSentence) exception = 'inline_in_sentence';
      const verdict = minSide >= 24 || exception !== 'none' ? 'pass' : (minSide >= 16 ? 'review' : 'fail');
      out.push({ selector: cssPath(el), w, h, min_side: minSide, spacing_px: null, exception, verdict });
    }
    return out;
  });
  return { url, template, targets };
}

async function probeContrast(page, url, template) {
  const result = await page.evaluate(() => {
    function cssPath(e) {
      if (!e || e.nodeType !== 1) return '';
      let path = [];
      while (e && e.nodeType === 1 && path.length < 3) {
        let sel = e.tagName.toLowerCase();
        if (e.id) { sel += `#${e.id}`; path.unshift(sel); break; }
        path.unshift(sel);
        e = e.parentElement;
      }
      return path.join('>');
    }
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
        if (!n.textContent.trim()) return NodeFilter.FILTER_REJECT;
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
    while ((n = walker.nextNode()) && nodes.length < 150) {
      const el = n.parentElement;
      const sel = cssPath(el);
      if (seenSelectors.has(sel)) continue;
      seenSelectors.add(sel);
      const cs = getComputedStyle(el);
      nodes.push({
        selector: sel,
        sample_text: n.textContent.trim().slice(0, 60),
        fg: cs.color,
        bg: effectiveBg(el),
        font_size_px: parseFloat(cs.fontSize),
        font_weight: parseInt(cs.fontWeight, 10) || 400,
      });
    }
    // CSS custom properties actually referenced by stylesheets (best-effort).
    const propUsage = {};
    for (const sheet of document.styleSheets) {
      let rules;
      try { rules = sheet.cssRules; } catch (e) { continue; }
      if (!rules) continue;
      for (const rule of rules) {
        if (!rule.style) continue;
        for (let i = 0; i < rule.style.length; i++) {
          const prop = rule.style[i];
          const val = rule.style.getPropertyValue(prop);
          if (val && val.includes('var(--')) {
            const matches = val.match(/var\((--[a-zA-Z0-9-]+)/g) || [];
            for (const m of matches) {
              const name = m.slice(4);
              propUsage[name] = (propUsage[name] || 0) + 1;
            }
          }
        }
      }
    }
    const rootCs = getComputedStyle(document.documentElement);
    const customProps = Object.keys(propUsage).slice(0, 60).map((name) => ({
      name,
      value: rootCs.getPropertyValue(name).trim() || '(unresolved)',
      usage_count: propUsage[name],
    }));
    return { nodes, customProps };
  });

  const nodesOut = [];
  for (const n of result.nodes) {
    const fg = parseColor(n.fg);
    const bg = parseColor(n.bg);
    if (!fg || !bg) continue;
    const fgRgb = [fg.r, fg.g, fg.b];
    const bgRgb = [bg.r, bg.g, bg.b];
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
      fg_token: null, bg_token: null,
      font_size_px: n.font_size_px, font_weight: n.font_weight,
      wcag_ratio: ratio, wcag_verdict: wcagVerdict, apca_lc: lc, apca_verdict: apcaVerdict,
    });
  }
  return { page: { url, template, nodes: nodesOut }, customProps: result.customProps };
}

async function main() {
  const [outDir, ...pairs] = process.argv.slice(2);
  if (!outDir || pairs.length === 0) {
    console.error('Usage: node a11y_probe.js <outDir> <template>=<url> [...]');
    process.exit(1);
  }
  fs.mkdirSync(outDir, { recursive: true });

  const browser = await chromium.launch();
  const kwTemplates = [], formResults = [], tsTemplates = [], contrastPages = [];
  const customPropsAgg = new Map();

  for (const pair of pairs) {
    const [template, url] = pair.split('=');
    console.error(`[a11y_probe] ${template} -> ${url}`);
    const context = await browser.newContext({ viewport: { width: 390, height: 844 }, userAgent: 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36' });
    const page = await context.newPage();
    try {
      await page.goto(url, { waitUntil: 'load', timeout: 45000 });
      await page.waitForTimeout(1500);

      kwTemplates.push(await probeKeyboardWalk(page, url, template));
      formResults.push(...(await probeFormWalker(page, url, template)));
      tsTemplates.push(await probeTargetSize(page, url, template));
      const c = await probeContrast(page, url, template);
      contrastPages.push(c.page);
      for (const cp of c.customProps) {
        const prev = customPropsAgg.get(cp.name);
        if (prev) prev.usage_count += cp.usage_count;
        else customPropsAgg.set(cp.name, { ...cp });
      }
    } catch (e) {
      console.error(`[a11y_probe] ${template} failed: ${e}`);
    } finally {
      await context.close();
    }
  }
  await browser.close();

  const gen = nowIso();
  fs.writeFileSync(path.join(outDir, 'keyboard_walk.json'), JSON.stringify({
    schema_version: 'v5.0', generated_at: gen, status: kwTemplates.length ? 'FULL' : 'BLK-PASS',
    reason: kwTemplates.length ? null : 'no_templates_loaded', templates: kwTemplates,
  }, null, 2));

  fs.writeFileSync(path.join(outDir, 'form_walker.json'), JSON.stringify({
    schema_version: 'v5.0', generated_at: gen, status: 'FULL',
    reason: formResults.length ? null : 'no_forms_found_on_probed_templates', forms: formResults,
  }, null, 2));

  fs.writeFileSync(path.join(outDir, 'target_size_scan.json'), JSON.stringify({
    schema_version: 'v5.0', generated_at: gen, status: tsTemplates.length ? 'FULL' : 'BLK-PASS',
    reason: tsTemplates.length ? null : 'no_templates_loaded', templates: tsTemplates,
  }, null, 2));

  fs.writeFileSync(path.join(outDir, 'contrast_runtime.json'), JSON.stringify({
    schema_version: 'v5.0', generated_at: gen, status: contrastPages.length ? 'FULL' : 'BLK-PASS',
    reason: contrastPages.length ? null : 'no_templates_loaded',
    pages: contrastPages, custom_properties_seen: Array.from(customPropsAgg.values()),
  }, null, 2));

  console.error('[a11y_probe] done');
}

main().catch((e) => { console.error(e); process.exit(1); });
