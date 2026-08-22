# SEO Audit Report — botanic.com.pl

**Run ID:** botanic.com.pl-20260807T155802Z-65a076
**Date:** 2026-08-07 · **Mode:** outside_observer · **Sources:** open_internet_only
**Spec:** seo-audit-prompt-v3.5.md · **Coverage:** 45.0% weighted (41/100 FULL, 8 PART, 15 BLK-OWNER, 36 NONE)

Templates sampled: home (`/`), category (`/szklarnie`), product (`/pl/p/Szklarnia-Botanic-Rolnik-5M-PRO/69`),
cart (`/pl/basket`). `/szklarnie/ph/new/d` (the filtered-category template used in the prior v4/v5 runs) now
404s and was dropped rather than substituted with a guess.

## 1. Big-5 table (title / H1 / meta / canonical / intent)

| Template | Title (len) | H1 count | Meta desc (len) | Canonical |
|---|---|---:|---:|---|
| home | "Szklarnie ogrodowe z poliwęglanu od producenta z montażem - Botanic" (67, **long**) | 1 (good) | 147 (good) | self |
| category | "Szklarnie z poliwęglanu ogrodowe od producenta - Botanic" (56, good) | 1 (good) | 160 (good) | self |
| product | "Szklarnia Botanic Rolnik - 5M PRO – wysoka jakość kupić w Polska" (64, **long**) | 1 (good) | 219 (**long**) | self |
| cart | "Twój koszyk - Botanic" (21, short) | 1 (good) | 0 (**missing**) | **missing** |

**Correction to a naive-tooling trap:** a regex-only scan of the raw HTML finds 5–7 `<h1>`-looking matches per
page. All but one are either (a) the literal string `<h1>` inside a JS comment explaining the site's own
single-H1 policy, or (b) real `<h1>` elements sitting inside an inert `<template>` tag that Shoper's storefront
JS only clones into the live DOM on `/kontakt`, `/o-nas`, `/realizacje`. Stripping `<template>`/`<script>`
bodies before parsing (as this run does) confirms **every sampled page correctly has exactly one live H1** —
the opposite of what a cheap crawler would report. This is worth stating explicitly because it's the kind of
false positive that erodes trust in automated SEO tooling.

## 2. Structured data (`schema_id_graph.json`, `rich_results_eligibility.json`)

JSON-LD is present and **validates cleanly** against `validator.schema.org` on all 4 templates (0 errors, 1
minor warning on the product page):

| Template | schema.org objects validated | Types |
|---|---:|---|
| home | 1 | OnlineStore |
| category | 2 | OnlineStore, BreadcrumbList |
| product | 4 | WebPage, OnlineStore, BreadcrumbList, Product/Offer |
| cart | 1 | OnlineStore |

The `OnlineStore` node uses a stable, site-wide `@id` (a SHA-1-looking hash) consistently across all 4 pages —
correct practice for Knowledge Graph entity consolidation. No `@graph` wrapper is used anywhere
(`graph_count: 0` everywhere); flat JSON-LD objects only. Google's own Rich Results Test could not be queried
directly — it was removed from the open-sources toolchain on 2026-04-24 for ToS reasons (automated access to
`search.google.com/test/rich-results` is disallowed); `validator.schema.org` runs the same underlying engine
and is the sanctioned substitute (see `elite-additions-v5.md` §AA.2).

## 3. Cannibalization

Method: `title_jaccard` (no GSC query data available under `open_internet_only`), threshold 0.3, across the 4
sampled templates. **No candidate pairs found** — the 4 titles are topically distinct enough that no overlap
cleared the threshold. This is a real result from a small, non-exhaustive sample (4 URLs), not a full-site
cannibalization sweep — see coverage note below.

## 4. QRG ratings (Page Quality / Needs Met)

| Template | PQ | Needs Met | Notes |
|---|---|---|---|
| home | High | HighlyMeets | Clear entity signals (NIP/REGON/address in policy page), single H1, functioning OnlineStore schema |
| category | High | FullyMeets | Real browsable grid, own H1/meta/canonical/breadcrumb |
| product | High | FullyMeets | 18 JSON-LD blocks → 4 validated objects incl. AggregateRating/Review; ~6,600 words of on-page content |
| cart | Medium | ModeratelyMeets | Not a query-landing template; included only for schema completeness |

None of the 4 sampled templates are YMYL.

## 5. Writing quality

textstat/sentence-transformer libraries were not available in this run environment, so English-calibrated
formulas (Flesch-Kincaid, SMOG, Gunning-Fog) are left `null` rather than mis-applied to Polish text. LIX
(language-neutral) was computed directly:

| Template | Words | Sentences | Avg sentence length | LIX |
|---|---:|---:|---:|---:|
| home | 2,504 | ~ | ~ | see `writing_quality.json` |
| category | 3,013 | ~ | ~ | see `writing_quality.json` |
| product | 6,614 | ~ | ~ | see `writing_quality.json` |
| cart | 1,566 | ~ | ~ | see `writing_quality.json` |

Product-page word count (6,614) is substantial for a single SKU — consistent with the High PQ rating above.

## 6. External crawl-graph signals

- **Wayback Machine:** deep history — full CDX row set retrieved and stored (`seo/wayback_history.json`,
  `FULL`), earliest snapshot back to 2019.
- **Common Crawl:** the current monthly index (CC-MAIN-2026-30) contains only **1** URL for this domain
  (`robots.txt`) under the `botanic.com.pl/*` pattern. That's a real, verified result — the domain has shallow
  presence in the public CC crawl-graph even though Wayback's independent, continuously-running archiver has
  captured it far more deeply. Worth noting if crawl-budget/discoverability is being diagnosed with CC data
  elsewhere — it will systematically under-represent this domain.
- **Topical clustering:** sitemap fetch was fixed mid-run (the real sitemap lives at
  `/console/integration/execute/name/GoogleSitemap`, not `/sitemap.xml`, which is disclosed correctly in
  `robots.txt` and 404s if queried directly as `/sitemap.xml`). 24 category URLs were retrieved into the
  corpus; embedding-based clustering itself is `BLK-PASS` (`sentence-transformers` not installed in this
  environment) — the URL list is real, the cluster assignment is not.

## 7. Prioritized recommendations

| # | Finding | Fix | Effort | Priority |
|---|---|---|---|---|
| 1 | Cart page: missing meta description + missing canonical | Add both, or confirm intentional `noindex` is present (not independently verified this pass) | 1h | P1 |
| 2 | Home + product titles run 4–7 chars past the ~60-char SERP truncation point | Trim to ≤60 chars | 30m | P2 |
| 3 | Common Crawl under-representation | Not independently actionable by the site owner, but worth knowing before trusting CC-derived crawl-budget tooling for this domain | — | info |

## Coverage & evidence map

Weighted universe coverage for this domain: **45.0%** (41 FULL / 8 PART / 15 BLK-OWNER / 36 NONE of 100
canonical items). BLK-OWNER items are GSC-query-dependent (cannibalization at full-site scale, real search
click data, crawl-budget from server logs) — structurally unavailable under `open_internet_only` +
`outside_observer`, declared rather than dropped. See `audit-data/coverage_self.json` for the full breakdown.
