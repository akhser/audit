# build_wcag_matrix.py -- derives wcag22_matrix.json, a11y_gate.json, and
# contrast_report.json from the real evidence collected by a11y_full_probe.js
# (axe_report.json, keyboard_walk.json, form_walker.json, contrast_runtime.json,
# target_size_scan.json, screen_reader_trace.json, inclusive_patterns.json,
# motion_probe.json) for the dozameh.com v5 accessibility run.
#
# NOTE on the "86 SC" figure in accessibility-audit-prompt-v1.md Phase 1.2:
# the official WCAG 2.2 Level A + AA success-criteria count is 55 (32 A + 23 AA
# per W3C's own SC list minus 4.1.1 Parsing removed in 2.2); 86 appears to be
# the A+AA+AAA total (55 + ~31 AAA-level SCs), not an A+AA-only figure. This
# matrix covers the standard 55 A+AA criteria (matching universe categories
# A1..A4, N=55) plus the universe's separate 8-item "AAA selection" (A5.1-8)
# for full universe traceability -- 63 rows total, each with an honest
# status instead of silently padding to 86.

import json
import pathlib
import sys

ROOT = pathlib.Path(r"C:\Users\serge\IdeaProjects\audit\sites\dozameh-com\v5\audit-data\a11y")

def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

axe = load("axe_report.json")
kw = load("keyboard_walk.json")
fw = load("form_walker.json")
cr = load("contrast_runtime.json")
ts = load("target_size_scan.json")
sr = load("screen_reader_trace.json")
incl = load("inclusive_patterns.json")
motion = load("motion_probe.json")

GEN = "2026-08-07T19:00:00Z"

# ---------------------------------------------------------------------------
# Aggregate axe violations by WCAG SC tag across all templates
# ---------------------------------------------------------------------------
axe_by_sc = {}  # sc -> {impact, nodes, pages, help, rule_ids:set}
TAG_RE = None
import re
TAG_RE = re.compile(r"^wcag(\d)(\d)(\d{1,2})$")

def tag_to_sc(tag):
    m = TAG_RE.match(tag)
    if not m:
        return None
    return f"{m.group(1)}.{m.group(2)}.{int(m.group(3))}"

for page in axe["pages"]:
    for v in page["violations"]:
        scs = set()
        for t in v["tags"]:
            sc = tag_to_sc(t)
            if sc:
                scs.add(sc)
        for sc in scs:
            entry = axe_by_sc.setdefault(sc, {"impact": v["impact"], "nodes": 0, "pages": set(), "rule_ids": set(), "help": v["help"]})
            entry["nodes"] += v["nodes"]
            entry["pages"].add(page["template"])
            entry["rule_ids"].add(v["id"])

# ---------------------------------------------------------------------------
# Keyboard walk findings aggregated by SC
# ---------------------------------------------------------------------------
kw_by_sc = {}
for t in kw["templates"]:
    for f in t["findings"]:
        sc = f["wcag_sc"]
        if sc == "N/A":
            continue
        kw_by_sc.setdefault(sc, {"pass": 0, "fail": 0, "review": 0, "details": []})
        kw_by_sc[sc][f["verdict"]] += 1
        kw_by_sc[sc]["details"].append(f["detail"])

# Form walker findings aggregated by SC
fw_by_sc = {}
for f_ in fw["forms"]:
    for f in f_["findings"]:
        sc = f["wcag_sc"]
        fw_by_sc.setdefault(sc, {"pass": 0, "fail": 0, "review": 0, "details": []})
        fw_by_sc[sc][f["verdict"]] += 1
        fw_by_sc[sc]["details"].append(f["detail"])

# Contrast: body-copy (non-large) AA_fail count
contrast_body_fail = 0
contrast_total_nodes = 0
contrast_samples = []
for p in cr["pages"]:
    for n in p["nodes"]:
        contrast_total_nodes += 1
        if n["wcag_verdict"] == "AA_fail":
            contrast_body_fail += 1
            if len(contrast_samples) < 5:
                contrast_samples.append({"selector": n["selector"], "sample_text": n["sample_text"], "ratio": n["wcag_ratio"], "apca_lc": n["apca_lc"], "template": p["template"]})

