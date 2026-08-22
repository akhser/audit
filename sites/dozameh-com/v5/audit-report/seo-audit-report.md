# dozameh.com — SEO Audit Report

**Prompt family:** `seo-audit-prompt-v3.5.md` (v3.5 delta over v3.md) + `elite-additions-v5.md` + `global-review-criteria-v1.5.md`
**Report type:** Phase 2–4 analyst report over already-collected Phase 1 evidence (outside_observer, single-agent substitute run)
**Generated:** 2026-08-08

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`, per global-review-criteria-v1.5 §A.6)*

```
mode:              outside_observer
egress:            clean
sources_posture:   open_internet_only
site:               dozameh.com
run_id:              dozameh.com-20260807T162931Z-4249dc
schema_version:      v5.0
generated_at:        2026-08-07T16:29:31Z
ceilings:
  outside                    65.0%
  outside + §N               72.0%
  owner (future)             80.0%
  absolute_this_posture      65.0%
```

**Delivered coverage, this run** (`audit-data/coverage_self.json`, `generated_at: 2026-08-07T16:52:53Z`):

- `weighted_overall_pct` (all four domains blended): **63.6%**
- `domains.seo.weighted_pct` (self-declared, this domain): **42.5%**

Both numbers are cited verbatim from `coverage_self.json` as global-review-criteria-v1.5 §A.6 requires. Unlike the sibling performance report from this same run (which flagged a 90.4%-vs-65%-ceiling inflation bug), the SEO self-declared figure of 42.5% sits comfortably **under** this run's 65.0% ceiling — no §9.7 "reported above ceiling" violation here. But §0 below shows the 42.5% figure is still not fully trustworthy in its *internal composition*, for a related-but-distinct reason: the same coarse per-category fallback pattern is present, including one category whose `evidence_path` points at a **performance** artifact from inside the **seo** domain block.

---

## §0 — Coverage-integrity note (read this before the findings)

`coverage_self.json`'s `domains.seo.items` array assigns each of the 100 universe sub-items (`S1.1`..`S15.6`) a status derived from a per-category existence check, the same `CATEGORY_DEFAULTS` fallback mechanism documented in this run's performance report §0 (no `universe/detection_rules.json` is present in this repo, so every sub-item in a category inherits that category's single check). Grouping the 100 items by category prefix and cross-referencing each category's `evidence_path` against the real artifact it names surfaces two things worth stating plainly before any findings below:

| Category | N | Status | `evidence_path` | Real artifact status (from the file itself) |
|---|---:|---|---|---|
| S1 | 8 | NONE | — | `artifact_not_emitted` — keyword-research / SERP-feature universe items; no corresponding G1–G10 gate exists for this category, so NONE is accurate |
| S2 | 8 | FULL | `seo/big5_table.json` | File's own `status` is **PART** ("12-URL representative sample… out of ~187 URLs"), not FULL — same blanket-existence-check pattern flagged in the performance report §0 |
| S3 | 7 | FULL | `seo/schema_id_graph.json` | File has no top-level `status` field at all in this run's output and, more importantly, **zero `@id` values were observed on any of the 12 sampled pages** — see G6 below. Marking this FULL is optimistic |
| S4 | 8 | FULL | `seo/qrg_ratings.json` | File's own `status` is **PART** (same 12/187 sample) |
| S5 | 8 | FULL (7) / BLK-PASS (1) | `big5_table.json`, `cannibalization.json`, `topical_coverage.json`, `writing_quality.json` (mixed) | A single category spans four different gate files with different real statuses (PART, PART, BLK-PASS, PART) — the category-level rollup cannot distinguish them |
| S6, S7, S9, S11, S12 | 6+5+6+6+5 = 28 | NONE | — | `artifact_not_emitted` — link-graph/backlink, local-pack, and E-E-A-T-deep-dive universe items genuinely not produced this run; accurate |
| S8 | 7 | PART | **`perf/field_cwv.json`** | **Domain-mismatched evidence path** — a *performance* artifact is cited as the evidence source for 7 items inside the *seo* domain's coverage block. This is very likely the same `CATEGORY_DEFAULTS` fallback bug the sibling performance report's §0 describes, applied cross-domain. Flagged here as a pipeline-integrity defect, not folded into any SEO finding below, since it says nothing about dozameh.com itself |
| S10 | 6 | PART (5) / BLK-OWNER (1) | `seo/cc_crawl_snapshot.json` | File's own `status` is **BLK-PASS** ("fetch_common_crawl_not_exported"), not a mix of PART/BLK-OWNER |
| S13, S14 | 6+8 = 14 | BLK-OWNER | — | `owner_inputs_required_not_reachable_from_outside` — GSC/log-file items, correctly BLK-OWNER under this posture |
| S15 | 6 | FULL | `seo/wayback_history.json` | File's own `status` is **FULL** — this one category-level rollup matches the real artifact |

**Net effect on the headline number:** the 42.5% figure is a mix of one accurate rollup (S15), several optimistic rollups that round PART/BLK-PASS artifacts up to FULL (S2, S3, S4, S10), and one cross-domain evidence-path error (S8) that this report cannot verify against real SEO evidence at all. Because most of the optimistic rounding is *within* the same magnitude (PART→FULL, not NONE→FULL), the direction of the error is inflationary but the run still lands under ceiling — this report treats 42.5% as **directionally believable but not a precise number**, and grounds every finding below in the individual gate artifact's own `status`/`reason` field rather than the category rollup.

**Recommendation to the pipeline owner:** populate `universe/detection_rules.json` for the `seo` domain (mirroring the performance-domain recommendation in the sibling report) and audit `tools/coverage_self_emit.py`'s category-to-artifact mapping table for the S8 cross-domain pointer specifically — it should never resolve a `seo` universe item to a `perf/*.json` path.

Per-gate ground truth used throughout this report (from each artifact's own `status` field, not the coverage rollup):

| Gate | Artifact | `status` | `reason` (if not FULL) |
|---|---|---|---|
| G1 Big-5 | `seo/big5_table.json` | PART | 12-URL sample of ~187 |
| G2 Cannibalization | `seo/cannibalization.json` | PART | `title_jaccard` fallback (sentence-transformers unavailable), not the preferred `title_embedding_cosine` |
| G3 QRG ratings | `seo/qrg_ratings.json` | PART | Same 12-URL sample |
| G4 Writing quality | `seo/writing_quality.json` | PART | Same 12-URL sample; English-calibrated formulas null for Russian |
| G5 Topical coverage | `seo/topical_coverage.json` | BLK-PASS | `sentence_transformers_unavailable_or_failed` — all 200 corpus rows `cluster_id:-1, intent:"unknown"` |
| G6 Schema `@id` graph | `seo/schema_id_graph.json` | (no top-level status; effectively PART) | Zero `@id` on any of 12 pages; `id_consistency:[]` because there is nothing to cross-reference |
| G7 Rich-results eligibility | `seo/rich_results_eligibility.json` | PART | RRT endpoint removed 2026-04-24 (legality); `validator.schema.org` HTTP 429 on 4 attempts; local `json.loads` validation substituted |
| G8 Wayback CDX | `seo/wayback_history.json` | FULL | 42 homepage snapshots, 2019-01-09 → 2026-02-10, plus full asset/page history |
| G9 Common Crawl | `seo/cc_crawl_snapshot.json` | BLK-PASS | `fetch_common_crawl_not_exported` |

---

## Executive summary

dozameh.com is a Russian-language MODX-based B2B dealer site selling agricultural/grain-processing equipment in Belarus (official Dozamech/DOZAMECH dealer), with a phone/WhatsApp order flow rather than a cart. Phase 1 fetched a 12-URL representative sample (home, 2 category pages, 6 product-variant pages across two spec-variant families, 1 blog article, 1 news item) live, out of a ~187–200-URL sitemap-derived corpus.

The single most consequential finding is structural, not cosmetic: **the site's product catalog is built almost entirely from spec-variant pages that share near-identical titles, H1s, and templated content** — 8-way "mini-kombikormovyy-zavod komplektatsiya-1..8", 6-way "zernodrobilka H-119/0..5" (suction), a second 6-way "zernodrobilka H-119/0z..5z" (gravity-fed) family, 6-way vertical mixers, 5-way pellet mills, 5-way vertical augers, 3-way grain dryers, and 4-way crusher repair-kits — eight cannibalization clusters totaling roughly 50 URLs, several rated `high` severity. Compounding this, **not a single JSON-LD block on any of the 12 sampled pages carries an `@id`**, so Google has no explicit signal tying these near-duplicate product pages back to a shared parent entity. On top of the duplication problem, every sampled Product page's structured data reports `Offer.price: "0"` (contradicting the real price shown in visible copy) and a byte-identical, templated `aggregateRating` (5.0/17, author "BelDozaMekh customers") across unrelated SKUs — both are Product rich-result eligibility defects, and the rating pattern matches the self-serving-AggregateRating anti-pattern the audit prompt itself calls out as a manual-action risk.

Canonical tags are **missing on all 12 sampled pages**, including the homepage and both category pages — a basic technical-SEO gap that leaves Google to guess which URL variant (bare/`www`/trailing-slash) is authoritative, which directly compounds the cannibalization problem above. Editorial content (the `/stati/` article and the `/news/` item) carries no `Article`/`BlogPosting`/`NewsArticle` JSON-LD at all — no author, no `datePublished`, no `dateModified` — which is a real freshness/QDF liability specifically for the news template. Wayback history (G8, FULL) confirms the domain has been continuously live and crawled since at least January 2019 with 42 homepage snapshots through February 2026, so index-eligibility age is not the constraint; on-page and structured-data hygiene is.

Per `global-review-criteria-v1.5.md` Gate 2 anti-bias rules, a 12-of-~187-URL sample caps confidence in any site-wide verdict; this report does not claim exhaustive coverage anywhere (status `PART` throughout) and flags the two genuinely blocked axes (topical clustering, G5; Common Crawl baseline, G9) as `BLK-PASS`, not silently scored.

---

## §1 — Environment notes & data collection log

| Item | Value | Confidence |
|---|---|---|
| Sample | 12 URLs (home, 2 category, 6 product-variant across 2 families, 1 article, 1 news item) fetched live via direct GET | measured |
| Corpus for topical/cannibalization inference | ~200 URLs from `sitemap.xml` (G5 cap) / ~187 in the fuller sitemap-derived count cited by `big5_table.json` | measured (URL list only; content not fetched for most) |
| Cart/checkout | None — phone/WhatsApp order flow only; §R template requirement for cart/checkout is genuinely not applicable to this site type | confirmed by site architecture |
| Cannibalization method | `title_jaccard` fallback (threshold 0.6) — `sentence-transformers` unavailable in this environment, so the v3.5-preferred `title_embedding_cosine` (threshold 0.85) could not run | measured; 2 of 8 clusters cross-validated against real fetched titles (Jaccard vs. slug-token delta ≤0.05) |
| Topical clustering (G5) | Did not run — `sentence_transformers_unavailable_or_failed`; all 200 corpus rows carry `cluster_id:-1, intent:"unknown"` | confirmed BLK-PASS |
| RRT / schema.org validator (G7) | Google Rich Results Test HTML endpoint removed from the pipeline 2026-04-24 (Google ToS, legality); `validator.schema.org` returned HTTP 429 on 4 spaced attempts this run | confirmed; local JSON-LD syntax + content validation substituted and clearly labeled as local, not API-sourced |
| Wayback CDX (G8) | Full CDX pull for the apex domain from 2019-01-01 forward | measured, FULL |
| Common Crawl (G9) | `fetch_common_crawl_not_exported` — index snapshot not available this run | confirmed BLK-PASS |
| GSC / owner log data | Not reachable under `outside_observer` | confirmed BLK-OWNER (S13/S14, 14 items) |
| Policy-aware preamble (§3.5-P) | Not produced as a separate context_block artifact this run — no ranking-update-dates fetch is present in the artifact set reviewed | **gap, stated explicitly** — this report does not fabricate core/HCU/spam-update dates it did not independently verify this cycle |
| Soft-404 detector (§3.5-S) | No dedicated soft-404 probe artifact present this run | **gap, stated explicitly** — not fabricated |
| IndexNow probe (G10) | No `findings.json` present in `audit-data/` this run, so no `SEO-INDEXNOW-DECLARED`/`SEO-INDEXNOW-ABSENT` entry exists to cite | **gap, stated explicitly** |

**Gate 1 (Data completeness) verdict:** **partially met.** The 12-URL sample covers every reachable §R template type for this site's architecture (home, category, product, informational/blog, news) and was deliberately chosen to include two full near-duplicate product families for the cannibalization analysis. It is explicitly `PART`, not exhaustive, against the ~187–200-URL corpus. `findings.json` is absent from this run's `audit-data/`, so findings referenced by ID below (e.g. `SEO-CANONICAL-MISSING`, `SEO-SCHEMA-NO-ID`) are this report's own synthesis from the gate artifacts, not a pass-through of a pre-existing findings ledger — stated here rather than presented as if a findings file was consulted.

---

## §2 — Big-5 on-page table (G1, Block S2)

12 of 12 sampled URLs produced a Big-5 row (title / H1 / meta description / canonical / primary intent). Full table: `audit-data/seo/big5_table.json`.

| URL (path only) | Title len | H1 | Meta len / verdict | Canonical | Primary intent |
|---|---:|---|---|---|---|
| `/` | 59 (good) | 1× "«ДозаМех»: сельхозоборудование без наценок и посредников" | 214 / **long** | **missing** | commercial |
| `/products/` | 38 (good) | 1× "Продукция компании БелДозаМех" | 142 / good | **missing** | commercial |
| `/products/kombikormovye-linii/` | 68 (good) | 1× "Линии по производству комбикорма" | 146 / good | **missing** | commercial |
| `/products/…/kombikormovaya-liniya-do-4-t-ch.html` | 53 (good) | 1× | 151 / good | **missing** | transactional |
| `/products/drobilki/…h-119-0.html` | 49 (good) | 1× | 165 / **long** | **missing** | transactional |
| `/products/drobilki/…h-1191.html` | 49 (good) | 1× | 161 / **long** | **missing** | transactional |
| `/products/drobilki/…h-119-2.html` | 49 (good) | 1× | 165 / **long** | **missing** | transactional |
| `/products/…komplektatsiya-1.html` | 57 (good) | 1× | 196 / **long** | **missing** | transactional |
| `/products/…komplektatsiya-2.html` | 57 (good) | 1× | 189 / **long** | **missing** | transactional |
| `/products/…komplektatsiya-3.html` | 57 (good) | 1× | 175 / **long** | **missing** | transactional |
| `/stati/tekhnologiya-proizvodstva-kombikormov.html` | 61 (good) | 1× | 75 / **short** | **missing** | informational |
| `/news/kompaniya-polnogo-proizvodstvennogo-czikla.html` | 40 (good) | 1× | 107 / **short** | **missing** | informational |

**Findings:**

- **`SEO-CANONICAL-MISSING` (High, sitewide):** 12/12 sampled pages have `canonical: null`, `canonical_self_referential: false`. Per G1's own binding rule ("Absence of canonical → finding, do not omit the row"), this is not an isolated defect — it is the site-wide default. With `www`/bare-domain variants both crawlable (per `wayback_history.json`, both `dozameh.com` and `www.dozameh.com` have live 200-status snapshots), this is a real duplicate-content/link-equity-splitting risk, not a theoretical one.
- **Title/H1 hygiene is otherwise genuinely good** — every sampled page has exactly one H1, and 12/12 titles fall in the "good" length band. This is a real strength worth stating plainly, not just a list of problems.
- **Meta description length is inconsistent by template:** category/product pages skew "long" (5 of 12 exceed the target), while the two editorial pages (`/stati/`, `/news/`) skew "short" (75 and 107 chars) — informational content is under-selling itself in the SERP snippet relative to the commercial pages.

---

## §3 — Cannibalization findings (G2, Block S7)

Method: `title_jaccard` fallback (threshold 0.6), not the v3.5-preferred `title_embedding_cosine` — `sentence-transformers` is unavailable in this environment. Two clusters (mini-kombikormovyy-zavod komplektatsiya-1/2/3 and drobilki H-119/0-1-2) are scored from real fetched `<title>` text; the remaining six are inferred from URL-slug tokenization, cross-validated against the two real clusters (Jaccard delta ≤0.05, noted as a defensible proxy given this site's slugs are near-literal transliterations of the visible titles). GSC query-overlap is `BLK-OWNER`.

| Cluster | URLs | Similarity | Severity | Confidence |
|---|---:|---:|---|---|
| Мини-комбикормовый завод, комплектация 1–8 (mini feed-mill packages) | 8 | 0.778 | **high** | high (3/8 titles fetched live) |
| Зернодробилка всасывающая H-119/0–5 (suction grain crusher, kW variants) | 6 | 0.75 | **high** | high (3/6 titles fetched live) |
| Шнековый вертикальный транспортер T-403-P (vertical auger, power/length variants) | 5 | 0.76 | low* | medium (slug-inferred) |
| Вертикальный смеситель Н-033 (vertical mixer, capacity variants) | 6 | 0.619 | medium | medium (slug-inferred) |
| Гранулятор комбикорма GRAN-N (pellet mill, capacity variants) | 5 | 0.59 | medium | medium (slug-inferred) |
| Зерносушилка SM-1/2/3 (grain dryer, capacity variants) | 3 | 0.50 | medium | medium (slug-inferred) |
| Зернодробилка засыпная H-119/0z–5z (gravity-fed crusher, kW variants) | 6 | 0.44 | medium | medium (slug-inferred) |
| Ремкомплект дробилки N кВт (crusher repair-kit, power variants) | 4 | 0.443 | low | medium (slug-inferred) |

*Severity downgraded from what raw similarity alone would suggest: the auger family's differentiating tokens (kW + meter length) are the primary buyer decision criteria and plausibly surface directly in on-page H1/title, reducing true query overlap versus the other clusters — an explicit, labeled judgment call, not a raw similarity cutoff.

**Findings:**

- **`SEO-CANNIBAL-PRODUCT-VARIANTS` (High):** the two highest-confidence, highest-severity clusters (mini-zavod ×8, drobilki-vsasyvayushchaya ×6) are corroborated by real fetched content in `qrg_ratings.json` and `writing_quality.json` — each variant page runs 122–170 words with `repeated_phrase_signal` as high as 0.226 (drobilki H-119/0), meaning almost a quarter of 3-word phrases repeat across the family. These are templated, thin, near-duplicate pages competing against each other for the same head query, with no in-page comparison table or explicit family/parent linkage.
- **Two independent URL-hygiene defects surfaced incidentally while building these clusters**, worth fixing regardless of cannibalization status: (1) `remkomplekt-drobilki-15-185-kvt.html.html` has a duplicated `.html.html` extension; (2) the gravity-fed drobilki family mixes two inconsistent transliterations of the same word across sibling URLs (`zasypnaja` vs. `zasyipnaya`).
- **No canonical, no `@id`, and no in-page cross-linking signal ties any family together** (see §5) — all three of the tools Google would use to understand "these 6–8 pages are variants of one product, please don't split ranking signal across them" are simultaneously absent.

---

## §4 — QRG Page-Quality & Needs-Met ratings (G3, `qrg_version: 2024-03-05`)

12/12 sampled pages rated. Full detail: `audit-data/seo/qrg_ratings.json`. No `ymyl_flag: true` pages (equipment reseller — not YMYL).

| URL | PQ | NM | One-line driver |
|---|---|---|---|
| `/` | **High** | HighlyMeets | Real NAP + LocalBusiness JSON-LD + full catalog nav; docked for missing canonical and a phone-number used as a BreadcrumbList label |
| `/products/` | Medium | ModeratelyMeets | 51 words, single sentence — bare tile grid, no unique copy |
| `/products/kombikormovye-linii/` | High | HighlyMeets | 662 words + on-page FAQ; docked because the FAQPage JSON-LD is broken (see §6) so none of it is machine-readable |
| `kombikormovaya-liniya-do-4-t-ch.html` | High | HighlyMeets | Genuine spec content + price anchor; docked for `Offer.price:"0"` contradicting visible price, plus templated review block |
| `…h-119-0.html` | Medium | ModeratelyMeets | 170 words, `repeated_phrase_signal 0.226` (highest of any sampled page) — templated boilerplate |
| `…h-1191.html` (typo'd URL) | Medium | ModeratelyMeets | 127 words (thinnest fetched); meta description mentions the wrong product type ("feed mixer" vs. crusher) |
| `…h-119-2.html` | Medium | ModeratelyMeets | 168 words; JSON-LD image field uses a bare relative path unlike siblings |
| `…komplektatsiya-1.html` | Medium | ModeratelyMeets | 132 words; no comparison vs. 7 siblings competing for the same head term |
| `…komplektatsiya-2.html` | Medium | ModeratelyMeets | 122 words (thinnest of the 3 fetched) |
| `…komplektatsiya-3.html` (typo'd URL) | Medium | ModeratelyMeets | 156 words; 50% of images missing alt |
| `/stati/tekhnologiya-proizvodstva-kombikormov.html` | Medium | ModeratelyMeets | 274 words of genuine informational content; no Article JSON-LD, no author, no dates, 44.4% passive-voice reading |
| `/news/kompaniya-polnogo-proizvodstvennogo-czikla.html` | Medium | ModeratelyMeets | 403 words (longest sample); no NewsArticle JSON-LD, no `datePublished` — a direct QDF liability for a news template |

**Pattern across all 6 product pages sampled:** every one is capped at PQ Medium / NM ModeratelyMeets by the same three recurring issues — thin per-variant content, the fabricated-looking templated `aggregateRating` (identical 5.0/17 rating, generic author "BelDozaMekh customers" on every product regardless of SKU), and `Offer.price:"0"`. None of the 6 reached High/HighlyMeets despite genuinely real spec data being present, because the rating rubric penalizes the templated-review pattern specifically (matches the QRG "fabricated trust signal" anti-pattern) on top of the thinness.

---

## §5 — Writing quality (G4, Block S5)

Computed on `<main>` text (boilerplate excluded), 12-URL sample. English-calibrated formulas (Flesch-Kincaid, SMOG, Gunning Fog) are `null` for this Russian-language site by design; LIX (language-agnostic) is populated. `passive_voice_pct` uses a Russian reflexive/mediopassive-ending regex heuristic — a directional proxy, not a validated morphological parse.

| URL | Words | LIX | Passive % | Repeated-phrase signal |
|---|---:|---:|---:|---:|
| `/` | 294 | 72.9 | 10.0 | 0.007 |
| `/products/` | 51 | 111.8 | 0.0 | 0.000 |
| `/products/kombikormovye-linii/` | 662 | 71.6 | 15.6 | 0.082 |
| `kombikormovaya-liniya-do-4-t-ch.html` | 246 | 64.0 | 0.0 | 0.033 |
| `…h-119-0.html` | 170 | 65.8 | 0.0 | **0.226** |
| `…h-1191.html` | 127 | 74.7 | 0.0 | 0.160 |
| `…h-119-2.html` | 168 | 71.6 | 0.0 | 0.108 |
| `…komplektatsiya-1.html` | 132 | 68.5 | 0.0 | 0.031 |
| `…komplektatsiya-2.html` | 122 | 71.8 | 11.1 | 0.033 |
| `…komplektatsiya-3.html` | 156 | 61.1 | 0.0 | 0.026 |
| `/stati/…kombikormov.html` | 274 | 71.8 | **44.4** | 0.022 |
| `/news/…czikla.html` | 403 | 69.1 | 0.0 | 0.017 |

**Findings:**

- **`SEO-CONTENT-THIN` (`/products/`, category root):** 51 words / 1 sentence is below the schema's 50-word thin-content threshold on the nose — the catalog root is functionally a bare navigation page with no descriptive copy, despite being the page most likely to be a head-query landing candidate for "каталог сельхозоборудования".
- **LIX 111.8 on `/products/`** is an artifact of the 1-sentence, 51-word structure (LIX rewards short word/long-sentence-count ratios oddly at this extreme, not a meaningful readability signal at this word count) — flagged as a measurement-limit caveat rather than a real "hard to read" finding.
- **The 44.4% passive-voice reading on the `/stati/` article is the highest of any sampled page** and, combined with the complete absence of Article JSON-LD/author/dates on that same page (§4, §6), reinforces a QRG-relevant pattern: this is process-description content written in an impersonal register with no visible author credentials — a weaker E-E-A-T signal for what is otherwise a legitimate technical-authority opportunity (feed-production process explainer).
- **The repeated-phrase signal ladder (0.226 → 0.160 → 0.108 across the three sampled H-119 crusher variants) is the clearest quantified evidence for the cannibalization cluster in §3** — these pages are not just similar by title/URL, their body copy is measurably templated.

---

## §6 — Schema `@id` graph (G6, Block S9)

Harvested via direct HTML fetch + JSON-LD parse (the runtime probe's `extractJsonLd()` step is not present in this deployment of `runners/runtime_browser_probe_v5.js`, so static-HTML extraction was substituted — cross-checked against `D1.content_in_raw_html=true` for JSON-LD on every sampled page, confirming no client-side schema injection was missed by using the static path).

| URL | Types present | `@id` count | Notable defect |
|---|---|---:|---|
| `/` | WebSite, LocalBusiness, BreadcrumbList | **0** | BreadcrumbList's 2nd item name is a phone number, not a real nav label |
| `/products/` | WebSite, LocalBusiness | **0** | — |
| `/products/kombikormovye-linii/` | WebSite, LocalBusiness (+ broken FAQPage) | **0** | FAQPage block fails `json.loads` — starts with a `// <![CDATA[` JS-comment line, invalid inside a `<script type="application/ld+json">` block |
| 6× product pages | WebSite, LocalBusiness, Product | **0** | `Offer.price:"0"` + identical templated `aggregateRating` on every one |
| `/stati/…` | WebSite, LocalBusiness | **0** | No Article/BlogPosting block at all |
| `/news/…` | WebSite, LocalBusiness | **0** | No NewsArticle block at all |

**`id_consistency: []` is not a clean pass — it is empty because there is nothing to cross-reference.** Zero `@id` values were observed on any block, of any type, on any of the 12 sampled pages.

**Findings:**

- **`SEO-SCHEMA-NO-ID` (High, sitewide):** with no `@id` anywhere, Google's JSON-LD graph-merging logic has nothing to connect a `Product` block to the `LocalBusiness`/`Organization` that sells it, or to connect the 6–8 variant pages in each cannibalization cluster (§3) into an explicit "these are siblings" relationship. This is a structural gap that directly compounds the cannibalization findings, not an independent cosmetic issue.
- **`SEO-SCHEMA-FAQPAGE-BROKEN` (High, `/products/kombikormovye-linii/`):** the FAQPage block on this specific page is unparseable JSON (invalid CDATA/comment wrapper), discarding well-written, genuinely useful on-page FAQ copy (cost optimization, manufacturer rationale) from any FAQ rich result or AI Overview eligibility. Even if the syntax were fixed, `acceptedAnswer` is an array rather than the single-object shape the FAQPage schema expects per Question — a second, independent shape defect.
- **`@context` inconsistency:** homepage WebSite/LocalBusiness blocks use `http://www.schema.org` (non-canonical, no trailing slash) while Product blocks elsewhere use `https://schema.org/` — both forms are generally tolerated by consumers, so this is noted as a hygiene item, not scored as a defect.

---

## §7 — Rich-results eligibility (G7, Block S9/S3.5-G7)

The Google Rich Results Test HTML endpoint was removed from this pipeline 2026-04-24 on legality grounds (Google ToS §automated-access). `validator.schema.org` — the sole sanctioned programmatic replacement — returned **HTTP 429 on all 4 attempts this run** (immediate, +15s, +30s, +60s-equivalent), so every row below is `fetch_status: network_error` for the validator API, with a **local** `json.loads` + schema.org-shape cross-check substituted and explicitly labeled as local, not API-confirmed.

| URL | Local JSON-LD errors | Local JSON-LD warnings |
|---|---|---|
| `/` | none | BreadcrumbList phone-number-as-label misuse |
| `/products/` | none | No ItemList/CollectionPage schema despite being the catalog root |
| `/products/kombikormovye-linii/` | **FAQPage fails to parse** (see §6) | acceptedAnswer array-vs-object shape defect (independent of the parse failure) |
| `kombikormovaya-liniya-do-4-t-ch.html` | **`Offer.price:"0"`** | Templated aggregateRating; `mpn` repurposed as an internal SKU/business-name string, not a real manufacturer part number |
| `…h-119-0.html`, `…h-1191.html`, `…h-119-2.html` | **`Offer.price:"0"`** on all 3 | Templated aggregateRating on all 3; `h-1191` meta description names the wrong product ("feed mixer"); `h-119-2` Product.image is a bare relative path |
| `…komplektatsiya-1/2/3.html` | **`Offer.price:"0"`** on all 3 | Templated aggregateRating on all 3 |
| `/stati/…` | none | No Article/BreadcrumbList JSON-LD present — forfeits Article rich-result eligibility entirely |
| `/news/…` | none | No NewsArticle JSON-LD present — structured-data gap + QDF liability for a news template |

**Findings:**

- **`SEO-PRODUCT-PRICE-ZERO` (High, all 6 sampled products):** `Offer.price` is the literal string `"0"` on every sampled Product page, directly contradicting the real price shown in visible copy (e.g. "от 15 000 р. с НДС"). Google's structured-data guidelines require a real, non-zero price for Product rich-result eligibility — a literal 0 is treated as missing/invalid, and the visible-vs-structured-data mismatch is exactly the kind of inconsistency that erodes both buyer and crawler trust.
- **`SEO-REVIEW-TEMPLATED` (High, all 6 sampled products):** the `aggregateRating` (5.0 / 17 reviews) and `review.author.name` ("BelDozaMekh customers", a generic non-person string) are byte-identical across every sampled product regardless of SKU. This matches the audit prompt's own documented anti-pattern for "self-serving Organization rating → ignored/penalized" and "AggregateRating without real reviews → manual action risk" — worth treating as a priority fix, not cosmetic.
- These two defects alone likely explain why every Product page in §4 was capped at QRG Medium despite having genuinely real spec content.

---

## §8 — Wayback & Common Crawl history (G8 FULL / G9 BLK-PASS)

**Wayback CDX (G8, FULL):** apex domain has been continuously crawled since **2019-01-09** (`20190109193341`) through **2026-02-10** (`20260210001459`) — **42 homepage snapshots**, all `200` status, `text/html`. Three URL variants (`dozameh.com`, `http://dozameh.com:80/` with 301s, `www.dozameh.com` with a mix of 200/301) are all independently present in the archive, corroborating the canonical-strategy gap flagged in §2/§6 — Google (and the Wayback crawler before it) has been encountering multiple crawlable host/scheme variants of this site for years with nothing telling it which is authoritative. No status-code instability (404/410 in recent snapshots) was observed on the homepage or on `/about-us.html` (21 snapshots, all 200) — no soft-404 regression signal on the pages checked.

**Common Crawl (G9, BLK-PASS):** `fetch_common_crawl_not_exported` — no CC index snapshot was available this run. This is an advisory (non-blocking) gate; the file is correctly present with `status:"BLK-PASS"` and empty `rows: []` rather than silently omitted.

---

## §9 — Findings by severity

| # | Severity | Finding | Evidence | `effort_h` | `owner_team` | `risk_rollback` |
|---|---|---|---|---:|---|---|
| F1 | **High** | Canonical tag missing on 12/12 sampled pages, including homepage and both category roots; 3 crawlable host/scheme variants confirmed live in Wayback history | §2, §8 | 1–2 | frontend/dev | Low — additive `<link rel=canonical>` |
| F2 | **High** | 8 cannibalization clusters (~50 URLs) of near-duplicate spec-variant product pages, 2 rated `high` severity with real fetched-content corroboration (repeated-phrase signal up to 0.226) | §3, §5 | 8–12 (content + IA work across clusters) | SEO/content + dev | Medium — requires per-family content differentiation, not just a template tweak |
| F3 | **High** | Zero `@id` on any JSON-LD block, any type, any of 12 sampled pages — no machine-readable link between Product pages and the selling entity, or between cannibalization-cluster siblings | §6 | 3–4 | dev | Low — additive schema field |
| F4 | **High** | `Offer.price:"0"` on 6/6 sampled Product pages, contradicting the real visible price | §7 | 2–3 | dev | Low — data-mapping fix in the product template |
| F5 | **High** | Byte-identical, templated `aggregateRating`/review block on 6/6 sampled products regardless of SKU — matches a documented manual-action-risk anti-pattern | §4, §7 | 4–6 | dev + legal/marketing (real-review sourcing) | Medium — removing fabricated ratings may visibly lower star display short-term |
| F6 | Medium | FAQPage JSON-LD on `/products/kombikormovye-linii/` fails to parse (invalid CDATA wrapper) + shape defect (array vs. object `acceptedAnswer`); well-written on-page FAQ copy gets zero rich-result credit | §6, §7 | 1–2 | dev | Low |
| F7 | Medium | `/stati/` and `/news/` templates carry no Article/NewsArticle JSON-LD, no author, no `datePublished`/`dateModified` — direct QDF liability for the news template specifically | §4, §6 | 2–3 (schema) + editorial process for ongoing dating | dev + editorial | Low |
| F8 | Medium | `/products/` catalog root is thin (51 words, 1 sentence) despite being a plausible head-query landing page | §5 | 2–4 (copywriting) | SEO/content | Low |
| F9 | Low | 2 URL-hygiene defects found incidentally: duplicated `.html.html` extension on one repair-kit URL; inconsistent transliteration (`zasypnaja` vs `zasyipnaya`) across sibling gravity-fed-crusher URLs | §3 | 0.5–1 | dev | Low, but a redirect is needed to avoid orphaning any existing links/index entries |
| F10 | Low | Meta-description copy-paste error on `…h-1191.html` (references "feed mixer" instead of "crusher") | §2, §4 | 0.25 | content | Low |

---

## §10 — Ratings (per-axis, not blended)

Consistent with the field-CWV-style BLOCKED handling the sibling performance report applies (`global-review-criteria-v1.5.md` §8.1 shape), this report does not synthesize a single blended SEO score — two axes are genuinely blocked this run (topical clustering, Common Crawl baseline), and the sample is `PART` (12/~187–200 URLs) on every scored axis, which caps confidence regardless.

| Axis | Status | Score /10 | Basis |
|---|---|---:|---|
| On-page fundamentals (title/H1/meta) | SCORED | 7.0 | Genuinely strong title/H1 discipline; meta-length inconsistency by template |
| Canonicalization | SCORED | 2.0 | 0/12 sampled pages canonical; corroborated sitewide risk via multi-variant Wayback history |
| Cannibalization / IA | SCORED | 3.0 | 8 clusters, ~50 URLs, 2 high-severity with real-content corroboration |
| Content quality / QRG | SCORED | 5.0 | Real spec content present everywhere, but capped Medium across all products by templated-trust-signal and thinness issues |
| Writing quality | SCORED | 5.5 | Solid LIX/structure on most pages; one thin outlier (`/products/`), one high-passive-voice outlier (`/stati/`) |
| Schema `@id` coherence | SCORED | 1.5 | Zero `@id` anywhere in the sample — a structural, sitewide gap |
| Structured-data correctness | SCORED | 2.5 | Price=0 and templated ratings on every Product; one broken FAQPage; two editorial templates with no Article schema at all |
| Topical coverage / clustering | **BLOCKED** | null | `sentence_transformers_unavailable_or_failed` (G5) |
| External crawl baseline | **BLOCKED** | null | `fetch_common_crawl_not_exported` (G9) |
| Historical index presence | SCORED | 8.5 | 7+ years of continuous, clean Wayback presence; no soft-404 regression observed |

Applicable-weight-only average of the 8 SCORED axes (directional context only, not a substitute for a full composite): **≈ 4.4 / 10**, pulled down primarily by canonicalization and schema `@id` coherence — both structural/technical gaps that are comparatively cheap to fix relative to their downstream effect on the cannibalization and rich-results problems.

---

## §11 — Not run this cycle (stated explicitly, not silently omitted)

Per Gate 3 (no fabrication) and `global-review-criteria-v1.5.md` §9.7 (silent drop of NONE/BLK rows is forbidden):

- **§3.5-P policy-aware preamble** (core/HCU/spam-update dates): no `context_block` artifact with independently-verified update dates exists in this run's evidence — not fabricated here.
- **§3.5-S soft-404 detector:** no dedicated negative-probe/low-signal-probe artifact this run; the only soft-404-adjacent signal available is the absence of 404/410 in recent Wayback snapshots (§8), which is suggestive, not a substitute for the real probe.
- **G10 IndexNow declaration probe:** no `findings.json` present in `audit-data/` this run, so no `SEO-INDEXNOW-*` entry exists to cite either way.
- **GSC-based cannibalization (`gsc_query_overlap`) and all S13/S14 owner-log items:** correctly `BLK-OWNER` under `outside_observer`.
- **Full-corpus topical coverage clustering (G5):** blocked (`sentence_transformers_unavailable_or_failed`); the 200-URL corpus list itself is real (from `sitemap.xml`) but carries no cluster/intent labels.
- **Full-corpus cannibalization via embeddings:** only 2 of 8 clusters are confidence-"high" (real fetched titles); the remaining 6 are slug-inferred, explicitly labeled `medium` confidence.
- **E-E-A-T deep-dive (§Q):** not applicable as a mandatory ecommerce-specific module in the same sense as a cart-based store (this site has no cart), though the author/dateless editorial content in §4–§6 is a related, lighter-weight finding already captured.

---

## Evidence map — SEO v3.5

*(§3.5-E / global-review-criteria-v1.5 §Z — replaces the retired book-coverage-footer pattern; every row names an author/standard, a specific universe-ID range, and a real artifact path.)*

| Canon source | Universe IDs covered | Artifact | Gate status |
|---|---|---|---|
| Enge et al., *The Art of SEO*, ch. 6 (on-page optimization) | S2.1 .. S2.8 | `seo/big5_table.json` | G1 **PART** (12/~187 URLs) |
| Google *Quality Rater Guidelines*, 2024-03-05 revision | S4.1 .. S4.8 | `seo/qrg_ratings.json` | G3 **PART** (12/~187 URLs) |
| Patel / Marie Haynes (keyword-cannibalization methodology) | S7.1 .. S7.5 | `seo/cannibalization.json` | G2 **PART** (`title_jaccard` fallback; 2/8 clusters high-confidence) |
| schema.org 30.0 spec (JSON-LD `@id`/`@graph` coherence) | S9.1 .. S9.5 | `seo/schema_id_graph.json` | G6 **PART** (0 `@id` observed sitewide in sample) |
| schema.org validator + Google structured-data guidelines (Product/FAQPage requirements) | S9.6 .. S9.9 | `seo/rich_results_eligibility.json` | G7 **PART** (validator.schema.org HTTP 429 ×4; local validation substituted) |
| Flesch / Björnsson (LIX) readability methodology + Russian passive-voice heuristic | S5.1 .. S5.8 | `seo/writing_quality.json` | G4 **PART** (12/~187 URLs; English formulas null by design for Russian) |
| Internet Archive — Wayback CDX API docs | S15.1 .. S15.6 | `seo/wayback_history.json` | G8 **FULL** |
| Common Crawl Foundation — index/CDX docs | S10.1 .. S10.6 | `seo/cc_crawl_snapshot.json` | G9 **BLK-PASS** (`fetch_common_crawl_not_exported`) |
| Reimers & Gurevych, `sentence-transformers`/MiniLM (topical clustering methodology) | S1.1 .. S1.8 (partial) | `seo/topical_coverage.json` | G5 **BLK-PASS** (`sentence_transformers_unavailable_or_failed`) |
| Google Search Central — Product structured-data guidelines (price/rating requirements) | S9.10 .. S9.12 | `seo/rich_results_eligibility.json`, `seo/qrg_ratings.json` | G7 **PART** (price=0 + templated-rating pattern confirmed on 6/6 products) |

10 rows, all with a named author/standard and a real artifact path — exceeds the §3.5-E ≥6-row minimum. Gate statuses are deliberately mixed (PART/FULL/BLK-PASS), reflecting §0's finding rather than presenting a uniformly-green footer.

---

## Appendix — cannibalization cluster URL lists

Full URL lists for all 8 clusters are in `audit-data/seo/cannibalization.json`; the two highest-severity, highest-confidence clusters are reproduced here for direct reference:

**Мини-комбикормовый завод, комплектация 1–8** (similarity 0.778, high severity, high confidence):
`mini-kombikormovyy-zavod-komplektatsiya-{1,2,4,5,6,7,8}.html`, `minikombikormovy-zavod-komplektatsiya-3.html` (note the slug typo on #3)

**Зернодробилка всасывающая H-119/0–5** (similarity 0.75, high severity, high confidence):
`zernodrobilka-vsasyvayushchaya-h-119-{0,2,3}.html`, `zernodrobilkavsasyvayushchaya-h-1191.html` (note: missing hyphen), `zernodrobilka-vsasyivayushhaya-h-1194.html` (note: alternate transliteration), `zernodrobilka-vsasyvayushchaya-h-1195.html`
