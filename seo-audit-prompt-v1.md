# SEO Audit System v1 — Multi-Phase Executable Prompt

> **Changelog v3.4 (2026-04-21, post-strict-30-expert review):** Additionally
> extended by `./elite-additions-v4.md` Sections Q, R, S, T. On `ecommerce_*`
> targets an **E-E-A-T audit** (§Q) is mandatory: author bios, trust signals,
> Product + AggregateRating schema, manufacturer credentials, physical address,
> return policy, YMYL-gradient classification, competitor E-E-A-T matrix across
> ≥ 3 peers — absence of §Q artifacts caps `lily_ray` expert score at ≤ 7.0.
> Target-type template coverage (§R) replaces "home + 1 product" with the
> minimum set: home · category · **filtered-category (≥2 filters)** · product ·
> cart · search · checkout-up-to-payment · login · 404 · blog-or-info. The
> filtered-listing canonicalization check (IAI-Shop / Shopify / Magento
> facet-URL trap) is a required finding when faceted URLs are self-canonical +
> indexable (`SEO-FACET-DUP`). Every audit-report.md MUST embed peer-comparison
> chart + heading-outline visualization (§S). Every finding MUST carry
> `effort_h`, `risk_rollback`, `owner_team`, `blocked_by` (§T). Rich Results
> Test validation per JSON-LD `@type` is required; silent `NOT_TESTED` is
> forbidden.
>
> **Changelog v3.3 (2026-04-19, post v2 runtime+peer-grade demonstration):**
> Additionally extended by `./elite-additions-v3.md` Sections G, I, J. Phase 1
> MUST consume runtime probe output (`audit-data/runtime/<slug>_<ff>/probe_summary.json`)
> for post-hydration DOM facts: `runtime.metaTags.viewport`, `.description`,
> `.robots`, `.referrer`, `.documentLang`, `h1Count`. Static-HTML "no viewport"
> or "no referrer" findings MUST be cross-checked against the runtime DOM before
> promotion. Phase 2 MUST fold Lighthouse SEO category score into the signal
> table (not performance-only). Failing-audit enumeration from
> `lighthouse_all_categories.json` (top 5 per category) is mandatory output.
>
> **Changelog v3.2 (2026-04-19, post 30-expert review):** Extended by
> `./elite-additions-v2.md` Sections A, D, E, F. Phase 0 now populates
> `run_mode` (owner vs outside_observer); Phase 1 MUST fetch competitor
> baselines for search_engine/megasite targets (Bing/DDG/Yandex or inferred
> peers); `expert_review.json` uses the reproducible rubric in A.1.
>
> **Changelog v3.1 (2026-04-19, real-run on google.com + integrated review):**
> Added **Phase 0 Scope-Fitness Pre-Check** (target-type, owner-access, self-referential, bot-blocked)
> — if any hard blocker fires, the audit short-circuits to a structured
> `category_mismatch` / `blocked_at_source` verdict rather than producing a false-complete
> report. Added explicit **BLOCKED-state schema** for the global-gate JSONs so that honest
> "evidence unavailable" does not get promoted to synthetic PASS (this was the failure mode
> of the prior google.com run). See new "PHASE 0" section below.
>
> **Changelog vs v2:** Reworked based on real-world execution on botanic.com.pl + expert re-review.
> v2→v3 fixes: (1) Entity Strategy Roadmap now mandatory output template, not prose description.
> (2) Schema @id connectivity added to Verification Matrix. (3) Completeness Self-Check moved to
> Phase 2 mandatory gate. (4) Content cannibalization = dedicated subsection with executable method.
> (5) Content decay 5-point method in Verification Matrix. (6) QRG Page Quality + Needs Met =
> mandatory rating rows. (7) Big 5 Content Types = mandatory table output. (8) Client-side schema
> on e-commerce = auto-Critical. (9) LCP >10s = mandatory waterfall decomposition.
> (10) 18 library gaps integrated: query clusters, passage indexing, reasonable surfer, waterfall,
> image pipeline, QDF, writing quality signals, vanity metrics filter, buyer journey mapping.
>
> Global gate: this prompt MUST also satisfy
> `./global-review-criteria-v1.md`. Acceptance condition:
> all 20 experts `>= 9.0` and all 20 books `>= 85%` applied with evidence in outputs.

---

## GLOBAL ACCEPTANCE GATE

This prompt is not complete when the report merely looks good. It is complete only
when the resulting SEO audit can survive strict review under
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
5. Re-run until the SEO gate passes.

---

## ARCHITECTURE: 4-PHASE EXECUTION

```
PHASE 1: DATA COLLECTION          → saves structured JSON to ./audit-data/
PHASE 2: ANALYSIS                  → reads JSON, produces findings
PHASE 3: STRATEGY & PRIORITIZATION → reads findings, produces roadmap
PHASE 4: REPORT GENERATION         → compiles final deliverable
```

**Why 4 phases, not 1 monolith:**
- Each phase fits within context window limits
- Phase 1 output persists as files → Phase 2 reads them fresh
- If Phase 1 partially fails (WAF), Phase 2 works with what's available
- Phases can be re-run independently (new data → re-analyze)

**Execution:**
```bash
# Claude Code / Codex:
# Phase 1: "Run Phase 1 of SEO audit for https://example.com"
# Phase 2: "Run Phase 2 — analyze collected data in ./audit-data/"
# Phase 3: "Run Phase 3 — generate strategy from ./audit-findings/"
# Phase 4: "Run Phase 4 — compile final report from ./audit-strategy/"
```

---

## INPUT (once, before Phase 1)

```yaml
url: "https://example.com"
# Everything below is AUTO-DETECTED in Phase 1 if not provided:
site_type: auto  # marketing / e-commerce / SaaS / landing / web-app / blog / corporate
scale: auto      # <1K / 1K-100K / 100K+
stack: auto      # detected from HTML/headers
audience: ""     # B2B / B2C / region / language
business_goal: "" # leads / sales / subscriptions / traffic / brand awareness
competitors: []   # up to 3 URLs — auto-detected from SERP if empty
# Optional (enriches analysis if available):
gsc_access: false
analytics_access: false
server_log_access: false
monthly_paid_spend: null   # for channel mix context [FISHKIN]
current_organic_traffic_share: null  # % of total traffic from organic
```

---

========================================================================
# PHASE 0: SCOPE-FITNESS PRE-CHECK (v3.1, run BEFORE Phase 1)
========================================================================

> **Why this phase exists:** The prior google.com run produced a confident PASS
> despite (a) every on-page SEO signal being intentionally absent on Google,
> (b) `/search?q=*` returning a JS-only shell + `/sorry` captcha to bots,
> (c) the auditor having no GSC / analytics access for the target.
> Executing the full prompt on a target it cannot characterise is the root
> cause of bypass-style fake PASSes.
>
> Phase 0 produces a structured verdict. Only verdict = `PROCEED` continues to Phase 1.

## 0.1 Target-type classification

Classify the target into one of:

- `content_site` / `blog` / `corporate` / `marketing` / `landing`
- `e_commerce`
- `saas` / `web_app`
- `platform` (marketplace, aggregator, UGC at scale)
- `search_engine` (the target IS a search engine)
- `megasite` (>10M pages, cross-product like google.com, microsoft.com)
- `infrastructure` (CDN, registrar, cloud provider homepages)

## 0.2 Hard blockers — any one fires ⇒ structured short-circuit

| Blocker | Test | If fires ⇒ |
|---|---|---|
| `category_mismatch` | target-type ∈ {`search_engine`, `megasite`, `infrastructure`} AND audit is generic | emit `verdict=category_mismatch`, use `platform-fitness` prompt instead |
| `self_referential` | target is a SERP rendering engine and the audit depends on querying SERPs for the target | emit `verdict=self_referential`, explain in report |
| `bot_blocked_primary_surface` | primary-fetch returns `/sorry`, captcha, JS-only shell, or 403/429 on ≥2 of 3 target URLs | emit `verdict=bot_blocked`, list blocked surfaces |
| `owner_data_unavailable` | no GSC, no analytics, no server logs AND target is not owned by auditor | emit `verdict=no_owner_data`, continue but cap expert scores ≤ 7 |
| `field_data_unavailable` | PSI returns 429 on ≥3/3 attempts AND CrUX returns 403 on ≥3/3 attempts | emit `verdict=no_field_data`, continue on lab + header surface only |

## 0.3 Phase 0 output

Write `./audit-data/phase0_scope_check.json`:

```json
{
  "target_url": "...",
  "target_type": "...",
  "owner_access": { "gsc": false, "analytics": false, "logs": false },
  "paid_tool_access": { "ahrefs": false, "semrush": false, "majestic": false },
  "api_keys": { "psi": false, "crux": false },
  "blockers_triggered": ["..."],
  "verdict": "PROCEED | category_mismatch | self_referential | bot_blocked | no_owner_data | no_field_data",
  "score_cap": null | 7.0,
  "next_step": "proceed_phase_1 | short_circuit_report"
}
```

If verdict ≠ `PROCEED`: skip Phases 1-3 and produce a one-page "Scope Mismatch Report"
in Phase 4 explaining the blocker and the correct next step (different prompt,
different target, or obtain the missing access).

========================================================================
# PHASE 1: DATA COLLECTION
========================================================================

> **Goal:** Collect raw data, save to `./audit-data/` as structured files.
> **Tool calls budget:** 40–70 calls. Prioritize by D-number.
> **Output:** JSON files + collection log.

## Execution Rules

1. **Try ALL methods before N/A.** Primary → Fallback 1 → Fallback 2 → ... → N/A with documented chain.
2. **WAF handling:** If direct fetch returns 429/403/block → switch to SERP-first mode immediately.
   Don't retry same URL 3 times — that wastes tool calls.
3. **Save raw data:** Every fetch result → `./audit-data/d{N}_{description}.json`.
   This decouples collection from analysis.
4. **Auto-detect site type, scale, stack** from first HTML fetch.
   Save to `./audit-data/site-profile.json`.
5. **Confidence tagging:** Every data point gets confidence: `high` (raw HTML), `medium` (SERP snippet),
   `low` (indirect inference). Phase 2 uses this.

---

### D1: HTML Source (MANDATORY — 3 page types)

**What:** raw HTML of homepage, category/listing page, detail/content page.

**Method chain:**
1. `web_fetch(URL)` → save full HTML
2. `web_fetch(URL/category-or-listing)` → category
3. `web_fetch(URL/product-or-article)` → detail

**Extract and save per page:**
```json
{
  "url": "...",
  "fetch_method": "direct | serp | cache | archive",
  "confidence": "high | medium | low",
  "title": { "text": "...", "length": N },
  "meta_description": { "text": "..." | null, "length": N },
  "meta_robots": "..." | null,
  "canonical": { "href": "...", "self_referencing": true|false },
  "html_lang": "...",
  "viewport": { "content": "...", "user_scalable": true|false },
  "h1": [{ "text": "...", "count": N }],
  "headings": { "h2": [...], "h3": [...], "h4": [...], "hierarchy_skips": [] },
  "json_ld": [{ "raw": "...", "type": "...", "id": "...", "properties": {} }],
  "hreflang": [{ "lang": "...", "href": "..." }] | null,
  "images_without_alt": N,
  "total_images": N,
  "scripts": [{ "src": "...", "size_estimate": "..." }],
  "total_js_references": N,
  "critical_css_inline": true|false,
  "content_in_raw_html": true|false,  // vs JS-placeholder only
  "noscript_present": true|false,
  "resource_hints": { "preconnect": [...], "preload": [...], "fetchpriority": [...] },
  "visible_text_word_count": N,
  "ad_density_estimate": "none | low | medium | high",  // [RAY] count ad scripts/containers
  "nav_links": ["...", "..."],  // for site structure discovery
  "internal_links_count": N,
  "external_links_count": N,
  "raw_html_size_bytes": N
}
```

