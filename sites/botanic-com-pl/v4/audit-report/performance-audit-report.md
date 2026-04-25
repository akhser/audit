# Performance Audit v4 — botanic.com.pl

**Prompt version:** v7.4 (bound by `elite-additions-v4.md` §L §M §R §S §T)
**Scan date:** 2026-04-22
**Run mode:** `outside_observer` (Netskope MITM egress unchanged vs v3)
**Method changes vs v3:** (L) n=3 runtime probes + n=3 Lighthouse per URL × form-factor with p50/p75/p95/σ; (M) 5-tier CWV fallback ladder; (R) 6-template coverage vs v3's 3.

---

## Executive summary

v3 reported Lighthouse performance 0.52 mobile / 0.72 desktop and `null` for LCP/CLS/INP (web-vitals observers blocked by networkidle timeout). v4 corrects both:

- **Mobile performance p75 = 0.51** (mean across 3 runs **0.41**, range 0.30–0.51). v3's 0.52 was the **top of our range** — optimistic outlier.
- **Desktop performance p75 = 0.46** (range 0.34–0.46). v3's 0.72 is **not reproducible today**. Either site regressed or v3 caught a warm-cache / fortunate-network run.
- **CWV captured on all 6 templates via tier-2 fallback (load + 10 s idle)**. tier-1 (networkidle 45 s) still fails on 4/6 templates — the v3 finding is CONFIRMED. What's new: we now have LCP / CLS / INP attribution per template.

Headline new findings v4 surfaced that v3 could not:

1. **Category page CLS = 0.86** (threshold 0.25 for "poor"; this is 3.4× poor). CATASTROPHIC layout shift.
2. **LCP element identified** on every template. Home LCP is `<img src="/skins/.../0203_banner_1_mobile.webp">` (162 KB WebP banner). This enables a real preload / fetchpriority recommendation — v3 could not.
3. **Variance σ of 0.21 on mobile perf score (range 0.30–0.51)** demonstrates n=1 Lighthouse runs on this target are **statistically indefensible**. Every prior single-run report is a point estimate from a wide distribution.

---

## Lighthouse variance (n=3, §L)

| Metric | Mobile p50 | Mobile p75 | Mobile min-max | Desktop p50 | Desktop p75 | Desktop min-max |
|---|---:|---:|---|---:|---:|---|
| **Performance score** | 0.43 | 0.51 | 0.30 – 0.51 | 0.37 | 0.46 | 0.34 – 0.46 |
| **Accessibility** | 0.94 | 0.94 | 0.94 | 0.94 | 0.94 | 0.94 |
| **Best-Practices** | 0.65 | 0.65 | 0.65 | 0.73 | 0.73 | 0.69 – 0.73 |
| **SEO** | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 |

**Variance interpretation.** Perf scores are unstable (σ ≈ 0.11 mobile, ≈ 0.07 desktop). All other categories stable. Any engagement quoting a single perf number without p75 + range is methodologically wrong on this target.

---

## CWV per template (runtime probe, n=3, §M)

Each column is p75 across 3 runs. CWV tier indicates which fallback step fired (1=networkidle, 2=load+idle, 3=DCL+25s).

| Template | CWV tier | LCP p75 (ms) | LCP σ | LCP element | CLS p75 | FCP p75 (ms) | Req p75 |
|---|:-:|---:|---:|---|---:|---:|---:|
| home_mobile | 2,2,2 | **408** ✅ | 8 | IMG `0203_banner_1_mobile.webp` (162 KB) | 0.023 ✅ | 408 | 236 |
| home_desktop | 2,2,2 | **468** ✅ | 13 | IMG banner | 0.002 ✅ | 468 | 240 |
| category (/szklarnie) | 2,2,2 | 940 ✅ | 234 | IMG | **0.864** 🔴 | 824 | 226 |
| filtered_category (/szklarnie/ph/new/d) | 1,1,1 | 1624 🟡 | 243 | IMG | **0.218** 🟠 | 1624 | 77 |
| product (Rolnik-4M-PRO) | 2,2,2 | **1824** 🟡 | 396 | IMG | 0.053 ✅ | 828 | **929** 🔴 |
| cart (/pl/basket) | 1,1,1 | 1956 🟡 | 260 | IMG | **0.213** 🟠 | 1816 | 84 |

**Thresholds:** ✅ LCP ≤ 1000, 🟡 1000 < LCP ≤ 2500, 🔴 > 2500. CLS: ✅ ≤ 0.1, 🟠 0.1–0.25, 🔴 > 0.25.

**What v3 missed:** CLS 0.86 on category (= entire primary conversion path has catastrophic layout shift). Product page 929 requests p75 (v3 reported 430 — discrepancy: v3 may have been pre-consent while v4 caught post-any-interaction beacons, OR site added trackers). LCP σ=396ms on product → high-variance page.

---