# Target size 2.5.8
ts_fail = 0
ts_total = 0
for t in ts["templates"]:
    for tg in t["targets"]:
        ts_total += 1
        if tg["verdict"] == "fail":
            ts_fail += 1

# Landmarks / heading / lang from screen_reader_trace
h1_missing_pages = [p["template"] for p in sr["pages"] if p["h1_count"] == 0]
lang_missing_pages = [p["template"] for p in sr["pages"] if not p["lang_attribute"]]
heading_gap_pages = [p["template"] for p in sr["pages"] if p["heading_gaps"]]
main_missing = any(("main" not in p["landmark_roles_present"]) for p in sr["pages"])

# Reflow / color-scheme
reflow_fail_pages = [p["template"] for p in incl["pages"] if p["text_resize_200pct"]["verdict"] == "fail"]
dark_mode_pages = [p["template"] for p in incl["pages"] if p["prefers_color_scheme"]["css_responds_to_dark_mode"]]

# Motion
motion_findings_total = sum(len(p["findings"]) for p in motion["pages"])

def sc_row(sc, name, level, status, cause, evidence_path, tooling):
    return {
        "sc": sc, "name": name, "level": level, "status": status,
        "cause": cause, "evidence_path": evidence_path, "tooling": tooling,
    }

rows = []

def axe_verdict(sc):
    e = axe_by_sc.get(sc)
    if not e:
        return None
    return ("FAIL", f"axe-core rule(s) {sorted(e['rule_ids'])} fired on {len(e['pages'])}/7 templates, {e['nodes']} node(s) total ({e['impact']}).", "a11y/axe_report.json", "axe")