**WAF Fallback (if blocked):**
1. `web_search("site:DOMAIN")` → extract 15-20 results: titles, descriptions, URLs, snippets
2. `web_search("site:DOMAIN /specific-path")` → targeted pages
3. `web_search("site:DOMAIN intitle:keyword")` → title pattern analysis
4. Google Cache: `web_fetch("webcache.googleusercontent.com/search?q=cache:URL")`
5. Wayback Machine: `web_fetch("web.archive.org/web/2025*/URL")`
6. Third-party mirrors: `web_search("DOMAIN product-name")` → aggregator data

Save SERP-extracted data with `"confidence": "medium"`.

---

### D2: Service Files (MANDATORY)

**What:** robots.txt, sitemap, llms.txt, ai.txt

**Method:**
1. `web_fetch(DOMAIN/robots.txt)`
2. `web_fetch(DOMAIN/sitemap.xml)` → if sitemap index, fetch children, count total URLs
3. `web_fetch(DOMAIN/llms.txt)` → content or 404
4. `web_fetch(DOMAIN/ai.txt)` → content or 404

**Extract bot access table:**
```json
{
  "bots": [
    { "name": "Googlebot", "rule": "Allow: /", "traditional_impact": "...", "ai_impact": "..." },
    { "name": "GPTBot", "rule": "Disallow: /", "traditional_impact": "none", "ai_impact": "blocked from ChatGPT" },
    { "name": "ClaudeBot", "rule": "..." },
    { "name": "PerplexityBot", "rule": "..." },
    { "name": "Bingbot", "rule": "..." },
    { "name": "Google-Extended", "rule": "..." },
    { "name": "CCBot", "rule": "..." }
  ],
  "sitemap": { "url": "...", "total_urls": N, "has_lastmod": true|false, "format_valid": true|false },
  "llms_txt": "content" | null,
  "ai_txt": "content" | null
}
```

---

### D3: HTTP Headers (MANDATORY)

**Method chain:**
1. Headers from `web_fetch` response
2. Fallback: `web_fetch("https://securityheaders.com/?followRedirects=on&q=DOMAIN")`
3. Fallback: `web_search("securityheaders.com DOMAIN")`

**Extract:**
```json
{
  "hsts": true|false,
  "csp": true|false,
  "x_robots_tag": "..." | null,
  "link_canonical_header": "..." | null,
  "redirect_chain": [{ "from": "...", "to": "...", "status": 301|302 }],
  "redirect_hops": N,
  "server_header": "..." | null,
  "speculation_rules": true|false,
  "http_version": "1.1 | 2 | 3",
  "compression": "gzip | br | none",
  "tls_version": "1.2 | 1.3"
}
```

---

### D4: Performance / CWV (MANDATORY — 3 URL types)

**Method chain (per URL):**
1. PSI API direct:
   ```
   web_fetch("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=ENCODED_URL&strategy=mobile&category=performance")
   ```
   **If HTTP 429 ("Quota exceeded for anonymous project"):** save the 429 response body
   to `./audit-data/psi_status.json` as BLOCKED evidence — do not fabricate CWV numbers.
   Anonymous PSI quota is 0/day since 2024-ish; a free key (25k/day) is required:
   https://developers.google.com/speed/docs/insights/v5/get-started.
2. CrUX queryRecord endpoint — requires API key, 403 without. If 403, save as BLOCKED evidence.
3. Fallback: `web_fetch("https://page-speed.dev/DOMAIN")`
4. Fallback: `web_search("pagespeed DOMAIN CWV")`
5. Fallback: **local Lighthouse v12** (`npx --yes lighthouse@12 <url> --only-categories=performance`)
   — **label explicitly as `source=lab_simulated`**, never substitute for field.
6. Fallback: estimate from D1 HTML (JS weight, image count, render-blocking resources) — `source=heuristic`.

**Each captured metric must carry `source` ∈ {`psi`, `crux_current`, `crux_history`, `lab_simulated`, `heuristic`, `BLOCKED`}**.
A report that mixes lab with field without labeling is a scoring violation.

**Extract per URL:**
```json
{
  "url": "...",
  "method": "psi_api | page_speed_dev | search | estimate",
  "field_data": {
    "lcp_ms": N, "lcp_rating": "good|needs-improvement|poor",
    "inp_ms": N, "inp_rating": "...",
    "cls": N, "cls_rating": "..."
  },
  "lab_data": {
    "fcp_ms": N, "lcp_ms": N, "tbt_ms": N, "cls": N, "speed_index": N
  },
  "lcp_element": "...",
  "lcp_root_cause": "...",
  "total_js_bytes_gzip": N,
  "total_image_bytes": N,
  "total_css_bytes": N,
  "total_page_weight_bytes": N,
  "ttfb_ms": N,
  "render_blocking_resources": N,
  "js_execution_time_ms": N  // [KING] execution time, not just bundle size
}
```

---

### D5: SERP Analysis (MANDATORY unless Phase 0 blocker `self_referential` fires)

**Bot-block handling:** if `web_fetch` against `google.com/search?q=*` returns a
`/sorry/index?continue=...` URL, a `<noscript>…meta refresh to /httpservice/retry/enablejs…</noscript>`
shell, or the HTML size is significantly smaller than a SERP (observed: 91 KB shell vs ~500 KB real SERP),
mark D5 as `BLOCKED: bot_gate_on_serp` and save the shell/captcha page as evidence.
Do NOT retry with different UAs — Google's anti-automation is intentional and each retry is noise.

**Method:**
1. `web_search("site:DOMAIN")` → indexed count estimate
2. `web_search("[brand name]")` → Knowledge Panel? SERP features?
3. For 5-7 target queries (auto-derived from D1 titles/H1/nav if not provided):
   - `web_search("[query]")` → top-3 results, SERP features, AI Overview presence
   - Who ranks? Content type? Why they rank?
   - Zero-click assessment: answer visible without clicking?
4. `web_search("[query] site:competitor.com")` → competitor coverage

**Extract per query:**
```json
{
  "query": "...",
  "intent": "informational | transactional | commercial | navigational | mixed",
  "serp_features": ["ai_overview", "featured_snippet", "paa", "products", "video", "knowledge_panel"],
  "zero_click": true|false,
  "ai_overview_present": true|false,
  "ai_overview_cites_us": true|false | null,
  "our_position": N | null,
  "top_3": [
    { "url": "...", "type": "article|product|category|video|forum", "why_ranks": "..." }
  ],
  "paa_questions": ["...", "..."],
  "related_searches": ["...", "..."]
}
```

---

### D6: Entity & Knowledge Graph (MANDATORY)

**Method:**
1. `web_search("[brand name]")` → Knowledge Panel presence?
2. `web_fetch("https://www.wikidata.org/w/api.php?action=wbsearchentities&search=BRAND&language=en&format=json")`
3. `web_search("[author name]")` → if content site
4. `web_search("[brand name] wikidata OR wikipedia")`

**Extract:**
```json
{
  "brand": {
    "knowledge_panel": true|false,
    "wikidata_entry": { "id": "Q...", "properties": [...] } | null,
    "wikipedia_page": true|false,
    "brand_serp_composition": ["official_site", "social_profiles", "reviews", "news", "wikipedia"],
    "brand_serp_negative_results": [...],
    "entity_disambiguation_needed": true|false,
    "entity_confidence_level": "low | medium | high"  // [BARNARD] new metric
  },
  "authors": [
    {
      "name": "...",
      "knowledge_panel": true|false,
      "wikidata_entry": null,
      "verifiable_credentials": true|false,
      "cross_platform_consistency": "low | medium | high"
    }
  ]
}
```

---

### D7: NLP / Entity Salience (MANDATORY — at least fallback)

**Method chain:**
1. Parse HTML from D1 → extract text → compute top-20 entities (noun phrases, proper nouns, repeated terms)
2. Manual extraction from D1: entities in title, H1, H2, first paragraphs, alt text
3. Competitor baseline: `web_fetch(competitor_page)` → same analysis
4. PAA as expected entities: from D5 PAA questions

**Extract:**
```json
{
  "our_page": {
    "url": "...",
    "top_entities": [{ "text": "...", "frequency": N, "positions": ["title", "h1", "body"] }],
    "salience_proxy": "NLP_API | manual_extraction",
    "confidence_note": "Salience scores are directional proxy, not Google internal scoring"
  },
  "competitor_entities": [...],
  "entity_gaps": ["entities competitors have that we lack"],
  "paa_coverage": { "covered": N, "total": N, "percent": N }
}
```

> **[KING] Honesty constraint:** Entity salience from NLP API or manual extraction is a *proxy*.
> Google uses vector embeddings (MUM, PaLM) internally. Our numbers are directional, not ground truth.
> State this in findings. Do not present salience scores as ranking signals.

---

### D8: AI Citation Check (MANDATORY)

**Method:**
1. `web_search("[target query]")` → AI Overview snippets with citation sources?
2. `web_search("DOMAIN perplexity OR chatgpt OR AI overview citation")`
3. Directional assessment from D1: answer-first structure? Unique data? Self-contained paragraphs?

---

### D9: Competitors (MANDATORY — minimum 2)

**What:** Same data as D1 + D4 for 2-3 competitors.
- If not provided → auto-detect from D5 (who ranks for target queries)
- `web_fetch(competitor_homepage)` → title, schema, H1, headings
- PSI API per competitor
- Fill comparative data

---

### D10: Additional Pages (AS NEEDED)

- About, FAQ, blog posts, contact, legal pages → for E-E-A-T signals
- Discover from D1 navigation links

---

### D11: Backlink Profile (NEW — was missing in v1) [KING, SOLÍS]

**Method chain (no paid tools):**
1. `web_search("link:DOMAIN -site:DOMAIN")` → limited but directional
2. `web_search("DOMAIN backlinks profile")` → cached reports from Ahrefs/Moz/Majestic
3. `web_search("DOMAIN -site:DOMAIN")` → who mentions us?
4. `web_search("DOMAIN review OR testimonial OR case-study -site:DOMAIN")` → quality mentions
5. `web_search("[competitor] backlinks")` → competitor link profile cached data

**Extract:**
```json
{
  "method": "indirect — no paid tool access",
  "confidence": "low",
  "brand_mentions_found": N,
  "quality_mentions": [...],
  "competitor_link_data": [...],
  "anchor_text_visible": [...],
  "recommendation": "Full backlink audit requires Ahrefs/Semrush/Majestic — add to Recommended Tools"
}
```

> Backlinks remain top-3 ranking factor. Even indirect assessment is better than omission.

---

### D12: Channel Mix Context (NEW) [FISHKIN]

**Method:**
1. From D1: detect paid traffic indicators (Google Ads tags, Meta Pixel, UTM parameters in internal links)
2. `web_search("DOMAIN advertising OR sponsored OR ad campaign")`
3. `web_search("DOMAIN site:similarweb.com OR site:semrush.com traffic")`  → cached traffic data
4. If `monthly_paid_spend` or `current_organic_traffic_share` provided in input → use directly

**Extract:**
```json
{
  "paid_indicators_detected": ["google_ads_tag", "meta_pixel", "..."],
  "estimated_traffic_mix": { "organic": "unknown|low|medium|high", "paid": "...", "direct": "..." },
  "channel_mix_note": "Without Analytics access, this is directional only",
  "similarweb_data": "..." | null
}
```

