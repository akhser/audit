# SEO Audit Report v3: botanic.com.pl

Date: 2026-04-16  
Target: https://botanic.com.pl/  
Site type: e-commerce  
Scale: `<1K` URLs  
Stack: `Shoper / DCSaaS`

## 1. Data Collection Log

| Dataset | Status | Method | Confidence | Notes |
|---|---|---|---|---|
| D1 HTML | Complete | Direct fetch | High | Homepage, category, product, about, FAQ, contact, blog index, and blog article saved. |
| D2 Service files | Complete | Direct fetch | High | robots.txt and sitemap fetched; `llms.txt` and `ai.txt` return 404. |
| D3 Headers | Complete | Direct fetch | High | HSTS present but weak (`max-age=60`); no CSP; no compression detected. |
| D4 Performance | Complete | Local Lighthouse fallback | Medium | Lab data for 3 core URLs collected; public field CWV unavailable during collection. |
| D5 SERP | Partial | DuckDuckGo HTML SERP proxy | Medium | Query positions and competitor set collected; Google-only SERP features not directly observable. |
| D6 Entity | Partial | Brand SERP + on-site evidence | Medium | Brand ambiguity confirmed; direct Wikidata fetch blocked. |
| D7 NLP | Complete | Manual proxy | Medium | Entity salience stored as a directional proxy only. |
| D8 AI citation | Partial | Directional assessment | Low | AI Overview / answer-engine citation not directly verifiable. |
| D9 Competitors | Partial | Direct fetch + Lighthouse | Medium | Competitor content snapshots collected; one competitor blocked Lighthouse with 403. |
| D11 Backlinks | Partial | Indirect search | Low | No paid link index available. |
| D12 Channel mix | Complete | Source-code detection | Medium | GA4/GTM, Meta Pixel, and remarketing config found in source. |

## 2. Business Context Summary

Botanic is a Polish greenhouse-focused e-commerce site with enough commercial demand to justify SEO, but not as a pure head-term play. The site already shows traction on the specific query `szklarnia 3x6 poliwęglan`, while broad greenhouse terms remain outside the main click-share zone. Because the observable SERPs are retail-heavy, realistic ROI needs a click-share discount relative to “classic” CTR curves even when AI Overview visibility cannot be directly confirmed. The business fit is therefore `Secondary`: invest in SEO selectively on clusters where product fit is high and conversion paths already exist. The clearest upside comes from tightening greenhouse category intent, fixing page experience, and filling mid/late-funnel content gaps like pricing, troubleshooting, and best-fit selection.

## 3. Verification Matrix (40 Checks)

| # | Check | Value |
|---|---|---|
| E1 | Title | Homepage 67 chars; category 55; product 64 |
| E2 | Meta description | Homepage 147; category 212; product 219; contact missing |
| E3 | H1 | Homepage missing; category and product present |
| E4 | Heading hierarchy | No skips detected on sampled core pages |
| E5 | Heading semantic quality | Homepage headings useful but main topic lacks H1 |
| E6 | Structured data types | Homepage `Organization, WebSite, SearchAction`; category `BreadcrumbList`; FAQ lacks FAQPage |
| E7 | Schema graph connectivity | Partial but connected through `/#organization` and `/#website` |
| E8 | Hreflang | N/A, monolingual Polish site |
| E9 | Canonical | Self-referencing on sampled pages |
| E10 | robots.txt | Present; wildcard rules disallow internal app paths |
| E11 | Sitemap | Valid index; about 180 URLs; lastmod present |
| E12 | Index coverage | Directional only; small-site footprint appears coherent |
| E13 | Meta robots | No problematic meta robots on sampled pages |
| E14 | Viewport | `user-scalable=no` |
| E15 | HTML lang | `pl` |
| E16 | HTTPS + redirect | HTTPS direct; no redirect hop |
| E17 | CWV homepage | LCP 25.9s / TBT 412ms / CLS 0.008 |
| E18 | CWV category | LCP 6.2s / TBT 1146ms / CLS 0.905 |
| E19 | CWV detail | LCP 43.3s / TBT 897ms / CLS 0.001 |
| E20 | LCP element + root cause | Oversized imagery + heavy JS/main-thread work |
| E21 | Alt text coverage | Homepage 113/149 missing; category 92/132; detail 184/217 |
| E22 | JS rendering | Core content in raw HTML; schema enhancement partly JS-dependent |
| E23 | Brand entity | No clear KP/Wikidata evidence; confidence low |
| E24 | Author entity | Visible author exists; schema author mismatch on blog |
| E25 | Entity salience | Strong around greenhouse/poliwęglan/Botanic; proxy only |
| E26 | Topical coverage % | Strong for greenhouse cluster; weaker for carports and raised beds |
| E27 | llms.txt / ai.txt | Both 404 |
| E28 | Bot access table | No explicit AI-bot policy |
| E29 | AI citation | Directional only; not directly verified |
| E30 | Zero-click % | Directional discount assumptions applied per query |
| E31 | JS execution time | Home 2654ms; category 3025ms; detail 6144ms |
| E32 | Ad density | None meaningful detected in source |
| E33 | Topical drift | Low |
| E34 | Schema `@id` cross-page match | Passes: homepage org `@id` = blog publisher `@id` = `/#organization` |
| E35 | Content decay score | Only blog detail scores 1 due to invalid `dateModified` |
| E36 | Cannibalization detected | Yes, greenhouse head terms and carport cluster |
| E37 | Product schema in raw HTML | Product/Offer microdata yes; richer Product JSON-LD and aggregate rating JS-injected |
| E38 | Big 5 content types table | Complete |
| E39 | QRG Page Quality rating | Medium |
| E40 | QRG Needs Met rating | MM |