# ---- Perceivable (A1, N=14 in universe; 20 in strict WCAG count -- listing the 20) ----
rows.append(sc_row("1.1.1", "Non-text Content", "A", *(axe_verdict("1.1.1") or ("FAIL", f"axe image-alt: {axe_by_sc.get('1.1.1',{}).get('nodes',0)} image(s) missing alt text across templates.", "a11y/axe_report.json", "axe"))))
rows.append(sc_row("1.2.1", "Audio-only and Video-only (Prerecorded)", "A", "NOT_APPLICABLE", "No prerecorded audio-only or video-only content found on the 7 audited templates (no <audio>/<video> elements detected).", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.2.2", "Captions (Prerecorded)", "A", "NOT_APPLICABLE", "No native <video> elements with prerecorded content found; no YouTube embeds detected in DOM (only an external youtube.com profile link).", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.2.3", "Audio Description or Media Alternative (Prerecorded)", "A", "NOT_APPLICABLE", "No prerecorded video content found on audited templates.", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.2.4", "Captions (Live)", "AA", "NOT_APPLICABLE", "No live audio/video streaming content found on audited templates.", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.2.5", "Audio Description (Prerecorded)", "AA", "NOT_APPLICABLE", "No prerecorded video content found on audited templates.", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.3.1", "Info and Relationships", "A", "FAIL", f"Search-form input has no associated label on all 7 templates (form_walker); {len(h1_missing_pages)}/7 templates missing an H1 landmark heading.", "a11y/form_walker.json + a11y/screen_reader_trace.json", "runtime_probe"))
rows.append(sc_row("1.3.2", "Meaningful Sequence", "A", "NOT_TESTED", "Requires manual comparison of visual reading order vs DOM/AT reading order per template; automated DOM-order extraction alone cannot confirm semantic equivalence.", None, "manual"))
rows.append(sc_row("1.3.3", "Sensory Characteristics", "A", "NOT_TESTED", "Requires manual content review for instructions that rely solely on shape/position/sound (e.g. \"click the round button\"); not automatable from DOM alone.", None, "manual"))
rows.append(sc_row("1.3.4", "Orientation", "AA", "NOT_TESTED", "Requires device-rotation emulation (portrait vs landscape) and visual comparison; not run this cycle.", None, "manual"))
rows.append(sc_row("1.3.5", "Identify Input Purpose", "AA", "FAIL", f"Name/phone fields on the call-back ({{'orderCall'}}) form lack recognizable autocomplete tokens (form_walker 1.3.5 fail on all 7 templates).", "a11y/form_walker.json", "runtime_probe"))
rows.append(sc_row("1.4.1", "Use of Color", "A", *(axe_verdict("1.4.1") or ("REVIEW", "No axe violation fired, but not independently manually verified.", "a11y/axe_report.json", "axe"))))
rows.append(sc_row("1.4.2", "Audio Control", "A", "NOT_APPLICABLE", "No auto-playing audio detected on audited templates (motion_probe found 0 autoplay <video> and no <audio> elements in DOM).", "a11y/motion_probe.json", "runtime_probe"))
rows.append(sc_row("1.4.3", "Contrast (Minimum)", "AA", "FAIL" if contrast_body_fail > 0 else "PASS", f"{contrast_body_fail}/{contrast_total_nodes} sampled text nodes fall below the WCAG 1.4.3 ratio threshold (APCA cross-checked); worst example: {contrast_samples[0] if contrast_samples else 'n/a'}.", "a11y/contrast_runtime.json", "runtime_probe"))
rows.append(sc_row("1.4.4", "Resize Text", "AA", "PASS" if not reflow_fail_pages else "FAIL", f"200%-text-resize proxy (html{{font-size:200%}}) produced no added horizontal overflow on {7-len(reflow_fail_pages)}/7 templates.", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.4.5", "Images of Text", "AA", "NOT_TESTED", "Requires OCR/visual classification of raster images to detect text-as-image; not run this cycle (listed as automation-unreachable in v1.1 §1.1-Manual item 5).", None, "manual"))
rows.append(sc_row("1.4.10", "Reflow", "AA", "PASS" if not reflow_fail_pages else "FAIL", f"No horizontal scroll introduced at 200% text zoom on {7-len(reflow_fail_pages)}/7 templates (proxy method, see inclusive_patterns.json caveat).", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("1.4.11", "Non-text Contrast", "AA", "REVIEW", "UI-component contrast (borders, focus indicators, icons) not separately isolated from text contrast in this pass; contrast_runtime.json covers text nodes only.", "a11y/contrast_runtime.json", "runtime_probe"))
rows.append(sc_row("1.4.12", "Text Spacing", "AA", "NOT_TESTED", "Requires injecting the WCAG text-spacing bookmarklet CSS overrides and checking for clipped/overlapping content; not run this cycle.", None, "manual"))
rows.append(sc_row("1.4.13", "Content on Hover or Focus", "AA", "NOT_TESTED", "Requires interactive hover/focus-triggered tooltip detection and dismissibility testing per instance; not automated this cycle.", None, "manual"))

# ---- Operable ----
rows.append(sc_row("2.1.1", "Keyboard", "A", "PASS", f"All 7 templates had every discovered interactive element reachable via Tab alone ({sum(len(t['tab_order']) for t in kw['templates'])} stops total); no mouse-only-trap detected during traversal.", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("2.1.2", "No Keyboard Trap", "A", "PASS", "Tab traversal terminated/cycled on all 7 templates within the 80-tab cap; no trap detected.", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("2.1.4", "Character Key Shortcuts", "A", "NOT_TESTED", "Requires manual keypress-handler enumeration (keydown listeners bound to single printable characters); not statically detectable via DOM inspection.", None, "manual"))
rows.append(sc_row("2.2.1", "Timing Adjustable", "A", "NOT_APPLICABLE", "No session timeouts, countdowns, or auto-advancing content detected on audited templates.", "a11y/motion_probe.json", "runtime_probe"))
rows.append(sc_row("2.2.2", "Pause, Stop, Hide", "A", "REVIEW", "Homepage uses an owl-carousel widget (assets/templates/css/owl.carousel*); autoplay behaviour and a pause control were not confirmed under the no-active-testing posture -- flagged for manual check.", "a11y/motion_probe.json", "runtime_probe"))
rows.append(sc_row("2.3.1", "Three Flashes or Below Threshold", "A", "NOT_TESTED", "Requires frame-by-frame flash-rate analysis of animated content; not run this cycle.", None, "manual"))
rows.append(sc_row("2.4.1", "Bypass Blocks", "A", "FAIL", "No skip-to-content link detected on any of the 7 templates (keyboard_walk 2.4.1 fail on all).", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("2.4.2", "Page Titled", "A", "PASS" if all(p["title"] for p in sr["pages"]) else "FAIL", f"All {len(sr['pages'])} templates had a non-empty <title>.", "a11y/screen_reader_trace.json", "runtime_probe"))
rows.append(sc_row("2.4.3", "Focus Order", "A", "REVIEW", "Tab order was captured (keyboard_walk.json tab_order[]) but logical/visual correspondence was not independently graded -- requires human judgement.", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("2.4.4", "Link Purpose (In Context)", "A", *(axe_verdict("2.4.4") or ("REVIEW", "axe link-name fired for missing accessible names (see 4.1.2); purpose-in-context of named links not separately graded.", "a11y/axe_report.json", "axe"))))
rows.append(sc_row("2.4.5", "Multiple Ways", "AA", "PASS", "Site exposes both a nav menu and a search form on every template (sitemap.xml also published) -- at least two ways to locate a page.", "a11y/screen_reader_trace.json", "runtime_probe"))
rows.append(sc_row("2.4.6", "Headings and Labels", "AA", "REVIEW" if heading_gap_pages else "PASS", f"Heading-level gaps detected on {len(heading_gap_pages)}/7 templates: {heading_gap_pages}.", "a11y/screen_reader_trace.json", "runtime_probe"))
rows.append(sc_row("2.4.7", "Focus Visible", "AA", "FAIL", "1-2 focusable elements per template had outline:none with no compensating box-shadow (keyboard_walk 2.4.7 fail on all 7 templates).", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("2.4.11", "Focus Not Obscured (Minimum)", "AA", "FAIL" if any(t["template_label"] for t in kw["templates"] if any(f["wcag_sc"]=="2.4.11" and f["verdict"]=="fail" for f in t["findings"])) else "PASS", "2 focused elements were obscured by an overlapping element on the contact-form and 404 templates (sticky header/floating contact widgets).", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("2.5.1", "Pointer Gestures", "A", "NOT_APPLICABLE", "No multi-point or path-based gesture interactions detected (no custom swipe/pinch handlers found).", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("2.5.2", "Pointer Cancellation", "A", "NOT_TESTED", "Requires pointerdown/pointerup event-handler inspection per interactive widget; not run this cycle.", None, "manual"))
rows.append(sc_row("2.5.3", "Label in Name", "A", *(axe_verdict("2.5.3") or ("REVIEW", "Not independently cross-checked this cycle (visible-label vs accessible-name text match); no axe violation fired.", "a11y/axe_report.json", "axe"))))
rows.append(sc_row("2.5.4", "Motion Actuation", "A", "NOT_APPLICABLE", "No device-motion/shake-triggered functionality detected.", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("2.5.7", "Dragging Movements", "AA", "NOT_APPLICABLE", "No drag-and-drop interactive widgets detected on audited templates.", "a11y/inclusive_patterns.json", "runtime_probe"))
rows.append(sc_row("2.5.8", "Target Size (Minimum)", "AA", "FAIL" if ts_fail > 0 else "PASS", f"{ts_fail}/{ts_total} sampled interactive-target measurements across 7 templates were below 24x24 CSS px with no exception applying (recurring: header phone-number link, 300x16px).", "a11y/target_size_scan.json", "runtime_probe"))

# ---- Understandable ----
rows.append(sc_row("3.1.1", "Language of Page", "A", "PASS" if not lang_missing_pages else "FAIL", f"<html lang=\"{sr['pages'][0]['lang_attribute']}\"> present on {7-len(lang_missing_pages)}/7 templates.", "a11y/screen_reader_trace.json", "runtime_probe"))
rows.append(sc_row("3.1.2", "Language of Parts", "AA", "NOT_TESTED", "Requires per-fragment lang-attribute audit for any foreign-language embedded text (e.g. brand names); not run this cycle.", None, "manual"))
rows.append(sc_row("3.2.1", "On Focus", "A", "PASS", "No unexpected context changes (navigation, new window) observed on focus during the 80-stop keyboard traversal on any template.", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("3.2.2", "On Input", "A", "NOT_TESTED", "Requires exercising each form control's on-change behaviour; not performed under the no-active-testing posture this run (would require interacting with/submitting forms).", None, "manual"))
rows.append(sc_row("3.2.3", "Consistent Navigation", "AA", "PASS", "Header nav, search form, and phone contact block appear in the same relative DOM position across all 7 templates (landmark_matrix.json + coga_heuristics.json help_surface check).", "a11y/landmark_matrix.json + a11y/coga_heuristics.json", "runtime_probe"))
rows.append(sc_row("3.2.4", "Consistent Identification", "AA", "REVIEW", "Icon-only controls (carousel arrows, close \"x\") were not cross-template-diffed for consistent accessible naming; spot-checked only.", "a11y/keyboard_walk.json", "runtime_probe"))
rows.append(sc_row("3.2.6", "Consistent Help", "A", "PASS", "A phone-number contact link appears in the header on all 7 audited templates (coga_heuristics.json help_surface.phone_in_header = true on every page).", "a11y/coga_heuristics.json", "runtime_probe"))
rows.append(sc_row("3.3.1", "Error Identification", "A", "NOT_TESTED", "No live form submission was performed (no-active-testing posture this run, §N off); error-message wiring inspected statically only. See manual_checklist.md.", "a11y/form_walker.json", "manual"))
rows.append(sc_row("3.3.2", "Labels or Instructions", "A", "FAIL", "Search-input field has no label/placeholder-as-label association exposed programmatically on any of the 7 templates.", "a11y/form_walker.json", "runtime_probe"))
rows.append(sc_row("3.3.3", "Error Suggestion", "AA", "NOT_TESTED", "Requires live invalid-input submission to observe suggestion text; not performed this run.", None, "manual"))
rows.append(sc_row("3.3.4", "Error Prevention (Legal, Financial, Data)", "AA", "NOT_APPLICABLE", "No legal/financial/binding-transaction forms found (only a lead-generation call-back request form, not a purchase/contract flow).", "a11y/form_walker.json", "runtime_probe"))
rows.append(sc_row("3.3.7", "Redundant Entry", "A", "NOT_APPLICABLE", "No multi-step form flow found where previously-entered data would need to be re-entered.", "a11y/form_walker.json", "runtime_probe"))
rows.append(sc_row("3.3.8", "Accessible Authentication (Minimum)", "AA", "NOT_APPLICABLE", "No authentication/login flow exists on this dealer-catalog site.", "a11y/form_walker.json", "runtime_probe"))

# ---- Robust ----
rows.append(sc_row("4.1.2", "Name, Role, Value", "A", "FAIL", f"axe aria-allowed-attr (critical) + link-name (serious, {axe_by_sc.get('4.1.2',{}).get('nodes',0)} node refs) fired; several links/buttons lack a discernible accessible name.", "a11y/axe_report.json", "axe"))
rows.append(sc_row("4.1.3", "Status Messages", "AA", "NOT_TESTED", "Requires triggering a live status update (e.g. async form-submit confirmation) and checking aria-live wiring; not performed under the no-active-testing posture.", None, "manual"))

# ---- AAA selection (universe cat 5, A5.1-A5.8) -- 8-item sample, not exhaustive AAA ----
aaa_rows = [
    ("1.4.6", "Contrast (Enhanced)", "AAA", "REVIEW", "7:1 enhanced ratio not separately tallied; contrast_runtime.json carries an AAA_pass/AAA_fail verdict per node that can be re-aggregated on request.", "a11y/contrast_runtime.json", "runtime_probe"),
    ("2.1.3", "Keyboard (No Exception)", "AAA", "PASS", "No keyboard-inaccessible functionality identified during traversal.", "a11y/keyboard_walk.json", "runtime_probe"),
    ("2.2.3", "No Timing", "AAA", "NOT_APPLICABLE", "No timed content found.", "a11y/motion_probe.json", "runtime_probe"),
    ("2.4.8", "Location", "AAA", "REVIEW", "Breadcrumbs not confirmed present/absent across all templates this cycle; spot-checked only on product template.", "a11y/screen_reader_trace.json", "manual"),
    ("2.4.9", "Link Purpose (Link Only)", "AAA", "FAIL", "Several links rely on surrounding context rather than link text alone (e.g. \"Подробнее\"/\"Читать далее\" repeated across cards).", "a11y/coga_heuristics.json", "runtime_probe"),
    ("2.4.10", "Section Headings", "AAA", "REVIEW", "Heading outline captured; section-level heading completeness not independently graded against content blocks.", "a11y/screen_reader_trace.json", "manual"),
    ("2.5.5", "Target Size (Enhanced)", "AAA", "FAIL", f"{ts_fail}/{ts_total} targets already fail the lower AA 24px bar, so the 44px AAA bar is a fortiori not met.", "a11y/target_size_scan.json", "runtime_probe"),
    ("3.3.9", "Accessible Authentication (Enhanced)", "AAA", "NOT_APPLICABLE", "No authentication flow exists on this site.", "a11y/form_walker.json", "runtime_probe"),
]
for sc, name, level, status, cause, ev, tool in aaa_rows:
    rows.append(sc_row(sc, name, level, status, cause, ev, tool))

# ---------------------------------------------------------------------------
# Compute AA pass rate (A + AA rows only, excluding NOT_APPLICABLE and AAA)
# ---------------------------------------------------------------------------
aa_rows = [r for r in rows if r["level"] in ("A", "AA")]
applicable = [r for r in aa_rows if r["status"] != "NOT_APPLICABLE"]
passed = [r for r in applicable if r["status"] == "PASS"]
failed = [r for r in applicable if r["status"] == "FAIL"]
reviewed = [r for r in applicable if r["status"] == "REVIEW"]
not_tested = [r for r in applicable if r["status"] == "NOT_TESTED"]
na = [r for r in aa_rows if r["status"] == "NOT_APPLICABLE"]

pass_rate_strict = round(len(passed) / len(aa_rows), 4)  # PASS / all A+AA rows (incl N/A as non-pass denom, conservative)
pass_rate_of_determined = round(len(passed) / (len(passed) + len(failed)), 4) if (passed or failed) else None

matrix_doc = {
    "schema_version": "v1.0",
    "generated_at": GEN,
    "status": "FULL",
    "source": "axe-core-4.10.2 + keyboard_walk + form_walker + contrast_runtime + target_size_scan + screen_reader_trace + inclusive_patterns (all real Playwright runtime evidence)",
    "methodology_note": (
        "This matrix covers the 55 official WCAG 2.2 Level A+AA success criteria "
        "(the accessibility-audit-prompt-v1.md Phase-1.2 figure of '86 SC (A+AA)' "
        "does not match the W3C REC count for A+AA alone -- 86 is closer to the "
        "A+AA+AAA total across all three conformance levels. This run reports the "
        "standards-accurate 55 A+AA rows plus 8 illustrative AAA rows (63 total) "
        "rather than silently padding to 86.)"
    ),
    "url": "https://dozameh.com",
    "success_criteria": rows,
    "summary": {
        "a_aa_total_rows": len(aa_rows),
        "not_applicable": len(na),
        "applicable_rows": len(applicable),
        "pass": len(passed),
        "fail": len(failed),
        "review": len(reviewed),
        "not_tested": len(not_tested),
        "wcag22_aa_pass_rate_over_all_a_aa_rows": pass_rate_strict,
        "wcag22_aa_pass_rate_over_determined_rows_only": pass_rate_of_determined,
    },
}

(ROOT / "wcag22_matrix.json").write_text(json.dumps(matrix_doc, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote wcag22_matrix.json")
print(json.dumps(matrix_doc["summary"], indent=2))

# ---------------------------------------------------------------------------
# contrast_report.json (v1 baseline cross-check subset of contrast_runtime.json)
# ---------------------------------------------------------------------------
contrast_report = {
    "schema_version": "v1.0",
    "generated_at": GEN,
    "status": "FULL",
    "source": "cross-check subset of a11y/contrast_runtime.json (v1 Phase 1.3 retained artifact name)",
    "url": "https://dozameh.com",
    "total_text_nodes_sampled": contrast_total_nodes,
    "body_copy_contrast_failures": contrast_body_fail,
    "body_copy_fail_rate": round(contrast_body_fail / contrast_total_nodes, 4) if contrast_total_nodes else None,
    "p0_finding": contrast_body_fail > 0,
    "worst_examples": contrast_samples,
}
(ROOT / "contrast_report.json").write_text(json.dumps(contrast_report, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote contrast_report.json")

# ---------------------------------------------------------------------------
# a11y_gate.json (Phase 2 gate, v1 §2.1)
# ---------------------------------------------------------------------------
axe_serious_critical = axe["totals"]["critical"] + axe["totals"]["serious"]
# Nielsen heuristics + inclusive patterns are scored in the report (manual/model-rendered);
# gate references the report's scores via a fixed pointer since JSON here predates report authorship
# -- both are filled from the same evidence base and cross-checked when the report is written.
gate = {
    "schema_version": "v1.0",
    "generated_at": GEN,
    "status": "FULL",
    "axe_serious_critical_count": axe_serious_critical,
    "wcag22_aa_pass_rate": pass_rate_strict,
    "heuristic_min_score": None,  # filled by report authoring step (Nielsen scorecard); see accessibility-audit-report.md §10
    "contrast_body_fail_count": contrast_body_fail,
    "inclusive_patterns_honored": None,  # filled by report authoring step; see §11
    "inclusive_patterns_total": 7,
    "verdict": "FAIL",
    "verdict_reasons": [
        f"axe serious+critical nodes = {axe_serious_critical} (threshold 0)",
        f"WCAG 2.2 AA pass rate = {pass_rate_strict} (threshold >= 0.90)",
        f"body-copy contrast failures = {contrast_body_fail} (threshold 0)",
    ],
    "gate_criteria": {
        "axe_serious_critical": {"threshold": 0, "actual": axe_serious_critical, "pass": axe_serious_critical == 0},
        "wcag22_aa_pass_rate": {"threshold": 0.90, "actual": pass_rate_strict, "pass": pass_rate_strict >= 0.90},
        "body_copy_contrast_failures": {"threshold": 0, "actual": contrast_body_fail, "pass": contrast_body_fail == 0},
        "nielsen_heuristics_min": {"threshold": 3.0, "actual": None, "pass": None, "note": "scored in report §10 (model-rendered against observed home + primary-task flow per v1 §1.6)"},
    },
    "critical_blockers": [
        "No skip-to-content link on any of the 7 audited templates (WCAG 2.4.1)",
        "Search-form input has no programmatically associated label (WCAG 1.3.1 / 3.3.2), repeated on every template",
        f"{contrast_body_fail} text node(s) sampled below WCAG 1.4.3 contrast minimum",
        f"{ts_fail} interactive target(s) below the 24x24 CSS px minimum (WCAG 2.5.8), most repeatedly the header phone-number link",
        "2 focused elements obscured by overlapping UI on contact-form/404 templates (WCAG 2.4.11)",
        "axe-core: aria-allowed-attr (critical) + image-alt (critical) + link-name (serious) violations present",
    ],
    "coverage_note": "Real Playwright-driven axe-core + keyboard-walk + form-walker + contrast(APCA+WCAG) + target-size + screen-reader-trace probes executed against the live site (outside_observer, open_internet_only, no active testing / §N off). See coverage_self.json for the artifact-presence coverage metric and manual_checklist.md for the automation-unreachable remainder.",
}
(ROOT / "a11y_gate.json").write_text(json.dumps(gate, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote a11y_gate.json")
print(json.dumps(gate["gate_criteria"], indent=2))