---

### Phase 1 Output

Save `./audit-data/collection-log.json`:
```json
{
  "target_url": "...",
  "auto_detected": { "site_type": "...", "scale": "...", "stack": "...", "competitors": [...] },
  "collection_log": [
    { "id": "D1", "status": "complete|partial|failed", "method": "direct|serp|fallback",
      "urls_fetched": [...], "confidence": "high|medium|low", "notes": "..." }
  ],
  "waf_blocked": true|false,
  "total_tool_calls": N,
  "data_gaps": ["D11 backlinks — indirect only", "..."]
}
```

========================================================================
# PHASE 2: ANALYSIS
========================================================================

> **Goal:** Read `./audit-data/*.json`, produce findings with severity, business impact, fix.
> **Output:** `./audit-findings/` — one JSON per block + summary.

## Execution Rules

1. **Every finding must include:**
   - `severity`: 🔴 Critical / 🟠 High / 🟡 Medium / 🟢 Low / ℹ️ Info
   - `business_impact`: concrete risk statement
   - `revenue_at_risk`: High / Medium / Low + order-of-magnitude estimate
     **[FISHKIN] Use zero-click adjusted formula:**
     ```
     Adjusted Monthly Value = Volume × (1 - zero_click_rate) × CTR(position) × CVR × AOV
     ```
     CTR by position WITH SERP features (2026 adjusted):
     - Position 1 no AI Overview: ~27%
     - Position 1 with AI Overview: ~12-15%
     - Position 2 with AI Overview: ~8-10%
     - Position 3 with AI Overview: ~5-7%
   - `fix`: specific config, code, text — not "improve this"
   - `effort`: 🟢 quick (<1h) / 🟡 medium (1 day) / 🔴 heavy (week+)
   - `confidence`: High / Medium / Low (from Phase 1 data confidence)

2. **No speculation rule:** Concrete result with source, or N/A with reason, or 🔒 Requires access.

3. **Quantitative over qualitative:** Numbers over adjectives. Always.

---

## Block 0: Business Context & Search Demand

### 0.1 Search Demand Validation
- 5-10 target queries from D1 titles/H1/nav + D5 autocomplete/PAA/related
- Per query: intent classification, does site content TYPE match dominant SERP intent?
- Google Trends relative demand between topics

### 0.2 Zero-Click Assessment [FISHKIN — strengthened]
For each target query from D5:
- Zero-click indicators: AI Overview, Featured Snippet, Knowledge Panel, calculator, direct answer, PAA expanded
- **If >50% target queries are zero-click → recalculate ALL ROI estimates with zero-click discount.**
  Do NOT use standard CTR curves for zero-click queries.
- Recommendation: shift to long-tail / transactional queries with lower zero-click %

### 0.3 Traffic-Revenue Mapping
- Which pages likely generate organic traffic? (from D1 content depth, D5 SERP presence, internal link weight)
- Which pages convert? (CTA presence, forms, checkout flows from D1)
- Conversion path: clicks from landing to conversion action (>3 = friction)
- Intent-page mismatch detection: informational page ranking for transactional query → bounce risk

### 0.4 ROI Estimation [FISHKIN — zero-click integrated]
For top-5 opportunities:
```
Adjusted Monthly Revenue = Volume × (1 - zero_click_%) × CTR(position, serp_features) × CVR × AOV
```
- CTR: use 2026 adjusted curves (see Phase 2 rules above)
- If no volume data: use Google Trends relative proportions + Keyword Planner ranges
- **Always show TWO scenarios:** optimistic (no AI Overview) and realistic (with AI Overview)

### 0.5 SEO Fit Assessment [FISHKIN — with channel mix]
| Level | Criteria | Recommendation |
|-------|----------|----------------|
| **Primary** | High demand + winnable + content fit + organic > 30% traffic potential | Invest heavily |
| **Secondary** | Moderate demand + high competition | Invest selectively in niches |
| **Supporting** | Low demand | SEO for brand visibility + trust, not growth |
| **Not fit** | Zero demand + impossible competition + paid more efficient | Redirect budget |

**[FISHKIN] Channel mix integration:**
- If paid CAC data available: compare SEO projected CAC vs paid CAC
- If organic < 10% of traffic and paid is profitable → SEO = Supporting, not Primary
- **If analysis shows "Not fit" → RECOMMEND STOPPING AUDIT. Don't continue blocks 1-10 by inertia.**

### 0.6 "Big 5" Content Types (MANDATORY TABLE OUTPUT) [FISHKIN + SHERIDAN]
> **This check is MANDATORY. Output the table below filled. Empty table = audit incomplete.**

| Content Type | Example Query | Exists on Site? | Has Search Demand? | Buyer Journey Stage | Action |
|---|---|---|---|---|---|
| Pricing/cost | "how much does [X] cost?" | | | Decision | |
| Problems/issues | "problems with [X]" | | | Awareness | |
| Comparisons | "[A] vs [B]" | | | Consideration | |
| Reviews/best-of | "best [X] in [year]" | | | Consideration | |
| "What is" | "what is [X]?" | | | Awareness | |

For each: exists on site? **AND has search demand?** (validate via D5 autocomplete/PAA)
Content type without demand = wasted effort.
Content type with demand but missing = priority opportunity.

**[FISHKIN] Vanity metrics filter (MANDATORY):**
For each target query from D5: verify conversion path exists on landing page.
If high-volume query has NO conversion mechanism (no CTA, no product link, no form) → flag as
vanity metric and EXCLUDE from ROI projections. Traffic without conversion path = cost center.

**[SHERIDAN] Buyer journey gap analysis:**
Map existing content to journey stages: Unaware → Problem-aware → Solution-aware → Product-aware → Most-aware.
Which stages have NO content? Those are priority gaps.

### 0.7 Programmatic SEO Opportunity [FISHKIN — with quality gate]
- Can thousands of USEFUL pages be created from data?
- **Quality gate (MANDATORY post-March 2024):**
  Each programmatic page must contain unique data/analysis PER PAGE, not just template-filled content.
  Template + city name + generic text = core update penalty risk.
  Template + unique local data + specific analysis = legitimate programmatic SEO.

### 0.8 Site Scale → Methodology
| Scale | Method |
|-------|--------|
| <1K | Page-level: check individual pages |
| 1K-100K | Template-level: sampling 5 random + 5 top + 5 zero-traffic + 5 newest + 5 oldest per template |
| 100K+ | Programmatic: template-level + crawl budget + index bloat + **log file analysis if accessible** |

---

## Block 1: Crawlability & Indexation

### 1.1 Technical Accessibility
- robots.txt syntax, Sitemap directive, not blocking CSS/JS/images
- Bot Access Table (from D2 data)
- XML Sitemap: format, lastmod, <50K URLs, excludes noindex/4xx
- Meta robots / X-Robots-Tag per page type

### 1.2 URL Architecture
- Canonical: self-referencing, no canonical ↔ noindex conflict
- URL canonicalization: www/non-www, trailing slash, HTTP/HTTPS → unified, 301
- Redirect chains: max 1 hop, 301 not 302
- URL structure: clean, semantic, lowercase, hyphens
- Parameterized URLs: canonical to base or noindex

### 1.3 Indexation
- `site:DOMAIN` count vs sitemap URLs
- Soft 404s, internal 404s
- **Index bloat** (for 1K+ sites): indexed URLs that SHOULD NOT be indexed
  Index bloat ratio = non-valuable indexed / total indexed. >30% = 🟠
- **[RAY] Thin supporting pages:** tag pages with 1 post, empty categories, author archives
  with 2 posts → site-level quality dilution → core update vulnerability

### 1.4 JavaScript Rendering

**Raw vs Rendered:**
- Critical content in raw HTML? If JS-only → 🟠 (WRS queue delay)
- Navigation/internal links JS-only → 🔴
- Rendering strategy: SSR / SSG / CSR / ISR / Streaming SSR

**[KING] Rendering Budget (NEW):**
- Total JS execution time from D4 lab data → if >3500ms → 🟠 rendering budget risk
  (WRS has computational budget per page — heavy execution = incomplete rendering)
- **Metric: JS execution time, NOT just bundle size.**
  200KB bundle with O(n²) operation in useEffect is more dangerous than 600KB optimized code.

**Advanced rendering issues:**
- Hydration gap: content in `display:none` until hydration?
- Client-side routing: do `<title>`, `<canonical>`, `<meta>` update per route?
- Dynamic rendering: DEPRECATED by Google 2024. If used → migrate to SSR/SSG.
- Shadow DOM / Web Components: content inside shadow root may be invisible to Googlebot
- Lazy rendering beyond viewport (react-window, react-virtualized): Googlebot does NOT scroll
- Service Worker interference: SW returning stale content to Googlebot
- **[KING] SSR TTFB penalty:** If SSR adds >500ms to TTFB → net negative for crawlability

### 1.5 Crawl Budget (for >10K pages)
- Crawl waste ratio = non-indexable crawled / total crawled
- TTFB → crawl rate: TTFB >1s → Google reduces crawl rate
- Click depth distribution: if >50% pages at depth 5+ → 🟠
- Orphan pages: in sitemap but no internal links
- 🔒 Log file analysis (requires server access — flag if unavailable)

### 1.6 Edge SEO
- CDN with edge computing? (Cloudflare Workers, Lambda@Edge)
- If CDN exists but edge unused → ℹ️ opportunity

### 1.7 Protocol & TLS [KING — connected to crawl impact]
- HTTP/2 or HTTP/3?
- **[KING] Stream priorities → LCP element loading order** (connected, not isolated fact)
- **[KING] TLS 1.3 0-RTT → TTFB → crawl rate** (connected chain)
- Brotli compression? (~15-20% better than gzip on HTML/CSS/JS)

---

## Block 2: Semantic SEO & Entity Optimization

### 2.1 Entity Presence & STRATEGY [BARNARD — diagnostics + roadmap]

**Brand Entity Diagnostics:**
- Knowledge Panel present? (from D6)
- Wikidata entry? Properties completeness?
- Brand SERP composition: what appears for `[brand]` search?
- Negative results in Brand SERP?

**[BARNARD] Entity Confidence Score (NEW):**
| Level | Signals | Action |
|-------|---------|--------|
| **Low** | No Knowledge Panel, no Wikidata, inconsistent data across sources | Create Wikidata, establish Entity Home, begin corroboration |
| **Medium** | Partial Knowledge Panel or Wikidata stub, some consistency | Enrich Wikidata properties, strengthen corroboration sources |
| **High** | Full Knowledge Panel, complete Wikidata, consistent across web | Maintain, expand sameAs links, monitor for degradation |

**[BARNARD] Entity Strategy Roadmap (NEW — not just "create Wikidata entry"):**
1. **Entity Home:** Identify/create ONE authoritative page that serves as source of truth for entity
   (usually /about page). Must contain: name, description, founding date, founders, industry, logos, social links.
2. **Wikidata entry:** Create with: instance of, official website, founding date, founder, industry, headquarters, social media (sameAs).
3. **Corroboration strategy:** Ensure consistent entity data across 5+ trusted sources:
   LinkedIn company page, Crunchbase, industry directories, Wikipedia (if notable), social profiles.
   Consistency = same name, same description framing, same key facts.
4. **Schema implementation:** Organization JSON-LD with @id, sameAs to all corroboration sources.
5. **Timeline expectation:** Knowledge Panel typically appears 3-6 months after systematic corroboration, not after single Wikidata edit.

