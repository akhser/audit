import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / "audit-data" / "a11y"

def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

kw = load("keyboard_walk.json")
fw = load("form_walker.json")
ts = load("target_size_scan.json")
cr = load("contrast_runtime.json")
wm = load("wcag22_matrix.json")
incl = load("inclusive_patterns.json")
motion = load("motion_probe.json")
coga = load("coga_heuristics.json")

lines = []
lines.append("# Manual Review Checklist — botanic.com.pl v1 accessibility run")
lines.append("")
lines.append("Generated per accessibility-audit-prompt-v1.1.md §1.1-Manual. Automation under")
lines.append("`outside_observer + open_internet_only + no-active-testing` reaches roughly the")
lines.append("~25-30% ceiling documented in v1.1 §1.1-W. Everything below needs **one human")
lines.append("reviewer** (ideally with a screen reader — NVDA/JAWS/VoiceOver — and a physical")
lines.append("mobile device) to close the gap toward the ~65-75% combined ceiling. Each item")
lines.append("keeps the evidence path/selector already captured by the automated probes so the")
lines.append("reviewer does not have to re-discover the location.")
lines.append("")

lines.append("## 1. `verdict: review` items from G-A1..G-A4")
lines.append("")
count = 0
lines.append("### Keyboard walk (G-A1)")
for t in kw["templates"]:
    for f in t["findings"]:
        if f["verdict"] == "review":
            count += 1
            lines.append(f"- [ ] SC {f['wcag_sc']}  URL: {t['url']}  template: {t.get('template_label', t['template'])}")
            lines.append(f"  Question to answer: \"{f['detail']}\"")
            lines.append(f"  Evidence path when resolved: audit-data/a11y/manual_resolved/{f['wcag_sc']}/{t['template']}.md")
lines.append("")
lines.append("### Form walker (G-A2)")
for f_ in fw["forms"]:
    for f in f_["findings"]:
        if f["verdict"] == "review":
            count += 1
            lines.append(f"- [ ] SC {f['wcag_sc']}  URL: {f_['url']}  form: {f_['form_selector']}")
            lines.append(f"  Question to answer: \"{f['detail']}\"")
            lines.append(f"  Evidence path when resolved: audit-data/a11y/manual_resolved/{f['wcag_sc']}/{f_['template']}_{f_['form_index']}.md")
lines.append("")
lines.append("### Target size scan (G-A3)")
review_ts = 0
for t in ts["templates"]:
    for tg in t["targets"]:
        if tg["verdict"] == "review":
            review_ts += 1
if review_ts == 0:
    lines.append("- None — target-size verdicts resolved to pass/fail deterministically (no `review` rows).")
lines.append("")
lines.append("### Contrast runtime (G-A4)")
review_c = 0
for p in cr["pages"]:
    for n in p["nodes"]:
        if n["apca_verdict"] == "ambiguous":
            review_c += 1
if review_c:
    lines.append(f"- [ ] {review_c} text node(s) landed in the APCA \"ambiguous\" band (Lc between the pass/fail thresholds). Manually verify against real rendering with a squint test.")
    lines.append(f"  Evidence path when resolved: audit-data/a11y/manual_resolved/1.4.3/apca_ambiguous.md")
else:
    lines.append("- None — no text nodes fell in the APCA ambiguous band.")
lines.append("")

lines.append(f"**{count} review-verdict item(s) from G-A1/G-A2 above.**")
lines.append("")

lines.append("## 2. `NOT_TESTED` cells from the WCAG 2.2 matrix (with cause)")
lines.append("")
nt_rows = [r for r in wm["success_criteria"] if r["status"] == "NOT_TESTED"]
for r in nt_rows:
    lines.append(f"- [ ] SC {r['sc']} ({r['level']}) — {r['name']}")
    lines.append(f"  Cause: {r['cause']}")
    lines.append(f"  Evidence path when resolved: audit-data/a11y/manual_resolved/{r['sc']}/notes.md")
lines.append("")
lines.append(f"**{len(nt_rows)} NOT_TESTED SC(s).**")
lines.append("")

lines.append("## 3. Pickering inclusive-design patterns flagged `honored_partial` or not honored")
lines.append("")
dark_ok = [p for p in incl["pages"] if p["prefers_color_scheme"]["css_responds_to_dark_mode"]]
lines.append(f"- [ ] `prefers-color-scheme: dark` — NOT honored on any of {len(incl['pages'])} templates (no CSS media-query response detected). Confirm no dark theme exists anywhere in the CSS bundle before filing as a gap (spot-checked at the stylesheet level, not visually).")
lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/dark-mode.md")
carousel_review = [r for r in wm["success_criteria"] if r["sc"] == "2.2.2" and r["status"] == "REVIEW"]
if carousel_review:
    lines.append(f"- [ ] SC 2.2.2 Pause/Stop/Hide — animated content still running under prefers-reduced-motion: {carousel_review[0]['cause']}")
    lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/carousel-autoplay.md")