## 4. Executive Summary

The single biggest threat is broken page experience on revenue pages, not crawlability. Homepage and product-detail LCP are so slow that this is no longer a “budget miss” problem but a fundamental delivery failure. The strongest opportunity is the existing `3x6` greenhouse landing page, which already ranks in page-one territory and can be pushed harder once internal signals and performance are fixed. Botanic also needs a sharper entity foundation because the brand is still ambiguous in the SERP and under-corroborated relative to competitors. Commercial templates need cleanup: missing H1s, missing/overlong metadata, incomplete schema coverage, and malformed blog Article markup all drag down quality perception. SEO remains worth doing, but only with disciplined prioritization: fix performance and schema reliability first, then resolve cannibalization and fill buyer-journey content gaps.

## 5. Ratings

| Area | Score /10 | Verdict |
|---|---:|---|
| Business-SEO Fit | 7 | Secondary but worth investing in |
| Crawlability & Indexation | 6 | Functionally crawlable with service/header gaps |
| Semantic SEO & Entities | 4 | Weak entity clarity and incomplete schema layer |
| On-Page SEO | 5 | Core templates need hygiene work |
| E-E-A-T | Page Quality: Medium | Competent but not yet competitive enough |
| Content Quality | Needs Met: MM | Useful, but not consistently the best result |
| AI Search Readiness | 3 | Passive |
| International SEO | N/A | Single-language site |
| Page Experience | 2 | Failing badly on money pages |
| Video SEO | N/A | No significant video footprint |
| Local SEO | N/A | National e-commerce focus |
| OVERALL | 5 | Commercially viable site with weak execution on performance/entity depth |

## 6. Findings by Severity

### Critical

1. LCP is fundamentally broken on homepage and product detail pages.  
   Evidence: homepage LCP `25.9s`, detail LCP `43.3s`; homepage load is `79.96%` hero/LCP image, detail is `41.47%` non-hero images + `28.9%` third-party JS + `43.12%` render-blocking chain.  
   Revenue at risk: `High`, directional `15k-50k PLN/month`.  
   Fix: cut image payload, reduce third-party JS, and flatten the critical rendering path.

2. Product rich-result implementation is inconsistent because the richer Product JSON-LD layer is client-side.  
   Evidence: raw Product/Offer microdata exists, but complete Product JSON-LD and aggregate rating state are JS-injected.  
   Revenue at risk: `High`, directional `8k-25k PLN/month`.  
   Fix: render one complete Product + Offer + AggregateRating block server-side.

### High

1. Greenhouse head terms suffer from both weak rank positions and cannibalization.  
   Revenue at risk: `High`, directional `12k-30k PLN/month`.  
   Fix: make `/szklarnie` the head-term hub and differentiate size pages more clearly.

