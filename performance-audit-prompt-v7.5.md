# Performance Audit System v7.5 — v5 bindings + open-sources posture

> **Changelog v7.5 (2026-04-23, post-547-item-coverage rollup, under the
> open-sources constraint).** This is a minor bump over v7.4. The 4-phase
> architecture, expert panel, book coverage, and all historical tightening
> (v7.4 §L variance harness, §M CWV capture ladder, §R template coverage,
> §S waterfall diagram, §T effort_h) remain binding unchanged — see
> `performance-audit-prompt-v7.md` for the full body.
>
> **v7.5 deltas.** Six concrete changes, each tied to a root cause from the
> 547-item rollup:
>
> 1. **Throttle parity (§7.5-1).** The v4 probe ran unthrottled, producing
>    LCP 408 ms vs Lighthouse LCP 9 680 ms on the same URL — a 24–30× gap
>    that made the probe's findings unusable for prioritization. v7.5
>    introduces the `--throttle=lh-mobile|lh-desktop|clean|both` flag on
>    `runners/runtime_browser_probe_v5.js`. When `both`, the runner emits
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
> **Binding to v5 cross-cutting sections.** v7.5 inherits:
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
> **v7.4 and all prior changelogs** remain traceable via
> `performance-audit-prompt-v7.md`. They are not duplicated here — v7.5 is
> the *delta*, not a rewrite.

---

## Section 7.5-1 — Throttle parity

### What the runner emits

`runners/runtime_browser_probe_v5.js` accepts:

```
--throttle=lh-mobile    # Lighthouse Slow-4G + 4× CPU throttle (mobile preset)
--throttle=lh-desktop   # Lighthouse default-desktop (no CPU throttle, cable network)
--throttle=clean        # no throttle at all (shows the upper-bound of the stack)
--throttle=both         # run twice, emit both runtime_fast.json + runtime_throttled.json
```

When `--throttle=lh-mobile` (the v5 default):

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
  "schema_version": "v5.0",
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
(§5 of the v5 plan).

---

## Section 7.5-C — Smoke-test command

From the repo root, against `sites/botanic-com-pl/v5/`:

```bash
# Phase 1 — runner produces lab + throttled + radar artifacts
node runners/runtime_browser_probe_v5.js \
  --url https://botanic.com.pl/ \
  --throttle both \
  --out sites/botanic-com-pl/v5/audit-data/perf/

# Field axis via PSI-unkeyed
python3 -m tools.open_sources_fetchers psi \
  --url https://botanic.com.pl/ --strategy mobile \
  --out sites/botanic-com-pl/v5/audit-data/perf/field_cwv.json

# Radar baseline
python3 -m tools.open_sources_fetchers radar \
  --endpoint /quality/iqi/summary --location PL \
  --out sites/botanic-com-pl/v5/audit-data/perf/radar_baseline.json

# Gate check (must exit 0 for the perf/field_cwv.json gate)
python3 tools/gate_check.py \
  --site-run-root sites/botanic-com-pl/v5/ \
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
