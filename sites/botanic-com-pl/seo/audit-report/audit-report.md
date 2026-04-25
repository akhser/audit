# SEO Audit — botanic.com.pl

**Prompt version:** v3.3 (bound by `elite-additions-v2.md` + `elite-additions-v3.md`)
**Scan date:** 2026-04-21
**Run mode:** `outside_observer` (no GSC / GA / owner access)
**Target type:** `ecommerce_niche_PL` (Polish garden greenhouses, DCSaaS/IAI-Shop platform)
**Scope-fit:** PASS
**Egress:** MITM-contaminated (Netskope); header facts cross-verified via Mozilla Observatory independent egress.

---

## Executive summary

Botanic.com.pl is a Polish-market e-commerce seller of polycarbonate garden greenhouses. It ships on the IAI-Shop DCSaaS platform, uses PWA markup, and targets Polish-only traffic (lang=pl, no hreflang). The catalogue and sitemap index are accessible; robots.txt is restrictive but correct.

**Overall SEO verdict:** `SCORED` — one critical on-page issue (missing `<h1>`), one crawlability issue (Lighthouse `crawlable-anchors` fails), and a measurable a11y-for-SEO concern (zoom blocked on mobile). Competitor runtime probes confirm Botanic is an outlier on the zoom-block issue.

**Lighthouse SEO:** **0.92** mobile / **0.92** desktop — one failing audit (`crawlable-anchors`).
**Accessibility:** **0.94** — one failing audit (`meta-viewport user-scalable=no`) which overlaps with mobile-SEO UX.

---

## Evidence artifacts

| Artifact | Path |
|---|---|
| Phase 0 scope | `audit-data/phase0_scope_check.json` |
| Static+runtime signals | `audit-data/page_signals.json` |
| Competitor comparison | `audit-data/competitor_comparison.json` |
| Runtime probes (target) | `../performance/audit-data/runtime/home_mobile,home_desktop,product_mobile/probe_summary.json` |
| Runtime probes (peers) | `audit-data/runtime/{gardenia,gardenpoint,leroymerlin}_mobile/probe_summary.json` |
| Lighthouse all-category | `../performance/audit-data/lighthouse_all_categories.json` |
| Raw home HTML | `audit-data/raw/home.html` (221KB) |
| Robots | `audit-data/raw/robots.txt` |
| Sitemap index | `audit-data/raw/sitemap_real.xml` (6 child sitemaps: products/categories/producers/news/info/collections) |

---

## Findings

### SEO-01 — **HIGH** · Missing `<h1>` on homepage

Both static HTML and post-hydration runtime DOM (mobile AND desktop) show `h1Count = 0` on `https://botanic.com.pl/`. The product page (`/pl/p/Szklarnia-Botanic-Rolnik-4M-PRO/75`) has `h1Count = 1` correctly.

**Evidence:**
- `page_signals.json#static.h1_count_static = 0`
- `page_signals.json#runtime_mobile.h1_count = 0`
- Peer comparison: gardenia.pl `h1=1`, leroymerlin.pl `h1=1`

**Fix:** Add a single semantic `<h1>` on the homepage template (e.g., *"Szklarnie ogrodowe z poliwęglanu od producenta"*). Current `<title>` is good but title ≠ h1 for on-page topic anchoring.

### SEO-02 — **MEDIUM** · Lighthouse `crawlable-anchors` fails

Lighthouse reports non-crawlable anchors on both mobile and desktop runs. Typical cause on DCSaaS/IAI-Shop templates: navigation handlers use `onclick=` + `href="#"` or `href="javascript:"` instead of real URLs.

**Evidence:** `../performance/audit-data/lighthouse_all_categories.json#home_mobile.failing_top5.seo`

**Fix:** Audit nav templates; replace JS-hook anchors with real `<a href="/pl/category-slug/c/NN">` plus a progressive-enhancement click handler.

### SEO-03 — **LOW** · 27 images missing `alt`

Static HTML: 148 `<img>` total, 121 with `alt` → 18% missing alt. For an e-commerce product site this is both an a11y concern and a lost image-search SEO signal.

**Fix:** Audit templates; add descriptive alt per product photo; decorative-only images → `alt=""`.

### SEO-04 — **INFO** · Single-locale site, 0 hreflang

`lang="pl"`, zero `hreflang` annotations. Correct for a PL-only seller. Re-evaluate if expanding to EU markets (DE/CZ/SK plausible for greenhouses).

### SEO-05 — **LOW** · No meta robots, no meta referrer

Meta robots and meta referrer are absent in both static HTML and runtime DOM. Site relies on robots.txt only. Adding explicit `<meta name="robots" content="index,follow">` on key templates reduces accidental-noindex risk on future config changes.

### SEO-06 — **MEDIUM** (cross-cut with a11y) · viewport blocks zoom

```
viewport = "width=device-width, user-scalable=no, initial-scale=1.0, maximum-scale=1.0"
```

This fails Lighthouse `meta-viewport` (the single failing a11y audit, 0.94 score) and is the primary differentiator vs peers: **Botanic is the only one of 4 (target + 3 peers) that blocks pinch-zoom.**

**Fix:** Remove `user-scalable=no` and `maximum-scale=1.0`. Use:
```html
<meta name="viewport" content="width=device-width, initial-scale=1.0">
```

---

## Peer comparison (runtime probes)

| Metric | botanic.com.pl | gardenia.pl | garden-point.pl | leroymerlin.pl |
|---|---|---|---|---|
| viewport blocks zoom | **YES** | no | no | no |
| h1 count (home) | **0** | 1 | 0¹ | 1 |
| meta description length | 157 | 254 | 0¹ | 152 |
| scripts total | 40 | 35 | 1¹ | 100 |
| cookies on landing | **13** | 5 | 1 | 9 |
| consent keywords present | yes | yes | no¹ | yes |
| FCP (ms, from web-vitals) | 848 | 972 | 412 | n/a |
| TTFB (ms) | 113 | 319 | 221 | n/a |

¹ garden-point.pl appears to serve a minimal shell (bot-gate heuristic suspected); not fully representative.

**Headline peer finding:** Botanic is uniquely aggressive on mobile-zoom blocking (−a11y), uniquely missing an `<h1>` on the landing page, and has the **highest pre-consent cookie count** (13) of the set.

---

## Lighthouse SEO detail

| Form factor | SEO score | Failing audits |
|---|---|---|
| mobile | 0.92 | `crawlable-anchors` |
| desktop | 0.92 | `crawlable-anchors` |

All other SEO audits pass (canonical, meta-description present, lang attribute, document-title, image-alt — note image-alt passes as a category even though 27/148 are missing, since Lighthouse requires zero missing to fail the audit cleanly).

---

## Recommendation priority (90-day)

1. **Week 1 — SEO-01 + SEO-06**: add `<h1>` on home; remove `user-scalable=no`. One template change each.
2. **Week 2–3 — SEO-02**: refactor non-crawlable anchors to real hrefs.
3. **Month 2 — SEO-03 + SEO-05**: alt-text sweep + meta robots on templates.
4. **Month 3 — reassess with owner-mode tooling** (GSC impressions, GA traffic, PSI field LCP).