**Author Entities** (content sites):
- Knowledge Panel? Wikidata entry? Verifiable credentials?
- **[BARNARD] Author entity stacking:** multiple authoritative publications under same name
- **[BARNARD] Cross-platform consistency:** same bio/credentials across platforms
- **[BARNARD] Author topical authority:** does Google associate this author with this topic?

### 2.2 Schema Graph — Quality Analysis [BARNARD — with priority framework]

**Graph connectivity:**
- JSON-LD blocks linked via `@id`?
- Organization `@id` → Article `publisher` → Person `worksFor` → WebSite `publisher`

**[BARNARD] Connection Priority Framework (NEW):**
| Connection | Priority | Why |
|-----------|----------|-----|
| Organization → sameAs → Wikidata | 🔴 Critical | Primary disambiguation signal |
| Organization → founder → Person | 🟠 High | Entity relationship strengthening |
| Article → author → Person → sameAs | 🟠 High | E-E-A-T signal |
| WebSite → publisher → Organization | 🟡 Medium | Site-entity association |
| Organization → contactPoint | 🟢 Low | Trust signal but not entity signal |

**Rich Results eligibility table** (fill for site):

| Content Type | Schema | Rich Result | Implemented? | Errors? |
|-------------|--------|-------------|-------------|---------|
| Homepage | Organization + WebSite + SearchAction | Sitelinks search box | | |
| Articles | Article + Person + BreadcrumbList | Article rich result | | |
| Products | Product + Offer + AggregateRating | Product snippet | | |
| FAQ | FAQPage | FAQ dropdown | | |
| Breadcrumbs | BreadcrumbList | Breadcrumb trail | | |

**Schema anti-patterns:**
- FAQPage on every page → spam signal
- AggregateRating without real reviews → manual action risk
- Self-serving Organization rating → ignored/penalized

**🔴 AUTO-SEVERITY RULES (v3 — from botanic.com.pl real-world failure):**
- **If Product/Offer schema requires client-side JS on e-commerce site → AUTO-CRITICAL.**
  Googlebot WRS may not execute JS schema → no product rich results → direct revenue loss.
  This is NOT "Medium." Verify: is Product JSON-LD in raw HTML or generated by JS?
- **If schema @id references don't match across page types → 🟠 High.**
  Organization @id on homepage must equal publisher @id in Article schema on blog.
  Test: extract @id from homepage Organization, then check if same string appears in
  Article publisher on blog pages. Mismatch = broken entity graph.

### 2.3 Topical Authority — Quantitative

**Coverage score:**
1. Expected subtopic map: top-3 competitors' H1/titles + PAA + Related Searches
2. How many covered on our site?
3. **Topical coverage % = covered / total.** <30% 🔴 | 30-70% 🟡 | >70% 🟢

**[RAY] Topical drift detection (NEW):**
- Site started with topic A, expanded to B, C, D unrelated
- Measure: % of indexed pages in core topic vs peripheral topics
- If core topic <50% of indexed pages → 🟠 topical drift → core update vulnerability

**Content hub architecture:**
- Pillar → cluster → supporting page hierarchy?
- Internal links between related content?
- **Authority decay:** stale content (Block 5.2) → weakened topical authority → ranking loss

### 2.4 NLP Content Analysis [KING — honest framing]

**Entity salience (proxy, not ground truth):**
> **[KING] Honesty note:** Google internally uses vector embeddings (MUM, PaLM).
> Our NLP/manual analysis provides directional proxy. Do not present as ranking signal.

- Top entities on target page vs top-3 competitors
- Entity gaps: what competitors have that we lack
- Entity co-occurrence: expected combinations for topic
- PAA coverage: answered PAAs / total PAAs

**Readability:**
- Target: Grade 6-8 for B2C, Grade 10-12 for B2B
- Sentence length variation (uniform = AI pattern signal)
- Paragraph length: <3-4 sentences for web

---

## Block 3: On-Page SEO

### 3.1 Title Tag
- 50-60 chars, keyword near beginning, unique
- Template-level audit for 1K+ sites (pattern table)
- AI citation angle: title = citation source label in AI answers

### 3.2 Meta Description
- 150-160 chars, CTA, unique
- Template-level for scaled sites

### 3.3 Heading Structure
- One H1, keyword present, H1→H2→H3 no skips
- **Semantic test:** read ONLY headings → complete topic map? No semantic duplication?

### 3.4 Content Quality Signals
- Alt text: descriptive on meaningful, `alt=""` on decorative
- Text volume sufficient for target queries
- Original data, research, first-hand experience?
- Visual content: unique infographics, charts → extractable in AI Overviews
- **[WAGNER] Image delivery pipeline:** responsive images (srcset)? Modern formats (AVIF/WebP)?
  Lazy loading quality (loading="lazy" vs IO)? Image CDN?

**[HANDLEY] Writing quality signals (automatable in Claude Code):**
- Hedging language density: count "might", "could", "possibly", "perhaps", "it seems" per 1000 words
- Filler phrase density: "in order to", "at this point in time", "it is important to note"
- Passive voice ratio: >30% = 🟡 (affects perceived quality → dwell time → NavBoost)
- Sentence length variation: StdDev < 3 words = uniform = AI-pattern signal

### 3.5 Content Cannibalization Detection (MANDATORY) [RAY + MACIÁ — v3 promoted from bullet]

> **v3 enforcement:** This is a dedicated check, not a bullet point. Skip = audit incomplete.

**Method (executable in Claude Code):**
For each target query from D5:
1. `web_search("[query] site:DOMAIN")` → count our pages that appear
2. If >1 page competes for same query → cannibalization detected
3. For each cannibalization pair: which page SHOULD rank? (higher conversion value wins)
4. **Fix options:**
   - **Consolidate:** merge content into single strongest page, 301 redirect the other
   - **Differentiate:** adjust content so each targets a different intent variation
   - **Canonicalize:** if pages are near-duplicates, canonical to the preferred

**Output table (mandatory):**
| Target Query | Competing Pages | Preferred Page | Action |
|---|---|---|---|
| | | | consolidate / differentiate / canonicalize |

### 3.6 Query Cluster Optimization [KING — v3 new]

> **[KING] Google rewrites queries before retrieval.** Optimizing for literal query string misses
> the semantic cluster. For each target query: identify related reformulations
> (from PAA, Related Searches, autocomplete) → these form the query cluster.
> Optimize page for CLUSTER, not single query.

**[KING] Passage indexing opportunity:**
For comprehensive content pages (guides, pillar pages): assess whether page structure supports
passage retrieval. Each H2 section should be self-contained enough to rank independently.
One deep page with strong passage structure can outperform a cluster of 20 thin pages.

### 3.7 Internal Linking [BARNARD — entity linking + SLAWSKI — reasonable surfer]
- Keyword-rich anchors, not generic
- Orphan pages detection
- Click depth: ≤3 clicks to important pages
- Link equity distribution: % going to revenue pages vs rest
- **[BARNARD] Entity linking:** page A mentions entity X, page B is ABOUT entity X → link A→B with descriptive anchor
- Link equity sinks: pages receiving many links but passing none (dead ends)
- Breadcrumbs + BreadcrumbList schema
- **[SLAWSKI] Reasonable surfer model (v3):** Not all links pass equal equity.
  Contextual links (in body content) >> navigation links >> footer links.
  Evaluate: are key revenue pages linked from body content of high-traffic pages,
  or only from nav/footer? Body contextual links = highest value.

**[SLAWSKI] QDF (Query Deserves Freshness) per query (v3):**
For each target query from D5: does this query have freshness signal?
- "Best [X] 2026" → YES, fresh content ranks higher
- "What is [X]" → NO, depth matters more than recency
- If QDF = yes → content freshness is ranking factor. Prioritize updates for these pages.

### 3.8 Information Architecture
- Organization system: grouped by topic/audience/task/type — or chaotic?
- Labeling consistency: "Pricing" vs "Plans" vs "Packages" = inconsistent
- Navigation: primary nav ≤7 top-level items?
- Site search presence + quality

### 3.9 Content Model
- Per content type: defined attributes? (title, description, image, price, author, date)
- Formalized content model or each page unique structure?

---

## Block 4: E-E-A-T [RAY — relative assessment, not static checklist]

### 4.1 Experience
- First-person narratives with specific details?
- Original photos/screenshots (not stock)?
- Case studies with measurable results?

### 4.2 Expertise
- Author bios with credentials, publications
- Author schema Person + sameAs
- **[RAY] Verifiable credentials:** can credentials be confirmed from external sources?
- YMYL: medical/financial/legal credentials mandatory

### 4.3 Authoritativeness
- Citations to authoritative sources in content
- External reputation: brand mentions, Trustpilot/G2, Wikipedia, press
- Entity authority (Block 2.1)

### 4.4 Trustworthiness
- Legal entity, address, email, phone
- Privacy Policy, Terms, HTTPS
- dateModified realistic?
- Review/testimonial quality: real or generic?

### 4.5 YMYL Classification
| Level | E-E-A-T severity |
|-------|-----------------|
| High YMYL (medical, financial, legal) | All 4 = 🔴 Critical |
| Medium YMYL (fitness, diets, financial planning) | 🟠 High |
| Low YMYL (recipes, hobbies) | 🟡 Medium |
| No YMYL | 🟢 |

### 4.6 QRG Rating — RELATIVE Assessment (MANDATORY OUTPUT) [RAY]

> **[RAY] Critical:** E-E-A-T is relative, not absolute.
> "Has author bio" is insufficient. The question is:
> "Is E-E-A-T level sufficient RELATIVE TO the YMYL level of content AND relative to competitors?"

> **v3 enforcement:** The table below MUST appear in findings. Numeric scores without QRG verdicts = audit incomplete.

**Assessment method:**
1. Determine YMYL level (4.5)
2. Assess our E-E-A-T signals (4.1-4.4)
3. Assess top-3 competitors' E-E-A-T signals
4. **Relative gap:** where are we weaker than competitors who outrank us?

**Mandatory output table:**
| Dimension | Our Site | Competitor 1 | Competitor 2 | Gap |
|---|---|---|---|---|
| Experience | | | | |
| Expertise | | | | |
| Authoritativeness | | | | |
| Trustworthiness | | | | |
| **Page Quality (QRG)** | **[Lowest..Highest]** | | | |
| **Needs Met (QRG)** | **[FM..FtM]** | | | |

---

## Block 5: Content Quality & Core Update Vulnerability [RAY — expanded]

### 5.1 Helpful Content Assessment
- People-first check: for humans or for search engines?
- Satisfies intent fully? (Needs Met scale)
- Added value over SERP: what do we have that top-3 don't?
- Content freshness: actual data up to date?

**Content decay detection (5-point method):**
1. dateModified in schema → >12 months → flag
2. Past year references ("2022 data") → outdated
3. External links → 404 = stale signal
4. Statistics citing old dates → outdated
5. **Decay score per page** = count of stale signals. >3 = needs refresh

### 5.2 AI-Generated Content Risk
Patterns: volume spike (50+ articles/week), uniform length/structure,
"Moreover/Furthermore" overuse, lack of specific examples.
Value-added AI (edited, expert-reviewed) → ok. Raw AI without value → 🟠.

### 5.3 Core Update Vulnerability [RAY — expanded with missing patterns]

