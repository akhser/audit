# Performance Audit System v1 — Multi-Phase Executable Prompt

> **Changelog v7.4 (2026-04-21, post-strict-30-expert review):** Additionally
> extended by `./elite-additions-v4.md` Sections L, M, R, S, T. **Multi-run
> variance is now mandatory (§L):** Lighthouse n=5 per URL×form-factor reporting
> p75; Playwright runtime probe n=3 reporting median+IQR; WebPageTest n=3 when
> reachable. Every metric emits `{value,p50,p75,p95,n,sigma_pct}` — point
> estimates are forbidden. Variance σ/median > 20% triggers `high_variance=true`
> auto-rerun. **CWV capture fallback ladder (§M)** is mandatory: networkidle →
> load+10s-idle → DCL+25s → buffered PerformanceObserver → LCP-candidate
> polling. `probe_summary.cwv_capture_tier` records which tier succeeded;
> `null` LCP/CLS/INP is acceptable ONLY after all 5 tiers fail, and that is
> itself a P0 finding (`PERF-NETIDLE-UNREACHABLE`). LCP-element identification
> (tagName, src/text, boundingRect, initiatorType) is required before any
> preload / fetchpriority recommendation may be emitted — unbacked priority
> recommendations are forbidden. Template coverage per §R. WPT filmstrip +
> SpeedIndex-from-video required when reachable (Meenan-grade). Waterfall
> diagram (§S) inline in audit-report.md. Per-finding `effort_h` (§T).
>
> **Changelog v7.3 (2026-04-19, post v2 runtime+peer-grade demonstration):**
> Additionally extended by `./elite-additions-v3.md` Sections G, I, J. The
> `field_axis` MAY be filled from the runtime probe's web-vitals v4
> attribution (`cwv.LCP/CLS/INP/FCP/TTFB`) when PSI/CrUX remain BLOCKED — this
> is `source: "runtime_probe"` not `"field"`, but carries real user-timing
> attribution (LCP element, INP interactionTarget, CLS largestShiftTarget).
> The `assets_axis` MUST consume `coverage.jsUnusedPercent` and
> `cssUnusedPercent` from the probe. LoAF and longtasks from `runtime.loaf` /
> `runtime.longtasks` replace the v2 "multi-axis ambiguity" with concrete
> measurements. Lighthouse MUST run with DEFAULT preset — `--preset=perf` is
> forbidden (it drops a11y/BP/SEO categories, a regression observed in v2).
>
> **Changelog v7.2 (2026-04-19, post 30-expert review):** Extended by
> `./elite-additions-v2.md` Sections A, B, E, F. Phase 0 populates `run_mode`;
> Phase 1 additionally attempts anonymous WebPageTest when PSI/CrUX keys absent;
> `performance_composite.json` requires `field_axis | lab_axis | transport_axis
> | assets_axis` each SCORED or BLOCKED, `overall_0_100: null` when any axis
> BLOCKED. `expert_review.json` uses the A.1 reproducible rubric.
>
> **Changelog v7.1 (2026-04-19, real-run on google.com + integrated review):**
> 1. Added **Phase 0 Scope-Fitness Pre-Check** — PSI/CrUX key presence,
>    bot-gate probe, MITM-egress detection. Without PSI key, anonymous PSI is
>    0/day quota ⇒ any pass assigned without the key ignoring HTTP 429 is the bypass
>    the prior google.com run produced.
> 2. **Field vs lab labeling now mandatory.** Every CWV number must carry `source` ∈
>    {`psi`, `crux_current`, `crux_history`, `lab_simulated`, `heuristic`, `BLOCKED`}.
>    The single composite 0–100 score is **dropped** when field data is BLOCKED —
>    emit the multi-axis score instead (field/lab/transport/assets) with per-axis
>    `DONE | BLOCKED`.
> 3. **`/sorry` captcha / anti-bot redirect** handling is now explicit: if Lighthouse's
>    final URL is `/sorry/index?...`, mark that run BLOCKED and do not use its 0-KB
>    result as a legitimate measurement.
> 4. **Corporate-egress MITM detection:** if any upstream header expected from the target
>    (HSTS, COOP/COEP/CORP, XCTO) is suspiciously absent and a non-target issuer CN is
>    visible in `openssl s_client` (e.g. `ca.*.goskope.com`), tag all transport findings
>    as `[MITM-OBSCURED]` and hold the TLS/HSTS score until re-run from a clean egress.
>
> **Changelog vs v6:** Closing pass — convergence edition.
> v6 → v7 fixes (each closes a specific 9.0-borderline concern):
> 1. **Speculation Rules API** detection (Chrome 122+ prerender/prefetch). [Osmani LJDP 2023]
> 2. **HTTP/3 stream priority** (RFC 9218 priority header) vs H/2 weights distinction. [Grigorik]
> 3. **Redirect chain grading** (YSlow #11). [Souders]
> 4. **CDN-presence rule** added to HPWS checklist (rule #2). [Souders]
> 5. **BackgroundSync / BackgroundFetch** detection in SW probe. [Hempenius]
> 6. **Time-on-page weighting** added to session-impact formula. [Kadlec]
> 7. **BigQuery histogram → own-percentile derivation** code sample. [Kadlec]
> 8. **scheduler.yield() / requestIdleCallback** pattern scan. [Osmani]
> 9. **React Compiler / compile-hint** detection markers. [Osmani]
> 10. **ECH + 0-RTT replay-safety** headers probe. [Grigorik]
>
> Global gate: this prompt MUST also satisfy
> `./global-review-criteria-v1.md`. Acceptance condition:
> all 20 experts `>= 9.0` and all 20 books `>= 85%` applied with evidence in outputs.

---

## GLOBAL ACCEPTANCE GATE

This prompt is not complete when the report merely contains Lighthouse numbers. It
is complete only when the resulting performance audit survives strict review under
`./global-review-criteria-v1.md`.

Mandatory outputs for every target site:

- `expert_review.json`
- `book_coverage.json`
- `gap_register.json`
- `iteration_log.json`

Iteration rule:

1. Run the prompt on the target site.
2. Score the produced outputs against the global review gate.
3. Convert every sub-`9.0` expert score and every book gap into concrete defects.
4. Patch prompt and runner logic.
5. Re-run until the performance gate passes.

---

## Archived v6 changelog (traceability)

> v5 → v6 fixes:
> v5 → v6 fixes:
> 1. **initcwnd modern values** — IW10 min, Linux 4.19+ often IW20-30; math updated. [Grigorik]
> 2. **Navigation Timing + Resource Timing API** as first-class primitives in D7. [Grigorik]
> 3. **Import-on-interaction minified detection** — per-bundler chunk-URL pattern taxonomy
>    (webpack `__webpack_require__.e`, Vite `/assets/*-[hash].js`, Rollup manualChunks). [Osmani LJDP]
> 4. **Per-island hydration cost** via LoAF attribution filtered by `astro-island`,
>    `q:container`, RSC boundary markers. [Osmani]
> 5. **Session-weighting formula** — `impact = frequency × conversion_proximity × tail_weight`
>    with numerical weights table. [Kadlec]
> 6. **CrUX 4-level data hierarchy** — URL / origin / history / BigQuery in verification. [Kadlec]
> 7. **Workbox minified detection fallback** — namespace sniff, importScripts regex,
>    build-artifact filenames. [Hempenius]
> 8. **View Transitions + SW integration** — same-document transitions with SW interception. [Hempenius + Osmani]
> 9. **Iframe detection programmatic method** — widget-taxonomy → iframe-candidate score. [Souders]
> 10. **Budget fallback cascade** — when competitor-p25 sample <5, drop to web.dev reference. [Souders + Kadlec]
> 11. **HPWS rules completeness** — #6 CSS-at-top, #7 scripts-at-bottom, #10 minify JS. [Souders]

---

## Archived v5 changelog (traceability)

> v4 → v5 fixes:
> 1. **p95/p99 claim removed from CrUX** — public CrUX returns p75 only.
>    Replaced with p75 trend + own-RUM requirement for tail. [Kadlec]
> 2. **JPEG-XL factual correction** — removed from Chrome 2023, Safari 17+ only. [Hempenius]
> 3. **Per-industry conversion coefficients cited** — each row has source, ranges
>    marked `(directional)` where no public report exists. [Souders + Everts]
> 4. **USE method as walk-table** across 6 resource classes, not name-check. [Gregg]
> 5. **Soft Navigations API** observer added to attribution probe. [Osmani]
> 6. **INP probe targets real CTAs** (button, role=button, a.cta). [Osmani]
> 7. **initcwnd-based RTT math** in LCP waterfall. [Grigorik]
> 8. **DNS lookup count** restored (Souders rule #9).
> 9. **Iframe isolation matrix** for third-parties. [Souders — EFWS Ch.13]
> 10. **App-shell pattern detection** dedicated section. [Grigsby]
> 11. **Design-phase pre-audit checklist** — Block K. [Bermes]
> 12. **View Transitions API** + **`fetch(url,{priority})`** checks. [Osmani]
> 13. **BBR vs Cubic + tentative priorities + promotion rules** noted. [Grigorik]
> 14. **PerformanceObserver direct-API fallback** when web-vitals CDN blocked. [Souders]
> 15. **Navigation Preload correctness** check. [Hempenius]
> 16. **Cache Storage quota/eviction** via `navigator.storage.estimate()`. [Hempenius]
> 17. **Workbox-symbol + regex dual SW detection**. [Hempenius]
> 18. **DORA quantitative proxy** — CrUX sawtooth pattern = rare deploys. [Forsgren]
> 19. **Circuit breaker frontend** — real pattern with failure counter + tracer. [Nygard]
> 20. **Process indicators ceiling disclosure** — HTML-only ≠ full culture. [Hogan]

---

## Archived v4 changelog (traceability)

> v3 → v4 fixes:
> 1. **4-phase architecture** — data collection (bash/Python) → analysis → strategy → report
> 2. **Removed fictional framing** ("$500/час") — instructional tone only
> 3. **Contextual budgets from competitor p25**, not hard-coded 300KB/1.5MB numbers [Kadlec, Souders]
> 4. **Bfcache eligibility check** — mandatory Verification Matrix row [Souders]
> 5. **TCP slow-start + TLS 1.3 0-RTT safety + mobile RRC radio state** [Grigorik]
> 6. **Early Hints (103) decision matrix** — when it helps, when it hurts [Grigorik]
> 7. **Long Animation Frames (LoAF) API + Soft Navigations API** for INP attribution [Osmani]
> 8. **Session-level perf via Puppeteer flow trace** — not just page-level [Kadlec]
> 9. **CrUX traffic-threshold warning** + sampling bias note + p99/p99.9 tail [Kadlec, SRE book]
> 10. **Service Worker caching strategies** section (cache-first / network-first / SWR-on-SW) [Hempenius, Keith]
> 11. **Server-side TTFB via USE method + N+1 hypotheses** [Gregg, Kleppmann]
> 12. **Third-party circuit-breaker patterns** [Nygard]
> 13. **Custom / user-defined perf metrics** beyond CWV [Stefanov]
> 14. **Font subsetting via `unicode-range`** [Wagner]
> 15. **Connection coalescing + HPACK / cookie weight** [Pollard, Ludin]
> 16. **Image decode cost** on low-end CPU, not just transfer size [Bendell/Kadlec/Weiss]
> 17. **Per-industry conversion curves** instead of universal 100ms=+0.2-0.6% formula [Everts]
> 18. **Modern primitives**: `blocking="render"`, `rel="expect"`, Zstandard, JPEG-XL [Hempenius]
> 19. **V8 code cache rules corrected** (URL + content + cache headers) [Osmani]
> 20. **JS as inequality** framing for emerging markets [Wagner — Responsible JS]

---

## ARCHITECTURE: 4-PHASE EXECUTION

```
PHASE 1: DATA COLLECTION          → bash/Python → ./audit-data/*.json
PHASE 2: ANALYSIS                  → reads JSON → ./audit-findings/*.json
PHASE 3: STRATEGY & PRIORITIZATION → reads findings → ./audit-strategy/*.json
PHASE 4: REPORT GENERATION         → compiles final ./audit-report.md
```

**Why 4 phases:**
- Phase 1 writes raw data to disk — Phase 2 re-reads fresh (no context bloat)
- Phase 1 failures (WAF, no Chrome) don't cascade — Phase 2 works with what exists
- Phases re-runnable independently (new PSI data → re-analyze without re-collecting HTML)
- Matches the directory layout in `./sites/<slug>/performance/` already used by SEO audit

**Execution:**
```bash
# Phase 1: "Run Phase 1 of performance audit for https://example.com"
# Phase 2: "Run Phase 2 — analyze ./audit-data/"
# Phase 3: "Run Phase 3 — strategy from ./audit-findings/"
# Phase 4: "Run Phase 4 — compile ./audit-report.md"
```

---

## INPUT (once, before Phase 1)

```yaml
url: "https://example.com"
# Auto-detected in Phase 1 if not provided:
site_type: auto        # marketing / e-commerce / SaaS / landing / web-app / blog / corporate / news
scale: auto            # <1K / 1K-100K / 100K+
stack: auto            # React, Next, Vue, WordPress, Shoper, Shopify, custom
audience: ""           # B2B / B2C / region / mobile-first?
business_goal: ""      # leads / sales / subscriptions / engagement / brand
competitors: []        # 1-3 URLs — auto-detect from SERP if empty
# Optional (enriches analysis):
crux_api_key: null     # richer CrUX history if provided
psi_api_key: null      # higher rate limit
monthly_traffic: null  # for revenue-impact math
conversion_rate: null  # industry-specific (Everts)
aov: null              # average order value for e-commerce
industry: ""           # "retail | travel | news | saas | finance | gov" — drives conversion curve
rum_endpoint: null     # if RUM already deployed, ingest payload
```

---

========================================================================
# PHASE 0: SCOPE-FITNESS PRE-CHECK (v7.1, run BEFORE Phase 1)
========================================================================

> **Why:** The prior google.com run under v7 produced `9.2 / 92` despite PSI 0/6,
> CrUX 0/3, and `/sorry` captcha on 2/6 Lighthouse runs. The composite score was
> mechanically computed from lab data alone and presented as if it were field-validated.
> Phase 0 prevents that failure mode by making blockers explicit **before** scoring.

## 0.1 API access probe (one-time)

- Attempt PSI with any key supplied via env (`PSI_API_KEY`). Record `psi_available: true|false`.
- Attempt CrUX with `CRUX_API_KEY`. Record `crux_available: true|false`.
- Anonymous PSI returns HTTP 429 `Quota exceeded` — treat as `psi_available: false`, save 429 body as BLOCKED evidence.

## 0.2 Bot-gate / captcha probe (one-time per target URL)

- `curl -sSL <target>` and inspect final URL. If redirected to `/sorry/`, captcha-service,
  or a `<noscript>` shell with meta-refresh to an enable-js endpoint, set `bot_gated: true`
  for that URL.
- If `bot_gated` on ≥ 1/3 target URLs, the SERP-like surface cannot be measured headless;
  note this as a per-URL BLOCKED flag in the per-URL matrix.

## 0.3 Corporate-egress MITM probe (one-time)

- `echo | openssl s_client -connect www.google.com:443 -servername www.google.com -showcerts 2>/dev/null | openssl x509 -noout -issuer`
- If issuer CN contains `goskope.com`, `zscaler`, `bluecoat`, `netskope`, a corporate-root-CA
  naming pattern, or any non-target-family CA, set `mitm_egress: true`.
- If `mitm_egress: true`, ALL transport/TLS/HSTS/COOP/COEP/CORP/XCTO findings carry
  `[MITM-OBSCURED]` label. No composite-score attempt on those axes until re-run from
  clean egress.

## 0.4 Phase 0 output

Write `./audit-data/phase0_scope_check.json`:

```json
{
  "target_urls": ["..."],
  "psi_available": false,
  "crux_available": false,
  "bot_gated_urls": ["..."],
  "mitm_egress": true,
  "observed_tls_issuer": "...",
  "score_axes_available": {
    "field": false,
    "lab": true,
    "transport": false,
    "assets": true
  }
}
```

## 0.5 Scoring rule under Phase 0 blockers

- Never emit a single `overall_0_100` when any of `score_axes_available` is false.
- Instead emit per-axis `DONE | BLOCKED` with per-axis numeric where applicable.
- `expert_review.json` entries for the blocked axes MUST carry `status: "BLOCKED"`,
  `score: null`, `blocker: "<reason>"` — NOT a fabricated ≥9.0 score.

========================================================================
# PHASE 1: DATA COLLECTION
========================================================================

> **Goal:** Collect raw performance data, save structured files to `./audit-data/`.
> **Tool calls budget:** 30-60 bash invocations + 5-15 web_fetch/web_search.
> **Output:** JSON files + collection log + Lighthouse HTML reports.

## Execution Rules

1. **Prefer Lighthouse CLI** over PSI API — works offline after install, not subject
   to googleapis.com egress blocks, more data per invocation.
2. **Every data point tagged confidence:** `measured` (from tool output), `derived`
   (computed from measured), `estimated` (heuristic), `missing` (documented why).
3. **Save raw + parsed:** keep full Lighthouse JSON AND extracted summary — Phase 2
   may need full data for hypothesis that Phase 1 didn't anticipate.
4. **WAF / network failure ≠ stop.** Cascade: Lighthouse CLI → PSI API → HTML fetch
   → SERP-cached PSI → competitor benchmark. Document chain.
5. **Directory convention:** `./sites/<slug>/performance/audit-data/` if running
   within the audit project (matches SEO pattern); otherwise `./audit-data/`.

---

### D0: Environment Bootstrap (MANDATORY — run once)

**What:** verify Chrome + Lighthouse + Python + network.

```bash
#!/bin/bash
# File: ./scripts/performance/bootstrap.sh
set -u
OUT="./audit-data/environment.json"
mkdir -p ./audit-data

# Chrome binary detection — order of preference
CHROME=""
for candidate in \
  "$(which google-chrome-stable 2>/dev/null)" \
  "$(which google-chrome 2>/dev/null)" \
  "$(which chromium 2>/dev/null)" \
  "$(which chromium-browser 2>/dev/null)" \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "$(find ~/.cache/puppeteer -name 'Google Chrome for Testing' -o -name chrome 2>/dev/null | head -1)"; do
  if [ -n "$candidate" ] && [ -x "$candidate" ]; then CHROME="$candidate"; break; fi
done

# Auto-install Lighthouse if missing (npx works without global install)
if ! command -v lighthouse >/dev/null 2>&1; then
  npx --yes lighthouse@latest --version >/dev/null 2>&1 || echo "warn: lighthouse install failed"
fi

# Python + deps
python3 -c "import json, urllib.request, re" 2>/dev/null || echo "warn: python3 missing stdlib"

# Node availability for ES module parsing
node --version >/dev/null 2>&1 || echo "warn: node missing"

python3 - <<PY > "$OUT"
import json, os, shutil, subprocess
def safe(cmd):
    try: return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return None
out = {
  "chrome_path": "$CHROME" or None,
  "chrome_version": safe("'$CHROME' --version") if "$CHROME" else None,
  "lighthouse_version": safe("lighthouse --version") or safe("npx lighthouse --version"),
  "node_version": safe("node --version"),
  "python_version": safe("python3 --version"),
  "has_playwright": shutil.which("playwright") is not None,
  "has_puppeteer": os.path.isdir(os.path.expanduser("~/.cache/puppeteer")),
  "has_jq": shutil.which("jq") is not None,
  "has_curl": shutil.which("curl") is not None,
}
print(json.dumps(out, indent=2))
PY
```

**Guardrail:** if Chrome missing AND Lighthouse install failed AND no npx → fall through to PSI-only path (D2) with documented reason.

---

### D1: Lighthouse Multi-URL Run (MANDATORY — ≥3 page types + ≥1 competitor)

**What:** Lab audit for homepage + internal category + internal detail + 1 competitor.
Mobile and desktop. Full JSON saved.

**Page-type selection logic** (Kadlec — "homepage may score 90 while product scores 35"):
- Homepage
- Second-busiest page type (category for e-commerce, article for content, dashboard for SaaS)
- Conversion-critical page (product detail / checkout / signup)
- One competitor's equivalent page

```bash
#!/bin/bash
# File: ./scripts/performance/lighthouse_multi.sh
set -u
CHROME="${CHROME_PATH:-$(cat ./audit-data/environment.json | python3 -c 'import json,sys;print(json.load(sys.stdin)["chrome_path"] or "")')}"
OUT_DIR="./audit-data/lighthouse"
mkdir -p "$OUT_DIR"

run_lh() {
  local url="$1" label="$2" preset="$3"
  local slug; slug=$(echo "$label" | tr -c 'a-zA-Z0-9' '_')
  local args=(
    "$url"
    --chrome-path="$CHROME"
    --chrome-flags="--headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --hide-scrollbars"
    --output=json --output=html
    --output-path="$OUT_DIR/$slug"
    --only-categories=performance
    --throttling-method=simulate
    --max-wait-for-load=60000
    --quiet
  )
  [ "$preset" = "desktop" ] && args+=(--preset=desktop)
  # form-factor both mobile and desktop per URL
  npx --yes lighthouse@latest "${args[@]}" 2>"$OUT_DIR/$slug.stderr" || \
    echo "lh_failed: $url $preset" >> "$OUT_DIR/failures.log"
}

# URLs come from Phase 1 discovery (D4 HTML will fill this)
# For bootstrap, start with input URL + attempt to discover internal pages
URLS_FILE="./audit-data/target_urls.json"
if [ -f "$URLS_FILE" ]; then
  python3 - <<'PY'
import json, subprocess, os
urls = json.load(open("./audit-data/target_urls.json"))
for entry in urls:
    u = entry["url"]; label = entry["label"]
    for preset in ("mobile", "desktop"):
        subprocess.run(["bash", "./scripts/performance/lighthouse_multi.sh", u, label, preset])
PY
fi
```

**Parser** (`./scripts/performance/parse_lighthouse.py`):

```python
#!/usr/bin/env python3
"""Parse Lighthouse JSON → extract 50+ data points for Verification Matrix."""
import json, sys, pathlib, os

def extract(lh_path: str) -> dict:
    lh = json.load(open(lh_path))
    audits = lh["audits"]
    cat = lh["categories"]["performance"]
    fetch = lh["configSettings"]
    out = {
        "score": round(cat["score"] * 100) if cat["score"] is not None else None,
        "form_factor": fetch.get("formFactor"),
        "throttling": fetch.get("throttling", {}),
        "metrics": {},
        "lcp_element": None,
        "ttfb_ms": None,
        "render_blocking": [],
        "unused_js": [],
        "unused_css": [],
        "third_party": [],
        "bootup": [],
        "network_by_type": {},
        "image_audits": {},
        "cls_elements": [],
        "critical_chain_depth": None,
        "dom": {},
        "bfcache": {},
        "long_tasks": [],
    }
    for key in ["first-contentful-paint", "largest-contentful-paint",
                "total-blocking-time", "cumulative-layout-shift",
                "speed-index", "interactive", "max-potential-fid"]:
        a = audits.get(key)
        if a: out["metrics"][key] = {"value": a.get("numericValue"),
                                      "unit": a.get("numericUnit"),
                                      "score": a.get("score")}
    lcp = audits.get("largest-contentful-paint-element")
    if lcp and lcp.get("details", {}).get("items"):
        out["lcp_element"] = lcp["details"]["items"][0]
    ttfb = audits.get("server-response-time")
    if ttfb: out["ttfb_ms"] = ttfb.get("numericValue")
    rb = audits.get("render-blocking-resources")
    if rb and rb.get("details"):
        out["render_blocking"] = [
            {"url": i["url"], "bytes": i.get("totalBytes"),
             "wasted_ms": i.get("wastedMs")}
            for i in rb["details"].get("items", [])]
    for audit_id, key in [("unused-javascript", "unused_js"),
                          ("unused-css-rules", "unused_css")]:
        a = audits.get(audit_id)
        if a and a.get("details"):
            out[key] = [{"url": i["url"], "total": i.get("totalBytes"),
                         "wasted": i.get("wastedBytes"),
                         "pct": i.get("wastedPercent")}
                        for i in a["details"].get("items", [])[:15]]
    tp = audits.get("third-party-summary")
    if tp and tp.get("details"):
        out["third_party"] = [
            {"entity": i.get("entity"),
             "transfer": i.get("transferSize"),
             "main_thread_ms": i.get("mainThreadTime"),
             "blocking_ms": i.get("blockingTime")}
            for i in tp["details"].get("items", [])]
    bu = audits.get("bootup-time")
    if bu and bu.get("details"):
        out["bootup"] = [
            {"url": i["url"], "total_ms": i.get("total"),
             "scripting_ms": i.get("scripting"),
             "parsing_ms": i.get("scriptParseCompile")}
            for i in bu["details"].get("items", [])[:20]]
    nw = audits.get("network-requests")
    if nw and nw.get("details"):
        by_type = {}
        for i in nw["details"].get("items", []):
            t = i.get("resourceType") or "Other"
            by_type.setdefault(t, {"count": 0, "bytes": 0})
            by_type[t]["count"] += 1
            by_type[t]["bytes"] += i.get("transferSize") or 0
        out["network_by_type"] = by_type
    for key in ["offscreen-images", "modern-image-formats",
                "uses-responsive-images", "uses-optimized-images",
                "efficient-animated-content"]:
        a = audits.get(key)
        if a and a.get("details"):
            out["image_audits"][key] = [
                {"url": i["url"], "wasted": i.get("wastedBytes"),
                 "total": i.get("totalBytes")}
                for i in a["details"].get("items", [])[:10]]
    cls = audits.get("layout-shift-elements")
    if cls and cls.get("details"):
        out["cls_elements"] = [
            {"score": i.get("score"),
             "selector": (i.get("node") or {}).get("selector"),
             "snippet": (i.get("node") or {}).get("snippet")}
            for i in cls["details"].get("items", [])]
    ch = audits.get("critical-request-chains")
    if ch and ch.get("details"):
        lc = ch["details"].get("longestChain", {})
        out["critical_chain_depth"] = lc.get("length")
    dom = audits.get("dom-size")
    if dom:
        out["dom"] = {"elements": dom.get("numericValue"),
                      "score": dom.get("score")}
        for item in (dom.get("details") or {}).get("items", []):
            out["dom"][item.get("statistic", "stat")] = item.get("value")
    # Bfcache (Lighthouse 10+)
    bfc = audits.get("bf-cache")
    if bfc:
        out["bfcache"] = {"score": bfc.get("score"),
                          "blockers": (bfc.get("details") or {}).get("items", [])}
    # Long tasks
    lt = audits.get("long-tasks")
    if lt and lt.get("details"):
        out["long_tasks"] = [
            {"url": i.get("url"), "duration": i.get("duration"),
             "start": i.get("startTime")}
            for i in lt["details"].get("items", [])[:10]]
    # Config settings for reproducibility
    out["reproducibility"] = {
        "lighthouse_version": lh.get("lighthouseVersion"),
        "user_agent": lh.get("userAgent"),
        "fetchTime": lh.get("fetchTime"),
    }
    return out

if __name__ == "__main__":
    src = sys.argv[1]; dst = sys.argv[2]
    pathlib.Path(dst).parent.mkdir(parents=True, exist_ok=True)
    json.dump(extract(src), open(dst, "w"), indent=2)
    print(f"wrote {dst}")
```

**Saved artifacts:**
- `./audit-data/lighthouse/<label>_<form_factor>.json` (raw)
- `./audit-data/lighthouse/<label>_<form_factor>.html` (human-readable report)
- `./audit-data/lighthouse/<label>_<form_factor>.parsed.json` (extracted)

---

### D2: PSI API + CrUX Field Data (MANDATORY — ≥2 URL types)

**What:** CrUX field data (real users, 28d) + Lighthouse lab per URL.

**[Kadlec] CRITICAL traffic-threshold warning:**
CrUX requires sufficient traffic to release public data (approx: a few hundred
unique visitors/28d per origin). "No CrUX data" ≠ "site is slow" — it may
mean low traffic.

```bash
#!/bin/bash
# ./scripts/performance/psi.sh
set -u
URL_ENC=$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1], safe=''))" "$1")
STRATEGY="${2:-mobile}"
KEY="${PSI_API_KEY:-}"
KEY_PARAM=""
[ -n "$KEY" ] && KEY_PARAM="&key=$KEY"
OUT="./audit-data/psi_${STRATEGY}_$(echo "$1" | python3 -c 'import re,sys;print(re.sub(r"[^A-Za-z0-9]","_",sys.stdin.read().strip())[:80])').json"
curl -sS --max-time 90 \
  "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=${URL_ENC}&strategy=${STRATEGY}&category=performance${KEY_PARAM}" \
  -o "$OUT" || echo "psi_failed: $1 $STRATEGY"
python3 - <<PY
import json, sys
try:
    d = json.load(open("$OUT"))
    le = d.get("loadingExperience", {})
    ole = d.get("originLoadingExperience", {})
    out = {
      "url": "$1",
      "strategy": "$STRATEGY",
      "has_url_level_field": bool(le.get("metrics")),
      "has_origin_level_field": bool(ole.get("metrics")),
      "field_url": {k: {"p75": v.get("percentile"),
                        "distribution": v.get("distributions"),
                        "category": v.get("category")}
                    for k, v in (le.get("metrics") or {}).items()},
      "field_origin": {k: {"p75": v.get("percentile"),
                           "distribution": v.get("distributions"),
                           "category": v.get("category")}
                       for k, v in (ole.get("metrics") or {}).items()},
      "overall_category": le.get("overall_category"),
      "origin_overall_category": ole.get("overall_category"),
      "lab_score": round((d.get("lighthouseResult", {}).get("categories", {}).get("performance", {}).get("score") or 0) * 100),
    }
    open("${OUT%.json}.parsed.json", "w").write(json.dumps(out, indent=2))
except Exception as e:
    print(f"parse_failed: {e}")
PY
```

**Extract:**
- URL-level field data (if eligible) vs origin-level (usually available)
- **Distribution %** per metric (GOOD / NI / POOR) — p75 alone is incomplete
- **Threshold warning:** if neither URL nor origin has field data → `"reason": "insufficient_traffic_for_crux"`
- **Sampling-bias note:** CrUX = Chrome + opted-in users. If target audience
  is Samsung Internet-heavy (India, Brazil), CrUX under-represents their experience.

**[Kadlec] CrUX 4-level data hierarchy — pick the most specific level that has data:**

| Level | Source | Grain | When to use | Limitations |
|---|---|---|---|---|
| **L1: URL-specific** | PSI API `loadingExperience` | Per-URL (current 28d) | Page-level verdicts; A/B of a single URL pre/post | Only eligible high-traffic URLs; no history |
| **L2: Origin-level** | PSI API `originLoadingExperience` | All URLs of origin, rolled up (current 28d) | Global posture; small/medium sites | Hides per-template variance; can mask a bad checkout page under a popular blog |
| **L3: CrUX History API** | `chromeuxreport.googleapis.com/v1/records:queryHistoryRecord` | Same as above **but 40-week p75 series** | Trend detection, DORA sawtooth (D6) | p75 only — no tail; weekly granularity |
| **L4: CrUX BigQuery** | `bigquery-public-data.chrome-ux-report.materialized.*` | Origin × country × device × connection, monthly bins, full histogram | Cohort comparisons (country, device, effective type); derived percentiles from histogram | Requires GCP account; monthly lag; still Chrome-only; still opted-in users |

**Usage policy:**
1. Start at **L1** (URL). If empty → fall to **L2** (origin). If empty → `insufficient_traffic` + mark finding `"field_confidence": "low"`.
2. Use **L3** always for trend (D6 already does this).
3. Escalate to **L4** when: (a) need country-specific view (emerging-markets split), (b) need own-computed percentile from the histogram bins (BigQuery exposes `bin.start/end/density`), (c) competitor research at scale.
4. Record which level was used per finding in `./audit-data/crux_level.json` → Phase 4 report's confidence column reads from this.

**Tail latency remains unavailable** at all four public levels — own-RUM is still the only path to p95/p99 per user/URL/country.

**L4 BigQuery histogram → own-percentile derivation** [Kadlec]:

CrUX BigQuery exposes full histogram bins per origin × country × device × month.
You CAN compute p50 / p90 (approximate) from bin densities — still not p95+ at user
level, but finer than p75 alone.

```sql
-- Derive arbitrary percentile from CrUX BigQuery histogram
-- Table: chrome-ux-report.materialized.device_country_summary
-- Or per-origin: chrome-ux-report.all.202601
WITH bins AS (
  SELECT
    origin,
    bin.start AS lo,
    bin.end   AS hi,
    bin.density AS d
  FROM `chrome-ux-report.all.202601`,
    UNNEST(largest_contentful_paint.histogram.bin) AS bin
  WHERE origin = 'https://example.com'
    AND effective_connection_type.name IN ('4G', '3G')   -- optional cohort
),
cumulative AS (
  SELECT lo, hi, d,
    SUM(d) OVER (ORDER BY lo) AS cum
  FROM bins
)
-- Target percentile: 0.90
SELECT
  -- Linear interpolation within the straddling bin
  lo + (hi - lo) * (0.90 - (cum - d)) / d AS p90_lcp_ms
FROM cumulative
WHERE cum >= 0.90 AND (cum - d) < 0.90
LIMIT 1;
```

Change `0.90` to `0.75` / `0.95` as desired. BigQuery histogram max percentile
is still bounded by distribution granularity and cohort size — document this in
findings that cite BQ-derived percentiles.

---

### D3: HTML Source + Resource Inventory (MANDATORY — ≥2 pages)

```python
#!/usr/bin/env python3
# ./scripts/performance/html_inventory.py
"""Parse HTML → script inventory, image inventory, resource hints, SSR markers."""
import json, re, sys, urllib.parse, urllib.request
from html.parser import HTMLParser

class Inv(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts, self.images, self.links, self.styles = [], [], [], []
        self.inline_script_bytes = 0
        self.viewport, self.lang = None, None
        self.ssr_markers = []
        self.in_script = False; self.cur_script = []
        self.ssr_data_bytes = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script":
            self.in_script = True
            self.scripts.append({
                "src": a.get("src"),
                "async": "async" in a,
                "defer": "defer" in a,
                "type": a.get("type"),
                "fetchpriority": a.get("fetchpriority"),
                "blocking": a.get("blocking"),
                "crossorigin": a.get("crossorigin"),
                "nomodule": "nomodule" in a,
                "inline": a.get("src") is None,
            })
        elif tag == "img":
            self.images.append({
                "src": a.get("src"), "srcset": a.get("srcset"),
                "sizes": a.get("sizes"), "alt": a.get("alt"),
                "loading": a.get("loading"),
                "fetchpriority": a.get("fetchpriority"),
                "decoding": a.get("decoding"),
                "width": a.get("width"), "height": a.get("height"),
            })
        elif tag == "link":
            self.links.append({
                "rel": a.get("rel"), "href": a.get("href"),
                "as": a.get("as"), "crossorigin": a.get("crossorigin"),
                "fetchpriority": a.get("fetchpriority"),
                "type": a.get("type"),
                "media": a.get("media"), "blocking": a.get("blocking"),
                "imagesrcset": a.get("imagesrcset"),
            })
        elif tag == "style":
            self.styles.append({"media": a.get("media")})
        elif tag == "meta" and a.get("name") == "viewport":
            self.viewport = a.get("content")
        elif tag == "html":
            self.lang = a.get("lang")
    def handle_endtag(self, tag):
        if tag == "script":
            content = "".join(self.cur_script)
            self.cur_script = []; self.in_script = False
            if content.strip():
                self.inline_script_bytes += len(content.encode("utf-8"))
                if "__NEXT_DATA__" in content:
                    self.ssr_markers.append("next"); self.ssr_data_bytes += len(content.encode())
                if "__NUXT__" in content:
                    self.ssr_markers.append("nuxt"); self.ssr_data_bytes += len(content.encode())
                if "window.__APOLLO_STATE__" in content:
                    self.ssr_markers.append("apollo")
                if "self.__remixContext" in content:
                    self.ssr_markers.append("remix")
                if "speculationrules" in content.lower():
                    self.ssr_markers.append("speculation_rules")
    def handle_data(self, data):
        if self.in_script: self.cur_script.append(data)

def fetch(url: str) -> tuple[str, dict]:
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 AuditBot/4.0 (performance-audit)",
        "Accept-Encoding": "br, gzip"
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
        if r.info().get("Content-Encoding") == "gzip":
            import gzip; body = gzip.decompress(body)
        elif r.info().get("Content-Encoding") == "br":
            import brotli; body = brotli.decompress(body)
        headers = dict(r.headers.items())
    return body.decode("utf-8", errors="replace"), headers

def detect_framework(scripts: list, html: str) -> dict:
    urls = " ".join([s.get("src") or "" for s in scripts])
    hits = {}
    for fw, pattern, baseline_kb in [
        ("next", r"/_next/static", 95),
        ("nuxt", r"/_nuxt/", 75),
        ("react", r"react(\.production)?\.min\.js|react-dom", 42),
        ("vue", r"vue(\.runtime)?\.min\.js", 33),
        ("angular", r"/angular/|@angular/|ng-version", 65),
        ("svelte", r"/_app/immutable/", 8),
        ("astro", r"astro-island|astro-slot", 0),
        ("qwik", r"q:container|qwik", 10),
        ("remix", r"remix-run|/build/_shared/", 45),
        ("shopify", r"cdn\.shopify\.com", 180),
        ("shoper", r"rwd_shoper|shoper", 200),
        ("wordpress", r"/wp-content/|/wp-includes/", 120),
        ("jquery", r"jquery(-\d)?(\.min)?\.js", 30),
    ]:
        if re.search(pattern, urls) or re.search(pattern, html[:40000], re.I):
            hits[fw] = {"baseline_gzip_kb": baseline_kb}
    return hits

def inventory(url: str) -> dict:
    html, headers = fetch(url)
    p = Inv(); p.feed(html)
    return {
        "url": url,
        "byte_size_raw": len(html.encode("utf-8")),
        "headers": headers,
        "viewport": p.viewport, "html_lang": p.lang,
        "scripts": p.scripts,
        "inline_script_bytes": p.inline_script_bytes,
        "images": p.images,
        "links": p.links,
        "styles_inline_count": len(p.styles),
        "ssr_markers": list(set(p.ssr_markers)),
        "ssr_data_bytes": p.ssr_data_bytes,
        "frameworks": detect_framework(p.scripts, html),
        "resource_hints": {
            "preconnect": [l["href"] for l in p.links if (l["rel"] or "").lower() == "preconnect"],
            "preload": [l for l in p.links if (l["rel"] or "").lower() == "preload"],
            "prefetch": [l["href"] for l in p.links if (l["rel"] or "").lower() == "prefetch"],
            "dns_prefetch": [l["href"] for l in p.links if (l["rel"] or "").lower() == "dns-prefetch"],
            "modulepreload": [l["href"] for l in p.links if (l["rel"] or "").lower() == "modulepreload"],
        },
        "critical_css_inlined": any(s.get("media") is None for s in p.styles),
        "speculation_rules": "speculation_rules" in p.ssr_markers,
        "content_in_raw_html": bool(re.search(r"<p\b|<article\b|<h[12]\b", html, re.I)),
        "empty_shell": bool(re.search(r'<div id="(root|app|__next)"[^>]*>\s*</div>', html)),
    }

if __name__ == "__main__":
    out = inventory(sys.argv[1])
    print(json.dumps(out, indent=2))
```

**Per page, extract and validate:**
- **Script inventory** with blocking classification
- **Image inventory** with LCP-candidate flagging (above-fold, large, `fetchpriority="high"`)
- **Resource hint sanity**: preconnect without `crossorigin` on font? preload unused?
  **preload font without `crossorigin` = double-fetch bug** [Hempenius]
- **Framework + non-reducible baseline** detection
- **SSR / hydration bytes** (`__NEXT_DATA__`, `__NUXT__`, `self.__remixContext`)
- **Cookie weight** from response `Set-Cookie` count + size [Ludin HTTP/2]
- **Modern primitives**: `blocking="render"` on `<script>` or `<link>`,
  `<link rel="expect">`, `<link rel="modulepreload">`

---

### D4: HTTP Headers — Full + Per-Asset (MANDATORY)

```bash
#!/bin/bash
# ./scripts/performance/headers.sh
URL="$1"; OUT="./audit-data/headers.json"
mkdir -p ./audit-data

# HTML headers
HTML_HEAD=$(curl -sSI --max-time 20 -L "$URL" 2>/dev/null)
# Asset fingerprinting — pick first 5 static resources from HTML
ASSETS=$(curl -sS --max-time 20 "$URL" | grep -oE '(src|href)="[^"]+\.(css|js|woff2|jpg|png|webp|avif|svg)"' | \
  sed -E 's/^(src|href)="//; s/"$//' | head -5)

python3 - <<PY
import json, subprocess, urllib.parse as up
html_head = """$HTML_HEAD"""
def parse_head(raw):
    out = {}
    for line in raw.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out
def absolute(base, ref):
    if ref.startswith("http"): return ref
    return up.urljoin(base, ref)
assets = """$ASSETS""".splitlines()
detail = {"html": parse_head(html_head), "assets": []}
for a in assets:
    u = absolute("$URL", a.strip())
    if not u: continue
    try:
        raw = subprocess.check_output(["curl", "-sSI", "--max-time", "15", "-L", u],
                                      text=True, stderr=subprocess.DEVNULL)
        detail["assets"].append({"url": u, "headers": parse_head(raw)})
    except Exception: pass
json.dump(detail, open("$OUT", "w"), indent=2)
PY
```

**Verify per asset type:**
- `Cache-Control`: directives, `max-age`, `immutable`, `stale-while-revalidate`,
  `must-revalidate`, `private` vs `public`
- **Immutable prerequisite:** filename hashed? (`app.a1b2c3.js` ✅, `app.js` ❌)
- **SWR present on HTML/API?** — huge for dynamic content
- `Content-Encoding`: `br` / `gzip` / `zstd` / none
  [Hempenius — Zstandard support landed in Chrome 123+]
- `Alt-Svc: h3=` for HTTP/3 support
- **`Vary` header pitfalls:** `Vary: Accept-Encoding` ok; `Vary: User-Agent` kills CDN
  cache hit ratio [Hempenius — web.dev CDN docs]
- `Server-Timing` breakdown (if present) — direct evidence of backend cost
- `103 Early Hints` support (requires protocol trace — mark `unknown` if absent)
- **Cookie weight:** sum `Set-Cookie` bytes + request-side `Cookie:` estimate.
  HTTP/2 HPACK helps but doesn't free [Ludin — Learning HTTP/2]
- `Link: rel="preload"` HTTP-level hints (cloud-native / edge-injected)

---

### D5: Network / Protocol Probe (MANDATORY)

**What:** TCP/TLS/HTTP protocol facts + RTT sampling.

```bash
#!/bin/bash
# ./scripts/performance/protocol_probe.sh
HOST=$(python3 -c "import urllib.parse,sys; print(urllib.parse.urlparse(sys.argv[1]).netloc)" "$1")
OUT="./audit-data/protocol.json"

# RTT sample (4 pings)
PING=$(ping -c 4 -W 2 "$HOST" 2>/dev/null | tail -1 | awk -F'/' '{print $5}')

# TLS version + cert chain timing
TLS_TIMES=$(curl -sS -o /dev/null -w '{"dns":%{time_namelookup},"connect":%{time_connect},"tls":%{time_appconnect},"ttfb":%{time_starttransfer},"total":%{time_total},"http_ver":"%{http_version}"}' \
  --max-time 30 "$1" 2>/dev/null)

# HTTP/3 advertisement
ALT_SVC=$(curl -sSI --max-time 10 "$1" | grep -i '^alt-svc:' | head -1)

# IPv6 reachability (often underdiagnosed cause of RTT variance)
IPV6_OK=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 5 -6 "$1" 2>/dev/null || echo "0")

python3 - <<PY > "$OUT"
import json
print(json.dumps({
  "host": "$HOST",
  "rtt_ms_avg": "$PING",
  "curl_timing": $TLS_TIMES if """$TLS_TIMES""" else {},
  "alt_svc": """$ALT_SVC""".strip() or None,
  "http3_advertised": "h3" in """$ALT_SVC""".lower(),
  "ipv6_reachable": "$IPV6_OK" == "200",
}, indent=2))
PY
```

**Derived metrics** [Grigorik — HPBN]:
- **TCP slow-start impact:** first 14.6KB delivered in 1 RTT (initcwnd=10, IW10).
  Modern hosts may use IW20/IW30 — see A.2 for updated math.
- **TLS handshake cost:** TLS 1.3 = 1 RTT, TLS 1.3 0-RTT = 0 RTT.
  **⚠️ 0-RTT safety** [Grigorik — RFC 8446 §8, Cloudflare blog]: only for
  idempotent requests (GET). POST over 0-RTT = replay risk. Probe:

  ```bash
  # Detect 0-RTT acceptance + replay-safety posture
  openssl s_client -connect "$HOST:443" -tls1_3 -sess_out /tmp/sess.pem </dev/null 2>&1 | \
    grep -E "Early data was (accepted|rejected|not sent)"
  # Then reissue with -sess_in and -early_data to test if server accepts early-data POSTs
  # Servers that accept early-data for non-idempotent methods = 🔴 replay-attack surface.
  ```

- **ECH (Encrypted Client Hello)** [Grigorik — TLS 1.3 ESNI successor; Cloudflare
  rollout 2024]: protects SNI from on-path observers. Detect:
  ```bash
  # DNS HTTPS RR carries the ECH config
  dig +short HTTPS "$HOST" | grep -Eo 'ech=[A-Za-z0-9+/=]+'
  ```
  - ECH configured + TLS 1.3 → ✅ modern privacy posture; marginal perf impact
    (single extra DNS lookup first time, cached thereafter)
  - Absent on privacy-sensitive site (health, finance, gov) → 🟡 note
- **HTTP/3 vs HTTP/2 decision:** HTTP/3 wins under packet loss > 1-2% (emerging markets).
  On stable links, H/2 and H/3 perform similarly. Don't recommend H/3 migration
  without evidence of lossy-link user population.
- **Mobile RRC (Radio Resource Control) states** [Grigorik]:
  - IDLE → CONNECTED transition: 100-2000ms wake-up on 4G, ~20-100ms on 5G SA
  - Impacts TTFB on first-request-after-idle scenarios (entire class of field LCP issues)
  - If field TTFB p75 >> lab TTFB → suspect RRC wake-up, not backend slowness

---

### D6: CrUX API — p75 History Trend + Sawtooth Detection

**What:** Public CrUX exposes **p75 only** (28-day trailing window, 40-week history).
**p90/p95/p99 are NOT available** from the public API — it's a privacy-preserving design decision by Google.

**For tail latency (p95/p99) you need ONE of:**
- Own RUM: web-vitals library + endpoint (instrumented in D7 if `rum_endpoint` input provided)
- BigQuery `chrome-ux-report` dataset with country-level aggregation (still not per-origin tail)
- Synthetic testing with network variability emulation (inexact proxy)

**Do NOT claim p95/p99 from CrUX.** Report explicitly:
```
"Tail latency (p95/p99) unavailable from public CrUX.
Recommendation: deploy web-vitals RUM for p99 SLO monitoring."
```

**What CrUX History DOES give you:**

```bash
# ./scripts/performance/crux_history.sh
KEY="${CRUX_API_KEY:-}"
[ -z "$KEY" ] && { echo "skip: CRUX_API_KEY not set — history unavailable"; exit 0; }

curl -sS -X POST \
  -H "Content-Type: application/json" \
  -d '{"origin":"'"$1"'","formFactor":"PHONE",
       "metrics":["largest_contentful_paint","interaction_to_next_paint","cumulative_layout_shift"]}' \
  "https://chromeuxreport.googleapis.com/v1/records:queryHistoryRecord?key=$KEY" \
  > ./audit-data/crux_history.json

# Extract trend + sawtooth pattern (deployment-frequency proxy)
python3 - <<'PY'
import json, statistics
try:
    d = json.load(open("./audit-data/crux_history.json"))
    metrics = d.get("record", {}).get("metrics", {})
    out = {"trend": {}, "sawtooth_score": {}}
    for m, data in metrics.items():
        series = [t.get("p75") for t in data.get("percentilesTimeseries", {}).get("p75s", [])
                  if t.get("p75") is not None]
        if len(series) < 4: continue
        # Trend: linear regression slope
        n = len(series); xs = list(range(n))
        mx, my = sum(xs)/n, sum(series)/n
        slope = sum((xs[i]-mx)*(series[i]-my) for i in range(n)) / max(sum((x-mx)**2 for x in xs), 1)
        # Sawtooth: std of week-over-week deltas / mean
        deltas = [abs(series[i]-series[i-1]) for i in range(1, n)]
        sawtooth = (statistics.stdev(deltas) / max(statistics.mean(series), 1)) if len(deltas) > 1 else 0
        out["trend"][m] = {"slope_per_week": slope, "n_weeks": n,
                           "direction": "improving" if slope < 0 else "degrading" if slope > 0 else "stable"}
        out["sawtooth_score"][m] = {"score": sawtooth,
                                     "interpretation": "high variance = rare big deploys (low DORA)" if sawtooth > 0.15 else "stable = continuous delivery likely"}
    json.dump(out, open("./audit-data/crux_trend.json", "w"), indent=2)
except Exception as e:
    print(f"trend_parse_failed: {e}")
PY
```

**[Forsgren — Accelerate / DORA]** Sawtooth pattern in CrUX history =
deployment-frequency signal. Continuous delivery teams show smoothly trending
p75; teams that deploy rarely show sudden regressions + gradual recoveries
(sawtooth). **sawtooth_score > 0.15 = likely rare big deploys.**

**[SRE book — Beyer et al]** p75 from CrUX hides the worst 25%. For
conversion-sensitive pages (checkout, power-user flows), tail latency is the
ground truth — but it **requires own-RUM instrumentation**, not CrUX.

---

### D7: Web Vitals Attribution + LoAF (MANDATORY when Chrome available)

**What:** beyond lab synthetic — capture real interaction attribution and Long Animation Frames.

```javascript
// ./scripts/performance/attribution_probe.mjs
// Run: node attribution_probe.mjs <URL>
import puppeteer from "puppeteer";
import { readFileSync, writeFileSync } from "fs";

const URL = process.argv[2];
const OUT = "./audit-data/attribution.json";

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
await page.emulate(puppeteer.KnownDevices["Moto G Power"]);

// Inject web-vitals attribution
await page.evaluateOnNewDocument(() => {
  window.__vitals = [];
  window.__loaf = [];
  window.__longTasks = [];

  // Long Animation Frames (LoAF) — Chrome 123+ [Osmani gap]
  try {
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.__loaf.push({
          duration: e.duration,
          blockingDuration: e.blockingDuration,
          startTime: e.startTime,
          renderStart: e.renderStart,
          styleAndLayoutStart: e.styleAndLayoutStart,
          scripts: (e.scripts || []).map(s => ({
            name: s.name, duration: s.duration,
            invokerType: s.invokerType, sourceURL: s.sourceURL,
            sourceFunctionName: s.sourceFunctionName,
            forcedStyleAndLayoutDuration: s.forcedStyleAndLayoutDuration,
          })),
        });
      }
    }).observe({ type: "long-animation-frame", buffered: true });
  } catch (e) { window.__loaf_err = String(e); }

  // Classic Long Tasks
  try {
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.__longTasks.push({
          duration: e.duration, startTime: e.startTime,
          attribution: (e.attribution || []).map(a => ({
            containerType: a.containerType,
            containerSrc: a.containerSrc,
          })),
        });
      }
    }).observe({ type: "longtask", buffered: true });
  } catch (e) {}
});

// web-vitals library attribution build
await page.evaluateOnNewDocument(() => {
  const s = document.createElement("script");
  s.type = "module";
  s.textContent = `
    import { onLCP, onINP, onCLS, onFCP, onTTFB } from
      "https://unpkg.com/web-vitals@4?module";
    const push = (m) => window.__vitals.push({
      name: m.name, value: m.value, rating: m.rating,
      attribution: m.attribution,
    });
    onLCP(push, { reportAllChanges: true });
    onINP(push, { reportAllChanges: true });
    onCLS(push, { reportAllChanges: true });
    onFCP(push);
    onTTFB(push);
  `;
  document.head.appendChild(s);
});

// Soft Navigations API (Chrome 119+) — for SPA LCP tracking [Osmani]
await page.evaluateOnNewDocument(() => {
  window.__softNavs = [];
  try {
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.__softNavs.push({
          name: e.name, startTime: e.startTime,
          navigationId: e.navigationId,
        });
      }
    }).observe({ type: "soft-navigation", buffered: true });
  } catch (e) { window.__softNav_err = String(e); }
});

// Direct PerformanceObserver fallback if web-vitals CDN blocked [Souders]
await page.evaluateOnNewDocument(() => {
  window.__direct = { lcp: null, cls: 0, longestInteraction: 0 };
  try {
    new PerformanceObserver((list) => {
      const entries = list.getEntries();
      const last = entries[entries.length - 1];
      if (last) window.__direct.lcp = { value: last.startTime,
        element: last.element?.tagName, url: last.url, size: last.size };
    }).observe({ type: "largest-contentful-paint", buffered: true });

    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        if (!e.hadRecentInput) window.__direct.cls += e.value;
      }
    }).observe({ type: "layout-shift", buffered: true });

    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        const d = e.processingEnd - e.startTime;
        if (d > window.__direct.longestInteraction) window.__direct.longestInteraction = d;
      }
    }).observe({ type: "event", durationThreshold: 16, buffered: true });
  } catch (e) { window.__direct_err = String(e); }
});

// Navigation Timing + Resource Timing API as first-class primitives [Grigorik — HPBN Ch.10]
// PerformanceNavigationTiming gives phase breakdown: redirect → DNS → TCP → TLS → request → response → DOM
// PerformanceResourceTiming gives every byte's DNS/TCP/TLS/TTFB/download slice — the basis for
// waterfall causal analysis without HAR export.
await page.evaluateOnNewDocument(() => {
  window.__perfCapture = () => {
    const nav = performance.getEntriesByType("navigation")[0];
    const navPhases = nav ? {
      redirect: nav.redirectEnd - nav.redirectStart,
      dns: nav.domainLookupEnd - nav.domainLookupStart,
      tcp: nav.connectEnd - nav.connectStart,
      tls: nav.secureConnectionStart > 0 ? nav.connectEnd - nav.secureConnectionStart : 0,
      request: nav.responseStart - nav.requestStart,      // TTFB - connect
      response: nav.responseEnd - nav.responseStart,      // download
      domInteractive: nav.domInteractive,
      domContentLoaded: nav.domContentLoadedEventEnd,
      loadEvent: nav.loadEventEnd,
      transferSize: nav.transferSize,
      encodedBodySize: nav.encodedBodySize,
      decodedBodySize: nav.decodedBodySize,
      nextHopProtocol: nav.nextHopProtocol,  // h2, h3, http/1.1
      type: nav.type,                        // navigate, reload, back_forward, prerender
      activationStart: nav.activationStart,  // prerender measurement
    } : null;

    // Resource Timing: per-resource network phase breakdown
    const resources = performance.getEntriesByType("resource").map(r => ({
      name: r.name,
      initiatorType: r.initiatorType,   // script, css, img, xmlhttprequest, fetch, iframe, ...
      nextHopProtocol: r.nextHopProtocol,
      startTime: r.startTime,
      redirect: r.redirectEnd - r.redirectStart,
      dns: r.domainLookupEnd - r.domainLookupStart,
      tcp: r.connectEnd - r.connectStart,
      tls: r.secureConnectionStart > 0 ? r.connectEnd - r.secureConnectionStart : 0,
      ttfb: r.responseStart > 0 ? r.responseStart - r.requestStart : 0,
      download: r.responseEnd - r.responseStart,
      total: r.duration,
      transferSize: r.transferSize,          // 0 → memory or disk cache hit
      encodedBodySize: r.encodedBodySize,
      decodedBodySize: r.decodedBodySize,
      renderBlockingStatus: r.renderBlockingStatus,  // "blocking" | "non-blocking"
    }));

    // Derived: connection reuse rate (tcp==0 implies reused)
    const sameOriginBytes = resources.filter(r => {
      try { return new URL(r.name).origin === location.origin; } catch { return false; }
    });
    const reused = sameOriginBytes.filter(r => r.tcp === 0 && r.dns === 0).length;
    const connectionReuseRate = sameOriginBytes.length
      ? reused / sameOriginBytes.length : null;

    // Derived: cache hit rate (transferSize === 0 with encodedBodySize > 0)
    const cacheHits = resources.filter(r => r.transferSize === 0 && r.encodedBodySize > 0).length;
    const cacheHitRate = resources.length ? cacheHits / resources.length : null;

    // Derived: unique hosts = DNS lookup count (Souders rule #9)
    const uniqueHosts = new Set(resources.map(r => {
      try { return new URL(r.name).host; } catch { return null; }
    }).filter(Boolean));

    return {
      navigation: navPhases,
      resources,
      derived: {
        connectionReuseRate,
        cacheHitRate,
        uniqueHosts: uniqueHosts.size,
        totalTransferBytes: resources.reduce((s, r) => s + (r.transferSize || 0), 0),
        totalDecodedBytes: resources.reduce((s, r) => s + (r.decodedBodySize || 0), 0),
        renderBlockingCount: resources.filter(r => r.renderBlockingStatus === "blocking").length,
      },
    };
  };
});

await page.goto(URL, { waitUntil: "networkidle2", timeout: 60000 });

// Find and click a REAL interactive element for INP measurement [Osmani]
const clickedSelector = await page.evaluate(() => {
  const candidates = [
    "button:not([disabled]):not([aria-hidden=true])",
    "[role=button]:not([aria-disabled=true])",
    "a.cta, a.btn, a[class*='button']",
    "input[type=submit]",
    "nav a[href]",
    "a[href]:not([href^='#']):not([href^='mailto'])",
  ];
  for (const sel of candidates) {
    const el = document.querySelector(sel);
    if (el) {
      const rect = el.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0 && rect.top < innerHeight * 2) {
        el.scrollIntoView({ block: "center" });
        return sel + (el.textContent ? ` [${el.textContent.slice(0,30).trim()}]` : "");
      }
    }
  }
  return null;
});

if (clickedSelector) {
  const sel = clickedSelector.split(" [")[0];
  await page.waitForTimeout(400);
  try {
    await page.click(sel, { delay: 20 });
    await page.waitForTimeout(1500);
  } catch (e) { /* element may navigate away */ }
} else {
  // Fallback: hover over first heading (some sites have heavy hover handlers)
  await page.evaluate(() => document.querySelector("h1,h2")?.scrollIntoView());
  await page.waitForTimeout(300);
}

// Scroll to trigger lazy elements
await page.evaluate(() => window.scrollBy(0, 600));
await page.waitForTimeout(800);

const data = await page.evaluate(() => ({
  vitals: window.__vitals,
  loaf: window.__loaf,
  longTasks: window.__longTasks,
  softNavs: window.__softNavs,
  directAPI: window.__direct,
  loafError: window.__loaf_err,
  softNavError: window.__softNav_err,
  directError: window.__direct_err,
  navTiming: window.__perfCapture(),   // Navigation + Resource Timing [Grigorik]
  navigationType: performance.getEntriesByType("navigation")[0]?.type,
  clickedCTA: null,  // filled below from Node context
}));
data.clickedCTA = clickedSelector;

writeFileSync(OUT, JSON.stringify(data, null, 2));
await browser.close();
console.log(`wrote ${OUT}, ${data.vitals.length} vitals, ${data.loaf.length} LoAF`);
```

**What LoAF gives you that Long Tasks doesn't** [Osmani]:
- Script-level attribution INSIDE the frame (which function, which script URL)
- `forcedStyleAndLayoutDuration` = forced synchronous reflow isolated
- `renderStart` vs `styleAndLayoutStart` → distinguishes script vs rendering cost
- **LoAF is the correct INP attribution primitive in 2024+.** Long Tasks API is legacy.

---

### D8: Session-Level Flow Trace (MANDATORY for e-commerce / SaaS)

**What:** page-level CWV hides the real user journey [Kadlec].
Users abandon at the slowest page in their path, not at the fastest homepage.

```javascript
// ./scripts/performance/flow_trace.mjs
// Simulates a realistic user flow, captures CWV per hop
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const FLOWS = {
  ecommerce: ["", "/category", "/product", "/cart", "/checkout"],
  content:   ["", "/article", "/article-2", "/subscribe"],
  saas:      ["", "/features", "/pricing", "/signup"],
};
const origin = process.argv[2];
const flow = FLOWS[process.argv[3] || "ecommerce"];

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
await page.emulate(puppeteer.KnownDevices["Moto G Power"]);
await page.emulateNetworkConditions({
  offline: false, downloadThroughput: 1.6 * 1024 * 1024 / 8,
  uploadThroughput: 750 * 1024 / 8, latency: 150,
});  // Slow 4G

const report = [];
for (const path of flow) {
  const url = origin.replace(/\/$/, "") + path;
  const start = Date.now();
  try {
    await page.goto(url, { waitUntil: "networkidle2", timeout: 45000 });
    const metrics = await page.evaluate(() => {
      const nav = performance.getEntriesByType("navigation")[0] || {};
      const paint = performance.getEntriesByType("paint");
      return {
        ttfb: nav.responseStart - nav.requestStart,
        domContentLoaded: nav.domContentLoadedEventEnd,
        load: nav.loadEventEnd,
        fcp: paint.find(p => p.name === "first-contentful-paint")?.startTime,
        transferSize: nav.transferSize,
        bfcacheRestored: nav.type === "back_forward",
      };
    });
    report.push({ url, elapsed_ms: Date.now() - start, metrics });
  } catch (e) {
    report.push({ url, error: String(e) });
  }
}

// Session totals
const totals = report.reduce((acc, r) => {
  if (r.metrics) {
    acc.session_ttfb_sum += r.metrics.ttfb || 0;
    acc.session_transfer_sum += r.metrics.transferSize || 0;
    acc.session_load_sum += r.metrics.load || 0;
  }
  return acc;
}, { session_ttfb_sum: 0, session_transfer_sum: 0, session_load_sum: 0 });

writeFileSync("./audit-data/flow_trace.json",
  JSON.stringify({ flow: report, totals }, null, 2));
await browser.close();
```

**Session-level findings** [Kadlec + SRE book]:
- If cart/checkout LCP > 3s while homepage LCP < 2s → weakest-link rule: users
  abandon at the slow page. **Highest business-impact fix regardless of homepage score.**
- bfcache restore detection: if back-nav is NOT bfcache-restored, that's a
  unique-to-sessions finding invisible to page-level audits.

---

### D9: Bfcache Eligibility (MANDATORY) [Souders gap]

```javascript
// ./scripts/performance/bfcache_probe.mjs
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const browser = await puppeteer.launch({ headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"] });
const page = await browser.newPage();

await page.goto(process.argv[2], { waitUntil: "networkidle2" });
await page.goto("about:blank");
await page.goBack({ waitUntil: "networkidle2" });

const report = await page.evaluate(() => {
  const nav = performance.getEntriesByType("navigation")[0];
  return {
    wasRestoredFromBfcache: nav?.type === "back_forward" && (nav.transferSize || 0) === 0,
    navType: nav?.type,
    transferSize: nav?.transferSize,
  };
});

// Known bfcache blockers (static analysis of HTML)
const html = await page.content();
const blockers = [];
if (/unload\s*=/.test(html)) blockers.push("unload_handler");
if (/Cache-Control.*no-store/i.test(html)) blockers.push("no_store_declared_inline");
if (/navigator\.connect/.test(html)) blockers.push("device_apis_in_use");

writeFileSync("./audit-data/bfcache.json",
  JSON.stringify({ ...report, heuristic_blockers: blockers }, null, 2));
await browser.close();
```

**Known bfcache killers** (must NOT be present):
- `Cache-Control: no-store` on the main document
- `unload` event handler (use `pagehide` instead)
- `window.opener` cross-origin + not explicitly cleared
- IndexedDB transaction open on pagehide
- In-flight fetch with no cleanup

**[Souders]** bfcache hit rate > 10% typically = +5-15% session CWV improvement.
Single highest-ROI free win on many sites. v3 missed this entirely.

---

### D10: Service Worker + App-Shell + Cache Quota [Hempenius, Keith, Grigsby]

```javascript
// ./scripts/performance/sw_probe.mjs
import puppeteer from "puppeteer";
import { writeFileSync } from "fs";

const browser = await puppeteer.launch({ headless: "new",
  args: ["--no-sandbox"] });
const page = await browser.newPage();
await page.goto(process.argv[2], { waitUntil: "networkidle2" });

const swInfo = await page.evaluate(async () => {
  if (!("serviceWorker" in navigator)) return { supported: false };
  const regs = await navigator.serviceWorker.getRegistrations();
  const out = {
    supported: true, registered: regs.length > 0,
    scopes: regs.map(r => r.scope),
    activation_state: regs[0]?.active?.state,
  };

  // Cache Storage quota + usage [Hempenius]
  if (navigator.storage?.estimate) {
    try {
      const est = await navigator.storage.estimate();
      out.storage = {
        quota_bytes: est.quota,
        usage_bytes: est.usage,
        usage_pct: est.quota ? (est.usage / est.quota) * 100 : null,
        cache_breakdown: est.usageDetails || null,
      };
    } catch (e) {}
  }

  // Cache Storage API: enumerate caches + first entries (app-shell detection)
  try {
    const names = await caches.keys();
    const breakdown = [];
    for (const n of names.slice(0, 5)) {
      const c = await caches.open(n);
      const reqs = await c.keys();
      breakdown.push({
        name: n, entry_count: reqs.length,
        sample_urls: reqs.slice(0, 5).map(r => r.url),
      });
    }
    out.caches = breakdown;
    // App-shell pattern: cache containing HTML shell URLs + core CSS/JS [Grigsby]
    out.app_shell_detected = breakdown.some(b =>
      b.sample_urls.some(u => /\/$|index\.html|shell/.test(u)) &&
      b.sample_urls.some(u => /\.css$|\.js$/.test(u)));
  } catch (e) { out.caches_err = String(e); }

  // Fetch SW script and parse (dual detection: workbox symbols + regex)
  if (regs[0]?.active?.scriptURL) {
    try {
      const r = await fetch(regs[0].active.scriptURL);
      const src = await r.text();
      out.sw_size = src.length;
      out.sw_url = regs[0].active.scriptURL;

      // Workbox detection — multi-layer fallback for minified SWs [Hempenius]
      // Level 1: explicit workbox tokens (source / debug builds)
      // Level 2: `__WB_MANIFEST` / `__WB_DISABLE_DEV_LOGS` build constants (always present post-build)
      // Level 3: `importScripts('.../workbox-*.js')` CDN reference
      // Level 4: known build-artifact filenames (Workbox InjectManifest / GenerateSW output)
      // Level 5: namespace sniff via runtime global `workbox` / `self.workbox`
      //          (requires executing SW — do via client.postMessage probe below)
      const workboxImportScripts =
        /importScripts\s*\(\s*["'][^"']*workbox-[a-z0-9.]+\.js["']/i.test(src);
      const workboxBuildArtifacts =
        /(?:service-worker\.js|sw\.js|workbox-[a-f0-9]{8}\.js|workbox-sw\.[a-z0-9.]+\.js)$/
          .test(regs[0].active.scriptURL);
      const workboxTokens =
        /workbox[-_]/i.test(src) ||
        /__WB_MANIFEST/.test(src) ||
        /__WB_DISABLE_DEV_LOGS/.test(src) ||
        /WorkboxError/.test(src);
      // Namespace sniff (runtime) — asks the controlling SW if `workbox` global exists
      let workboxNamespace = null;
      try {
        if (navigator.serviceWorker.controller) {
          workboxNamespace = await new Promise((resolve) => {
            const ch = new MessageChannel();
            const timer = setTimeout(() => resolve(null), 500);
            ch.port1.onmessage = (e) => { clearTimeout(timer); resolve(!!e.data?.has_workbox); };
            navigator.serviceWorker.controller.postMessage(
              { type: "__AUDIT_WORKBOX_PROBE__" }, [ch.port2]
            );
          });
        }
      } catch (e) { /* SW doesn't handle the probe — inconclusive */ }

      out.workbox = {
        detected: workboxTokens || workboxImportScripts || workboxBuildArtifacts || !!workboxNamespace,
        detection_method: workboxTokens ? "tokens"
          : workboxImportScripts ? "importScripts"
          : workboxBuildArtifacts ? "build-artifact"
          : workboxNamespace ? "runtime-namespace"
          : "none",
        confidence: workboxTokens ? "high"
          : workboxNamespace ? "high"
          : workboxImportScripts ? "medium"
          : workboxBuildArtifacts ? "low"
          : "none",
        precacheAndRoute: /precacheAndRoute|\.P\(|__WB_MANIFEST/.test(src),
        registerRoute: /registerRoute|\.R\(/.test(src),
        strategies: {
          CacheFirst: /CacheFirst\b|cache-first|\bCF\b/.test(src),
          NetworkFirst: /NetworkFirst\b|network-first|\bNF\b/.test(src),
          StaleWhileRevalidate: /StaleWhileRevalidate\b|stale-while-revalidate|\bSWR\b/.test(src),
          NetworkOnly: /NetworkOnly\b/.test(src),
          CacheOnly: /CacheOnly\b/.test(src),
        },
      };

      // Regex fallback for hand-written SWs
      out.patterns = {
        cache_first: /caches\.match.*then.*\|\|.*fetch/s.test(src),
        network_first: /fetch.*catch.*caches\.match/s.test(src),
        stale_while_revalidate: /caches\.match.*\&\&.*fetch.*\.then.*cache\.put/s.test(src),
        navigation_preload_registered: /navigationPreload\.enable/.test(src),
        navigation_preload_consumed: /preloadResponse/.test(src),
        preload_activated_correctly:
          /navigationPreload\.enable/.test(src) &&
          /activate.*waitUntil/.test(src) &&
          /preloadResponse/.test(src),
        clients_claim: /clients\.claim|self\.clients\.claim/.test(src),
        skip_waiting: /skipWaiting/.test(src),
        // Background Sync / Background Fetch [Hempenius — web.dev]
        background_sync:
          /self\.addEventListener\(['"]sync['"]|SyncManager|registration\.sync\.register/.test(src),
        background_fetch:
          /self\.addEventListener\(['"]backgroundfetch/.test(src) ||
          /registration\.backgroundFetch/.test(src),
        periodic_sync: /self\.addEventListener\(['"]periodicsync/.test(src),
        // Compression Streams API client-side [Hempenius]
        compression_streams: /CompressionStream\(|DecompressionStream\(/.test(src),
      };
    } catch (e) { out.parse_err = String(e); }
  }
  return out;
});

writeFileSync("./audit-data/sw.json", JSON.stringify(swInfo, null, 2));
await browser.close();
```

**Analysis rules:**
- **Navigation Preload correctness** [Hempenius]: registered in `activate` but
  `preloadResponse` never consumed in `fetch` handler = broken. Both flags
  (`navigation_preload_registered` AND `navigation_preload_consumed`) must be
  true, otherwise 🟡 "preload configured but not used".
- **Cache Storage quota check** [Hempenius]: `usage_pct` > 60% on Safari
  (1GB hard cap) = 🟠 eviction risk. On Chrome quotas are dynamic but
  aggressive eviction triggers above ~60% of estimated quota.
- **App-shell pattern** [Grigsby]: `app_shell_detected=true` + SPA navigation
  = mature offline strategy. Missing + PWA manifest present = 🟡 opportunity.
- **`skipWaiting` without `clients.claim`** → new SW activates but doesn't
  control existing tabs → stale content for active sessions = 🟡.

**Decision matrix** [Keith — Going Offline, Hempenius — web.dev]:
| Resource type | Recommended SW strategy |
|---|---|
| HTML shell | network-first with timeout, cache fallback (SWR alt: 2s budget) |
| Static JS/CSS (hashed) | cache-first (immutable) |
| API JSON (user-specific) | network-first; don't cache |
| API JSON (public, changes slowly) | stale-while-revalidate with `caches.put` on background fetch |
| Images | cache-first with expiration (100 entries, 30 days) |

If SW registered but no `navigationPreload` used + SW has any startup cost →
🟡 missed optimization (navigationPreload parallelizes request with SW boot).

---

### D11: Third-Party Resilience Probe [Nygard — Release It!]

**What:** what happens if third-party X hangs for 30s?

```bash
# ./scripts/performance/third_party_resilience.sh
# Extract third-party origins from lighthouse, then simulate hang
python3 - <<'PY'
import json, os
lh_files = [f for f in os.listdir("./audit-data/lighthouse/")
            if f.endswith(".parsed.json")]
origins = set()
for f in lh_files:
    d = json.load(open(f"./audit-data/lighthouse/{f}"))
    for tp in d.get("third_party", []):
        ent = tp.get("entity") or ""
        origins.add(ent)
json.dump(sorted(origins), open("./audit-data/third_party_origins.json", "w"), indent=2)
PY
```

**Per third-party script, static-analysis classification:**
- **Position in HTML:** in `<head>` (high blast-radius) vs end of `<body>`
- **async / defer present?** Absence + `<head>` position = 🔴
- **`<script blocking="render">`** deliberately blocks — should be rare and justified
- **Can be iframed + sandboxed?** (Souders — Even Faster Web Sites Ch.13)
- **Timeout wrapper**: is there a JS timeout around `addEventListener('load', ...)`?
- **Fallback UX:** does the feature degrade if the script never loads?

**Circuit breaker equivalents for frontend:**
- `AbortController` with timeout on `fetch` calls
- `loading="lazy"` on iframes containing third-party widgets
- Fragment isolation: render third-party content in iframes so main thread is unaffected

---

### D12: Server-Side TTFB Decomposition [Gregg + Kleppmann]

**What:** TTFB > 800ms = server-side work. Static audit can't access server,
but can generate hypotheses.

**`Server-Timing` header parsing** (already in D4):
- `db;dur=53` → database time
- `cache;dur=0` → cache miss/hit
- `render;dur=85` → SSR render time
- `edge;dur=12` → edge processing

**USE method hypothesis** [Gregg — Systems Performance]:
For each resource class, check:
- **Utilization:** is it saturated?
- **Saturation:** is there queue?
- **Errors:** any failure count?

Static proxies we *can* check:
- Repeated requests to same endpoint in flow trace (D8) → N+1 signal [Kleppmann]
- TTFB variance across multiple probes → backend thrashing signal
- TTFB disproportionately high on dynamic pages vs static → cache miss pattern
- HTTP 500/502/503 visible in flow trace → saturation signal

**[Kleppmann] Common TTFB root causes** to flag as hypotheses (not conclusions):
1. N+1 query in product listings (repeated DB calls per item)
2. Missing index on frequent filter
3. No caching layer (Redis/Memcached)
4. Synchronous third-party API calls on render path
5. Cold cache / cold serverless function (common on Vercel/Netlify free tiers)

---

### D13: Competitor Benchmarks (MANDATORY — ≥1, ideally 3)

Run D1-D2 for 1-3 competitors. Used in Phase 3 to derive **contextual budgets**
instead of hard-coded targets [Kadlec, Souders critique].

---

### D14: RUM Payload Ingest (IF `rum_endpoint` provided)

If the site already has web-vitals RUM deployed, ingest last 7-28d of payloads.
Real field data beats CrUX for fresh deploys.

---

### Phase 1 Output

`./audit-data/collection-log.json`:
```json
{
  "target_url": "...",
  "auto_detected": { "site_type": "...", "scale": "...",
                     "stack": "...", "competitors": [...] },
  "environment": { "chrome_found": true, "lighthouse_version": "...",
                   "puppeteer_available": true },
  "collection_log": [
    { "id": "D1", "status": "complete|partial|failed",
      "method": "lighthouse_cli|psi_api|html_fallback",
      "urls_covered": [...], "notes": "..." }
  ],
  "waf_blocked": true|false,
  "crux_data_available": true|false,
  "crux_traffic_sufficient": true|false,
  "session_trace_captured": true|false,
  "bfcache_probe_ran": true|false,
  "total_bash_calls": N,
  "data_gaps": [...]
}
```

---

========================================================================
# PHASE 2: ANALYSIS
========================================================================

> **Goal:** Read `./audit-data/*.json`, produce findings with severity,
> business impact, concrete fix, savings estimate.
> **Output:** `./audit-findings/*.json` — one file per block.

## Execution Rules

1. **Every finding must include:**
   - `severity`: 🔴 Critical / 🟠 High / 🟡 Medium / 🟢 Low / ℹ️ Info
   - `metric_impact`: specific CWV + delta (`LCP -400ms`, `INP -80ms`)
   - `user_impact`: what 50th vs 99th percentile user experiences
   - `fix`: config / code / tag — not "improve"
   - `savings`: ms / KB / score-points with basis
   - `business_impact`: per-industry conversion formula (see below)
   - `effort`: 🟢 <1h / 🟡 1 day / 🔴 week+
   - `confidence`: High / Medium / Low

2. **[Everts — Time Is Money] Per-industry conversion coefficients with cited sources.**
   Do NOT use universal 0.2-0.6%. Where a public number exists, cite it.
   Where not, mark `(directional)` explicitly.

   | Industry | Signal | Range | Source / Citation |
   |---|---|---|---|
   | Mass retail e-commerce | 1s faster mobile LCP → conversion | +2% / 1s (≈ +0.2% per 100ms) | Deloitte "Milliseconds Make Millions" 2020 (study of 37 retailers) |
   | Travel booking | 100ms faster page load → conversion | +7-8% / 1s (≈ +0.7% per 100ms) | Google/SOASTA Akamai retail report 2017 (aggregate) |
   | Luxury / high-AOV | speed → conversion | `(directional)` — public data sparse; assume lower elasticity than mass retail due to considered purchases | industry heuristic, no public SOASTA-grade study |
   | News / media (ad) | page latency → session depth + ad impressions | −1s load time ≈ +2-5% pageviews (`(directional)` mid-range) | Financial Times historical A/B (2016), The Telegraph (2018) |
   | SaaS signup / trial | load time → trial conversion | Pinterest: −40% perceived wait → +15% SEO traffic + signups (2017); `(directional)` mid-single-digit per 100ms | Pinterest engineering blog "Driving user growth with performance improvements" (2017) |
   | Financial services | load time → form-completion rate | +0.2-0.4% per 100ms `(directional)` | aggregate industry reports (no single authoritative study) |
   | Gov / free service | N/A for conversion | use bounce rate + task-completion rate instead | GOV.UK performance manual |
   | B2B lead-gen | form-completion per load time | `(directional)` — depends on lead value × volume | no public benchmark comparable to retail |

   **Rules when applying:**
   - Always show range, never single point estimate
   - Tag `(directional)` when source is indirect
   - Compute TWO scenarios per finding: realistic (midpoint) + stretch (upper bound)
   - If neither citation nor industry derivable → use `(no benchmark)` and express only as ordinal ranking, not %

3. **[SRE book] p75 AND tail:**
   Report `lcp_p75`, `lcp_p95`, `lcp_p99` if CrUX history available. Flag
   where p99 > 3× p75 — tail users have broken experience.

4. **[Kadlec] Session-level over page-level — quantitative weighting:**
   The weakest page in the user journey caps the business outcome. Sort
   findings by **session impact**, not by page-level severity. Use:

   ```
   impact_score = frequency × conversion_proximity × tail_weight
                  × engagement_weight × severity_ordinal
   ```

   | Factor | How to compute | Source |
   |---|---|---|
   | `frequency` | Share of sessions that hit the page. From analytics if available; otherwise funnel position proxy: entry=1.0, category=0.6, product=0.4, cart=0.2, checkout=0.15 | own analytics → D8 flow |
   | `conversion_proximity` | Distance to monetary outcome. Checkout=1.0, cart=0.9, product=0.7, category=0.5, content=0.3, landing=0.2, admin/acct=0.1 | Kadlec "Meeting Performance Budgets" |
   | `tail_weight` | 1.0 if issue hits p75+; 1.5 if issue only manifests at p95; 2.0 if only at p99 (SRE book — tail users are the churn pool) | D6 CrUX history distribution |
   | `engagement_weight` | Time-on-page normalized. `log(1 + median_seconds_on_page / 30)`. A 3-min reading page (≈1.9) weights heavier than a 10-sec 404 (≈0.1). Without analytics, use: reading=1.5, form=1.2, listing=0.8, error/404=0.2 | own analytics; Kadlec — session over page |
   | `severity_ordinal` | 🔴=8, 🟠=4, 🟡=2, 🟢=1, ℹ️=0 | A.1 matrix |

   **Tie-breaker:** when two findings score equal, prefer the one with lower
   fix effort (see Phase 3 effort estimate).

   **Example:** A 🟡 CLS on `/checkout` (0.15 × 1.0 × 1.0 × 2) = **0.30** beats
   a 🔴 CLS on `/blog` (0.10 × 0.3 × 1.0 × 8) = **0.24** — because the blog
   shift doesn't cost money. This is the whole point of Kadlec's framing.

   Phase 3 strategy files MUST emit `impact_score` per finding; Phase 4 report
   sorts the "Top Findings" list by it, not by raw severity.

---

## Block A: CWV Decomposition

### A.1 CWV Matrix (MANDATORY OUTPUT TABLE)

| Metric | Threshold | Home field | Home lab | Category field | Category lab | Detail field | Detail lab | p75 | p95 | p99 |
|---|---|---|---|---|---|---|---|---|---|---|
| LCP | ≤2.5/≤4/>4 | | | | | | | | | |
| INP | ≤200/≤500/>500 | | | | | | | | | |
| CLS | ≤0.1/≤0.25/>0.25 | | | | | | | | | |
| FCP | ≤1.8/≤3/>3 | | | | | | | | | |
| TTFB | ≤800/≤1800/>1800 | | | | | | | | | |
| SI | ≤3.4/≤5.8/>5.8 | | | | | | | | | |
| TBT | ≤200/≤600/>600 | | | | | | | | | |

### A.2 LCP Waterfall (MANDATORY)

| Sub-part | Description | Actual | Target | Fix |
|---|---|---|---|---|
| TTFB | Time to first byte | | < 800ms | See Block F |
| Resource load delay | TTFB → LCP request start | | ~0 | preload / fetchpriority |
| Resource load duration | LCP resource download | | depends | format, size, CDN |
| Element render delay | Resource ready → paint | | ~0 | inline CSS, avoid bg-image |

**TTFB decomposition** (from D5 curl timing + D4 Server-Timing):
| Phase | Measured ms | Note |
|---|---|---|
| DNS | | preconnect/dns-prefetch? |
| TCP | | 0-RTT resumption? |
| TLS | | TLS 1.3? |
| Server processing | | Server-Timing: db=X, render=Y |
| Mobile RRC wake-up estimate | 100-2000ms on 4G | added only for cold-visit field TTFB gap |

**initcwnd-based RTT math for above-fold delivery** [Grigorik — HPBN, modernized]:

TCP initcwnd floor = **10 segments (IW10 ≈ 14.6 KB)** — RFC 6928 standard since 2013.
However, many modern hosts have upgraded:
- **Linux kernel ≥ 4.19 (default) & Google fleet** frequently ship `IW20` or `IW30`
  (≈ 29.2 KB or 43.8 KB in first RTT). [Grigorik — "TCP Congestion Control Defaults",
  Linux `tcp_slow_start_after_idle`, kernel 4.19 changelog]
- **Cloudflare Argo / Fastly** negotiate BBR with effective `IW` up to 40–60 segments
  after pacing warms.
- Fallback assumption when unknown: **IW10 (14.6 KB)** — conservative.

Detection: `sysctl net.ipv4.tcp_init_cwnd` on origin if shell access; otherwise
probe via `curl -w '%{size_download} %{time_starttransfer}\n'` across a warm
connection vs cold (`--resolve` to bypass DNS) — a sharp step at ~14.6 KB vs
~29.2 KB reveals IW10 vs IW20.

First paint needs: HTML ≤ first byte of critical CSS ≤ first critical image.

```
# Pick initcwnd_bytes from the table; default 14600 if unknown.
IW = {IW10: 14600, IW20: 29200, IW30: 43800, IW40: 58400}
initcwnd_bytes = IW.get(detected_iw, 14600)

critical_bytes_to_paint = html_head_bytes + critical_css_bytes + (LCP image up to first paint trigger)
rtts_needed = max(1, ceil(critical_bytes_to_paint / initcwnd_bytes))  # on cold connection
lcp_network_floor_ms = rtts_needed × measured_rtt_ms + TLS_handshake_ms
```

If `lcp_network_floor_ms` > measured field LCP → measurement anomaly (or IW larger than assumed).
If `lcp_network_floor_ms` ≈ measured LCP → **network-bound, optimize bytes**.
If `lcp_network_floor_ms` << measured LCP → **compute/render-bound**, not network.

This distinguishes "optimize images" from "optimize JS" with math, not guesswork.

**Congestion control note** [Grigorik]: CDNs (Cloudflare, Fastly) default to
**BBR**; many origins still use **Cubic**. BBR recovers faster from packet loss
on mobile → 10-30% better throughput under 2%+ loss. If audit target is
mobile-dominant and TTFB slow → check origin `sysctl net.ipv4.tcp_congestion_control`.

**DNS lookup count** [Souders — HPWS rule #9]:
From Lighthouse `network-requests` group by `Host`. Unique hosts = DNS lookups.
Each first-contact host adds 1 RTT (DNS) + 1 RTT (TCP) + 1 RTT (TLS) = 3× RTT
unless preconnect/dns-prefetch deployed.
> 4 unique hosts in critical path = 🟡, > 8 = 🟠.

**Souders HPWS 14-Rule Audit Checklist (completeness)** [Souders — High Performance Web Sites, 2007 — still applicable]:

Most rules are modernized in later blocks; these four are often missed by modern audits
and belong in this block explicitly:

| # | Rule | Modern relevance | Detection | Verdict |
|---|---|---|---|---|
| **#1** | Make fewer HTTP requests | Still true on H/1; on H/2+ consolidation of *tiny* files still helps (TLS overhead per origin) | D3 inventory count per origin | > 80 requests to same origin = 🟡 |
| **#2** | Use a Content Delivery Network | Still foundational — origin-only serving from one region puts p75 latency at RTT + origin compute, no geo amortization | D4 headers: `Server`, `CF-Ray`, `X-Served-By`, `X-Amz-Cf-Pop`, `X-Cache` → presence of CDN header; absence + global audience = 🟠 | |
| **#5** | Put stylesheets at the top | Still the rule — stylesheets in `<body>` delay render. Exception: CSS-in-JS loaded async is OK if paired with `critical-css` inline | D3: every `<link rel="stylesheet">` is under `<head>` | one in `<body>` = 🟠 |
| **#6** | Put scripts at the bottom | **Modernized:** prefer `<script defer>` in `<head>` (Souders later correction, Hempenius). Legacy rule: if no `defer/async`, script tag after content. Blocker: `<script>` in `<head>` without `async`/`defer`/`type=module` | D3: scan `<head>` for blocking scripts | any blocker in `<head>` = 🟠 |
| **#9** | Reduce DNS lookups | — | above table | — |
| **#10** | Minify JavaScript (and CSS, HTML) | Still applies in 2026 — many Wordpress/Joomla sites ship un-minified admin-injected JS; dev-mode builds leaked to prod | Lighthouse `unminified-javascript` + `unminified-css`; sniff for readable identifiers in top JS files | > 5KB unminified JS on critical path = 🟡 |
| **#11** | Avoid redirects (YSlow) | Still critical — each redirect adds RTT + TLS negotiation on new hostnames. Marketing stacks pile 3-5 redirects on landing URLs | D7 `navTiming.resources` where `redirect > 0` + D2 PSI `network-requests` chain | ≥ 2 redirects on landing = 🟠; ≥ 3 = 🔴 |
| **#13** | Eliminate duplicate scripts | Still hits — same library bundled twice (jQuery global + React-internal, moment + dayjs, different React versions from different CMS plugins) | Lighthouse `duplicated-javascript` audit | any duplicate ≥ 5KB = 🟠 |

**Why call these out:** Rules #6/#7/#10 are the ones modern audits assume are
"long solved" but still fail frequently on legacy-CMS sites, WordPress plugins,
and marketing landing pages shipped via external platforms (Instapage, Unbounce).

> Block B covers #10 in more depth for JS; Block G covers #14 (no ETag conflicts) via cache-control analysis.

### A.3 INP Attribution via LoAF (MANDATORY when D7 ran)

From `./audit-data/attribution.json`:
- Worst LoAF frame: duration, blockingDuration, script attribution
- Forced synchronous reflow detected (`forcedStyleAndLayoutDuration` > 50ms) → 🟠
- Interaction-to-paint breakdown (input delay / processing / presentation)

**TBT is NOT INP.** TBT = sum of long-task excess. INP = worst single interaction.
**[Osmani]** Long Animation Frames API is the correct attribution primitive.

### A.4 CLS Attribution

From `./audit-data/lighthouse/*.parsed.json` `cls_elements`:
- Exact selector + shift score per element
- Root cause classification:
  - image without `width`+`height`: 🟠
  - font-induced (FOIT → FOUT): 🟡
  - late-injected ad / banner: 🔴
  - cookie consent push-down: 🟠
- **[Pollard]** Identify TOP contributor, don't list all possible causes.

---

## Block B: JavaScript Cost

### B.1 JS Budget — Contextual (MANDATORY TABLE)

**[Kadlec + Souders]** Budget = function of competitor p25, NOT hard-coded.

| Metric | Our actual | Competitor p25 | Competitor median | Industry p25 | Target | Verdict |
|---|---|---|---|---|---|---|
| Total JS gzip | | | | | competitor p25 | |
| First-party JS gzip | | | | | | |
| Third-party JS gzip | | | | | | |
| Main-thread JS time | | | | | | |

Budget = "be at or below competitor p25 in our vertical." If competitor-p25 is
terrible, choose best-in-class reference site in same industry.

**Budget derivation fallback cascade** [Souders + Kadlec — when competitor sample is thin]:

Phase 1 must emit `./audit-data/budget_source.json` declaring which tier was used.

| Tier | Condition | Source | Example target |
|---|---|---|---|
| **T1 — Competitor p25** (preferred) | ≥ 5 competitors in same vertical with CrUX data available via PSI | compute p25 across competitor set from PSI runs in D2 | Total JS gzip ≤ `min(competitor_JS_gzip)` p25 |
| **T2 — Best-in-class reference** | 1–4 competitors with data, or all competitors perform poorly (>50% POOR on any metric) | pick best single competitor site in vertical as reference | Copy the leader's values minus 10% stretch |
| **T3 — Industry p25 (CrUX BigQuery)** | No per-competitor CrUX, but vertical is represented in CrUX BQ cohort | BigQuery `chrome-ux-report.materialized.device_country_summary` filtered by `rank` bucket matching industry | p25 of that rank bucket |
| **T4 — web.dev reference budget** | No competitor data at all; new site, obscure vertical | web.dev performance-budgets guidance: 170KB JS gzip, 250KB CSS gzip, 500KB images, 100ms TBT on mid-range mobile ([web.dev/performance-budgets-101](https://web.dev/articles/performance-budgets-101)) | hard caps labeled `reference_budget` |
| **T5 — Core Web Vitals Good thresholds** | Last resort | LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1, TTFB ≤ 800ms p75 mobile | from CWV documentation |

**Cascade logic in Phase 2:**
```python
def derive_budget(competitors_with_data, industry_bq_available, vertical):
    if len(competitors_with_data) >= 5:
        return {"tier": "T1", "values": p25(competitors_with_data)}
    if 1 <= len(competitors_with_data) <= 4:
        best = min(competitors_with_data, key=lambda c: c["total_JS_gzip"])
        return {"tier": "T2", "values": {k: v * 0.9 for k, v in best.items()}}
    if industry_bq_available:
        return {"tier": "T3", "values": crux_bigquery_p25(vertical)}
    return {"tier": "T4", "values": WEB_DEV_REFERENCE_BUDGET}
```

Each finding in Phase 4 report must state which tier fed its target (prevents
silently applying a generic 170KB budget to a site whose peers ship 80KB).

### B.2 Framework Baseline Separation

From D3 detection: framework adds X KB non-reducible. Application JS = total − baseline.
**Only application JS is directly optimizable.** Framework JS → choose lighter or reduce features.

### B.3 V8 Code Cache Rules [Osmani — corrected from v3]

V8 caches compiled bytecode when ALL of:
- Script URL unchanged between visits
- Script content unchanged (ETag match)
- `Cache-Control` allows caching (not `no-store`)
- Script > 1KiB

**If JS files have `Cache-Control: no-store`** → every visit re-parses.
On median Android, 500KB JS re-parse ≈ 500-1000ms CPU per visit.

### B.4 Import-on-Interaction Detection [Osmani — Learning JS Design Patterns, 2023]

**Source-level signal:** grep HTML/JS for `addEventListener(...)` → `import(...)` inside handler.

**Minified / production detection** — most real audits hit minified bundles, so rely
on the bundler's chunk-URL fingerprint and runtime loader calls:

| Bundler | Runtime loader call | Chunk URL pattern | Detection grep |
|---|---|---|---|
| **webpack 4/5** | `__webpack_require__.e(chunkId)` then `.then(__webpack_require__.bind(null,id))` | `<publicPath>/<chunkId>.<contenthash>.js` (or named `[name].[contenthash].js`) | `__webpack_require__\.e\(` in main chunk; `/static/chunks/\d+-[a-f0-9]+\.js` in Network |
| **Next.js (webpack)** | Same as webpack + `__next_f` | `/_next/static/chunks/*.js`, `pages/*.js`, `app/*.js` | `/_next/static/chunks/` in Network + grep `__next_f` |
| **Vite (dev+prod)** | `import(/* @vite-ignore */ 'url')` compiled to `__vitePreload()` | `/assets/[name]-[hash].js` (default `assetsDir`) | `__vitePreload\(` in main chunk; `/assets/.*-[a-f0-9]{8}\.js` |
| **Rollup** | Plain native `import('chunkUrl.js')` | `chunk-[hash].js` or `manualChunks` names | `import\(['"]\./chunk-` |
| **esbuild** | Plain native `import('./chunk-XXX.js')` | `chunk-[hash].js` or configured `chunkNames` | `import\(['"]\.\/chunk-` |
| **Parcel 2** | `require(parcelRequireXXX).resolve(id).then(...)` | `<hash>.js` beside main | `parcelRequire` in bundle |
| **Turbopack / Next 14+** | `__turbopack_import__` / `T.r(...)` | `/_next/static/chunks/*.js` (similar shape) | grep `__turbopack_` |
| **SvelteKit** | Vite-based | `/_app/immutable/chunks/[name].[hash].js` | `/immutable/chunks/` in Network |
| **Astro (Vite+ESM)** | `<astro-island>` + `import()` via islands loader | `/_astro/*.<hash>.js` | `/_astro/` + `<astro-island`|
| **Nuxt 3 (Vite)** | `import()` via `__nuxt_component_` | `/_nuxt/*.[hash].js` | `/_nuxt/` |

**Scoring rule:**
- ≥3 chunks loaded *only* after user interaction (click / scroll / hover past threshold) → ✅ import-on-interaction confirmed
- 0 chunks after interaction + > 200KB JS evaluated at load → 🟡 candidate
- Evidence via `navTiming.resources` (from D7): filter `r.startTime > firstInteractionTime` AND `initiatorType === "script"` AND URL matches bundler fingerprint above

**Integration with D7 output:**
```python
# In parse step
first_interaction = min((v["value"] for v in vitals if v["name"] == "INP"), default=None)
if first_interaction:
    lazy_chunks = [r for r in resources
                   if r["initiatorType"] == "script"
                   and r["startTime"] > first_interaction]
    verdict = "import_on_interaction" if len(lazy_chunks) >= 3 else "static_bundle"
```

### B.5 Unused JS + CSS

Top 10 offenders from Lighthouse `unused-javascript` + `unused-css-rules`.
Savings = `wastedBytes` per file.

### B.6 JS-as-Inequality Framing [Wagner — Responsible JS]

Median Android in emerging markets ≈ 4-6× slower CPU than developer laptop.
For every 100KB JS gzipped:
- Developer MacBook: ~50-100ms parse
- Mid-range Android (Moto G): ~300-500ms parse
- Low-end Android (Android Go): ~700-1500ms parse

State this explicitly for JS budget findings. Performance is distribution, not average.

---

## Block C: Image Pipeline

### C.1 Image Audit (MANDATORY TABLE)

Top 10 images by transfer size:
| # | URL | Format | Transfer | Displayed | Decoded size | Could be | Savings | lazy | fetchpriority |
|---|---|---|---|---|---|---|---|---|---|

### C.2 Image CDN Detection

URL patterns → CDN identification → auto-negotiation capability check
(serve `Accept: image/avif` vs `Accept: image/webp` → different bytes?)

### C.3 Decode Cost [Bendell/Kadlec/Weiss — High Performance Images]

**Transfer size ≠ total cost.** AVIF can be 30% smaller than WebP but 2-3×
slower to decode on low-end ARM. For hero/LCP on mobile, this matters.

Rule:
- **Above-fold LCP image on mobile:** WebP generally wins (fast decode + small)
- **Below-fold / progressive:** AVIF wins (best compression, decode cost hidden)
- **Photos with >1MP:** AVIF > WebP > JPEG (by 30-50%)
- **Screenshots / graphics with flat regions:** PNG or WebP lossless

### C.4 LCP Image Optimization (6-point check)

- [ ] `fetchpriority="high"` present?
- [ ] `<link rel="preload" as="image" imagesrcset="..." fetchpriority="high">`?
- [ ] NOT `loading="lazy"` (anti-pattern for LCP)
- [ ] Format optimal for viewport + device?
- [ ] Sized correctly (displayed 400px × DPR=2 = serve 800px wide)?
- [ ] Same origin OR preconnected CDN?

### C.5 Responsive Images Quality

- `srcset` + `sizes` present?
- `sizes` uses viewport math, not hardcoded px?
- `<picture>` with format variants?

### C.6 Modern Formats (2026 reality)

- **WebP**: universal support (Chrome/Edge/Firefox/Safari 14+/Android/iOS 14+) — **safe default**
- **AVIF**: Chrome 85+, Edge 121+, Firefox 93+, Safari 16.4+. Best compression for photos. Decoder cost on low-end ARM = 2-3× WebP.
- **JPEG-XL**: **removed from Chrome in 2023** (Chromium bug 1178058), not restored as of 2026.
  Safari 17+ supports natively. Firefox behind flag.
  **Rule: do NOT recommend JXL as primary format for web delivery until Chrome restores support.**
  Optional `<picture>` progressive enhancement for Safari-dominant audiences only.
- **PNG**: lossless; large. Use for UI chrome, icons that can't be SVG.
- **SVG**: icons/logos, infinite scale, smallest for geometric content.

**Format negotiation strategy:**
Serve `.avif` to browsers sending `Accept: image/avif`, fall back to `.webp`,
fall back to `.jpg`. Cloudflare Polish, Cloudinary, imgix do this automatically —
detect via `Vary: Accept` on image CDN responses.

### C.7 Font Subsetting (MANDATORY check) [Wagner — WPiA]

- `unicode-range` present in `@font-face`?
  - If site is primarily Latin but font includes full Cyrillic + CJK → potential 60-90% savings
  - Split into subsets per script; browser downloads only needed glyphs
- Preloaded fonts with `crossorigin` attribute? (absence = double-fetch bug)
- Self-hosted vs Google Fonts? (self-hosted preferred for DNS/TCP/TLS savings)

---

## Block D: Caching, Compression, Delivery

### D.1 Cache Strategy Table (MANDATORY)

From D4 asset-level headers:
| Resource | Cache-Control | Immutable? | Hashed? | SWR? | Verdict |
|---|---|---|---|---|---|
| HTML | | N/A | N/A | desired | |
| CSS hashed | | | | | |
| JS hashed | | | | | |
| Images | | | | | |
| Fonts | | | | | |

**Immutable prerequisite check** [Hempenius]:
Filename hashed (`app.a1b2c3.js`) → `immutable` safe.
Filename NOT hashed → `immutable` STUCKS users with stale asset → 🔴.

### D.2 Compression

- `br` (Brotli) — typical
- `zstd` [Hempenius] — Chrome 123+, ~10-20% better on text than Brotli
- `gzip` only → 🟡 switch to Brotli
- None on text assets → 🔴

### D.3 HTTP Protocol

- HTTP/2 default
- HTTP/3 (QUIC) — benefit under packet loss > 1-2% [Grigorik]
- **Connection coalescing** [Pollard] — single H/2 connection serves multiple
  origins sharing cert + IP. Check: assets on different subdomains (CDN.site.com,
  img.site.com) with same cert? If yes, no penalty to using separate hosts.
- **HPACK header weight** [Ludin] — repeated cookies, oversized CSP headers
  cost real bytes per request. Sum Cookie bytes × RPS.

### D.4 Resource Hints Decision Tree

| Situation | Correct hint |
|---|---|
| 3rd-party origin for critical resource | `preconnect` |
| 3rd-party origin, not critical | `dns-prefetch` |
| Critical known URL (LCP image, font) | `preload` |
| ES module | `modulepreload` |
| Likely next navigation | `prefetch` |
| Full next page | Speculation Rules |

Anti-patterns:
- preconnect > 4 origins: 🟡
- preload unused: 🟠
- lazy on LCP image: 🔴
- fetchpriority=high on > 2 images: 🟡 (unless ALL are legitimate LCP candidates [Hempenius — relaxed from v3])
- preload font without `crossorigin` = 🔴 (double-fetch)

### D.5 Early Hints (103) [Grigorik]

**When it helps:**
- Cacheable non-personalized critical subresources (CSS, hero image)
- Backend with measurable render time (>200ms)
- CDN supports 103 passthrough (Cloudflare, Fastly, Shopify)

**When it doesn't:**
- Fully static / cached HTML (no render gap to fill)
- Heavily personalized pages (can't predict subresources)
- If first-byte HTML is already < 100ms, 103 overhead not worth it

**Check:** is 103 used? Measurable? Shopify saw LCP -30%; many saw 0.

### D.6 Speculation Rules

`<script type="speculationrules">` with `"eagerness": "moderate"` on likely next hops.
E-commerce: product → cart. Content: article → next article.

### D.7 Bfcache Eligibility (MANDATORY ROW from D9)

- Restored on back-nav? Yes/No
- Blockers present (static heuristics from D9)
- **[Souders]** +5-15% session CWV win if enabled.

### D.8 Service Worker Strategy (if registered)

From D10: which strategy per resource class. Navigation Preload used?
Decision matrix applied correctly?

---

## Block E: Render Pipeline

### E.1 Render-Blocking (MANDATORY TABLE)

From Lighthouse `render-blocking-resources`.

### E.2 Critical CSS

- Inlined? Above-fold covered? `blocking="render"` used explicitly?
- `<link rel="expect" blocking="render" href="#hero">` [Hempenius] —
  synchronize paint with DOM readiness on specific elements.

### E.3 Font Loading

From D3: `font-display` per face + preload check + format.

### E.4 Critical Request Chain

Max depth. Deep chain → preload or fold the dependent request.

### E.5 DOM Size + Paint Cost

From Lighthouse `dom-size`. > 1500 elements → 🟡, > 3000 → 🟠.
INP presentation-phase scales with DOM.

### E.6 SSR / CSR / SSG / Islands / RSC [Osmani — expanded]

From D3 markers:
| Pattern | Detection | Perf profile |
|---|---|---|
| Next SSR | `__NEXT_DATA__` + full HTML | Fast FCP, hydration cost |
| Nuxt SSR | `__NUXT__` | Fast FCP, hydration cost |
| SSG pre-built | full HTML + no serialized data | Fastest TTFB |
| CSR empty shell | `<div id="root"></div>` empty | 🟠 Blank until JS |
| Astro islands | `<astro-island client:*>` | Minimal JS ✅ |
| React Server Components | RSC markers + `_flight` payload | Zero-JS server parts ✅ |
| Qwik resumability | `q:container` + `q:*` attrs | No hydration cost ✅ |
| Remix streaming | `_remixContext` | Progressive HTML stream |

**[Grigsby — PWA]** App-shell pattern: shell cached via SW, only content swaps.
Detection: stable HTML skeleton + injected content slot.

### E.7 Per-Island Hydration Cost via LoAF Attribution [Osmani]

"Islands" and RSC only win when *each* island stays cheap. Audit must attribute
LoAF scripts back to their owning island, not just report aggregate hydration time.

**Method — mine D7 LoAF output + D3 framework markers:**

```python
# parse_attribution.py — attribute LoAF frames per island
import json, re

ATTR = json.load(open("./audit-data/attribution.json"))

ISLAND_MARKERS = {
  "astro":  [r"astro-island", r"/_astro/", r"astro/dist/runtime"],
  "qwik":   [r"q:container", r"q-[a-z0-9]+\.js", r"qwik/core"],
  "rsc":    [r"_flight", r"/_next/static/chunks/.*\.js", r"react-server-dom"],
  "lit":    [r"lit-element", r"@lit/"],
  "preact": [r"preact/hooks", r"preact/compat"],
}

islands = {k: {"total_ms": 0, "frames": 0, "blocking_ms": 0} for k in ISLAND_MARKERS}
unmatched = 0

for frame in ATTR.get("loaf", []):
    for script in frame.get("scripts", []):
        src = (script.get("sourceURL") or script.get("name") or "")
        fn  = (script.get("sourceFunctionName") or "")
        matched = False
        for island, patterns in ISLAND_MARKERS.items():
            if any(re.search(p, src) or re.search(p, fn) for p in patterns):
                islands[island]["total_ms"] += script.get("duration", 0)
                islands[island]["blocking_ms"] += script.get("forcedStyleAndLayoutDuration", 0)
                islands[island]["frames"] += 1
                matched = True
                break
        if not matched:
            unmatched += script.get("duration", 0)

# Per-island cost ranking
ranked = sorted(islands.items(), key=lambda kv: kv[1]["total_ms"], reverse=True)
```

**Report table:**

| Island / boundary | Total script ms | Blocking layout ms | LoAF frames | INP contribution |
|---|---|---|---|---|

**Verdict thresholds (single page session):**
- Astro island > 150ms cumulative → 🟡 (island is misused — make it static or `client:idle`)
- Qwik container > 50ms → 🟠 (resumability broken — check `q:container` pairs)
- RSC client-boundary > 200ms → 🟡 (too much moved out of server; reconsider)
- Any single island > 40% of total LoAF → 🔴 (single-island hotspot)

**[Osmani]** "Islands that hydrate eagerly are just SPA fragments in disguise."
A single `client:load` on a large island erases the architecture's win.

---

## Block F: Server-Side TTFB — USE Method Walk [Gregg — Systems Performance]

If TTFB > 800ms, walk the **USE method** across every resource class.
For each: Utilization, Saturation, Errors. Fill what's observable from
outside; mark the rest `unknown (requires server access)`.

| Resource class | U — Utilization evidence | S — Saturation evidence | E — Errors evidence | Common root cause |
|---|---|---|---|---|
| **CPU (server)** | `Server-Timing: render;dur=X` > 200ms; TTFB variance across probes | queue proxy: TTFB p95/p75 ratio > 3 | HTTP 500/502/503 in D8 flow | SSR render cost; missing cache |
| **DB / datastore** | `Server-Timing: db;dur=X` > 50ms | slow query queue: TTFB spikes on filter/search pages; timeout 502 | HTTP 503 on search/category | N+1 query [Kleppmann]; missing index |
| **Cache layer (Redis/Memcached/CDN edge)** | `CF-Cache-Status: MISS` dominant; `Age: 0` on pages that should hit | eviction if multiple keys thrashing (hard to observe externally) | cache TTL too short; wrong `Vary` key | stale-while-revalidate missing; `Vary: User-Agent` splintering cache |
| **Network egress (origin → edge)** | asset `Server-Timing: edge;dur=X` | origin connection pool exhaustion: TTFB >> expected RTT | 521/522/523 from Cloudflare | origin shielding missing; no HTTP/2 keepalive |
| **Thread pool / event loop** | bootup cold start: first-visit TTFB 2-5× subsequent | 504 gateway timeout under moderate load | 504 bursts | cold serverless (Vercel/Lambda); sync blocking calls on event loop |
| **3rd-party API on render path** | TTFB correlated with external domain reachability | rate-limit 429 from 3rd-party | 5xx bubble-up from 3rd-party | blocking call in SSR render; needs timeout + fallback |

**For each row where U or S is elevated:**
- State the hypothesis
- Propose a specific fix (not "optimize backend")
- Mark confidence: `High` (direct evidence), `Medium` (strong proxy), `Low` (pattern-based guess)

**[Kleppmann — DDIA] Common TTFB root causes** ranked by frequency:
1. N+1 query in listings (repeated DB calls per item) — fix: batch query, DataLoader pattern
2. Missing index on frequent filter — fix: `EXPLAIN` slow query; add covering index
3. No caching layer — fix: Redis/Memcached for hot data
4. Synchronous 3rd-party API on render path — fix: cache 3rd-party response; move to background job
5. Cold serverless / cold cache — fix: provisioned concurrency; `stale-while-revalidate`
6. SSR framework overhead — fix: switch to SSG where possible; streaming SSR for progressive hydration

---

## Block G: Third-Party Impact + Resilience

### G.1 Third-Party Table (MANDATORY)

From Lighthouse `third-party-summary`:
| # | Origin | Category | Transfer | Main-thread ms | Blocks render? | Failure-tolerant? | Can defer? |
|---|---|---|---|---|---|---|---|

### G.2 Failure Mode Analysis [Nygard — Release It!]

Per third-party:
- **In `<head>` without async/defer:** hang = page blocks = 🔴
- **Async in `<head>`:** hang = feature broken, page loads = 🟡
- **Deferred/body:** minimal impact = 🟢
- **In iframe:** isolated from main thread = 🟢

### G.3 Iframe Isolation Decision Matrix [Souders — EFWS Ch.13]

Iframe isolation is the most robust containment for third-parties. Apply per
type:

| Third-party type | Iframe-safe? | Recommendation |
|---|---|---|
| Chat / support widget (Intercom, Drift, Zendesk) | ✅ yes | iframe with `loading="lazy"`; main thread untouched |
| Video player (YouTube, Vimeo) | ✅ yes | `<iframe loading="lazy">` with facade pattern (click-to-load) |
| Social embeds (Twitter, Instagram) | ✅ yes | facade first, hydrate on intent |
| Reviews widget (Trustpilot, Yotpo) | ⚠️ partial | iframe works if visible SEO-indexable copy is in parent DOM |
| Ads (Google Ad Manager, Criteo) | ⚠️ partial | iframe is default; measure viewability impact |
| A/B test / feature flag (Optimizely, LaunchDarkly) | ❌ no | needs DOM mutation access; use SDK with `defer` + timeout |
| Analytics (GA4, Amplitude) | ❌ no | parent DOM needed for event tracking; `async` + timeout |
| Tag manager (GTM) | ❌ no | by design mutates parent; `async` + container audit |
| Consent management (OneTrust, CookieBot) | ❌ no | must block before other scripts; optimize payload instead |
| CDN libraries (jQuery, lodash from CDN) | ❌ no | bundle instead; remove CDN dependency |

**Programmatic iframe-candidate scoring** [Souders — EFWS]:

For each third-party origin in G.1, compute a score; audit recommends iframe
isolation when score ≥ 6.

```python
# scripts/performance/score_iframe_candidates.py
IFRAME_SAFE_ORIGINS = {
  # widget hostnames → prior, computed from public widget documentation
  "widget.intercom.io": 10, "js.driftt.com": 10, "static.zdassets.com": 10,
  "youtube.com": 10, "vimeo.com": 10, "player.twitch.tv": 10,
  "platform.twitter.com": 9, "www.instagram.com": 9,
  "widget.trustpilot.com": 8, "staticw2.yotpo.com": 8,
  # DOM-mutating → cannot iframe
  "cdn.optimizely.com": 0, "app.launchdarkly.com": 0,
  "googletagmanager.com": 0, "consent.cookiebot.com": 0,
  "google-analytics.com": 1,
}

SIGNAL_WEIGHTS = {
  "loaded_in_head": -2,       # must run in parent
  "mutates_body_before_load": -3,
  "uses_document_write": -5,
  "declares_cross_origin_isolate": +3,
  "already_in_iframe": +10,   # keep it
  "uses_postMessage": +2,     # designed for isolation
  "has_facade_pattern": +3,   # youtube-preview style
  "non_critical_below_fold": +2,
  "blocks_LCP": -3,
}

def score(origin, evidence):
    s = IFRAME_SAFE_ORIGINS.get(origin_host(origin), 5)  # default 5 (neutral)
    for sig, present in evidence.items():
        if present and sig in SIGNAL_WEIGHTS:
            s += SIGNAL_WEIGHTS[sig]
    return max(0, min(10, s))
```

Evidence fields come from D3 HTML inventory + D7 resource timing:
- `loaded_in_head`: script tag parent == `<head>`
- `mutates_body_before_load`: detected via MutationObserver in attribution probe
- `uses_document_write`: grep script src fetched content
- `blocks_LCP`: appears in LCP waterfall critical path
- `non_critical_below_fold`: first reference below fold

Output `./audit-data/iframe_candidates.json` with per-origin score + contributing signals.

### G.4 Frontend Circuit Breaker [Nygard]

For third-parties that cannot be iframed, implement a circuit breaker:

```javascript
// ./scripts/performance/circuit_breaker_template.js
// Insert before third-party script tag, wrap its loader
const CB_KEY = "cb_thirdparty_X";
const CB_THRESHOLD = 3;      // N failures before opening
const CB_COOLDOWN_MS = 60e3; // 1min before tracer retry

function circuitBreakerLoad(url, timeoutMs = 3000) {
  const state = JSON.parse(localStorage.getItem(CB_KEY) || '{"fails":0,"openedAt":0}');
  const now = Date.now();
  // Circuit open: reject fast, but allow tracer after cooldown
  if (state.fails >= CB_THRESHOLD && now - state.openedAt < CB_COOLDOWN_MS) {
    console.warn(`[cb] ${url} circuit open, skipping`);
    return Promise.reject(new Error("circuit_open"));
  }
  return new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.async = true; s.src = url;
    const timer = setTimeout(() => {
      s.remove();
      state.fails++; state.openedAt = now;
      localStorage.setItem(CB_KEY, JSON.stringify(state));
      reject(new Error("timeout"));
    }, timeoutMs);
    s.onload = () => {
      clearTimeout(timer);
      localStorage.setItem(CB_KEY, JSON.stringify({ fails: 0, openedAt: 0 }));
      resolve();
    };
    s.onerror = () => {
      clearTimeout(timer);
      state.fails++; state.openedAt = now;
      localStorage.setItem(CB_KEY, JSON.stringify(state));
      reject(new Error("script_error"));
    };
    document.head.appendChild(s);
  });
}
```

**Detection in audit:** look for `AbortController`, explicit timeouts on script
loaders, `localStorage` keys starting with `cb_` / `circuit_` — evidence that
the team has implemented any form of isolation. If none found + critical
third-parties present → 🟠 finding with the template above as fix.

### G.5 Tag Manager Cost

GTM / Tealium container = N cascading scripts. Cumulative cost often > 500KB.
Public GTM ID visible? Inspect container list via:
`web_search("GTM-XXXXXX tags list")` or decode container from URL pattern.

---

## Block H: Custom / User-Defined Metrics [Stefanov — Daybook Vol 2]

CWV is page-load-centric. For SaaS/web-apps, domain-specific metrics matter more:
- **Time to first meaningful interaction** (dashboard renders with real data, not skeleton)
- **Time to search result** (query input → first result painted)
- **Time to cart confirmation** (add-to-cart click → server confirmation + UI update)

**Detection:** `performance.mark()` / `performance.measure()` custom marks in D7 attribution.
If present → site has custom perf instrumentation (maturity indicator).
If absent → recommend adding, listing specific events to measure.

---

## Block I: Performance Culture + Process [Hogan, Bermes, Accelerate]

### I.1 HTML-Level Indicators (retained from v3)

Detection per indicator; score 0-9.

### I.2 Process-Level Indicators — with honesty disclosure [Hogan]

**Ceiling disclosure:** HTML-only detection CAN show tool presence; it CANNOT
show team rituals, design review gates, perf-as-requirement culture. For
full culture assessment, interview + repo access required. Mark this
explicitly in the report; do not claim 10/10 from HTML alone.

Detectable proxies:
- RUM script present (web-vitals, GA4 with CWV, Speedcurve beacon) = field data collected
- `<link rel="manifest">` present = some PWA awareness
- Content-hashed filenames (`[name].[hash].js`) = build pipeline with cache-busting
- `<meta name="generator">` points to mature framework (Next, Nuxt, Astro) vs bare WordPress
- Visible source maps in production = 🟡 (accidental exposure, suggests rushed pipeline)

If repo URL derivable (`.github.io`, `package.json` link in footer):
- `web_search("site:github.com DOMAIN lighthouserc OR size-limit OR bundlewatch")` → CI evidence
- Public `.github/workflows` with Lighthouse CI = strong process signal

### I.3 DORA Quantitative Connection [Forsgren — Accelerate]

**[Forsgren]** High-performing teams (daily+ deploys) show smoothly-trending
CWV p75. Low-performing teams (monthly+ deploys) show **sawtooth** — periods
of stable perf punctuated by sudden regressions followed by gradual recoveries.

From D6 CrUX history `sawtooth_score`:
- `< 0.05`: continuous delivery likely — mature CI/CD
- `0.05-0.15`: weekly-ish deploys — standard maturity
- `> 0.15`: rare big deploys — elite/struggling dichotomy
- `> 0.30` + degradation trend: performance regression likely went unnoticed between deploys

Pair with I.2 indicators: CI evidence + low sawtooth = high-performing.
No CI + high sawtooth = 🟠 finding on process maturity.

---

## Block J: Custom / SPA-Specific Metrics [Stefanov, Osmani]

### J.1 View Transitions API [Osmani]

Detection from HTML/JS:
- Presence of `document.startViewTransition(` in JS = adopted (same-document)
- `@view-transition { navigation: auto }` in CSS = cross-document transitions (Chrome 126+)
- `view-transition-name:` in stylesheets = per-element named transitions

If SPA + no View Transitions + navigations feel janky → 🟡 opportunity:
perceived-speed win for cross-view transitions.

**View Transitions + Service Worker integration** [Hempenius + Osmani — web.dev]:

View Transitions hide latency *visually* but SW decides whether the next route's
content is actually ready. They must be co-designed. Audit for:

| Pattern | What to look for | Verdict |
|---|---|---|
| Cross-document VT + SW `navigate` handler | `@view-transition{navigation:auto}` AND SW `fetch` handler matching `event.request.mode === "navigate"` that returns *cached or streamed* HTML without waiting on network | ✅ mature (offline-friendly transition) |
| Cross-document VT + network-first SW without Navigation Preload | VT adopted, but SW forces `fetch()` round-trip → VT old-state snapshot lingers during network cost = feels *slower* than no VT | 🟠 — enable Navigation Preload or switch to SWR for navigation |
| Same-document VT + `import()` lazy route | `startViewTransition(async () => { const mod = await import('./route.js'); render(); })` with `await` **inside** the transition callback → snapshot held until chunk downloads (visible freeze) | 🟠 — prefetch route chunk on `pointerdown`; call `startViewTransition` only after module ready |
| VT + precached app-shell (Workbox `precacheAndRoute`) | D10 shows precached HTML shell + VT adopted | ✅ — best perceived-speed class available on the web |
| VT without `prefers-reduced-motion` guard | `startViewTransition(` without any `matchMedia("(prefers-reduced-motion: reduce)")` check | 🟡 — a11y regression risk; wrap with guard |

**Integration rule:** if D10 reports a SW AND J.1 reports View Transitions,
add a row to the Verification Matrix: `VT-SW coherent?` = YES only when the
SW's navigation strategy returns fast enough that the VT snapshot ≤ ~100ms.
Otherwise the VT is a regression dressed as an enhancement.

**Detection code addition — inside D10 SW probe handler above, also capture:**
```javascript
out.view_transitions = {
  same_doc: /startViewTransition\(/.test(src),
  cross_doc_css: false,   // filled from D3 CSS inventory
  precache_navigation: /precacheAndRoute.*navigate|NavigationRoute/.test(src),
};
```

### J.2 Priority Hints — both forms [Osmani]

Check:
- HTML declarative: `<img fetchpriority="high">`, `<script fetchpriority="low">`,
  `<link rel="preload" fetchpriority="high">`
- JS imperative: `fetch(url, { priority: "high" })` — Chrome 101+

**Absent + SPA with critical data-fetch on mount → 🟡 opportunity.**

### J.3 Resource Prioritization — browser internals context [Grigorik]

The browser assigns **tentative priorities** on encountering a resource
declaration, then **promotes** as understanding grows (e.g., image becomes
visible). `fetchpriority` overrides the initial tentative. This means:
- `fetchpriority="high"` on already-late-discovered LCP image = real win
- `fetchpriority="low"` on non-critical hero image = helps competing critical
  resources
- Setting on already-promoted resource = marginal

**H/2 vs H/3 stream priority model — they are NOT the same** [Grigorik; RFC 7540 vs RFC 9218]:

| Protocol | Priority mechanism | Status |
|---|---|---|
| **HTTP/2** | Stream weights + dependency tree (`PRIORITY` / `PRIORITY_UPDATE` frames, RFC 7540 / RFC 9218 extension) | Widely **ignored by servers** in practice — Cloudflare, Fastly re-prioritize based on browser hints instead |
| **HTTP/3** | Weights dropped entirely. Uses **Extensible Priorities** (`priority` HTTP header + `PRIORITY_UPDATE` frame, RFC 9218). Simpler `urgency=0..7` + `incremental=?1` pair | Browsers send; servers respect inconsistently |

Audit:
- From D7 `resource.nextHopProtocol`: if `h3` and fetchpriority used in HTML,
  verify server honors Extensible Priorities via response `Priority:` response
  header (if mirrored) or observed scheduling in DevTools-equivalent trace
- Flag scenario: site uses `fetchpriority="high"` on LCP image, serves via CDN
  that doesn't forward priority to origin → hint is client-side only → 🟡
  "test CDN priority forwarding"

For H/2: priorities map to stream weights + dependency tree (`PRIORITY_UPDATE`).
For H/3: priorities are header-based per RFC 9218 (no dependency tree).
In both: CDN must respect client priorities for fetchpriority to reach the
origin as useful scheduling.

### J.4 Custom `performance.mark` / `performance.measure` [Stefanov]

Detect from D7 attribution entries (navigation / measure types).
CWV is page-load-centric. For SaaS/web-apps, custom-named measures matter more:
- `time_to_first_data` (skeleton → real data swap)
- `time_to_interactive_for_primary_task` (feature-specific)
- `time_to_first_result` (search / autocomplete)

If custom marks present → maturity signal.
If absent + web-app type → recommend specific marks to add with code examples.

### J.5 Speculation Rules API [Osmani — LJDP 2023; Chrome 122+]

`<script type="speculationrules">` lets the author hint prefetch or **prerender**
target URLs declaratively. Prerender produces near-instant next navigation —
often the single biggest perceived-speed win available in 2024-2026.

Detection from D3 HTML inventory:
```python
# In html_inventory.py — add to script walker
if script_type == "speculationrules":
    try:
        rules = json.loads(script_inner_text)
        inv["speculation_rules"] = {
            "prerender_rules": rules.get("prerender", []),
            "prefetch_rules": rules.get("prefetch", []),
            "eagerness_levels": sorted({
                r.get("eagerness", "immediate")
                for group in ("prerender", "prefetch")
                for r in rules.get(group, [])
            }),
        }
    except Exception as e:
        inv["speculation_rules_parse_err"] = str(e)
```

**Verdicts:**
- Content site (blog / news / docs) WITHOUT speculation rules + plausible
  next-URL pattern (article → next article) → 🟡 opportunity
- E-commerce WITHOUT `prerender` rules on category → product transitions → 🟡
  (prerender the top-3 predicted products per category)
- Rules present with `eagerness: "eager"` on many URLs → 🟡 bandwidth cost risk;
  prefer `moderate` (pointerdown) or `conservative` (click) unless justified
- Rules present + LCP of prerendered page < 100ms → ✅ best-in-class

**Interaction with other primitives:**
- Prerender invalidates most caching assumptions — test that the prerendered
  page does not fire analytics / A/B flags until activation (`prerenderingchange` event)
- Pairs with View Transitions: prerender + cross-doc VT = instant + animated
- Prerender respects `Cache-Control`; works best behind SW precache

### J.6 scheduler.yield() / requestIdleCallback Patterns [Osmani]

Long-tasks broken up cooperatively signal mature main-thread discipline.
Grep from D3 JS:
- `scheduler.yield(` — Chrome 129+ preferred API
- `scheduler.postTask(` — cooperative task scheduler
- `requestIdleCallback(` — legacy, still valid
- `setTimeout(..., 0)` clusters ≥ 3 sequential — **anti-pattern proxy for yield**

If D7 shows LoAF frames > 250ms containing long scripts AND none of the yield
primitives appear in JS → 🟠 "script doesn't yield" recommendation.

### J.7 Compiler-Hint / Optimizing Compiler Detection [Osmani]

New generation of compilers reduces runtime work. Detect via D3:
- **React Compiler (Forget)**: imports from `react/compiler-runtime`, magic
  comment `"use memo"` at top of components (leaks in source maps / non-minified)
- **Solid.js**: `_$createComponent`, `_$template` prefixes in bundle
- **Svelte 5 runes**: `$state(`, `$derived(`, `$effect(` in source
- **Million.js**: `block(` wrapper usage
- **Vue Vapor mode**: `vaporInteropPlugin`, `__vapor`

Presence of any → ✅ optimizing-compiler adopted (hydration/render cost reduced).
Absence in React codebase + Next 14+ detected → 🟢 note (opt-in available).

---

## Block K: Design-Phase Pre-Audit [Bermes — Lean Websites]

**This block answers "what should have been decided before code was written"
— relevant for teams starting over, redesigning, or adopting a new platform.**

### K.1 Performance-as-Requirement Checklist

Before any design mock is signed off, answer:

| Question | Output |
|---|---|
| Target device tier (p75 vs p95 of audience)? | Moto G Power / iPhone 12 / etc |
| Target connection profile (p75 of audience)? | Slow 4G / Fast 4G / WiFi |
| Target LCP budget on that device × connection? | e.g., 2.0s on Moto G Power + Slow 4G |
| Target INP budget for primary interaction? | e.g., 150ms |
| Max page weight consistent with target LCP × target connection? | e.g., 800KB at 1.5Mbps = 4.3s raw download = fail → must reduce |
| Framework baseline acceptable? | React + Next (~95KB) OK? Or requires Astro Islands? |
| Third-party cost ceiling? | e.g., ≤ 50KB and ≤ 100ms main thread |
| LCP element known at design stage? | Usually hero image — designed for preload? |
| Font strategy decided? | swap / optional / self-host / Google Fonts |
| Image pipeline decided? | CDN with auto-WebP? Self-hosted with build step? |
| Offline / PWA requirement? | If yes, app-shell + SW strategy decided |
| Monitoring plan? | Lighthouse CI budget + RUM endpoint |

### K.2 Reverse-Engineering from Existing Site

When auditing, reconstruct what the design-phase answers SHOULD have been
based on current audience + business:
- If audience is emerging-market mobile + current JS = 1.2MB → design-phase
  budget was set too high (or never set)
- If LCP image has no `fetchpriority` + no preload → design never treated
  LCP image as a requirement
- If fonts use `font-display: block` + not preloaded → font strategy was
  not decided

Report as "Missing design-phase decisions" — framed constructively for the
team's next redesign cycle.

---

========================================================================
# PHASE 3: STRATEGY & PRIORITIZATION
========================================================================

> **Goal:** Convert findings into a ranked, costed roadmap with contextual budgets.
> **Output:** `./audit-strategy/*.json`

## 3.1 Contextual Budget Derivation [Kadlec + Souders]

**Budget ≠ fixed number.** Budget = function of:
1. Competitor p25 in vertical (from D13)
2. Business sensitivity (high-AOV = tighter budget on conversion pages)
3. Audience device tier (emerging markets = tighter mobile budget)
4. Product maturity (startup = can't match Amazon; enterprise can)

Formula:
```
target_LCP = min(2.5s, competitor_p25_LCP * 0.9)
target_JS_gzip = competitor_p25_total_JS
target_TTFB = min(600ms, competitor_p25_TTFB)
```

If no competitor data: fall back to CWV thresholds (2.5s / 200ms / 0.1) with note.

## 3.2 Session-Impact Ranking [Kadlec]

Weight findings by:
- Session frequency (homepage = high, obscure blog = low)
- Conversion proximity (checkout > product > category > homepage for e-commerce)
- p99 tail impact for power users

## 3.3 Roadmap Template

**Sprint 1 (Week 1-2): Critical path**
- Worst session bottleneck page
- Bfcache blockers removal
- LCP image optimization

**Sprint 2 (Week 3-4): JS diet**
- Unused JS elimination (Coverage tab workflow)
- Code splitting / import-on-interaction
- Third-party audit — move to async/defer or iframe

**Sprint 3 (Month 2): Infrastructure**
- Caching strategy audit (immutable on hashed, SWR on dynamic)
- Early Hints (103) if backend has measurable render time
- Service Worker strategies deployment

**Sprint 4 (Month 3): Monitoring**
- RUM deployment (web-vitals library + endpoint)
- Lighthouse CI on every PR
- Performance budget JSON in repo

**Ongoing:**
- Budget enforcement in CI
- Weekly CrUX snapshot
- Quarterly competitor re-benchmark

## 3.4 Conversion Impact Per Finding

Apply per-industry coefficient (Phase 2 table) to each 🔴 / 🟠 finding.
Output TWO scenarios per finding: realistic vs stretch.
**Never report single point estimate without range.**

---

========================================================================
# PHASE 4: REPORT GENERATION
========================================================================

> **Goal:** Compile `./audit-report.md`.

## Mandatory sections (all must appear):

1. **Data Collection Log** — what ran, what failed, confidence level
2. **Environment Notes** — Chrome version, Lighthouse version, throttling
3. **CWV Matrix** (Block A.1) — field + lab + p75/p95/p99
4. **LCP Waterfall** (A.2)
5. **INP Attribution via LoAF** (A.3) — if D7 ran
6. **CLS Top Contributor** (A.4)
7. **JS Budget — Contextual** (B.1) — vs competitor p25
8. **Image Audit Table** (C.1) — top 10
9. **Cache Strategy Table** (D.1)
10. **Render-Blocking Table** (E.1)
11. **Third-Party Impact Table** (G.1)
12. **Bfcache Eligibility** (D.7)
13. **Service Worker Strategy** (D.8) — if SW present
14. **Session Flow Trace** — from D8
15. **Server-Side Hypotheses** (Block F) — if TTFB elevated
16. **Custom Metrics Recommendations** (Block H) — SaaS/web-app only
17. **Performance Culture Rating** (I.1 + I.2)
18. **Verification Matrix** — 55 rows (expanded from v3's 50)
19. **Ratings Table** — CWV field, CWV lab, JS, Images, Caching, Render,
    Third-party, Session flow, Culture. Weighted overall.
20. **Findings by Severity**
21. **Quick Wins Top-10**
22. **Roadmap** (Phase 3.3)
23. **Competitor Comparison**
24. **Recommended Tools**
25. **Self-Check**

## Ratings Weights (v4, adjusted):

| Area | Weight |
|---|---|
| CWV (field) | 18% |
| CWV (lab) | 8% |
| Session flow | 10% (NEW — was 0 in v3) |
| JS cost | 14% |
| Images | 12% |
| Caching + Delivery | 10% |
| Render pipeline | 8% |
| Third-party | 10% |
| Bfcache | 4% (NEW) |
| Performance culture | 6% |

---

## ⛔ COMPLETION GATES

### Gate 1 — Data completeness
- D1 Lighthouse ran for ≥ 3 URLs × 2 form factors? If no: documented reason.
- D2 PSI + CrUX — URL-level AND origin-level distinguished?
- CrUX traffic threshold note added if field data missing?
- D7 LoAF attribution captured OR explicit reason (no Chrome, no Puppeteer)?
- D8 flow trace ran for > 1 hop?
- D9 bfcache probe ran?
- D13 ≥ 1 competitor benchmarked?

### Gate 2 — Anti-bias
- If all ratings ≥ 9: ≥ 2 genuine weaknesses documented?
- If no measured data: max rating per area = 7 (tightened from v3's 8)?
- Homepage-only audit + complex site: max overall = 6 (tightened from v3's 7)?

### Gate 3 — No fabrication
- Every number sourced (Lighthouse / PSI / curl / D*.json)?
- Estimates marked `ESTIMATE` with basis?
- No "likely" / "probably" for anything measurable?

### Gate 4 — Industry-specific math
- Conversion impact uses per-industry coefficient (not universal 0.2-0.6%)?
- Two scenarios shown (realistic + stretch) for 🔴 / 🟠?
- Or explicit N/A with reason if non-commercial?

### Gate 5 — Tail + session
- p95 / p99 reported where CrUX history available?
- Session-weakest-link identified from D8?
- Contextual budget derived from competitor p25?

### Gate 6 — Modern primitives check
- Bfcache eligibility in report?
- LoAF attribution (not just Long Tasks) if D7 ran?
- Service Worker strategies analyzed if SW present?
- Early Hints (103) decision stated?
- `unicode-range` font subsetting checked?

**ONLY after all 6 gates → "Audit complete."**

---

## VERIFICATION MATRIX (55 rows)

| # | Check | Source | Value |
|---|---|---|---|
| V1 | Performance Score mobile | D1 Lighthouse | |
| V2 | Performance Score desktop | D1 Lighthouse | |
| V3 | LCP field (p75 + distribution) | D2 CrUX | |
| V4 | LCP field (p95, p99) | D6 CrUX history | |
| V5 | LCP lab mobile | D1 | |
| V6 | INP field (p75 + distribution) | D2 CrUX | |
| V7 | INP attribution via LoAF | D7 | |
| V8 | CLS field + top contributor | D2 + D1 | |
| V9 | FCP field | D2 | |
| V10 | TTFB field | D2 | |
| V11 | TTFB decomposition (Server-Timing) | D4 | |
| V12 | Speed Index lab | D1 | |
| V13 | Field data level (URL vs origin) | D2 | |
| V14 | CrUX traffic sufficient? | D2 | |
| V15 | LCP element identity + type | D1 | |
| V16 | LCP image fetchpriority | D3 | |
| V17 | LCP image preloaded | D3 | |
| V18 | LCP image NOT lazy | D3 | |
| V19 | LCP image format + decode cost | D3 + D1 | |
| V20 | Render-blocking count + savings | D1 | |
| V21 | Critical chain max depth | D1 | |
| V22 | Unused JS total bytes | D1 | |
| V23 | Unused CSS total bytes | D1 | |
| V24 | Framework detected + baseline | D3 | |
| V25 | Total JS vs competitor p25 | D1 + D13 | |
| V26 | JS execution time mobile (p75 device) | D1 | |
| V27 | V8 code cache eligibility | D4 | |
| V28 | Code splitting evidence | D3 | |
| V29 | Import-on-interaction pattern | D3 | |
| V30 | Image CDN detected | D3 | |
| V31 | Image format distribution | D1 | |
| V32 | Responsive images quality (srcset + sizes) | D3 | |
| V33 | unicode-range font subsetting | D3 | |
| V34 | Font preload with crossorigin | D3 | |
| V35 | Cache-Control on static (immutable + hashed) | D4 | |
| V36 | stale-while-revalidate on dynamic | D4 | |
| V37 | Compression (brotli/zstd/gzip) | D4 | |
| V38 | Vary header correctness | D4 | |
| V39 | HTTP version (2/3) | D5 | |
| V40 | Early Hints 103 support | D4/D5 | |
| V41 | Alt-Svc h3 advertised | D5 | |
| V42 | TLS version + 0-RTT | D5 | |
| V43 | Bfcache restored on back-nav | D9 | |
| V44 | Bfcache heuristic blockers | D9 | |
| V45 | Service Worker registered | D10 | |
| V46 | SW strategies (per-resource) | D10 | |
| V47 | Navigation Preload used | D10 | |
| V48 | SSR/CSR/SSG/Islands/RSC | D3 | |
| V49 | Hydration data size | D3 | |
| V50 | Third-party top origin main-thread ms | D1 | |
| V51 | Third-party failure modes assessed | D11 | |
| V52 | Session flow weakest page | D8 | |
| V53 | Custom perf marks present | D7 | |
| V54 | Connection coalescing opportunities | D5 | |
| V55 | Competitor p25 benchmarks | D13 | |

---

## COMPLETENESS SELF-CHECK

☐ D0 bootstrap ran, environment documented
☐ D1 Lighthouse for ≥3 URLs × 2 form factors
☐ D2 PSI + CrUX; field data level distinguished
☐ D3 HTML inventory for ≥2 pages
☐ D4 headers + asset-level cache check
☐ D5 protocol probe (curl timing, Alt-Svc, IPv6)
☐ D6 CrUX history for p95/p99 (or marked unavailable)
☐ D7 LoAF attribution or marked unavailable
☐ D8 session flow trace (≥3 hops) or N/A with reason
☐ D9 bfcache probe
☐ D10 SW detection
☐ D11 third-party resilience analysis
☐ D12 server-side hypotheses from TTFB + Server-Timing
☐ D13 ≥1 competitor run end-to-end
☐ CWV matrix filled field + lab
☐ p95 + p99 filled (or unavailable documented)
☐ LCP waterfall 4 sub-parts
☐ INP via LoAF (not just TBT)
☐ CLS top contributor named
☐ JS budget contextual (vs competitor p25)
☐ V8 code cache rule applied
☐ Image audit with decode-cost consideration
☐ Bfcache row in cache strategy
☐ SW strategy matrix if applicable
☐ Early Hints decision stated
☐ Third-party failure modes classified
☐ Session flow weakest page identified
☐ Custom metrics discussion (if SaaS/web-app)
☐ Competitor p25 benchmarks
☐ Per-industry conversion coefficient applied
☐ Two scenarios per 🔴/🟠 finding
☐ No fabricated numbers; all sourced
☐ p99 tail reported where available
☐ Homepage-only → max 6/10 if complex site
☐ Process indicators attempted (CI configs, RUM)
☐ DevTools workflow per finding type
☐ All 55 Verification Matrix rows
☐ All 6 completion gates passed

**If any ☐ → audit incomplete.**

---

## Recommended Tools

| Tool | Purpose | Notes |
|---|---|---|
| Lighthouse CLI | Lab audit, full JSON output | Preferred over PSI web UI |
| PageSpeed Insights API | CrUX field + lab in one call | Rate-limited without key |
| CrUX History API | p95/p99 tail + 40-week trend | Requires Google Cloud API key |
| web-vitals (npm) | RUM library | Attribution build recommended |
| Puppeteer / Playwright | LoAF capture, flow trace, bfcache probe | |
| Lighthouse CI | Budget enforcement in PRs | `.lighthouserc.js` |
| size-limit / bundlewatch | JS bundle budget in CI | |
| WebPageTest | Detailed waterfall + filmstrip | Best for deep one-off |
| Chrome DevTools Performance + Performance Insights | Manual verification | |
| SpeedCurve / DebugBear / Calibre | Continuous RUM + synthetic | Paid |
| Treo.sh | Free CrUX viewer | |
| Squoosh / Sharp / @squoosh/lib | Image optimization | Sharp for automation |

---

## Version history

- **v1** (pre-2024): monolithic checklist, lab-only
- **v2** (2024): added field data emphasis, anti-positive-bias
- **v3** (2025): added Lighthouse CLI, anti-fabrication, competitor benchmarks
- **v4** (2026): multi-phase + LoAF + bfcache + session-level + contextual budgets
  + per-industry coefficients + SW strategies + expert + book-driven gaps

**THE AUDIT IS COMPLETE ONLY WHEN ALL 6 GATES PASS.**
# Performance Audit System v1 — Amendments (bindings + open-sources posture)

> **Changelog v7.5 (2026-04-23, post-547-item-coverage rollup, under the
> open-sources constraint).** This is a minor bump over v7.4. The 4-phase
> architecture, expert panel, book coverage, and all historical tightening
> (v7.4 §L variance harness, §M CWV capture ladder, §R template coverage,
> §S waterfall diagram, §T effort_h) remain binding unchanged — see above
> (this file now contains the full v7 body followed by the v7.5 deltas).
>
> **v7.5 deltas.** Six concrete changes, each tied to a root cause from the
> 547-item rollup:
>
> 1. **Throttle parity (§7.5-1).** The v4 probe ran unthrottled, producing
>    LCP 408 ms vs Lighthouse LCP 9 680 ms on the same URL — a 24–30× gap
>    that made the probe's findings unusable for prioritization. v7.5
>    introduces the `--throttle=lh-mobile|lh-desktop|clean|both` flag on
>    `runners/runtime_browser_probe_v1.js`. When `both`, the runner emits
>    two artifacts (`perf/runtime_fast.json` + `perf/runtime_throttled.json`)
>    and the report must cite the delta explicitly.
> 2. **PSI-unkeyed field CWV (§7.5-2).** `tools/open_sources_fetchers.fetch_psi()`
>    calls the public PageSpeed Insights endpoint without an API key. The
>    response carries CrUX `loadingExperience` + `originLoadingExperience`
>    blocks with field LCP / INP / CLS percentiles. Emits
>    `perf/field_cwv.json` (blocking gate under §X); on quota-exhausted
>    returns a `status: "BLK-PASS"` artifact with
>    `reason: "psi_quota_exhausted"`. Replaces the v4 CrUX-key path.
> 3. **INP interaction trigger (§7.5-3).** The v4 probe never triggered an
>    interaction, so `web-vitals.onINP` always returned null. v7.5 clicks one
>    non-destructive interactive element per template (menu toggle, search
>    open, load-more) from a safe-list, then waits 2 s for INP to settle.
>    Requires `Runtime.evaluate` + `Input.dispatchMouseEvent` via CDP.
> 4. **JS-coverage aggregation bug (§7.5-4).** v4 computed
>    `jsUnusedPercent = sum(ranges.unused) / sum(total)` but missed the
>    case where a script had zero coverage entries (dynamic-import chunks),
>    producing a null that the report misread as "fully used". v7.5 treats
>    the no-coverage-entry case as unknown, not 0, and emits a separate
>    `coverage_unknown_count` field.
> 5. **CLS / LCP selector + boundingClientRect (§7.5-5).** v4 captured
>    `cls.sources[i].source` as a raw node reference that JSON-serialised to
>    `null` after the page teardown. v7.5 stringifies selector + bounding
>    rect via `Element.getBoundingClientRect()` at observation time, before
>    the node goes out of scope.
> 6. **Cloudflare Radar population-baseline (§7.5-6).** A per-finding
>    contextual baseline ("the P75 in .pl is LCP 3.2 s") is powerful but v4
>    had nothing. v7.5 calls
>    `tools/open_sources_fetchers.fetch_cloudflare_radar()` on
>    `/quality/iqi/summary?location=PL` (or the detected country code) and
>    emits `perf/radar_baseline.json` (advisory). The report may cite it
>    but must carry the "public baseline, not site-specific" disclaimer.
>
> **Binding to v1 cross-cutting sections.** v7.5 inherits:
>
> - **§X (gate blockers)** — `perf/field_cwv.json` is mandatory; missing or
>   schema-invalid aborts the run (`tools/gate_check.py` enforces).
> - **§Y (`coverage_self.json`)** — every v7.5 run populates the
>   `performance` domain (171 items) in `coverage_self.json` via
>   `tools/coverage_self_emit.py`.
> - **§Z (evidence-map table)** — book-coverage footer retired; see §7.5-E
>   for the v7.5 evidence-map template.
> - **§AA (open-sources policy)** — every external call goes through
>   `tools/open_sources_fetchers.py`. Direct `fetch()` / `urllib` in the
>   runner is forbidden; `gate_check.py` cross-checks the cache directory
>   against the whitelist.
>
> **v7.4 and all prior changelogs** are traceable in the v7 body above (this
> file now carries the full v7 spec followed by the v7.5 delta) — v7.5 is
> still a *delta* on top of it, not a rewrite.

---

## Section 7.5-1 — Throttle parity

### What the runner emits

`runners/runtime_browser_probe_v1.js` accepts:

```
--throttle=lh-mobile    # Lighthouse Slow-4G + 4× CPU throttle (mobile preset)
--throttle=lh-desktop   # Lighthouse default-desktop (no CPU throttle, cable network)
--throttle=clean        # no throttle at all (shows the upper-bound of the stack)
--throttle=both         # run twice, emit both runtime_fast.json + runtime_throttled.json
```

When `--throttle=lh-mobile` (the v1 default):

- CDP `Network.emulateNetworkConditions({ offline: false, latency: 150,
  downloadThroughput: 1_638_400/8, uploadThroughput: 675_000/8 })` (slow 4G).
- CDP `Emulation.setCPUThrottlingRate({ rate: 4 })` (mobile-ish CPU).
- User agent set to the latest Chrome mobile UA.
- `web-vitals` library recorded under the throttled env.
- Emits `perf/runtime_throttled.json`.

When `--throttle=both`, the runner makes two passes. The prompt must cite
the delta in the report:

```
| URL | clean LCP | throttled LCP | ratio | LH LCP | throttle_parity |
|---|---:|---:|---:|---:|:-:|
| /  | 408 ms | 7 820 ms | 19.2× | 9 680 ms | ✓ |
```

**Parity target:** `throttled_LCP / LH_LCP ∈ [0.5, 2.0]`. Outside this band
is a `PERF-THROTTLE-MISMATCH` P1 finding — the probe is not reproducing
Lighthouse's measurement envelope and its recommendations are downgraded
from P0/P1 to P2/advisory until parity is recovered.

### Binding

v7.4 §L (n≥3 median+IQR) remains — each of the two passes is itself n=3.
§M capture-ladder remains unchanged — throttle mode does not relax the
LCP/CLS/INP null-tolerance rule (null after ladder = P0
`PERF-NETIDLE-UNREACHABLE`).

---

## Section 7.5-2 — PSI-unkeyed field CWV

### What the runner emits

`tools/open_sources_fetchers.py::fetch_psi(url, strategy)` calls:

```
https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<url>&strategy=<strategy>
```

with NO `key=` parameter. The unauthenticated quota is ~400 requests/day
per IP; sufficient for one integrated site audit (10–30 PSI calls).

The response carries two CrUX-derived blocks:

- `loadingExperience` — URL-level field data (when the URL has enough
  CrUX traffic).
- `originLoadingExperience` — origin-level field data (always present
  when the origin has any CrUX traffic).

v7.5 extracts:

```json
{
  "status": "ok",
  "source": "psi_unkeyed",
  "url": "https://botanic.com.pl/",
  "strategy": "mobile",
  "loadingExperience": {
    "LCP_MS":    { "p75": 3124, "category": "NEEDS_IMPROVEMENT", "distributions": [...] },
    "INP":       { "p75":  172, "category": "GOOD",              "distributions": [...] },
    "CLS":       { "p75": 0.08, "category": "GOOD",              "distributions": [...] },
    "FCP":       { "p75": 1820, "category": "GOOD",              "distributions": [...] },
    "TTFB":      { "p75":  487, "category": "GOOD",              "distributions": [...] }
  },
  "originLoadingExperience": { ... same shape ... }
}
```

Conforms to `schemas/field_cwv.schema.json`. Blocking under §X.

### BLK-PASS cases

- **Quota exhausted (HTTP 429):** `status: "BLK-PASS"`,
  `reason: "psi_quota_exhausted"`. Valid artifact. The run is not blocked
  by this alone but the report must note "field-axis BLK-PASS this cycle —
  cache TTL 24 h, rerun tomorrow to unblock".
- **Origin has no CrUX data:** `loadingExperience.*` is absent from the
  PSI response. v7.5 emits `status: "BLK-PASS"`,
  `reason: "crux_insufficient_traffic"`.
- **URL has no CrUX data but origin does:** URL-level is BLK-PASS,
  origin-level populates. Report cites origin + labels "origin-aggregated,
  not URL-specific".

### Binding

§M capture-ladder: PSI-unkeyed sits at tier 1 of the field axis (highest
confidence). When PSI is BLK-PASS, the runtime probe's own
`web-vitals` attribution moves up to tier 2 (with `source: "runtime_probe"`,
not `"field"` — same rule as v7.3). If both fail, field axis is BLK-PASS
and `overall_0_100` is `null` per v7.2.

---

## Section 7.5-3 — INP interaction trigger

### What the runner does

After the page reaches the v7.4 §M capture-ladder tier that won, the
runner runs this sequence:

1. Find the first element matching the safe-list selectors, in order:
   - `button[aria-label*="menu" i]`, `button[aria-label*="search" i]`,
     `button[aria-label*="filter" i]`, `[data-testid*="menu" i]`,
     `[role="button"]:not([aria-disabled])`, `.load-more`, `.show-more`.
2. If nothing matches, skip interaction — emit `inp_interaction_attempted:
   false` in the artifact with a reason.
3. Otherwise, dispatch `Input.dispatchMouseEvent` (mousemove → mousedown →
   mouseup → click) via CDP targeting the element's bounding-rect centre.
4. Wait 2 000 ms for the INP observer to settle.
5. Capture `web-vitals.onINP` — this now has a non-null value.
6. Emit to `perf/runtime_throttled.json::interactions[]` with
   `selector`, `accessible_name`, `inp_ms`, `target_frame_duration_ms`,
   `interaction_type`.

### Safety

Safe-list selectors were chosen because they are non-destructive on
typical ecommerce / content sites:

- **Menu toggle / filter toggle** — reversible state change.
- **Search-open** — opens a drawer; does not submit anything.
- **Load-more** — triggers idempotent fetch; does not mutate state.

Forbidden interactions (never triggered even if matched):

- `button[type="submit"]`, `form [type="submit"]`, `[data-action*="checkout"]`,
  `[aria-label*="add to cart" i]`, `[aria-label*="buy" i]`,
  `[aria-label*="delete" i]`, `[aria-label*="subscribe" i]`.

### Binding

§R template coverage: each template attempts one interaction; when none
matches, the artifact records the safe-list miss so the owner can add a
`data-perf-interaction-safe` hook in future.

---

## Section 7.5-4 — JS-coverage aggregation bug fix

### The v4 bug

v4 probe code:

```js
const jsTotal = scripts.reduce((a, s) => a + s.total, 0);
const jsUnused = scripts.reduce((a, s) => a + s.unused, 0);
const jsUnusedPercent = jsTotal === 0 ? null : jsUnused / jsTotal * 100;
```

The bug: when a dynamic-import chunk loaded AFTER
`Profiler.takePreciseCoverage()` fired, that chunk's `s.total === 0` but
`s.unused` was undefined. `undefined + number === NaN`. `NaN / X === NaN`.
The report then reported "NaN%" which the LLM read as "null, so fully
used".

### The v7.5 fix

```js
let jsTotalBytes = 0;
let jsUsedBytes = 0;
let coverageUnknownCount = 0;

for (const s of scripts) {
  if (typeof s.total !== "number" || typeof s.used !== "number") {
    coverageUnknownCount += 1;
    continue;
  }
  jsTotalBytes += s.total;
  jsUsedBytes  += s.used;
}

const jsUnusedPercent = jsTotalBytes === 0
  ? null
  : (jsTotalBytes - jsUsedBytes) / jsTotalBytes * 100;

// Emit both fields. A non-zero coverageUnknownCount means jsUnusedPercent
// is an under-count; the report must cite this caveat.
return { jsTotalBytes, jsUsedBytes, jsUnusedPercent, coverageUnknownCount };
```

### Binding

§T: every finding derived from `jsUnusedPercent` must carry
`coverage_unknown_count` in its evidence-map row. When `coverage_unknown_count > 0`,
the finding's `effort_h` estimate is tagged `(under-counted; dynamic imports
excluded)` so the prioritization layer knows the benefit may be larger.

---

## Section 7.5-5 — CLS / LCP selector + boundingClientRect

### The v4 bug

v4 captured:

```js
new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    results.push({ ...entry, source: entry.sources?.[0]?.node });
  }
}).observe({ type: "layout-shift", buffered: true });
```

`entry.sources[0].node` is a live `Node` handle. After
`JSON.stringify(results)`, live nodes become `null` or `{}` (Node has no
`toJSON`). So the final artifact carried `source: null` for every CLS entry,
losing attribution.

### The v7.5 fix

Capture-time stringification:

```js
function describeNode(node) {
  if (!node || node.nodeType !== 1) return null;
  const rect = node.getBoundingClientRect();
  return {
    tagName: node.tagName.toLowerCase(),
    id: node.id || null,
    className: (typeof node.className === "string" ? node.className : "") || null,
    selector: cssPath(node),                // simple ancestor-chain CSS selector
    boundingClientRect: {
      x: rect.x, y: rect.y,
      width: rect.width, height: rect.height
    },
    src: node.src || node.currentSrc || null,
    text: (node.innerText || node.textContent || "").slice(0, 120) || null
  };
}

new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    results.push({
      startTime: entry.startTime,
      value: entry.value,
      hadRecentInput: entry.hadRecentInput,
      sources: (entry.sources || []).map(s => ({
        node: describeNode(s.node),
        previousRect: s.previousRect,
        currentRect: s.currentRect
      }))
    });
  }
}).observe({ type: "layout-shift", buffered: true });
```

Same pattern applies to `largest-contentful-paint` — `entry.element` is
stringified at observation time via `describeNode`.

### Binding

§T: every CLS / LCP finding now carries `selector` + `boundingClientRect`.
`performance-audit-prompt` forbids emitting a preload or fetchpriority
recommendation without these two fields — v7.4 §M rule, now measurable.

---

## Section 7.5-6 — Cloudflare Radar population baseline

### What the runner does

`tools/open_sources_fetchers.fetch_cloudflare_radar()` calls:

```
https://api.cloudflare.com/client/v4/radar/quality/iqi/summary?location=<CC>
```

where `<CC>` is the ISO-2 country code detected from the target's
Accept-Language default, its `/robots.txt` `Host:` header, or falling back
to `WW` (worldwide).

Emits `perf/radar_baseline.json` (advisory, not blocking):

```json
{
  "schema_version": "v1.0",
  "generated_at": "2026-04-23T12:00:00Z",
  "status": "ok",
  "source": "cloudflare_radar",
  "location": "PL",
  "iqi_summary": { ... vendor-shaped ... },
  "disclaimer": "population-level baseline; not site-specific"
}
```

### Binding

The report may cite Radar as context ("for .pl users, median IQI is X"),
but every Radar-derived sentence MUST carry the disclaimer. Strict-panel
score caps at 9.2 when a Radar number is used without the disclaimer
(Valsorda rule: "baseline ≠ your site").

---

## Section 7.5-E — Evidence-map template (replaces book-coverage footer)

Every v7.5 `audit-report.md` ends with:

```
## Evidence map — Performance v7.5

| Canon source                                          | Universe IDs covered | Artifact                                 | Gate status |
|-------------------------------------------------------|----------------------|------------------------------------------|-------------|
| Walton — INP explainer (web.dev 2024)                 | P4.1..P4.8           | perf/runtime_throttled.json              | FULL        |
| Mocny — CrUX + PSI                                    | P2.1..P2.9           | perf/field_cwv.json                      | FULL        |
| Grigorik — HPBN, ch.11 TLS + ch.13 HTTP/2             | P6.1..P6.14          | perf/runtime_throttled.json              | FULL        |
| Souders — HPWS rules 1, 9, 10                         | P9.1..P9.11          | perf/runtime_throttled.json              | PART        |
| Pollard — HTTP/2 in Action, ch.6 prioritization       | P15.1..P15.9         | perf/runtime_throttled.json              | PART        |
| Osmani — Image Optimization (2021)                    | P7.1..P7.10          | perf/runtime_throttled.json              | FULL        |
| Archibald — Offline Cookbook + SW primer              | P13.1..P13.8         | perf/runtime_throttled.json              | PART        |
| Meenan — WebPageTest docs                             | P1.1..P1.12          | perf/lighthouse_variance.json            | FULL        |
```

Rows are selected so ≥ 6 are FULL (§Z threshold). Book name + chapter is
required — "web.dev" or "Chrome DevTools docs" as a vendor-blob does NOT
count per §9.5.

---

## Section 7.5-A — Artifact contract (the shape `gate_check.py` enforces)

```
audit-data/perf/
  field_cwv.json                     § 7.5-2   — blocking
  lab_cwv.json                       § M       — blocking OR field_cwv required
  runtime_fast.json                  § 7.5-1   — required when --throttle=both
  runtime_throttled.json             § 7.5-1   — blocking
  lighthouse_variance.json           § L       — required
  radar_baseline.json                § 7.5-6   — advisory
```

Schemas: `field_cwv.schema.json` (blocking), the others stabilise in P5
(§5 of the v1 plan).

---

## Section 7.5-C — Smoke-test command

From the repo root, against `sites/botanic-com-pl/v1/`:

```bash
# Phase 1 — runner produces lab + throttled + radar artifacts
node runners/runtime_browser_probe_v1.js \
  --url https://botanic.com.pl/ \
  --throttle both \
  --out sites/botanic-com-pl/v1/audit-data/perf/

# Field axis via PSI-unkeyed
python3 -m tools.open_sources_fetchers psi \
  --url https://botanic.com.pl/ --strategy mobile \
  --out sites/botanic-com-pl/v1/audit-data/perf/field_cwv.json

# Radar baseline
python3 -m tools.open_sources_fetchers radar \
  --endpoint /quality/iqi/summary --location PL \
  --out sites/botanic-com-pl/v1/audit-data/perf/radar_baseline.json

# Gate check (must exit 0 for the perf/field_cwv.json gate)
python3 tools/gate_check.py \
  --site-run-root sites/botanic-com-pl/v1/ \
  --schema-dir schemas --mode outside_observer \
  --check-evidence-map     # §Z ≥ 6 canon-source rows in audit-report.md
```

---

## Section 7.5-U — Binding update to v7.4 sections

- §L (variance harness) — unchanged; both passes of `--throttle=both` each
  run n=3. σ/median > 20% still triggers n=5 auto-rerun.
- §M (capture ladder) — unchanged tier 1–5 definition; PSI-unkeyed is now
  the concrete implementation of tier 1.
- §N (active testing) — v7.5 adopts the collapsed-single-flag form
  (`--enable-active-testing`). Under that flag, the INP trigger safe-list
  expands to include `form [type="submit"]` but only against explicit
  test pages declared by owner (`<meta name="audit-safe-submit" ...>`).
  Default run (no flag) leaves the safe-list as-is.
- §R (template coverage) — unchanged minimum 6 templates; each template
  now carries an INP trigger attempt.
- §S (waterfall diagram) — unchanged; v7.5 adds one new diagram type: the
  throttle-parity table described in §7.5-1.
- §T (effort_h + owner_team) — unchanged; every finding additionally
  carries `coverage_unknown_count` when derived from jsUnusedPercent.

---

## Section 7.5-W — Expected ceiling under v7.5 + open-sources posture

| Target profile | perf weighted coverage (of 171) | strict-30 perf median |
|---|---:|---:|
| v4 as-run on botanic                                    | 51% | 8.3 |
| v7.5 `outside_observer` + open-sources + MITM egress    | 58 – 62% | 8.4 |
| v7.5 `outside_observer` + open-sources + clean egress   | 60 – 66% | 8.6 |
| v7.5 `outside_observer+§N` + open-sources + clean      | 66 – 72% | 8.8 |
| v7.5 `owner` (future)                                   | 78 – 84% | 9.2 |

v7.5's biggest lever on the perf median is §7.5-1 (throttle parity):
Meenan's 9.0-borderline rubric item "your lab number must be in the same
envelope as LH or WPT" finally has a machine-enforced answer.