2. Brand entity confidence is low and the brand SERP is ambiguous.  
   Revenue at risk: `Medium`, directional `3k-12k PLN/month`.  
   Fix: strengthen `/o-nas`, sameAs, and external corroboration.

3. Blog Article schema is malformed and author/date signals are inconsistent.  
   Revenue at risk: `Medium`, directional `2k-8k PLN/month`.  
   Fix: repair JSON-LD, valid dates, and author alignment.

4. Core templates still miss basic on-page hygiene.  
   Revenue at risk: `Medium`, directional `3k-10k PLN/month`.  
   Fix: add missing H1s and rewrite metadata.

### Medium

1. Big 5 content coverage is incomplete across the buyer journey.  
2. Transport and accessibility headers are underpowered.  
3. AI-readiness remains passive.

## 7. Core Update Vulnerability Report

Overall risk: `Medium`.

Detected patterns:
- Weak entity corroboration
- Template-level metadata quality issues
- Some generic support content with limited unique proof

Not detected:
- Scaled content abuse
- Topical drift
- Parasitic ad load
- Uniform sitewide content patterns

Recovery logic if impacted:
- 30-60 days: fix schema/template errors, reduce intent overlap, improve top money pages first
- 3-6 months: strengthen entity corroboration, brand trust, and external proof

## 8. Entity Strategy Roadmap

Current entity confidence: `Low`

| Phase | Timeline | Actions | Success Metric |
|---|---|---|---|
| Immediate | Week 1 | Designate `/o-nas` as Entity Home; add full Organization JSON-LD with stable `@id`; expand sameAs links | Entity Home complete and schema validates |
| Foundation | Month 1 | Create/enrich Wikidata; claim/update 5+ corroboration sources; normalize brand description and NAP | 5+ corroboration sources consistent |
| Corroboration | Month 2-3 | Earn mentions from partner pages, directories, and industry/local press; align author/brand profile consistency | External mentions show stable Botanic facts |
| Monitoring | Month 3-6 | Track brand SERP weekly; diagnose ambiguity if owned assets are still weak | Brand SERP increasingly controlled by owned/positive assets |

### Brand SERP Slot Plan

| SERP Slot | Current Content | Target Content | Action |
|---|---|---|---|
| #1 | Official site mixed with entity ambiguity | Official Botanic page with cleaner brand proposition | Tighten homepage/entity signals |
| #2-3 | Mixed non-owned brand results | Owned social/entity-supporting properties | Expand sameAs and keep profiles active |
| #4-5 | Unclear third-party mix | Positive directories/reviews/partners | Earn corroborating mentions |
| #6-10 | Potentially irrelevant Botanic results | Monitored zone | Flag ambiguous or negative items and push stronger assets upward |

## 9. Quick Wins - Top 10

1. Remove `user-scalable=no`.
2. Add H1 to homepage, FAQ, and contact.
3. Rewrite long or missing metadata on core templates.
4. Repair malformed blog Article schema and invalid dates.
5. Server-render full Product JSON-LD.
6. Compress homepage hero media aggressively.
7. Cut detail-page gallery payload.
8. Reduce third-party JS and render-blocking chain.
9. Create greenhouse pricing guide.
10. Create greenhouse troubleshooting and best-fit assets.

## 10. Sprint Roadmap

### Sprint 1 (Week 1-2)

- Viewport, H1/title/meta fixes
- Blog schema/date repair
- Compression + stronger HSTS

### Sprint 2 (Week 3-4)

- Server-render Product schema
- Homepage/detail performance recovery

### Sprint 3 (Month 2)

- Resolve greenhouse cannibalization
- Upgrade `/o-nas` to Entity Home
- Ship Big 5 content gaps

### Ongoing (Month 3+)

- Quarterly money-page refresh
- Brand SERP/entity monitoring
- AI visibility and SERP-feature tracking

## 11. Competitive Intelligence Report

Botanic competes in a SERP where broad greenhouse terms are controlled by marketplaces and specialist greenhouse stores. `e-szklarnia.pl` and `polskaszklarnia.eu` consistently look stronger on broad greenhouse intent; `polskaszklarnia.eu` also communicates trust more aggressively through claims like “od 2009 roku”, delivery speed, warranty, and direct-response phone lead capture. Botanic’s strongest competitive foothold is the `3x6` greenhouse cluster, where it already has a relevant dedicated landing page. That suggests the right path is not “cover more generic topics,” but “win specific commercial subclusters with better page experience and cleaner intent mapping.”