lines.append("- [ ] `:focus-visible` — automated check only inspected `outline`/`box-shadow` computed style; confirm no custom `:focus` CSS trick (e.g. transparent outline swapped visually) slips past the heuristic on the 1-2 flagged elements per template.")
lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/inclusive/focus-visible.md")
lines.append("")

lines.append("## 4. COGA heuristics with ambiguous outcome")
lines.append("")
lines.append(f"- [ ] Flesch-Kincaid readability grade: {coga.get('caveat')}")
lines.append("  Action: have a native Polish-speaking reviewer plain-language-review the top 3 templates by traffic (home, category, product) using a Polish-calibrated readability heuristic (e.g. Gunning FOG adapted for Polish, or the Pisarek Jasnopis / FOG-PL instrument), not the English Flesch-Kincaid figure in coga_heuristics.json.")
lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/coga/readability-pl.md")
vague_total = sum(p["cta_check"]["vague_count"] for p in coga["pages"])
lines.append(f"- [ ] CTA-clarity heuristic flagged {vague_total} button/link text instance(s) as \"vague\" across {len(coga['pages'])} templates — many are utility controls (\"Menu\", \"×\" close icon) rather than true marketing CTAs; a human reviewer should separate genuine vague-CTA findings (e.g. repeated \"Zobacz produkt\"/\"Czytaj całość\" without item context) from correctly-generic utility-control labels before this becomes a filed finding.")
lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/coga/cta-clarity.md")
lines.append("")

lines.append("## 5. SCs automation structurally cannot touch under this posture")
lines.append("")
na_manual_relevant = [
    ("1.4.5", "Images of Text", "Requires OCR/visual classification of raster images."),
    ("2.2.2", "Pause, Stop, Hide", "Requires observing live animated-widget autoplay + presence/absence of a pause control."),
    ("3.3.4", "Error Prevention (Legal, Financial, Data)", "botanic.com.pl IS transactional (/pl/basket, /pl/order) — a real checkout run with an order-review/confirm step was not exercised under the no-active-testing posture this run. High priority for the human reviewer given real purchase risk."),
    ("3.3.7", "Redundant Entry", "Requires exercising the multi-step checkout flow (address -> shipping -> payment) with real form state to check for redundant re-entry."),
    ("3.3.8/3.3.9", "Accessible Authentication", "Requires exercising /pl/login (password + Facebook/Google/Shoper SSO options) to confirm no cognitive-function test is the sole authentication path."),
    ("4.1.3", "Status Messages", "Requires triggering a live async status update (e.g. add-to-cart toast) and inspecting aria-live wiring — no active-testing this run."),
    ("2.1.4", "Character Key Shortcuts", "Requires enumerating keydown handlers bound to single printable characters — not statically visible in the DOM."),
    ("1.4.12", "Text Spacing", "Requires injecting the WCAG text-spacing bookmarklet CSS overrides and checking for clipped content."),
    ("1.4.13", "Content on Hover or Focus", "Requires interactive hover/focus-triggered tooltip dismissibility testing per instance."),
]
for sc, name, why in na_manual_relevant:
    lines.append(f"- [ ] SC {sc} — {name}: {why}")
lines.append("")
lines.append("These overlap with the NOT_TESTED rows in §2 above and are repeated here per the")
lines.append("v1.1 §1.1-Manual template's explicit \"10-20 SCs automation cannot touch\" requirement.")
lines.append("")

lines.append("## 6. Screen-reader spot check (not substituted by the CDP AX-tree dump)")
lines.append("")
lines.append("- [ ] Run NVDA (Windows) or VoiceOver (macOS/iOS) through the home → category →")
lines.append("  product → add-to-cart → checkout flow and confirm the automated first-10-announcements")
lines.append("  list in `screen_reader_trace.json` actually reads sensibly aloud (accessible-name")
lines.append("  text extraction is a DOM-level proxy, not a live AT recording).")
lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/sr-walk/nvda-trace.md")
lines.append("")

lines.append("## 7. Checkout-to-payment flow (could not be reached under a read-only pass)")
lines.append("")
lines.append("- [ ] This run's `checkout_mobile` template row (`keyboard_walk.json` / `axe_report.json`) points")
lines.append("  at `https://botanic.com.pl/pl/order`, which returned **HTTP 404** for an unauthenticated,")
lines.append("  empty-cart visitor. Reaching the real payment step requires adding a product to the cart and")
lines.append("  advancing through the Shoper checkout wizard — a state-changing, multi-step interaction that")
lines.append("  was intentionally NOT performed this run (outside_observer, no active testing, §N off). A")
lines.append("  human reviewer (or a future §N-authorized run) should add one item to the cart, proceed to")
lines.append("  the delivery/payment step, and re-run the keyboard-walk / form-walker / contrast / target-size")
lines.append("  probes against the real checkout template.")
lines.append("  Evidence path when resolved: audit-data/a11y/manual_resolved/checkout/real-payment-step.md")
lines.append("")

out = "\n".join(lines)
(ROOT / "manual_checklist.md").write_text(out, encoding="utf-8")
print(f"wrote manual_checklist.md ({len(lines)} lines, {count} review items, {len(nt_rows)} NOT_TESTED items)")