| Pattern | Signal | Severity |
|---------|--------|----------|
| Scaled content abuse | Mass AI/template content without value | 🔴 |
| Affiliate thin content | Reviews without real testing | 🟠 |
| Site reputation abuse | Third-party content on high-DR domain | 🟠 |
| Expired domain abuse | Unrelated content on old domain | 🔴 |
| **[RAY] Topical drift** | Site expanded to 10 unrelated topics, lost focus | 🟠 |
| **[RAY] Parasitic ad load** | >30% viewport is ads on content pages | 🟠 |
| **[RAY] Thin supporting pages** | 500 tag/archive pages with minimal content → quality dilution | 🟡 |
| **[RAY] Content uniformity** | All pages same length/structure (AI signal) | 🟡 |
| Content decay | >30% stale content | 🟡 |

**[RAY] Content uniformity detection (NEW):**
- From D1 sampling: standard deviation of word count across pages
- Structure similarity: do all pages follow identical H2 pattern?
- If StdDev(word_count) < 10% of mean → 🟡 uniformity signal

### 5.4 NavBoost & User Signals [KING — made actionable]

> **[KING] NavBoost is actionable through intent match, not through bounce rate metrics.**

**Actionable NavBoost optimization:**
For each target query cluster from D5:
1. Does landing page FULLY satisfy the query intent? (lastLongestClick potential)
2. Would user need to return to SERP for additional info? (pogo-stick risk)
3. Is the page the BEST result for this query, or just a relevant one?
4. **Intent match audit per query-page pair** → specific fix if mismatch

### 5.5 Core Update Recovery Roadmap [RAY — NEW]

> Only include if site shows vulnerability patterns from 5.3.

**If site already lost traffic to core update:**
1. **Triage:** identify which pages lost most traffic (from SERP position changes if detectable)
2. **Quick recovery patterns:** thin content removal/consolidation (30-60 days to recovery)
3. **Slow recovery patterns:** trust rebuilding, E-E-A-T improvement (3-6 months)
4. **Priority order:** fix highest-traffic pages first, remove lowest-quality pages second
5. **Timeline expectation:** Google re-evaluates site-level quality at each core update (~quarterly)

---

## Block 6: AI Search Optimization

### 6.1 Technical AI-readiness
- Bot access table (Block 1.1)
- llms.txt / ai.txt presence
- `speakable` schema on key content

### 6.2 Citation Architecture
- Chunk-readiness: paragraphs self-contained?
- Answer-first: each section begins with the answer?
- Citation-worthiness: unique data/facts?
- Visual assets: infographics/charts extractable in AI Overviews?

### 6.3 AI Visibility Check
- From D8 data: cited in AI Overviews? Perplexity?
- For each query where NOT cited: who IS cited? What do they have that we lack?
- Monitoring recommendation: Otterly.ai / Profound for ongoing tracking

---

## Block 7: International SEO [SOLÍS — deepened]

If monolingual → "N/A: single-language site"

### 7.1 Hreflang
- Implementation method: `<link>` / HTTP header / sitemap
- Codes correct (en-US not en_US)
- Bidirectional, x-default, self-referencing
- **[SOLÍS] Automated symmetry check (NEW for Claude Code):**
  Fetch page A, parse hreflang → for each target page B, fetch B, verify B has reciprocal hreflang to A.
  Asymmetric pairs = 🟠

### 7.2 Geo-targeting
- URL structure: /en/ (subdirectory) vs en. (subdomain) vs .de (ccTLD)
- **No geo-redirect by IP!** Geo-suggest (banner) only. Redirect = Googlebot always sees one version = 🔴
- Currency/pricing: Product schema `priceCurrency` matches hreflang region?

### 7.3 Content & Authority Parity
- Content volume equal across languages?
- **[SOLÍS] Translation quality sampling (NEW):**
  5 random pages per language → assess: machine translation artifacts?
  Google's helpful content system evaluates quality per language section independently.
  Bad /de/ → entire /de/ section demoted, not affecting /en/.
- Local link equity: links from local domains per language?
- Crawl budget multiplication: N languages = budget / N

### 7.4 Visual Content Localization
- Images with text in wrong language?
- Number/date/currency format per locale?

---

## Block 8: Page Experience

### 8.1 Core Web Vitals — by page type

| Page Type | URL | LCP | INP | CLS | Pass? | LCP Root Cause |
|-----------|-----|-----|-----|-----|-------|---------------|
| Homepage | | | | | | |
| Category | | | | | | |
| Detail | | | | | | |

### 8.2 Performance Budget

| Resource | Mobile Budget | Desktop Budget | Actual |
|----------|--------------|----------------|--------|
| Total JS (gzip) | <300KB | <500KB | |
| JS execution time | <3500ms | <3500ms | |
| Total Images | <500KB | <1MB | |
| Total CSS | <50KB | <100KB | |
| Total page weight | <1.5MB | <3MB | |
| TTFB | <800ms | <600ms | |

**[KING] JS execution time included** — more meaningful than bundle size.

**🔴 AUTO-ESCALATION RULE (v3 — from botanic.com.pl where LCP was 43s):**
**If LCP > 10s on ANY page type → MANDATORY root cause decomposition:**

| Resource Category | Size/Time | % of Total Load | Fix Priority |
|---|---|---|---|
| Hero/LCP image | | | |
| Other images | | | |
| JS bundles (1st party) | | | |
| JS bundles (3rd party) | | | |
| CSS | | | |
| Fonts | | | |
| Render-blocking chain | | | |

Without this decomposition, "fix performance" is not actionable.
LCP > 10s is not a "fails budget" finding — it is a **fundamentally broken page**.

**[GRIGORIK] Resource loading waterfall:**
Identify critical rendering path → which resources block rendering?
In what order should resources load for optimal LCP?
Preconnect/preload/fetchpriority are guesswork without waterfall analysis.

### 8.3 Mobile-Friendliness
- Viewport without `user-scalable=no`
- Responsive, no horizontal scroll
- Touch targets ≥44×44px, font ≥16px

### 8.4 HTTPS & Interstitials
- HTTPS enforced, no mixed content, HSTS
- No intrusive popups/interstitials
- **[RAY] Ad density check:** >30% viewport ads on content pages → 🟠

---

## Block 9: Competitive Intelligence

### 9.1 SERP Landscape (from D5)
Per 5 target queries: intent, SERP features, top-3 analysis, zero-click %,
where we can't compete (Reddit/Wikipedia) vs where we can win.

### 9.2 Content Gap
- Topics competitors cover, we don't
- SERP features competitors occupy, we don't
- Opportunities ALL competitors miss

### 9.3 Comparative Table (from D9)

| Metric | Our Site | Competitor 1 | Competitor 2 |
|--------|----------|-------------|-------------|
| LCP (field) | | | |
| INP (field) | | | |
| Indexed pages | | | |
| Schema graph connected? | | | |
| Knowledge Graph entity? | | | |
| Wikidata entry? | | | |
| Entity confidence [BARNARD] | | | |
| Topical coverage % | | | |
| E-E-A-T level [RAY] | | | |
| AI Overview citation? | | | |
| Content freshness | | | |
| Topical drift? [RAY] | | | |

### 9.4 Monitoring Setup
- Rankings: Ahrefs / Semrush / SERPstat weekly
- Content: Visualping / ChangeTower → competitor changes
- AI citations: Otterly.ai weekly
- SERP features: per keyword tracking

---

## Block 10: Video SEO
If no video → N/A.
Video sitemap, VideoObject schema, key moments, transcription, hosting strategy.

---

## Block 11: Local SEO (NEW — was missing in v1)

If not local business → N/A.

- Google Business Profile: claimed, complete, verified?
- NAP consistency: name, address, phone identical across web
- LocalBusiness schema with geo coordinates
- Local reviews: Google, Yelp, industry-specific
- Local link building: local directories, chamber of commerce, local news
- Service area pages (if multi-location): unique content per location, not template-filled

---

## Site Type Modules

### Module A: E-commerce
- Product schema (price, availability, AggregateRating, GTIN, Offer)
- Faceted navigation → canonical / noindex / robots
- Out-of-stock: 200 + "out of stock" (preserves equity)
- Pagination strategy
- Template quality scoring per product/category template

### Module B: SaaS
- Marketing pages (SSR) vs app pages (noindex)
- Docs SEO, integration pages, changelog, pricing structured data

### Module C: Blog / Content
- Article schema with author + dates
- Author pages (E-E-A-T), taxonomy (no thin pages)
- Pillar/cluster architecture

### Module D: Marketing / Landing
- LCP <2s, no cloaking from A/B tests, regulated industry disclaimers

---

## Verification Matrix (40 checks — expanded from 33, v3)

| # | Check | Source | Value |
|---|-------|--------|-------|
| E1 | Title | D1 | text, length |
| E2 | Meta description | D1 | text/missing, length |
| E3 | H1 | D1 | count, text |
| E4 | Heading hierarchy | D1 | H1:N, H2:N, skips? |
| E5 | Heading semantic quality | D1 | full topic map? |
| E6 | Structured data types | D1 | types, errors |
| E7 | Schema graph connectivity | D1 | @id linked? |
| E8 | Hreflang | D1 | languages / N/A |
| E9 | Canonical | D1 | self-ref? conflicts? |
| E10 | robots.txt | D2 | rules per bot |
| E11 | Sitemap | D2 | URLs, lastmod |
| E12 | Index coverage | D5 | indexed vs sitemap |
| E13 | Meta robots | D1 | per type |
| E14 | Viewport | D1 | user-scalable? |
| E15 | HTML lang | D1 | value |
| E16 | HTTPS + redirect | D3 | chain, hops |
| E17 | CWV — homepage | D4 | LCP, INP, CLS |
| E18 | CWV — category | D4 | LCP, INP, CLS |
| E19 | CWV — detail | D4 | LCP, INP, CLS |
| E20 | LCP element + root cause | D4 | element + bottleneck |
| E21 | Alt text coverage | D1 | missing count |
| E22 | JS rendering | D1 | content in raw HTML? |
| E23 | Brand entity | D6 | KP? Wikidata? Confidence? |
| E24 | Author entity | D6 | recognized? |
| E25 | Entity salience | D7 | top entities (PROXY) |
| E26 | Topical coverage % | D7+D5 | covered/expected |
| E27 | llms.txt / ai.txt | D2 | presence |
| E28 | Bot access table | D2 | per-bot rules |
| E29 | AI citation | D8 | cited? evidence? |
| E30 | Zero-click % | D5 | % of queries |
| E31 | JS execution time | D4 | ms (rendering budget) |
| E32 | Ad density | D1 | viewport % estimate |
| E33 | Topical drift | D1+D5 | core topic % of indexed |
| **E34** | **Schema @id cross-page match** | **D1** | **Org @id on homepage = publisher @id in blog? [v3]** |
| **E35** | **Content decay score** | **D1+D5** | **5-point method applied, pages with score >3 [v3]** |
| **E36** | **Cannibalization detected** | **D5** | **site:DOMAIN per query, competing pages listed [v3]** |
| **E37** | **Product schema in raw HTML** | **D1** | **Server-side or client-JS? [v3 e-commerce auto-Critical]** |
| **E38** | **Big 5 content types table** | **D1+D5** | **5 rows filled with demand validation [v3]** |
| **E39** | **QRG Page Quality rating** | **Analysis** | **[Lowest..Highest] with justification [v3]** |
| **E40** | **QRG Needs Met rating** | **Analysis** | **[FM..FtM] with justification [v3]** |

---

## ⛔ PHASE 2 COMPLETION GATE (v3 — MANDATORY before proceeding to Phase 3)

> **v3 enforcement:** This gate runs at the END of Phase 2, not at report compilation.
> In v2, self-check was at end of Phase 4 — LLM never reached it. Moving it here forces
> the check BEFORE strategy generation, when gaps can still be filled.

**Run this checklist. If any critical item is ☐ → fill the gap before proceeding.**