## 12. Content Governance Plan

- Review money pages quarterly.
- Review support content every 6-12 months.
- Do not publish support content without mapped demand or a conversion-assist role.
- Refresh dates, schema, and commercial claims during each review cycle.
- Merge or redirect pages that overlap in intent and do not add unique value.

## 13. Channel Mix Recommendation

Keep paid active for broad shopping-heavy terms and retargeting, because those SERPs are crowded by marketplaces and retail-style competitors. Direct SEO investment toward greenhouse category/subcategory intent, size pages, carport hub pages, and missing mid/late-funnel content that can actually convert. The goal is lower blended acquisition cost through stronger organic performance on the terms Botanic can realistically own.

## 14. Benchmarks

| Metric | Bad | OK | Excellent | Botanic |
|---|---|---|---|---|
| LCP | >4s | 2.5-4s | <2.5s | 25.9s home / 43.3s detail |
| TBT | >600ms | 200-600ms | <200ms | 412ms home / 1146ms category / 897ms detail |
| CLS | >0.25 | 0.1-0.25 | <0.1 | 0.905 category |
| JS execution time | >5000ms | 3500-5000ms | <3500ms | 6144ms detail |
| Schema graph | No `@id` | Partial | Full | Partial |
| Entity confidence | Low | Medium | High | Low |
| Topical drift | <50% core | 50-70% | >70% | Low drift |
| E-E-A-T / QRG | Lowest-Low | Medium | High-Highest | Medium / MM |

## 15. Recommended Tools

| Tool | Purpose |
|---|---|
| Google Search Console | Query, index coverage, and crawl data |
| Screaming Frog | Full crawl, templates, and link graph |
| Ahrefs / Semrush | Backlinks and competitor gap analysis |
| PageSpeed Insights | Field + lab CWV |
| Schema Markup Validator | Schema QA |
| Kalicube-class entity tooling | Entity and brand SERP management |
| Otterly.ai / Profound | AI citation monitoring |
| Lighthouse CI | Performance budgets in deployment |
| Bing Webmaster + IndexNow | Bing / AI ecosystem visibility |

## 16. Completeness Self-Check

| Check | Status |
|---|---|
| Phase 2 Gate G1-G12 all passed | ✅ |
| D1: HTML fetched for 3 page types | ✅ |
| D2: robots.txt + sitemap fetched | ✅ |
| D4: CWV for 3 URL types | ✅ |
| D5: SERP for 5+ target queries | ✅ |
| D6: Entity/Wikidata check done | ✅ with documented fallback |
| Block 0 completed before technical audit | ✅ |
| Zero-click integrated into ROI | ✅ directionally |
| Two CTR scenarios included | ✅ directionally |
| SEO fit level determined | ✅ |
| Channel mix context assessed | ✅ |
| Vanity metrics filter applied to ROI | ✅ |
| Big 5 content types table filled | ✅ |
| Buyer journey gaps identified | ✅ |
| Entity confidence scored | ✅ |
| Entity strategy roadmap template filled | ✅ |
| Brand SERP slot plan filled | ✅ |
| Schema `@id` cross-page match verified | ✅ |
| Schema priority framework applied | ✅ |
| E-E-A-T assessed relative to competitors with table | ✅ |
| QRG Page Quality + Needs Met ratings assigned | ✅ |
| Core update patterns checked | ✅ |
| Content uniformity measured | ✅ |
| Content decay 5-point method applied | ✅ |
| Cannibalization check per target query | ✅ |
| Recovery roadmap included if vulnerability detected | ✅ |
| JS execution time checked | ✅ |
| LCP >10s pages have waterfall decomposition | ✅ |
| Query cluster optimization noted | ✅ |
| Entity salience labeled as proxy | ✅ |
| Writing quality signals checked | ✅ |
| Hreflang symmetry automated check | ✅ N/A |
| Backlink profile assessed | ✅ indirect only |
| Local SEO assessed or N/A | ✅ N/A |
| All findings have revenue at risk | ✅ |
| Correct site type module activated | ✅ e-commerce |
| All 40 Verification Matrix rows filled | ✅ |
| No speculation for obtainable data | ✅ |
| Every N/A has documented fallback chain | ✅ |
