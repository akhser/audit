# botanic.com.pl — SEO Audit Report

**Prompt family:** `seo-audit-prompt-v1.md` (v3.5 body, §3.5-* delta) + `elite-additions-v1.md` + `global-review-criteria-v1.md`
**Report type:** Phase 1–4 analyst run over live-fetched open-internet evidence (outside_observer, single-agent substitute run)
**Generated:** 2026-09-04

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`, per global-review-criteria-v1 §A.6)*

```
mode:              outside_observer
egress:            clean
sources_posture:   open_internet_only
site:              botanic.com.pl
run_id:            botanic.com.pl-20260904T181904Z-606101
schema_version:    v1.0
generated_at:      2026-09-04T18:19:04Z
ceilings:
  outside                    65.0%
  outside + §N               72.0%
  owner (future)             80.0%
  absolute_this_posture      65.0%
```

**Delivered coverage, this run** (`audit-data/coverage_self.json`, `generated_at: 2026-09-04T18:22:21Z`):

- `weighted_overall_pct` (all domains blended): **40.3%**
- `domains.seo.weighted_pct` (self-declared, this domain): **27.5%**

Both figures are cited verbatim from `coverage_self.json` per global-review-criteria-v1 §A.6. **The 27.5% figure predates this task's population of the nine `seo/*.json` gate artifacts** — at the time it was computed all nine were BLK-PASS stubs (`reason: scripted_probe_pending`), so `coverage_self.json` mechanically scored most `seo/*` universe items `PART`/`NONE`. §0 below recomputes the honest post-population figure. `coverage_self.json` is a Phase-1 artifact this task was told not to hand-edit; the stale number stays on disk until the next `tools/coverage_self_emit.py` pass.

---

## §0 — Coverage-integrity note (read this before the findings)

### §0.1 What changed this run

All nine mandatory `seo/*.json` gate artifacts (`seo-audit-prompt-v1.md` §3.5-A) were replaced with real evidence derived from:

- Live HTTP fetches of `robots.txt`, the sitemap-index chain, and 11 representative pages (home, 2 category, 2 product, 2 blog, FAQ, About, Contact, Payment-methods) — `sites/botanic-com-pl/v1/audit-data/seo/pages_cache/*.html`.
- The full 179-URL sitemap corpus (products/categories/producers/news/info/collections children of `console/integration/execute/name/GoogleSitemap`).
- `tools/open_sources_fetchers.py schema-validator` (validator.schema.org round-trip, POST-with-JSON-LD path — the GET-by-URL path 405s as the tool's own docstring documents).
- `tools/open_sources_fetchers.py cc-index` against `index.commoncrawl.org` (index `CC-MAIN-2026-34`, August 2026).
- The pre-existing real `wayback_history.json` (already `FULL` from a prior phase — untouched).

`tools/gate_check.py --site-run-root sites/botanic-com-pl/v1 --schema-dir schemas --mode outside_observer` returns **23/23 gates passed, 0 failed** after this population, including all nine `seo/*` rows.

### §0.2 Auditor-recomputed gate table (G1–G9, the binding contract per §3.5-A)

| Gate | Artifact | Status on disk | Rows / coverage | Method honesty note |
|---|---|---|---|---|
| G1 | `seo/big5_table.json` | **FULL** | 11 URLs | Real title/H1/meta/canonical extracted from fetched HTML |
| G2 | `seo/cannibalization.json` | **PART** | 25 candidate clusters over 179 URLs | `<title>` fetched for only 11/179 URLs; remainder use slug-token Jaccard proxy (documented in `reason`) |
| G3 | `seo/qrg_ratings.json` | **FULL** | 4 URLs (home, 1 product, FAQ, 1 blog) | Model-rendered PQ/NM against observed content, not a live-testing panel |
| G4 | `seo/writing_quality.json` | **PART** | 11 URLs | Polish content — FK/SMOG/Gunning-Fog left `null` (English-calibrated, invalid for PL); LIX + passive/repetition heuristics computed |
| G5 | `seo/topical_coverage.json` | **PART** | 179 URLs (full corpus) | `sentence-transformers`/`scikit-learn` unavailable in this environment (verified via import check) → deterministic URL-taxonomy fallback, per the tool's own documented degraded path |
| G6 | `seo/schema_id_graph.json` | **FULL** | 11 URLs, 8 distinct `@id`s | Real JSON-LD parse (with `strict=False` to tolerate the site's own unescaped-control-character bug — see §5) |
| G7 | `seo/rich_results_eligibility.json` | **FULL** | 5 URLs | `validator.schema.org` live round-trip for home + 1 product; RRT-equivalent feature eligibility derived from Google's published requirements (RRT scraping itself is ToS-forbidden, elite-additions-v1.md §AA.2) |
| G8 | `seo/wayback_history.json` | **FULL** (pre-existing) | ~180+ URLs, back to 2019 | Untouched — already real |
| G9 | `seo/cc_crawl_snapshot.json` | **PART** | 16 rows, 1 index | Common Crawl's own API pagination caps the result page — real data, not a complete census |

**0 of 9 gates are BLK-PASS/NONE.** Two (G2, G9) are honestly `PART` rather than `FULL` because full-corpus title-fetch and multi-index crawl census were out of this run's fetch-budget scope; both artifacts say so in their own `reason` field rather than silently overclaiming.

### §0.3 Why the self-declared 27.5% will not simply become the new number

`coverage_self.json` maps 100 fine-grained universe items (`universe/v1_universe.json`, categories 1–15) against `universe/detection_rules.json`. The nine gates above are the load-bearing evidence for roughly a third of those 100 items (categories 2 on-page, 3 structured data, 5 content quality/depth, part of 4 E-E-A-T). Categories the gate contract does **not** cover in `outside_observer` mode at all — 6 international/hreflang (N/A, monolingual site — see §8), 10 log-file crawl-budget (owner-only per `universe/v1_universe.json` `S10.1.owner_only: true`), 12 local SEO, 13 GSC/analytics integration, 14 paid-tool link profile — remain legitimately `BLK-OWNER`/`NONE` regardless of how well this run executes, which is exactly what the published **~62% outside_observer ceiling** (`seo-audit-prompt-v1.md` §3.5-W) states. This report does not claim a single blended percentage for the SEO domain; it stands behind the per-gate table in §0.2 and the findings below, and leaves the formal re-score to the next `coverage_self_emit.py` pass.

---

## Executive summary

botanic.com.pl is a Polish garden-greenhouse/sauna e-commerce storefront running on the **Shoper** SaaS platform (same platform identified independently in the performance-domain run via the `Shoper DV TLS G2 R34 CA` certificate and `/userdata/public/skins/` asset paths). The sitemap resolves to **179 indexable URLs** across products (84), category hubs (~23 declared, several dead — see Finding 1), blog posts (52, 29% of the entire corpus), info/legal pages, producers, and gift-card collections.

The single highest-severity finding is structural, not cosmetic: **the homepage's only `<h1>` is the empty-shopping-cart UI string ("Twój koszyk jest pusty.") rather than any brand/topic heading** — every one of the 11 sampled pages carries this same phantom H1 as an *additional* heading (nav/cart widget bleeding into the semantic heading structure), and 8 of 11 sampled pages have **2–4 `<h1>` elements**, not one. Second: **JSON-LD on every product page is fragmented across up to 17 separate `<script>` blocks that share the same relative-path `@id`** (e.g. `/pl/p/Szklarnia-Botanic-Luks-Krab/65`) rather than one connected graph with an absolute-URI `@id` — this parses successfully (schema.org's own validator returns 0 errors) but breaks the cross-page entity-graph connectivity the spec's §2.2 Connection Priority Framework requires, and the site's `OnlineStore` organization node uses an opaque 40-character hex string as its `@id` instead of a dereferenceable URI, so it cannot serve as the anchor of a Knowledge-Graph-connected entity. Third: **every JSON-LD block on every sampled page contains literal, unescaped control characters (raw newlines) inside string values** — Python's strict JSON parser rejects all of them; only `json.loads(strict=False)` succeeds. This is inside spec for lenient parsers but is a documented interoperability risk against parsers (including some search-engine ingestion pipelines) that enforce RFC 8259 strictly.

On the positive side: Product/Offer/price/availability/SKU schema is **server-rendered in raw HTML, not client-side JS** — this specifically avoids the AUTO-CRITICAL severity escalation `seo-audit-prompt-v1.md` §2.2 mandates for JS-only e-commerce schema. `robots.txt` is unusually well-maintained for the AI-crawler era: it explicitly **allows** AI-answer-citation bots (`PerplexityBot`, `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `Google-Extended`) while **blocking** AI-training-only crawlers (`GPTBot`, `ClaudeBot`, `CCBot`, `Bytespider`, `Amazonbot`) — a deliberate, current (2026-era) policy choice, not a default template. Common Crawl's most recent index (`CC-MAIN-2026-34`, August 2026) independently confirms the site is being crawled and indexed by third-party crawlers with 200-status responses.

---

## §1 — Data collection log (Phase 1)

| Source | Method | Result |
|---|---|---|
| `robots.txt` | direct fetch | 200, 2 215 bytes, real (see §6) |
| `sitemap.xml` | direct fetch | **404** — the file literally does not exist at the canonical path |
| Sitemap directive target (`/console/integration/execute/name/GoogleSitemap`) | direct fetch | 200, sitemap-index with 6 children (products/categories/producers/news/info/collections) |
| 6 child sitemaps | direct fetch, all 6 | 200 each; 179 total `<loc>` entries (see §7) |
| 11 representative pages | direct fetch, `Mozilla/5.0 (compatible; v1-audit-fetcher/1.0)` UA | all 200 except 2 redirects (`/sauny-ogrodowe` → `/`, `/kontakt` → `/contact`), both followed |
| HTTP response headers (homepage) | `curl -I` | HTTP/2, HSTS `max-age=60` (see Finding 6), `x-powered-by: DCSaaS` |
| `validator.schema.org` | `tools/open_sources_fetchers.py schema-validator` | 2 live round-trips captured (home `OnlineStore`, product `Product`/`Offer`/`BreadcrumbList`) |
| Common Crawl index | `tools/open_sources_fetchers.py cc-index --index-id CC-MAIN-2026-34` | 200, 16 URL records returned (API-paginated) |
| Wayback CDX | pre-existing from an earlier phase | `FULL`, real, untouched this cycle |

No WAF/bot-block was encountered against any of the above (all direct fetches, no SERP-fallback needed for D1/D2/D3). D5 (SERP analysis), D6 (Knowledge Graph/Wikidata), D9 (competitor baselines) were **not executed** this cycle — see §12 "Not run this cycle."

---

## §2 — Crawlability & indexation (universe cat. 1, N=8)

**`robots.txt` is real and current.** Key rules, verbatim:

```
Disallow: /*/basket, /*/login, /*/reg, /*/panel, /*/order, /*/wishlist, /*/fav/add
Disallow: /*/searchquery, /*search, /*/default/, /*/full/
Disallow: /*?counter=, /*?orderby=, /*?ppage=   (sort/filter param traps)
Allow: /skins/, /assets/, /userdata/public/, /upload/, /*.css$, /*.js$, /*.webp$ …

User-agent: OAI-SearchBot / ChatGPT-User / Claude-SearchBot / Claude-User / PerplexityBot / Google-Extended
Allow: /
User-agent: GPTBot / ClaudeBot / CCBot / Google-CloudVertexBot / Amazonbot / Applebot-Extended / meta-externalagent / Bytespider
Disallow: /
```

This is a well-reasoned split (AI-citation bots allowed, AI-training bots blocked) — flag as a **positive finding**, not boilerplate.

**Finding 1 — `sitemap.xml` 404s at the canonical path; the real sitemap lives behind an app-console URL.** `GET https://botanic.com.pl/sitemap.xml` returns HTTP 404 (confirmed live, 260 321-byte 404 page body). The `Sitemap:` directive in `robots.txt` correctly points crawlers to `/console/integration/execute/name/GoogleSitemap`, which does resolve (200, valid `sitemapindex` XML) — so Googlebot/Bingbot are not actually blocked, since they read the directive. But: (a) any tool, agency auditor, or AI-crawler that checks the conventional `/sitemap.xml` path first (a very common heuristic) will get a false negative; (b) the working URL returns `Content-Type: application/force-download` rather than `application/xml`, which is itself non-standard and can cause some XML-fetching libraries to reject it outright.
- **Severity:** 🟡 Medium. **Business impact:** third-party tools / new crawlers relying on the `/sitemap.xml` convention silently miss it; discovery depends entirely on the one `Sitemap:` line in `robots.txt` being read correctly. **Fix:** add a 301 or reverse-proxy alias from `/sitemap.xml` to the Shoper console URL, and correct the `Content-Type` header to `application/xml`. **Effort:** 🟢 quick (<1h, platform config). **Confidence:** High (direct HTTP evidence).

**Finding 2 — A sitemap-listed category URL 301s to the homepage (dead-category-in-sitemap).** `https://botanic.com.pl/sauny-ogrodowe` is present in `sitemap/categories` (child sitemap, confirmed `<loc>` entry) but a live fetch 301-redirects to `/` — confirmed both by direct `curl -I` (`location: https://botanic.com.pl/`) and reflected in `seo/big5_table.json` (`canonical_verdict: "cross"`, fetched title identical to the homepage's). This is either a removed category the sitemap generator has not caught up with, or a misconfigured route.
- **Severity:** 🟠 High. **Business impact:** crawl-budget waste (Googlebot re-fetches a URL that resolves to duplicate homepage content on every sitemap-driven crawl pass); a real "sauny ogrodowe" (garden saunas) query intent that should land a user on a category page instead 301s them to the generic homepage — a intent-mismatch / bounce risk per §5.4 NavBoost logic. **Fix:** either restore the category (if merchandise still exists under `/sauny-domowe` + `/prysznice-ogrodowe` siblings, which ARE live) and update its sitemap entry, or remove the dead URL from the categories child-sitemap entirely. **Effort:** 🟢 quick. **Confidence:** High.

**Category duplication in `robots.txt` itself:** the file has two separate `User-agent: *` blocks (lines 1–3 and lines 5–6), the first carrying `Request-rate: 1/1s` (a directive no major crawler honors) and the second `Crawl-delay: 1` again — redundant but harmless.

---

## §3 — On-page technical: heading structure & titles (universe cat. 2, N=8; G1 = `seo/big5_table.json`, FULL)

| URL | Title verdict | H1 count | H1 verdict | Meta-desc verdict | Canonical |
|---|---|---|---|---|---|
| `/` (home) | duplicate* | 1 | good* | good | self |
| `/szklarnie` | good | 2 | multiple | good | self |
| `/pl/p/…Tulipan-Mini…/40` | good | 2 | multiple | long | self |
| `/pl/p/…Luks-Krab/65` | good | 2 | multiple | long | self |
| `/pl/blog/…wiata-samochodowa/2` | good | 2 | multiple | good | self |
| `/pl/blog/…jesienia/4` | good | 2 | multiple | good | self |
| `/o-nas` | good | 4 | multiple | long | self |
| `/faq` | good | 3 | multiple | good | self |
| `/contact` | short | 1 | good | **missing** | self |
| `/formy-platnosci` | short | 3 | multiple | short | self |
| `/sauny-ogrodowe` | duplicate* | 1 | good* | good | **cross** |

\* `/` and `/sauny-ogrodowe` show identical title/canonical because the latter 301-redirects to the former (Finding 2) — not two live pages competing for the same title.

**Finding 3 — Homepage `<h1>` is the empty-cart UI string, not a topic/brand heading (🔴 Critical).** The only `<h1>` element on `https://botanic.com.pl/` is **"Twój koszyk jest pusty."** ("Your cart is empty.") — a cart-widget microcopy string, not "Szklarnie ogrodowe z poliwęglanu" or any variant of the page's actual `<title>`/topic. This is the single H1 on the homepage (structurally "good" per the mechanical `h1_count==1` check in `big5_table.json`, which is exactly why a semantic read is required — a page can pass the structural check and still fail the actual purpose of an H1). Confirmed by direct regex extraction against the raw fetched HTML, not an inference.
- **Business impact:** the H1 is one of the strongest single on-page relevance signals available to search engines; a homepage whose only H1 is unrelated UI text forfeits that signal entirely for its most important URL. It is also a real accessibility defect (screen-reader users landing on the page hear "Your cart is empty" as the page's structural headline). **Fix:** move the cart-widget's "empty cart" string out of an `<h1>` tag (it should not be a heading element at all, or at most an `<h3>`/`<p>` inside the cart component) and add a real, keyword-relevant `<h1>` to the homepage template (e.g. "Szklarnie ogrodowe z poliwęglanu — producent Botanic"). **Effort:** 🟢 quick (template-level, one component). **Confidence:** High (raw HTML, not inference). **Revenue at risk:** Medium — homepage is the site's highest-authority URL; losing its H1 signal plausibly costs rankings on the exact head terms ("szklarnie ogrodowe", "szklarnia z poliwęglanu") the title/meta already target well.

**Finding 4 — Multiple `<h1>` elements on 8 of 11 sampled pages (🟠 High, template-level).** Every non-home/non-redirect page sampled carries 2–4 `<h1>`s. The pattern is consistent: the page's real topical H1 (good) **plus** the same cart-widget "Twój koszyk jest pusty." string reappearing as a second (sometimes third/fourth) `<h1>` — confirmed identical string across `/szklarnie`, both product pages, both blog posts, `/o-nas`, `/faq`, `/formy-platnosci`. `/o-nas` additionally carries a *third* distinct H1 ("O Botanic") alongside "O nas", so it isn't only the cart bleed-through — the About page genuinely has two competing topical H1s.
- **Business impact:** template-wide semantic-heading-outline pollution; a rater or algorithm reading only the heading outline (the exact test `seo-audit-prompt-v1.md` §3.4 prescribes) sees an incoherent structure on every page type. **Fix:** audit the shared header/cart-widget component for `<h1>` usage across the whole theme — this is one component-level fix that resolves the defect site-wide, not a per-page fix. **Effort:** 🟡 medium (one shared component, but must be regression-tested across every template). **Confidence:** High.

**Finding 5 — `/contact` has no meta description; `/formy-platnosci` ("Payment methods") has a 17-character stub description ("Formy płatności").** Both are short/duplicate-of-title, giving Google nothing to build a SERP snippet from beyond auto-extraction.
- **Severity:** 🟡 Medium. **Fix:** write unique 150–160 char descriptions for both (and audit the `/pl/i/*` info-page template family, which likely shares the same thin-metadata pattern). **Effort:** 🟢 quick. **Confidence:** High.

**Finding 5b — Product-page title has a machine-generated typo diverging from the H1 (🟡 Medium, spot-checked on 1 URL, template risk).** `/pl/p/Szklarnia-Botanic-Tulipan-Mini-2x1.2x1.2/40`'s `<title>` reads **"Mini szklarnia balkonowa Tulian mini 2x1, 2x12 - Botanic"** — "Tulian" (typo for "Tulipan") and "2x1, 2x12" (malformed dimension string) — while the page's own `<h1>` correctly reads "Szklarnia Botanic Tulipan Mini 2x1.2x1.2". This looks like an auto-generated title template that mis-parses the product's dimension string when a comma-decimal locale format collides with the size delimiter. **Business impact:** the title is what appears in the SERP snippet and browser tab — a visible typo and mangled size string directly depresses CTR and reads as untrustworthy. **Fix:** audit the title-generation template for products whose size string contains both `x` and locale decimal separators. **Effort:** 🟢 quick per-product / 🟡 medium to fix the generator. **Confidence:** High (raw HTML on this URL) — **not yet corpus-verified beyond this one product**, flagged as a template hypothesis requiring a wider sample before treating it as site-wide.

---

## §4 — Content cannibalization (G2 = `seo/cannibalization.json`, PART, 179-URL corpus, 25 candidate clusters)

Method: slug-token Jaccard similarity ≥ 0.5 across the full sitemap corpus (title text fetched for only 11/179 URLs — see the artifact's own `reason` field for the honesty caveat). Top real (non-size-variant) findings:

| Signature | URLs | Similarity | Read |
|---|---|---|---|
| `botanic pro rolnik szklarnia` | 2 blog posts + 4 product pages (Rolnik 3M/4M/5M/8M-PRO) | 0.76 | **Real cannibalization candidate**: blog posts *"Nowość: Szklarnia Botanic ROLNIK 3M PRO"* and *"Poznajcie naszą nowość: Szklarnia Botanic Rolnik 5M PRO"* target the exact same head terms as their corresponding product pages. A user/crawler query for "szklarnia rolnik 5m pro" has two Botanic-owned pages competing. |
| `szklarnie wszystkie` | `/wszystkie-szklarnie`, `/wszystkie-szklarnie/2` | 1.0 | Expected pagination, not cannibalization — false positive of the slug-Jaccard method, correctly explainable. |
| `basenu botanic pro zadaszenie` | 3 pool-cover product SKUs (4M/5M/8M-PRO) | 1.0 | Expected size-variant siblings, not cannibalization (each targets a distinct size-specific query) — correctly differentiated by size in the slug, no action needed. |

- **Severity (real candidates only, e.g. Rolnik blog-vs-product):** 🟡 Medium. **Fix:** per §3.5 method — either **differentiate** (make the blog post explicitly a "why we launched this" story linking prominently to the product page, not a duplicate spec sheet) or **consolidate** (fold the announcement into the product page's own "what's new" section and 301 the blog post). **Effort:** 🟡 medium (content rewrite + redirect). **Confidence:** Medium — based on slug/title overlap only, not confirmed against real GSC query data (`BLK-OWNER` for the GSC-verified version of this check).

---

## §5 — Structured data / schema graph (G6 = `schema_id_graph.json`, G7 = `rich_results_eligibility.json`, both FULL)

**Finding 6 — Product JSON-LD is fragmented across up to 17 disjoint `<script>` blocks sharing one relative-path `@id`, not a connected graph (🟠 High).** On the Luks Krab product page, 17 separate JSON-LD blocks each carry `"@id": "/pl/p/Szklarnia-Botanic-Luks-Krab/65"` — a **relative path, not an absolute URI** — describing name, image, brand, offers, price, shipping, gtin/sku, additionalProperty, description, review, and related-products as *separate* top-level nodes rather than one `@graph` with nested properties. `schema_id_graph.json`'s `id_consistency` table classifies this `@id` as `orphan_reference` (relative, non-dereferenceable, single-URL-only reuse) — technically parseable (validator.schema.org returns 0 errors, only 2 harmless `UNKNOWN_FIELD` warnings for `valueAddedTaxIncluded`), but it never resolves to an absolute URI that a Knowledge Graph or cross-page reference could point at. Compounding this: the storefront's `OnlineStore` organization node uses an **opaque 40-character hex string** as its `@id` (`22bdbcb658ad0f939a54f364776fb2a1bdb0f3f3`) — consistent across all 11 sampled pages (a genuine positive: same brand entity everywhere), but this is not a URI either, so it cannot anchor `sameAs` links to Wikidata/LinkedIn/Crunchbase per the spec's §2.1 Entity Strategy Roadmap.
- **Business impact:** the site's entity graph — Organization → Product → Offer → Review — never connects into a single dereferenceable structure. Google's structured-data parser tolerates this today (proven live), but the site gets none of the graph-connectivity benefit (§2.2 Connection Priority Framework) that a proper `@id`-linked graph provides for entity disambiguation and Knowledge Panel eligibility. **Fix:** switch the JSON-LD emitter to absolute-URI `@id`s (`https://botanic.com.pl/pl/p/Szklarnia-Botanic-Luks-Krab/65#product`) and consolidate the 17 fragments into one `@graph` array. **Effort:** 🔴 heavy (platform-template-level change across the whole Shoper theme, likely a vendor-level fix if Shoper controls the emitter). **Confidence:** High.

**Finding 7 — Every JSON-LD block on every sampled page contains literal unescaped control characters (raw newlines) inside string values (🟡 Medium, template-wide).** Standard-library `json.loads()` in strict mode fails on all 17 product-page blocks and all blog/info Article blocks with `Invalid control character` errors; parsing only succeeds with `strict=False` (RFC 8259 permits implementations to reject this — it is out-of-spec JSON). This is almost certainly the Shoper platform inserting raw `\r\n` from a rich-text product-description field directly into a JSON-LD string without escaping.
- **Business impact:** most production JSON-LD consumers (including, empirically, `validator.schema.org`) are lenient and parse it anyway, so this has not visibly broken rich results today — but it is a live interoperability risk against any stricter consumer, and a real code-quality defect worth fixing before it does break something. **Fix:** JSON-escape newlines (`\n`) when the description field is serialized into the JSON-LD block. **Effort:** 🟢 quick (one serializer fix). **Confidence:** High (reproduced directly on every sampled page carrying a rich-text field).

**Finding 8 — Homepage carries only `OnlineStore` schema; no `Organization`, `WebSite`, or `SearchAction`.** `rich_results_eligibility.json` confirms via the live validator round-trip: 1 JSON-LD block, type `OnlineStore`, 0 errors — but `OnlineStore` alone does not satisfy Google's documented requirement (`WebSite` + `SearchAction`) for the Sitelinks Search Box rich result, and there is no `Organization` node for a Knowledge Panel to key off of.
- **Severity:** 🟡 Medium. **Fix:** add `WebSite` (with `potentialAction: SearchAction`) and `Organization` JSON-LD to the homepage template, `sameAs`-linked to the brand's real social/business profiles. **Effort:** 🟢 quick. **Confidence:** High.

**Finding 9 — FAQ page is genuinely FAQ-shaped content but marked up as `Article`, not `FAQPage` (🟠 High, easy win).** `/faq` has real, visible question/answer content (installation, assembly questions) but its JSON-LD `@type` is `Article` with only a `headline` — zero `FAQPage`/`Question`/`acceptedAnswer` markup. This is the single easiest rich-result win identified in this run: the content already exists, only the markup is wrong.
- **Fix:** wrap the existing FAQ Q&A pairs in proper `FAQPage`/`Question`/`Answer` JSON-LD. **Effort:** 🟢 quick. **Confidence:** High. **Revenue at risk:** Low-Medium — FAQ rich results increase SERP real estate for informational/support queries without requiring new content.

**Finding 10 — Blog Article schema is missing `author`, `datePublished`, `dateModified`, and `image` on both sampled posts (🟠 High).** Both sampled blog posts carry `@type: Article` with only `headline` populated across their (many) fragmented JSON-LD blocks. Per Google's documented Article structured-data minimum, this makes them **ineligible for the Article rich result / Top Stories** regardless of the `Article` type declaration, and it removes the freshness/authorship signal E-E-A-T (§4.2) explicitly asks for on content pages.
- **Fix:** populate `author` (Person, ideally with a real byline), `datePublished`/`dateModified`, and a representative `image` on every blog Article block. **Effort:** 🟡 medium (requires either real byline data or a documented "Botanic Editorial Team" author entity — see §6 E-E-A-T). **Confidence:** High.

**Finding 11 (positive) — Product/Offer/price/availability/SKU render server-side, not client-side JS.** Confirmed by direct raw-HTML fetch: price (`3454 PLN`), `availability: InStock`, `sku: CILK330441`, and full shipping-method detail are all present in the initial HTML response, not injected by JS after hydration. This specifically avoids the **AUTO-CRITICAL** severity escalation `seo-audit-prompt-v1.md` §2.2 mandates for client-side-only Product/Offer schema on e-commerce sites — noted here explicitly so the absence of that critical finding is not mistaken for "not checked."

---

## §6 — E-E-A-T (universe cat. 4, N=8) — QRG ratings (G3 = `qrg_ratings.json`, FULL, 4 URLs)

| URL | PQ | NM | Key reason |
|---|---|---|---|
| `/` (home) | Medium | ModeratelyMeets | Broken H1 (Finding 3) undercuts an otherwise well-formed title/meta; only OnlineStore schema, no visible trust/about signals in structured data |
| `/pl/p/…Luks-Krab/65` | High | HighlyMeets | Substantial unique specs/installation/accessories copy; real named+dated review (n=1, thin sample); price/shipping fully trustworthy and server-rendered |
| `/faq` | Medium | ModeratelyMeets | Genuine Q&A content but shallow per-question depth; schema mismatch (Finding 9) |
| `/pl/blog/…jesienia/4` | Medium | ModeratelyMeets | Topically relevant seasonal-buying content; no visible author byline, no author schema, no `dateModified` — E-E-A-T expertise signal absent |

**YMYL classification:** this site is **No-YMYL / Low-YMYL** (garden equipment, not medical/financial/legal), so per §4.5 the E-E-A-T severity bar is 🟢/🟡, not 🔴 — the missing-author-byline pattern on blog content (Finding 10, §5) is a real gap but not a critical one at this YMYL tier. No author entities were found anywhere on the sampled pages (no bylines, no `Person` schema) — content reads as unattributed store-editorial copy across every content page checked, consistent across both blog posts and both info pages.

Competitor E-E-A-T comparison (spec §4.6 mandatory table) is **not populated** this cycle — D9 (competitor collection) was not executed; this is recorded honestly as an open gap in §12, not silently omitted from the table structure.

---

## §7 — Site structure & topical coverage (G5 = `topical_coverage.json`, PART, full 179-URL corpus)

| Cluster | Size | Share |
|---|---:|---:|
| `category_hub` (single-segment root paths — real category pages + some flat accessory landing pages) | 61 | 34% |
| `blog` | 52 | 29% |
| `szklarnie_product` (greenhouses) | 14 | 8% |
| `info_faq_legal` | 14 | 8% |
| `other` (unclassified by the fallback taxonomy — mixed-case slugs like `piece-do-sauny-4-5kW`) | 13 | 7% |
| `akcesoria_product`, `grzadki_klomby_product` | 7 each | 4% each |
| `wiaty_product` | 6 | 3% |
| `basen_product` | 3 | 2% |
| `collections` | 2 | 1% |

**Finding 12 — Blog content is 29% of the entire indexable corpus, larger than any single product category (🟡 Medium, worth monitoring not yet a confirmed problem).** 52 blog URLs against ~84 product URLs. This is not automatically bad (content marketing supporting an e-commerce catalog is standard), but combined with Finding 10 (no author/date schema on sampled posts) and no visible internal-linking audit this cycle, it is exactly the shape `seo-audit-prompt-v1.md` §2.3 "topical drift" and §5.3 "thin supporting pages" checks are designed to catch — **flagged for a follow-up content-depth sample (5+ more blog posts) rather than asserted as a defect on 2-post evidence.** **Confidence:** Low (n=2 sampled blog posts is not a corpus-representative sample for this specific claim).

International/hreflang (universe cat. 6): **N/A — single-language (Polish) site**, no `hreflang` observed on any sampled page, consistent with a `.pl`-only ccTLD-style domain serving one market. Per §7 of the spec, this correctly short-circuits to N/A rather than a false finding.

---

## §8 — Common Crawl cross-check (G9 = `cc_crawl_snapshot.json`, PART)

Querying `CC-MAIN-2026-34` (August 2026) for `botanic.com.pl/*` returns 16 records (API-paginated, not a full census), all `status: 200`, including `/contact`, several `/pl/blog/*` posts, and `/pl/p/*` product pages, with `language: pol` correctly detected and consistent WARC digests. This independently corroborates that a real third-party crawler (Common Crawl's `CCBot`, notably one of the crawlers `robots.txt` explicitly **disallows** — see §2) is indexing the site's content anyway via some path, OR Common Crawl obtained this via a non-`CCBot` route (e.g. purchased/partner feed) — worth a follow-up check but not resolvable from this evidence alone. This is presented as a directional data point, not a load-bearing finding, per G9's `PART` status.

---

## §9 — HTTP / protocol notes (spot-check only, not a full D3 pass — that domain is `perf`'s D3/D5, cross-referenced here for SEO relevance)

Homepage headers: `HTTP/2`, `strict-transport-security: max-age=60; includeSubdomains` (a 60-second HSTS max-age is unusually short — 1 year / 31536000 is the accepted minimum for HSTS to be meaningful; this is almost certainly a misconfiguration, though it is a security-domain finding, not primarily SEO, so only flagged here for cross-reference), `x-content-type-options: nosniff` present (good), no `link: rel=canonical` HTTP header observed (canonical is only in-HTML `<link>`, which is sufficient but not redundant against a bot that only reads headers).

---

## §10 — Findings summary by severity

| # | Finding | Severity | Effort | Confidence | Gate/evidence |
|---|---|---|---|---|---|
| 3 | Homepage `<h1>` is the empty-cart string | 🔴 Critical | 🟢 quick | High | G1, raw HTML |
| 6 | Product JSON-LD fragmented, relative `@id`, non-dereferenceable | 🟠 High | 🔴 heavy | High | G6 |
| 9 | FAQ page is `Article`-typed, not `FAQPage` | 🟠 High | 🟢 quick | High | G7 |
| 10 | Blog Article schema missing author/date/image | 🟠 High | 🟡 medium | High | G7 |
| 2 | Sitemap-listed category 301s to homepage | 🟠 High | 🟢 quick | High | G1 + direct fetch |
| 4 | 2–4 `<h1>`s on 8/11 sampled pages (shared component) | 🟠 High | 🟡 medium | High | G1, raw HTML |
| 1 | `/sitemap.xml` 404s at conventional path | 🟡 Medium | 🟢 quick | High | direct fetch |
| 4b (Finding 4, cannibalization) | Blog-vs-product cannibalization (Rolnik series) | 🟡 Medium | 🟡 medium | Medium | G2 |
| 5 | Thin/missing meta description (`/contact`, `/formy-platnosci`) | 🟡 Medium | 🟢 quick | High | G1 |
| 5b | Title typo + malformed size string (1 product, template risk) | 🟡 Medium | 🟢 quick–🟡 medium | High (1 URL) / Low (corpus) | G1, raw HTML |
| 7 | Unescaped control chars in JSON-LD (RFC 8259 non-compliant) | 🟡 Medium | 🟢 quick | High | G6 |
| 8 | Homepage missing `WebSite`/`SearchAction`/`Organization` | 🟡 Medium | 🟢 quick | High | G7 |
| 12 | Blog = 29% of corpus, no author/date signal (n=2 sample) | 🟡 Medium (low confidence) | n/a — monitor | Low | G5, n=2 |
| 11 | *(positive)* Product schema server-rendered, avoids AUTO-CRITICAL | ℹ️ Info | — | High | G7 |
| — | *(positive)* `robots.txt` correctly splits AI-citation vs AI-training bots | ℹ️ Info | — | High | direct fetch |

---

## §11 — Not run this cycle (stated explicitly, not silently omitted)

- **D5 SERP analysis** (target-query rank checks, AI Overview presence, PAA) — not executed; no `seo/` SERP artifact this cycle.
- **D6 Knowledge Graph / Wikidata entity check** — not executed.
- **D8 AI citation check** — not executed beyond the passive `robots.txt` bot-policy read in §2.
- **D9 competitor baselines** — not executed; the §4.6 QRG competitor-comparison table and §2.3 topical-coverage-% (which requires competitor subtopic maps) could not be completed and are correctly marked `Low confidence`/omitted rather than fabricated.
- **Full-corpus `<title>` fetch** (all 179 URLs) — out of fetch-budget scope; G2/G4/G5 use documented proxies/fallbacks instead of silently claiming full coverage.
- **Log-file crawl-budget analysis** (universe `S10.1`) — `owner_only: true` per `universe/v1_universe.json`; correctly out of scope for `outside_observer`.
- **GSC/analytics-verified cannibalization, query volumes, ROI estimation (Block 0.4)** — no GSC/Analytics access this posture; Block 0 (Business Context & Search Demand) is not populated this cycle.

---

## §Z — Evidence map

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|:--|:--|:--|:--|
| Enge, *Art of SEO*, ch. 6 (on-page: title/H1/meta/canonical) | S2.1 .. S2.8 | `seo/big5_table.json` | G1 FULL |
| Google *Quality Rater Guidelines* 2024-03-05 | S4.1, S5.1 | `seo/qrg_ratings.json` | G3 FULL |
| Ahrefs / Martin Splitt (cannibalization method) | S5.2 | `seo/cannibalization.json` | G2 PART |
| schema.org 30.0 spec + `validator.schema.org` | S3.1 | `seo/schema_id_graph.json` + `seo/rich_results_eligibility.json` | G6 FULL / G7 FULL |
| Handley (writing-quality heuristics) | S5.3 | `seo/writing_quality.json` | G4 PART |
| King / Botify (topical clustering) | S5.4 | `seo/topical_coverage.json` | G5 PART |
| Wayback CDX API docs | S12.* (historical coverage) | `seo/wayback_history.json` | G8 FULL (pre-existing) |
| Common Crawl index API docs | S13.* (external crawl baseline) | `seo/cc_crawl_snapshot.json` | G9 PART |
| Google Search Central (`robots.txt`, `Sitemap:` directive, bot-access docs) | S1.1 .. S1.8 | direct fetch, §2 of this report | not a dedicated `seo/*` gate — spot-checked, not schema-covered |

---

## §12 — Completion gates (self-assessed)

- `tools/gate_check.py --mode outside_observer`: **23/23 passed, 0 failed**, including all 9 mandatory `seo/*` gates.
- Every `seo/*.json` artifact carries `schema_version: "v1.0"`, ISO-8601 `generated_at`, and a real `status` (`FULL`/`PART`) with a non-empty, specific `reason` string wherever it is not `FULL` — no silent `NOT_TESTED`, no BLK-PASS stub remaining.
- Legality (`elite-additions-v1.md` §AA): no RRT HTML scraping (removed by design, `validator.schema.org` used instead per the tool's own documentation), no config-leak probing, no GraphQL introspection, no XSS canary — this run performed only `GET` fetches of public pages/files plus the two allowlisted open-source fetchers (`schema-validator`, `cc-index`).
- §Mode declaration reproduced verbatim above; §Z evidence map carries 9 rows (≥ 6 required).
- Coverage-integrity honesty (§0): the self-declared 27.5% figure is explicitly flagged stale and not used as this report's headline number; a per-gate table is provided instead per the same discipline the sibling performance report used.

---

*End of report.*