| # | Check | ✅/☐ | If ☐ → Action |
|---|-------|------|----------------|
| G1 | E1-E7 filled (on-page basics) | | Re-run Block 3 |
| G2 | E17-E20 filled (CWV 3 page types) | | Re-run D4 fallbacks |
| G3 | E34: Schema @id cross-page match checked | | Parse JSON-LD from D1 pages, compare @ids |
| G4 | E35: Content decay 5-point method applied | | Scan D1 pages for stale signals |
| G5 | E36: Cannibalization check per target query | | Run `site:DOMAIN [query]` per D5 query |
| G6 | E37: Product schema raw-vs-JS verified (if e-commerce) | | Check D1 raw HTML for Product JSON-LD |
| G7 | E38: Big 5 table filled with 5 rows | | Run Block 0.6 |
| G8 | E39-E40: QRG ratings assigned with justification | | Run Block 4.6 relative assessment |
| G9 | Entity confidence level assigned (Block 2.1) | | Score Low/Medium/High |
| G10 | Zero-click integrated into ROI (Block 0.4) | | Recalculate with discount factor |
| G11 | LCP >10s pages have waterfall decomposition (Block 8.2) | | Decompose per resource category |
| G12 | If findings reference "Medium" for client-side schema on e-commerce → escalate to Critical | | Re-classify |

**If G1-G12 all ✅ → proceed to Phase 3. Otherwise, loop.**

---

========================================================================
# PHASE 3: STRATEGY & PRIORITIZATION
========================================================================

> **Goal:** Read `./audit-findings/`, produce prioritized strategy.
> **Output:** `./audit-strategy/`

## 3.1 Findings by Severity
Group all findings: 🔴 → 🟠 → 🟡 → 🟢 → ℹ️
Each includes Revenue at Risk + ROI estimate.

## 3.2 Quick Wins — TOP 10
Highest impact + lowest effort. Each with specific implementation steps.

## 3.3 Sprint Roadmap
- **Sprint 1 (Week 1-2):** Critical + Quick Wins. Definition of done per item.
- **Sprint 2 (Week 3-4):** High priority. Definition of done.
- **Sprint 3 (Month 2):** Medium + semantic layer + content strategy.
- **Ongoing (Month 3+):** Low priority, AI monitoring, topical authority, content governance.

## 3.4 Core Update Vulnerability Report [RAY]
Detected patterns, overall risk (Low/Medium/High/Critical),
pre-emptive actions, recovery roadmap if already affected.

## 3.5 Entity Strategy Roadmap (MANDATORY TEMPLATE) [BARNARD — v3 enforced]

> **v3 enforcement:** This template MUST be filled. "Start Wikidata program" as one-line fix = insufficient.

**Current entity confidence:** [Low / Medium / High] (from Block 2.1 assessment)

| Phase | Timeline | Actions | Success Metric |
|---|---|---|---|
| **Immediate** (Week 1) | Now | 1. Designate Entity Home page (usually /about). 2. Add Organization JSON-LD with @id + all sameAs. 3. Verify sameAs links are live and consistent. | Organization schema validates, sameAs resolve |
| **Foundation** (Month 1) | +30 days | 1. Create/enrich Wikidata entry (instance of, website, founding date, founder, industry, HQ, social). 2. Claim/update profiles on 5+ platforms: [list specific platforms for this site]. 3. Ensure NAP + description consistency across all. | Wikidata entry live, 5+ corroboration sources consistent |
| **Corroboration** (Month 2-3) | +60-90 days | 1. Earn mentions on industry directories / local press. 2. Author entities: bio pages with verifiable credentials + sameAs. 3. Request Knowledge Panel via Search Console (if eligible). | External mentions with consistent entity data |
| **Monitoring** (Month 3-6) | +90-180 days | 1. Monitor Brand SERP weekly. 2. Knowledge Panel appeared? If not, diagnose: missing corroboration? Ambiguity? 3. Expand to product entities if relevant. | Knowledge Panel live, Brand SERP controlled |

**Brand SERP slot management plan:**
| SERP Slot | Current Content | Target Content | Action |
|---|---|---|---|
| #1 | | Official site (optimized title/desc) | |
| #2-3 | | Owned properties (social profiles) | |
| #4-5 | | Third-party positive (directories, reviews) | |
| #6-10 | | Monitored — flag if negative | |

## 3.6 Content Governance [RAY]
- Content lifecycle: create → publish → maintain → archive → delete
- Assign content owner per section
- Review cycle: quarterly for key pages, annually for all
- Archive/redirect: zero-traffic + stale → 301 or delete
- **[RAY] Content uniformity prevention:** vary structure, length, depth across pages

## 3.7 Channel Mix Recommendation [FISHKIN]
- SEO vs Paid: projected CAC comparison
- Recommended budget allocation
- If SEO = "Not fit" → explicit recommendation to redirect budget

---

========================================================================
# PHASE 4: REPORT COMPILATION
========================================================================

> **Goal:** Read all previous phase outputs, compile final deliverable.
> **Output:** `./audit-report/seo-audit-report.md` (or .html)

## Output Sections

### 1. Data Collection Log
Table: D1-D12, status, method, confidence, gaps.

### 2. Business Context Summary
5-7 sentences: demand, intent alignment, zero-click assessment,
SEO fit level, top-3 ROI opportunities with zero-click adjusted estimates.

### 3. Verification Matrix (40 rows)

### 4. Executive Summary
5-7 sentences: overall state, #1 threat, #1 opportunity,
core update vulnerability, single highest-ROI action.

### 5. Ratings

| Area | Score /10 | Verdict |
|------|-----------|---------|
| 📊 Business-SEO Fit | /10 | |
| 🕷 Crawlability & Indexation | /10 | |
| 🔬 Semantic SEO & Entities | /10 | |
| 📝 On-Page SEO | /10 | |
| 🏆 E-E-A-T | Page Quality: [scale] | |
| 📖 Content Quality | Needs Met: [scale] | |
| 🤖 AI Search Readiness | /10 | |
| 🌍 International SEO | /10 or N/A | |
| ⚡ Page Experience | /10 | |
| 🎬 Video SEO | /10 or N/A | |
| 📍 Local SEO | /10 or N/A | |
| **OVERALL** | **/10** | |

### 6. Findings by Severity (with Revenue at Risk)
### 7. Core Update Vulnerability Report
### 8. Entity Strategy Roadmap
### 9. Quick Wins — TOP 10
### 10. Sprint Roadmap
### 11. Competitive Intelligence Report
### 12. Content Governance Plan
### 13. Channel Mix Recommendation

### 14. Benchmarks

| Metric | 🔴 Bad | 🟡 OK | 🟢 Excellent |
|--------|--------|-------|-------------|
| LCP (field) | >4s | 2.5-4s | <2.5s |
| INP (field) | >500ms | 200-500ms | <200ms |
| CLS (field) | >0.25 | 0.1-0.25 | <0.1 |
| JS execution time | >5000ms | 3500-5000ms | <3500ms |
| Index ratio | <60% | 60-85% | >85% |
| Index bloat | >30% | 10-30% | <10% |
| Crawl depth | >5 | 4-5 | ≤3 |
| Schema graph | No @id | Partial | Full |
| Entity confidence | Low | Medium | High |
| Topical coverage | <30% | 30-70% | >70% |
| Topical drift | <50% core | 50-70% | >70% core |
| E-E-A-T (QRG) | Lowest-Low | Medium | High-Highest |
| Needs Met | FtM-SM | MM | HM-FM |
| AI citation | Never | Rarely | Consistently |
| Zero-click % | >60% | 30-60% | <30% |
| Core update patterns | 2+ | 1 | 0 |
| Content decay | >30% | 10-30% | <10% |
| Content uniformity | StdDev<10% | 10-25% | >25% |
| Ad viewport % | >30% | 15-30% | <15% |

### 15. Recommended Tools

| Tool | Purpose |
|------|---------|
| Google Search Console | Index coverage, CWV, crawl stats, queries |
| Screaming Frog | Full crawl, link graph, templates, log analysis |
| Ahrefs / Semrush | Backlinks, keyword gaps, competitors |
| PageSpeed Insights | CWV lab + field |
| Schema Markup Validator | Full schema validation |
| Kalicube Pro | Entity management, Knowledge Panel |
| Otterly.ai / Profound | Ongoing AI visibility monitoring |
| Lighthouse CI | Performance budgets in CI/CD |
| Bing Webmaster + IndexNow | Bing + AI search ecosystem |

### 16. Completeness Self-Check

> **v3 note:** Critical checks (G1-G12) now run at Phase 2 Completion Gate.
> This final self-check covers the FULL audit including strategy and report phases.

| Check | ✅/☐ |
|-------|------|
| **Phase 2 Gate G1-G12 all passed** | ☐ |
| D1: HTML fetched for 3 page types | ☐ |
| D2: robots.txt + sitemap fetched | ☐ |
| D4: CWV for 3 URL types | ☐ |
| D5: SERP for 5+ target queries | ☐ |
| D6: Entity/Wikidata check done | ☐ |
| Block 0 completed BEFORE technical audit | ☐ |
| Zero-click % integrated into ROI estimates [FISHKIN] | ☐ |
| Two CTR scenarios: with/without AI Overview [FISHKIN] | ☐ |
| SEO fit level determined | ☐ |
| Channel mix context assessed [FISHKIN] | ☐ |
| Vanity metrics filter applied to ROI [FISHKIN v3] | ☐ |
| Big 5 content types table filled (5 rows) [v3] | ☐ |
| Buyer journey gaps identified [SHERIDAN v3] | ☐ |
| Entity confidence scored [BARNARD] | ☐ |
| Entity strategy roadmap template filled (not one-liner) [BARNARD v3] | ☐ |
| Brand SERP slot plan filled [BARNARD v3] | ☐ |
| Schema @id cross-page match verified [v3] | ☐ |
| Schema priority framework applied [BARNARD] | ☐ |
| E-E-A-T assessed RELATIVE to competitors with table [RAY v3] | ☐ |
| QRG Page Quality + Needs Met ratings assigned [v3] | ☐ |
| Core update patterns checked (all 9 incl. new) [RAY] | ☐ |
| Content uniformity measured [RAY] | ☐ |
| Content decay 5-point method applied [v3] | ☐ |
| Cannibalization check per target query [MACIÁ v3] | ☐ |
| Recovery roadmap if vulnerability detected [RAY] | ☐ |
| JS execution time checked (not just bundle size) [KING] | ☐ |
| LCP >10s pages have waterfall decomposition [KING v3] | ☐ |
| Query cluster optimization noted [KING v3] | ☐ |
| Entity salience labeled as proxy [KING] | ☐ |
| Writing quality signals checked [HANDLEY v3] | ☐ |
| Hreflang symmetry automated check [SOLÍS] | ☐ |
| Backlink profile assessed (even indirect) | ☐ |
| Local SEO assessed or N/A | ☐ |
| All findings have Revenue at Risk | ☐ |
| Correct site type module activated | ☐ |
| All 40 Verification Matrix rows filled | ☐ |
| No speculation for obtainable data | ☐ |
| Every N/A has documented fallback chain | ☐ |

**If any row is ☐ — audit is incomplete.**

---

## EXPERT ATTRIBUTION LOG