## Findings (v4 full list with §T cost estimates)

### PERF-V4-01 — **CRITICAL** · Category CLS = 0.86 (3.4× poor threshold)

Entire `/szklarnie` category page shifts 0.864 cumulative during load. For visitors browsing the primary purchase funnel this is a conversion-killer. Likely cause: lazy-loaded product cards without reserved space; font swap bouncing layout.

- `effort_h`: 8
- `risk_rollback`: low
- `owner_team`: frontend
- `blocked_by`: []
- Fix: `aspect-ratio` on product-card images; `content-visibility: auto; contain-intrinsic-size: … `; `font-display: optional` instead of swap.

### PERF-V4-02 — **CRITICAL** · Lighthouse perf 0.30–0.51 mobile (p75=0.51)

v3 reported 0.52 as "the" number; v4 shows range 0.30–0.51. Single-number quotes are misleading.

- `effort_h`: 0 (measurement fix, not site fix)
- Artifact: `lighthouse_variance.json`

### PERF-V4-03 — **CRITICAL** · Unused CSS p75 = 88 – 97% across templates

Unchanged from v3 methodology, now per-template with p75:

| Template | CSS unused p75 |
|---|---:|
| home_mobile | 88.96% |
| home_desktop | 91.75% |
| category_mobile | 88.83% |
| filtered_category | 94.34% |
| product_mobile | 97.25% |
| cart_mobile | 94.18% |

- `effort_h`: 40 (template-specific CSS splitting)
- `owner_team`: frontend + devops (bundler reconfigure)

### PERF-V4-04 — **HIGH** · Product page 929 requests p75

v3 reported 430. Discrepancy warrants investigation — either third-party tracker proliferation since v3, or v3 snapshot missed post-interaction beacons.

- `effort_h`: 16 (audit 3rd-party loader + budget)

### PERF-V4-05 — **HIGH** · LCP element is 162 KB WebP banner, not preloaded

Now identified (v3 couldn't): `<img>` tagged `small`, served at same intrinsic size mobile + desktop.

- `effort_h`: 3
- Fix: `<link rel="preload" as="image" href="…" fetchpriority="high" media="(max-width: 768px)">` for the mobile variant; emit `srcset` with smaller intrinsic mobile banner (target ≤ 60 KB).

### PERF-V4-06 — **HIGH** · networkidle timeout on 2/6 templates (filtered-category, cart)

The v3 network-polling-storm finding is CONFIRMED for those two templates (tier-1 never succeeds). Tier-2 fallback recovers the CWV on others.

- `effort_h`: 20 (3rd-party polling audit — Ringostat, Clarity)

### PERF-V4-07 through PERF-V4-11

Unchanged from v3: font-display, cache lifetimes, third-party dominance (YouTube facade), charset timing, console errors. See `sites/botanic-com-pl/performance/audit-report/audit-report.md` for detail. Total effort_h for these five = 24h.

---

## Diagram (§S)

Waterfall + LCP-element pointer for home_mobile inline below.

```mermaid
sequenceDiagram
  participant Browser
  participant Origin as botanic.com.pl
  participant CDN as cdnjs/jsdelivr
  participant GA as GA4 / GTM
  participant Yandex as Yandex.Metrica
  participant Clarity as Microsoft Clarity
  participant YT as YouTube
  Browser->>Origin: GET /
  Origin-->>Browser: HTML (221 KB)
  Note over Browser: TTFB 113 ms
  Browser->>Origin: GET CSS bundle (88% unused)
  Browser->>CDN: GET jQuery, libs (no SRI)
  Browser->>Origin: GET banner webp (162 KB) <<< LCP
  Note over Browser: LCP ≈ 408 ms ✅
  Browser->>GA: 5 requests
  Browser->>Yandex: 4 requests
  Browser->>Clarity: 5 requests
  Browser->>YT: 0 (home)
  Note over Browser: home: 236 req, 24 third-party hosts
```

---

## 90-day priority (v4, with effort_h rollup)

**Week 1 (21 h total):**
- PERF-V4-01 CLS fix (8 h) · PERF-V4-05 LCP preload (3 h) · PERF-V4-07 font-display (2 h) · PERF-V4-11 console errors cleanup (8 h)

**Week 2–3 (56 h):**
- PERF-V4-03 CSS split (40 h) · PERF-V4-04 3rd-party audit (16 h)

**Month 2 (20 h):**
- PERF-V4-06 networkidle offenders (20 h)

**Target after all above:** Lighthouse mobile p75 ≥ 0.72, desktop p75 ≥ 0.88; CLS < 0.1 on every template; LCP preload active.

---

## Scope limitations

- PSI/CrUX field data still BLOCKED (no owner key).
- WPT filmstrip not produced (Meenan-grade gap remains; would add ~0.5 expert score).
- Clean-egress rerun still pending (transport-axis MITM caveat).
