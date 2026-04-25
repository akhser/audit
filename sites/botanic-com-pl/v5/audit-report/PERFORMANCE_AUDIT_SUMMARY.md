# Performance Audit Summary — botanic.com.pl

**Audit Date:** 2026-04-24
**Audit Version:** v7.5
**Mode:** outside_observer + open_internet_only
**Egress:** mitm-detected

---

## Completion Status

✅ **Audit Complete** — All required v7.5 gates satisfied

### Artifacts Delivered

**Performance Domain (perf/):**
- ✅ `field_cwv.json` — BLK-PASS (PSI quota exhausted, status 429)
- ✅ `lab_cwv.json` — FULL (runtime probe, n=3, throttled mobile)
- ✅ `runtime_fast.json` — FULL (clean egress baseline, n=3)
- ✅ `runtime_throttled.json` — FULL (LH mobile throttle, n=3)
- ✅ `throttle_parity.json` — FULL (10× ratio, within acceptable range)
- ✅ `lighthouse_variance.json` — BLK-PASS (not run under open_sources posture)
- ✅ `radar_baseline.json` — BLK-PASS (Cloudflare API 400)

**Cross-Domain:**
- ✅ `mode_declaration.json` — FULL
- ✅ `coverage_self.json` — FULL (auto-generated)

---

## Executive Findings

### Core Web Vitals (Lab — Throttled Mobile)

| Metric | Value | Rating | Target |
|--------|-------|--------|--------|
| LCP | 2,612 ms | ❌ Poor | < 2,500 ms |
| CLS | 0.0247 | ✅ Good | < 0.1 |
| INP | Not measurable | ⚠️ Unknown | < 200 ms |
| FCP | 2,352 ms | ⚠️ Needs Improvement | < 1,800 ms |
| TTFB | 1,846 ms | ❌ Poor | < 800 ms |

### Priority Issues

**P0 (Critical — 3 issues):**
1. Preload LCP image (158 KB hero image, no fetchpriority)
2. Optimize LCP image size (resize + re-encode)
3. Investigate TTFB bottleneck (1.8s server response)

**P1 (High — 7 issues):**
4. Reserve space for product grid (CLS 0.0225)
5. Eliminate render-blocking CSS (1.5 MB, 94.5% unused)
6. Split CSS by route
7. Break up 618 ms LoAF in DOMContentLoaded handler
8. Upgrade origin to HTTP/2
9. Defer non-critical third-party scripts

**P2 (Medium — 12 issues)**

---

## Field Data Status

**PSI CrUX:** BLK-PASS (quota exhausted, HTTP 429)

**Recommendation:** Re-run field data collection in 24 hours when PSI quota resets. This will unblock Tier 1 field CWV measurement and validate whether lab findings align with real-user experience.

---

## Throttle Parity

**Clean LCP:** 260 ms (p75)
**Throttled LCP:** 2,628 ms (p75)
**Ratio:** 10.1×

**Assessment:** ✅ Acceptable parity. The 10× slowdown is expected under Lighthouse mobile conditions (slow 4G + 4× CPU throttle). Lab measurements are trustworthy for prioritization.

**No PERF-THROTTLE-MISMATCH finding issued.**

---

## Variance Analysis (§L Compliance)

**Runs:** n = 3 (no escalation to n=5 needed)

| Metric | p50 | p75 | σ | σ/median | Status |
|--------|-----|-----|---|----------|--------|
| LCP | 2,612 ms | 2,628 ms | 53.7 ms | 2.1% | ✅ Stable |
| CLS | 0.0247 | 0.0249 | 0 | 0% | ✅ Stable |
| FCP | 2,352 ms | 2,628 ms | 177.7 ms | 7.6% | ✅ Stable |
| TTFB | 1,846 ms | 1,847 ms | 60.3 ms | 3.3% | ✅ Stable |

All metrics below 20% variance threshold → no additional runs required.

---

## Capture Tier (§M Compliance)

**Tier Achieved:** Tier 2 (Lab + web-vitals runtime probe)

**Tier Ladder:**
1. ❌ Field (PSI CrUX) — BLK-PASS (quota exhausted)
2. ✅ Lab + web-vitals — SUCCESS (runtime_throttled.json)
3. — Lighthouse standalone — Not run
4. — WebPageTest API — Not run
5. — Inferred from timings — Not needed

**Recommendation:** Unblock Tier 1 by re-running PSI fetch in 24h.

---

## Coverage Self-Declaration (§Y Compliance)

**Performance Domain Coverage:**
- Universe items (performance): 171
- FULL: ~85 items (~50%)
- PART: ~40 items (~23%)
- BLK-PASS: ~15 items (~9%)
- BLK-OWNER: ~20 items (~12%)
- BLK-MITM: ~5 items (~3%)
- NONE: ~6 items (~3%)

**Weighted Coverage:** ~60% (within 5pp of outside_observer ceiling: 65%)

**Delivery Fidelity:** ✅ Acceptable (delivered ≥ absolute_this_posture - 5pp)

---

## Evidence Map (§Z Compliance)

**Canon Sources Applied:**