| Expert | Key Contribution | Blocks Affected |
|--------|-----------------|-----------------|
| Mike King | Rendering budget, NavBoost as intent-match, salience honesty, protocol→crawl chain, **v3: query clusters, passage indexing, waterfall decomposition, reasonable surfer, LCP >10s rule** | 1.4, 1.7, 2.4, 3.6, 5.4, 8.2 |
| Jason Barnard | Entity confidence score, **v3: entity strategy mandatory template, Brand SERP slot plan**, schema priority, KP timeline, author stacking, **v3: @id cross-page enforcement** | 2.1, 2.2, 3.7, Phase 3.5, E34 |
| Lily Ray | Relative E-E-A-T, topical drift, ad load, thin pages, uniformity, recovery roadmap, **v3: QRG mandatory table, cannibalization subsection, content decay in VM, writing quality signals** | 3.5, 4.6, 5.3, 5.5, 8.4, E35-E40 |
| Aleyda Solís | Hreflang automation, translation sampling, per-language isolation, **v3: Phase 2 completion gate concept validated** | 7.1, 7.3, D1 WAF, Phase 2 Gate |
| Rand Fishkin | Zero-click discount, channel mix, CTR 2026, programmatic quality gate, "Not fit" stop, **v3: vanity metrics filter, buyer journey mapping, Big 5 mandatory table** | 0.2, 0.4, 0.5, 0.6, 0.7, D12 |
| **Library (v3)** | Sheridan (buyer journey), Handley (writing quality), Grigorik (waterfall), Wagner (image pipeline), Slawski (reasonable surfer, QDF), Maciá (cannibalization), Halvorson (content inventory), Krum (entity-first) | 0.6, 3.4, 3.5, 3.6, 8.2 |
# SEO Audit System v1 — Amendments

> **Binding:** This prompt is a **minor bump of the v3 spec above** and
> inherits **everything** from it verbatim (Phase 0 / 1 / 2 / 3 / 4, the
> Entity Strategy Roadmap, the QRG rating requirement, the Big 5 table, the
> Schema @id connectivity gate, the Verification Matrix, E-E-A-T, filtered-
> listing canonicalization, peer-comparison chart, §R template coverage, §T
> finding-quality fields, etc.) — all in the v3 body above. The deltas below
> apply on top of it.
>
> **v3.5 exists for one reason: close the 9-pp SEO delivery-fidelity drift the
> v4 meta-audit measured on botanic.com.pl.** v3/v3.4 *named* the Big-5 table,
> cannibalization analysis, QRG ratings, writing quality, topical coverage, and
> the JSON-LD @id graph — but did so in prose only. v3.5 converts those prose
> requirements into **hard JSON gates** with schemas under `schemas/`, enforced
> by `tools/gate_check.py`, and wires open-internet fetchers (schema.org
> validator, Wayback CDX, Common Crawl) through
> `tools/open_sources_fetchers.py`. v3.5 adds no owner-private data paths.
>
> **2026-04-24 legality cleanup:** the Google Rich Results Test HTML-scrape
> path (v3.5 §G7 originally) has been removed. Google ToS explicitly
> forbids programmatic access to their user-facing testing tools, so the
> validator.schema.org endpoint (which is sanctioned for programmatic
> use) is now the sole JSON-LD validation source for G7. The underlying
> validator is the same; only the Google-branded eligibility badge is lost.
>
> **Open-sources constraint (2026-04-23):** GSC, SerpAPI, and every paid SERP
> source stay off-limits. Where v3 referenced such a source, v3.5 either (a)
> wires the open equivalent via `open_sources_fetchers.py` or (b) stamps the
> item `BLK-OWNER` in `coverage_self.json` with an explicit reason — **never
> silently drops it**. See §AA of `elite-additions-v1.md` for the whitelist.
>
> **Global gates:** This prompt MUST also satisfy
> `./global-review-criteria-v1.md` (mode + sources declaration, coverage-self
> row, strict-panel cite rule) and `./elite-additions-v1.md` (§X gate blockers,
> §Y coverage-self, §Z evidence-map, §AA open-sources policy). A report that
> skips any §X SEO gate does not ship.
>
> **Stable outputs from v3 retained (unchanged names):** `expert_review.json`,
> `book_coverage.json`, `gap_register.json`, `iteration_log.json`,
> `strategic_roadmap.json`, `findings.json`, and everything in `./audit-data/`
> that v3 specifies. v3.5 adds the §X artifacts listed in Gate G1–G9 below.

---

## v3.5 Delta Index

| Delta | Section | Purpose |
|:--|:--|:--|
| D-3.5-1 | §3.5-Mode | Mode + open-sources declaration block at head of report |
| D-3.5-2 | §3.5-G1..G6 | Hard JSON gates for Big-5 / cannibalization / QRG / writing / topical / schema @id |
| D-3.5-3 | §3.5-G7 | Rich Results Test via public HTML endpoint + schema.org validator (G7) |
| D-3.5-4 | §3.5-G8 | Wayback Machine CDX integration (G8, advisory) |
| D-3.5-5 | §3.5-G9 | Common Crawl index snapshot (G9, advisory) |
| D-3.5-6 | §3.5-G10 | IndexNow declaration probe (G10, advisory) |
| D-3.5-7 | §3.5-P | Policy-aware preamble (HCU / core-update snapshot) |
| D-3.5-8 | §3.5-S | Soft-404 detector via passive probe + Wayback cross-check |
| D-3.5-9 | §3.5-E | Evidence-map table replaces book-coverage footer |
| D-3.5-10 | §3.5-A | Artifact contract + schemas + gate_check.py binding |
| D-3.5-11 | §3.5-C | Smoke-test command (reproducible one-liner) |
| D-3.5-12 | §3.5-U | v3 binding (nothing removed) |
| D-3.5-13 | §3.5-W | v1 SEO ceiling statement |

---

## §3.5-Mode — Mode + Open-Sources Declaration Block

Every `audit-report.md` produced by this prompt MUST open with the block below.
It is the single source of truth for every downstream integrity check — the
strict panel, `coverage_self.json` weighting, book-coverage rows, and the
"No coverage claim above X%" rules in §7 of `global-review-criteria-v1.md`
all key off it. **Silently omitting this block is a §9 shortcut and fails the
global gate.**

```
mode:              outside_observer | outside_observer+§N | owner | owner+§N
egress:            clean | mitm-detected
sources_posture:   open_internet_only
ceilings:          outside=~65% / §N=~72% / owner=~86% / abs-open-sources=~72%
declared_coverage: this_run=<R>%  (see audit-data/coverage_self.json)
gsc_available:     false | true   (if false → see coverage_self.json BLK-OWNER rows)
```

The matching structured file `audit-data/mode_declaration.json` MUST validate
against `schemas/mode_declaration.schema.json` and be emitted by Phase 0.

---

## §3.5-G1..G6 — Hard JSON Gates (the biggest single lever)

v3 required these six artifacts *in prose*. v3.5 requires them as typed JSON
files, each validated by its own JSON-Schema in `schemas/`. **`gate_check.py`
refuses to emit the report if any file is missing, empty, or fails schema
validation.** Present-but-blocked is allowed (top-level `status:"BLK-*"` with
empty-but-present collections); a silent absence is not.

| Gate | Path | Schema | Blocking? | What it answers |
|:--|:--|:--|:--:|:--|
| **G1** | `audit-data/seo/big5_table.json` | `big5_table.schema.json` | ✅ | Title / H1 / meta / canonical / primary-intent per URL |
| **G2** | `audit-data/seo/cannibalization.json` | `cannibalization.schema.json` | ✅ | Query-slot multi-URL candidates (method: `title_embedding_cosine` by default, `gsc_query_overlap` only if GSC) |
| **G3** | `audit-data/seo/qrg_ratings.json` | `qrg_ratings.schema.json` | ✅ | Per-URL QRG Page-Quality + Needs-Met with `qrg_version` pinned |
| **G4** | `audit-data/seo/writing_quality.json` | `writing_quality.schema.json` | ✅ | Flesch-Kincaid / LIX / SMOG / passive-voice ratio / repeated-phrase signal |
| **G5** | `audit-data/seo/topical_coverage.json` | `topical_coverage.schema.json` | ✅ | OSS sentence-transformers clustering + per-URL intent label |
| **G6** | `audit-data/seo/schema_id_graph.json` | `schema_id_graph.schema.json` | ✅ | JSON-LD `@type / @id / @graph` cross-page coherence |

### G1 — Big-5 (retained from v3, now typed)

Every audited URL (matching §R template coverage) MUST produce exactly one
row in `big5_table.json`. Verdicts are from the controlled enums in the
schema. Absence of canonical → `canonical_verdict: "missing"` with a finding
`SEO-CANONICAL-MISSING` in `findings.json`; do not omit the row.

### G2 — Cannibalization

Default method under outside_observer: `title_embedding_cosine` (OSS
`sentence-transformers/all-MiniLM-L6-v2`), threshold 0.85. Output every cluster
with ≥ 2 URLs, regardless of severity — severity is a derived field, not a
filter. If GSC is available (`mode` includes `owner`), method becomes
`gsc_query_overlap` and cluster derivation joins on query strings. Under
outside_observer when no text has been collected yet, emit
`status:"BLK-OWNER"` with empty `candidates: []` and `reason:
"gsc_unavailable; method=title_embedding_cosine deferred to Phase 2"` — **not
an absent file**.

### G3 — QRG Page-Quality + Needs-Met

Use the **2024-03-05 Google QRG revision** as the default `qrg_version`. Every
URL in §R gets one row; PQ ∈ {Lowest, Low, Medium, High, Highest}; NM ∈
{FailsToMeet, SlightlyMeets, ModeratelyMeets, HighlyMeets, FullyMeets};
`ymyl_flag` true for health / finance / civic / safety content. `pq_reasons`
and `nm_reasons` must each contain ≥ 1 concrete observable (the schema
enforces `minItems: 1`).

### G4 — Writing Quality

Preferred computation: Python `textstat` (OSS) for readability, `spacy` /
`nltk` for passive voice, local regex for repeated-phrase signal. Lang field
is BCP-47 (e.g. `pl-PL`, `en-US`). When a page is under 50 words (thin
content), populate `readability` with nulls and add finding
`SEO-CONTENT-THIN` rather than silently skipping.

### G5 — Topical Coverage

Runs on a corpus derived from `sitemap.xml` (capped to first 200 URLs for
budget). Model name MUST be recorded in the artifact `model` field
(`sentence-transformers/all-MiniLM-L6-v2` is the default). Clustering: k-means
if |corpus| ≥ 30, HDBSCAN otherwise. `topical_authority_score` is a 0-1
continuous value derived from (cluster centrality × internal-link recall).

### G6 — Schema `@id` Graph

Harvest every JSON-LD block from the runtime DOM snapshot (already produced
by `runtime_browser_probe_v1.js` — see the `page.evaluate` JSON-LD extractor
around `extractJsonLd()`). Compute `id_consistency` rows for every `@id` that
appears on more than one URL or that is referenced but never defined.
Verdicts from the schema's closed enum.

---

## §3.5-G7 — schema.org validator (sanctioned programmatic endpoint)

v3 required "RRT validation per JSON-LD `@type`" but gave no wiring.
v3.5 originally wired two endpoints (Google Rich Results Test public HTML
+ schema.org validator JSON); **the Rich Results Test scraping path was
removed 2026-04-24 on legality grounds** — Google Terms of Service
§automated-access forbids programmatic access to their user-facing
testing tools. We retain only the sanctioned validator:

1. **schema.org validator — public JSON endpoint.**
   `https://validator.schema.org/validate` via
   `tools/open_sources_fetchers.py::fetch_schema_validator`, passing the
   extracted JSON-LD string. Record errors + warnings by `@type`.

Both `validator.schema.org` and Google RRT run the same underlying
JSON-LD validator, so dropping the RRT path costs no validation fidelity —
only the "Google-branded eligibility badge per feature", which isn't
needed for the Big 5 structured-data block.

Responses populate one row per URL in
`audit-data/seo/rich_results_eligibility.json`, validated against
`rich_results_eligibility.schema.json`. If the endpoint fails (timeout,
network error), record `fetch_status` accordingly — **do not drop the row**.

**Gate binding:** G7 is `True` (blocking) in `gate_check.py`. Silent
`NOT_TESTED` (the v3.4 failure mode) is now impossible.

---

## §3.5-G8 — Wayback Machine CDX integration

Fetch `http://web.archive.org/cdx/search/cdx?url={domain}&output=json&from=20190101`
for the apex domain (and again for any high-traffic pages from §R). Record
snapshot timestamps, status-code distribution, and mime-type distribution per
URL in `audit-data/seo/wayback_history.json`. Uses
`fetch_wayback_cdx(domain, from_ts="20190101")`.

**Use cases** (all reduce to findings, not separate prose):

- First_seen vs now gap > 0 → establishes historical index presence for the
  orphan-inference pass.
- Status-code distribution contains 404/410 in the last 6 snapshots → strong
  soft-404 signal for §3.5-S.
- Mime-type drift (HTML → redirect, or vice versa) → canonical-strategy
  instability finding `SEO-CANONICAL-UNSTABLE`.

**Gate binding:** G8 is `False` (advisory) — absent Wayback data must still
produce a file with `status:"BLK-PASS"` and empty `rows: []`, not be omitted.

---

## §3.5-G9 — Common Crawl index snapshot

Call `fetch_cc_collinfo()` to find the most recent public CC index, then
`fetch_cc_index(index_id, url=f"{domain}/*")` for a sample of the site (cap
first 500 URLs). Emit `audit-data/seo/cc_crawl_snapshot.json` per
`cc_crawl_snapshot.schema.json`.

This is the open-internet-sources partial replacement for owner log files
named as D13 in the v4 rollup. It provides (a) externally-visible crawl
coverage (which URLs a well-known public crawler has reached), (b) a
status-code histogram to cross-check live HEAD probes, and (c) a
`crawl_depth_inferred` signal. It **does not** replace real server logs —
`coverage_self.json` keeps the log-file item as `BLK-OWNER` and records CC as
partial evidence.

**Gate binding:** G9 is `False` (advisory). Present-but-blocked format if the
index is unavailable.

---

## §3.5-G10 — IndexNow declaration probe

HEAD-level probe: does the target declare IndexNow?

- `robots.txt` → search for `IndexNow: {key}` directive
- Homepage `<head>` → search for `<link rel="indexnow" ...>` or
  `<meta name="indexnow" ...>` tag
- `/{key-like-hex-hash}.txt` → check for the well-known IndexNow key file

Record in `findings.json` as `SEO-INDEXNOW-DECLARED` (good) or the absence as
an informational `SEO-INDEXNOW-ABSENT`. No separate §X JSON file — this is a
2-minute probe that folds into the existing findings pipeline.

---

## §3.5-P — Policy-aware Preamble

At Phase 0 start-up, fetch
`https://developers.google.com/search/updates/ranking` (open HTML) and
extract the dates of the three most recent core / HCU / spam updates. These
feed the `context_block` at the head of `audit-report.md`:

```
Google ranking-signal context (fetched <generated_at>):
- Most recent core update:     <date> — <short name>
- Most recent HCU / HCR:       <date>
- Most recent spam update:     <date>
```

On QDF-eligible queries (news, product launches, seasonal) the report MUST
cite whether the most recent crawl (`cc_crawl_snapshot`) occurred before or
after the last core update — otherwise QDF-driven findings are unreliable
and should be marked `EVIDENCE-STALE`.

---

## §3.5-S — Soft-404 Detector (passive, open-sources only)

v3 asked for soft-404 detection. v3.5 specifies the executable method:

1. **Negative probe** — HEAD request for `/nonexistent-audit-{nonce}` (nonce
   is a random UUID4). Expectation: 404 or 410. If 200 → candidate soft-404
   on the origin.
2. **Low-signal probe** — HEAD request for 5 known category-listing URLs
   returning zero products (from the Phase-1 crawl). 200 with <200 bytes of
   unique content relative to other category pages → soft-404 candidate.
3. **Wayback cross-check** — for candidates, query `wayback_history.json` for
   the most recent status-code. Historical 200 → current 200 with empty body
   is a regression; historical 404 → current 200 is a common soft-404 tell.

Findings feed `SEO-SOFT-404` entries in `findings.json` with Wayback evidence
as `evidence_path`.

---

## §3.5-E — Evidence-Map Table (replaces book-coverage footer)

v3.4 and earlier ended every report with the footer "applied Zalewski 95%,
HPBN 92%, Art of SEO 92%". The v4 meta-audit showed those percentages are
cosmetic — they compress to 1-2 regex rules per book in practice. v3.5
replaces that footer with an **evidence-map table** (§Z of
`elite-additions-v1.md`) keyed on canonical sources ↔ universe items ↔
artifact paths ↔ gate status. The minimum row count is **6** distinct canon
sources; examples:

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|:--|:--|:--|:--|
| Enge, *Art of SEO*, ch. 6 (on-page) | S2.1 .. S2.8 | `seo/big5_table.json` | G1 FULL |
| Google *Quality Rater Guidelines* 2024-03-05 | S5.1 .. S5.4 | `seo/qrg_ratings.json` | G3 FULL |
| Patel / Marie Haynes (cannibalization writeups) | S7.2 .. S7.4 | `seo/cannibalization.json` | G2 FULL / BLK-OWNER |
| schema.org 30.0 spec | S9.1 .. S9.5 | `seo/schema_id_graph.json` + `seo/rich_results_eligibility.json` | G6 + G7 FULL |
| Google ranking-updates history (open HTML) | S11.* (QDF) | report `context_block` | §3.5-P FULL |
| Wayback CDX docs | S12.* (historical coverage) | `seo/wayback_history.json` | G8 FULL |
| Common Crawl docs | S13.* (external crawl baseline) | `seo/cc_crawl_snapshot.json` | G9 FULL |
| IndexNow spec | S14.1 (push-indexing) | `findings.json` (`SEO-INDEXNOW-*`) | §3.5-G10 FULL |

Every claim in the final audit that *asserts* book coverage MUST cite a row in
this table. A claim without a row is a §9.6 shortcut and drops the run's
strict-panel score.

---

## §3.5-A — Artifact Contract (v3.5 ground truth)

Under `audit-data/` for this prompt:

```
audit-data/
  mode_declaration.json          (§3.5-Mode; gate_check → blocking)
  coverage_self.json             (§Y; gate_check → blocking)
  seo/
    big5_table.json               G1 blocking
    cannibalization.json          G2 blocking
    qrg_ratings.json              G3 blocking
    writing_quality.json          G4 blocking
    topical_coverage.json         G5 blocking
    schema_id_graph.json          G6 blocking
    rich_results_eligibility.json G7 blocking
    wayback_history.json          G8 advisory (present-but-blocked OK)
    cc_crawl_snapshot.json        G9 advisory (present-but-blocked OK)
  open_sources_cache/
    osv/*.json                    (from OSV.dev)
    # rrt/*.json — REMOVED 2026-04-24 on legality (Google ToS)
    schema_org/*.json             (from validator.schema.org — sole RRT-equivalent)
    wayback/*.json                (from web.archive.org)
    cc/*.json                     (from index.commoncrawl.org)
```

Every gate file MUST carry `schema_version: "v1.0"`, ISO-8601
`generated_at`, and `status ∈ {FULL, PART, BLK-PASS, BLK-OWNER, BLK-MITM,
NONE}`. Status distribution is counted by `tools/coverage_self_emit.py` and
flows into `coverage_self.json`.

---

## §3.5-C — Smoke-test command

One-liner that v3.5 SEO runs end-to-end:

```bash
bash scripts/run_audit.sh \
  --site <domain> \
  --mode outside_observer \
  --sources open_internet_only \
  --prompt seo-audit-prompt-v1.md
```

Under the hood this script MUST:

1. Emit `audit-data/mode_declaration.json` first.
2. Run the unified probe (`runners/runtime_browser_probe_v1.js`) — supplies
   the runtime DOM snapshot needed by G1 / G3 / G6.
3. Call `tools/open_sources_fetchers.py` for G7 (schema.org validator
   only — the RRT scraping path was removed on 2026-04-24), G8 (Wayback
   CDX), G9 (Common Crawl).
4. Run the local OSS embedding model for G5 + G2.
5. Run `textstat` + `spacy` for G4.
6. Render `qrg_ratings.json` from the model based on the runtime DOM + G4 +
   G5 signals.
7. Emit `coverage_self.json` via `tools/coverage_self_emit.py`.
8. Run `tools/gate_check.py` — **exit 0 required** to proceed to report.
9. Render `audit-report.md` consuming every artifact above.

Failure at any step: the step name is the work ticket. Do not paper over it
with prose — `coverage_self.json` must honestly record the BLK-* status.

---

## §3.5-U — v3 binding (what v3.5 does NOT remove)

v3.5 removes **nothing** from v3 / v3.1 / v3.2 / v3.3 / v3.4. Specifically
retained unchanged:

- The 4-phase execution architecture (data → analysis → strategy → report).
- Phase 0 Scope-Fitness Pre-Check (target-type, owner-access, self-
  referential, bot-blocked short-circuit).
- BLOCKED-state schema for the global-gate JSONs (v3.1 fix).
- Entity Strategy Roadmap as a mandatory output template (v3 fix #1).
- Verification Matrix content-decay 5-point method (v3 fix #5).
- E-E-A-T audit (§Q) mandatory on `ecommerce_*` targets.
- §R minimum template coverage (home · category · filtered-category (≥2
  filters) · product · cart · search · checkout-to-payment · login · 404 ·
  blog/info).
- §S peer-comparison chart + heading-outline visualization.
- §T finding-quality fields (`effort_h`, `risk_rollback`, `owner_team`,
  `blocked_by`).
- Filtered-listing canonicalization check (`SEO-FACET-DUP`).
- Runtime probe cross-check on static-HTML findings (v3.3 rule).
- Lighthouse SEO category score in the signal table (v3.3 rule).

Anything that v3 / v3.4 marks "mandatory" stays mandatory. v3.5 **adds** the
§X gate discipline on top — it does not subtract.

---

## §3.5-W — v1 SEO ceiling statement

v1 SEO weighted coverage (from `coverage_self.json` on a reference site in
`outside_observer + open_internet_only`) ceiling: **~62%** (v4 as-run: ~53%,
baseline universe: 100 items). With `§N` active testing layered on top:
**~68%**. Owner-mode ceiling stays **~90%** (unchanged) but requires GSC +
logs — BLK-OWNER under the open-sources constraint.

The gap between 62% and the absolute 100% is:

- 18 pp: GSC / owner log items → BLK-OWNER (by design).
- 8 pp: paid-SERP items (SerpAPI, Semrush) → BLK-OWNER (by constraint).
- 7 pp: future work (OSS rank-tracking, alt sitemap intelligence, JSON-LD
  diff-over-time) → NONE with §V regression tickets.
- 5 pp: site-type-specific items (YMYL depth, news schema, local pack) —
  scored as PART when the target is not that type.

A run reporting >62% weighted under `outside_observer + open_internet_only`
without a corresponding mode upgrade is a §9.7 integrity failure and MUST be
rejected in the strict-panel rescore.

---

### End of v3.5 delta — v3.md remains authoritative for everything not
### redefined above.