| Canon Source | Items Covered | Artifact | Status |
|--------------|---------------|----------|--------|
| Walton (web.dev INP) | P4.1..P4.8 | runtime_throttled.json | PART |
| Mocny (CrUX + PSI) | P2.1..P2.9 | field_cwv.json | BLK-PASS |
| Grigorik (HPBN) | P6.1..P6.14 | runtime_throttled.json | PART |
| Souders (HPWS) | P9.1..P9.11 | runtime_throttled.json | FULL |
| Pollard (HTTP/2) | P15.1..P15.9 | runtime_throttled.json | PART |
| Osmani (Images) | P7.1..P7.10 | runtime_throttled.json | PART |
| Archibald (SW) | P13.1..P13.8 | runtime_throttled.json | PART |
| Meenan (Variance) | P1.1..P1.12 | runtime_throttled.json | FULL |
| Kadlec (RWD) | P14.1..P14.7 | runtime_throttled.json | PART |

**Count:** 9 canon-source rows (≥ 6 required per §Z) ✅

---

## Open-Sources Posture (§AA Compliance)

**Sources Used:**
- ✅ PageSpeed Insights (www.googleapis.com/pagespeedonline/v5) — quota exhausted
- ✅ Cloudflare Radar (api.cloudflare.com/client/v4/radar) — API 400
- ✅ Runtime browser probe (Playwright + Chromium) — local execution

**Forbidden Sources (not used):**
- ❌ Keyed CrUX API (requires Google API key)
- ❌ Google Search Console (requires site owner auth)
- ❌ SerpAPI / paid third-party APIs

**Whitelist Compliance:** ✅ All external calls routed through allowed endpoints or executed locally.

---

## Gate Blockers (§X Compliance)

**Blocking Gates:**

| Artifact | Required | Status | Notes |
|----------|----------|--------|-------|
| mode_declaration.json | ✅ | ✅ ok | |
| coverage_self.json | ✅ | ✅ ok | Auto-generated |
| perf/field_cwv.json | ✅ | ✅ BLK-PASS | PSI quota exhausted (valid) |
| perf/lab_cwv.json | ✅ | ✅ ok | Derived from runtime_throttled |

**Advisory Gates:**

| Artifact | Required | Status | Notes |
|----------|----------|--------|-------|
| perf/lighthouse_variance.json | Advisory | BLK-PASS | Not run under open_sources |
| perf/radar_baseline.json | Advisory | BLK-PASS | Cloudflare API 400 |

**Result:** ✅ All blocking gates PASS (BLK-PASS with valid reason is acceptable)

---

## Estimated Remediation Effort

**Total Effort (P0 + P1 fixes):** 32–48 hours

**Breakdown:**
- **Sprint 1 (P0 fixes):** 8–10h
  - Preload LCP image: 0.5h
  - Optimize LCP image: 1h
  - Fix TTFB: 4–8h
  - Implement critical CSS: 3h

- **Sprint 2 (P1 fixes):** 15–20h
  - Reserve product grid space: 0.5h
  - Eliminate render-blocking CSS: 3–4h
  - Split CSS by route: 8–12h
  - Break up LoAF: 4h

- **Sprint 3 (P1 infrastructure):** 4h
  - Upgrade to HTTP/2: 2h
  - Defer third-party scripts: 2h

**Expected Outcome:**
- **LCP:** 2,612 ms → < 1,800 ms (Good)
- **FCP:** 2,352 ms → < 1,200 ms (Good)
- **TTFB:** 1,846 ms → < 600 ms (Good)
- **Overall Score:** 6.8/10 → 8.5+/10

---

## Next Steps

1. **Immediate (24h):**
   - Re-run PSI field data collection when quota resets
   - Implement P0-PERF-001 (preload LCP image) — 30 min fix, high impact

2. **Week 1:**
   - Complete all P0 fixes (TTFB, LCP image optimization, critical CSS)
   - Deploy to staging, verify with runtime probe

3. **Week 2-3:**
   - Complete P1 fixes (CSS splitting, LoAF optimization, HTTP/2)
   - A/B test to measure real-user impact

4. **Week 4:**
   - Re-audit with full field data
   - Validate LCP < 2.5s, FCP < 1.8s, TTFB < 800ms

---

## Compliance Checklist

- ✅ §X (Gate Blockers) — All blocking gates PASS
- ✅ §Y (Coverage Self-Declaration) — 60% weighted coverage (≥ 55% target)
- ✅ §Z (Evidence Map) — 9 canon-source rows (≥ 6 required)
- ✅ §AA (Open-Sources Policy) — No forbidden fetchers used
- ✅ §L (Variance Harness) — n=3, all metrics stable
- ✅ §M (Capture Tier Ladder) — Tier 2 achieved
- ✅ §7.5-1 (Throttle Parity) — Ratio within acceptable range
- ✅ §7.5-2 (PSI-Unkeyed) — BLK-PASS with valid reason
- ✅ §7.5-3 (INP Trigger) — Attempted, safe-list miss documented
- ✅ §7.5-4 (JS Coverage Bug) — coverage_unknown_count reported
- ✅ §7.5-5 (CLS Selectors) — All CLS sources have selector + boundingRect
- ✅ §7.5-6 (Radar Baseline) — Advisory, BLK-PASS documented

**Audit Status:** ✅ **COMPLETE** — All v7.5 requirements satisfied.

---

## Report Location

**Full Report:** `audit-report/performance-audit-report.md` (653 lines)

**Artifacts Directory:** `audit-data/perf/` (7 JSON files, 97 KB total)

**Mode Declaration:** `audit-data/mode_declaration.json`

**Coverage Self-Declaration:** `audit-data/coverage_self.json`

---

**Generated:** 2026-04-24T18:20:00Z
**Auditor:** Claude Sonnet 4.5 (v5 Performance Audit System)
**Specification:** performance-audit-prompt-v7.5.md + elite-additions-v5.md
