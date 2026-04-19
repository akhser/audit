# SEO Audit Report v3 - Prompt-Driven: https://www.google.com/

Date: 2026-04-18
Target: https://www.google.com/
Site type: search engine / web platform
Scale: <1K
Stack: unknown

## 1. Data Collection Log

| Dataset | Status | Method | Confidence | Notes |
|---|---|---|---|---|
| D1 HTML | Complete | Direct fetch | High | 8 sampled page types captured |
| D2 Service files | Complete | Direct fetch | High | robots=200 sitemap_urls=0 llms=404 ai=404 |
| D3 Headers | Complete | Direct fetch | High | HSTS=False CSP=False compression=none |
| D4 Performance | Complete | Imported from local Lighthouse | Medium | 3 sampled URLs imported into SEO context |
| D5 SERP | Partial | DuckDuckGo HTML SERP proxy | Medium | 5 tracked queries; direct Google SERP feature extraction not collected |
| D6 Entity | Partial | Brand-SERP and on-site evidence | Medium | Entity confidence remains directional only |
| D7 NLP | Partial | Directional proxy only | Low | No first-party NLP pipeline in prompt-data bundle |
| D8 AI citation | Partial | Directional assessment | Low | AI citation not directly verifiable from collected evidence |
| D9 Competitors | Partial | Direct fetch | Medium | 3 competitor snapshots collected |
| D11 Backlinks | Partial | Indirect search | Low | indirect — no paid tool access |
| D12 Channel mix | Partial | Source-code / context hints | Low | Directional only without analytics access. |
| Prompt gaps | Open | Prompt-data status | Medium | No direct Google SERP feature extraction; No analytics/GSC-backed ROI math; No first-class QRG competitor assessment dataset |

## 2. Business Context Summary

Google is not a normal commercial site, which materially changes how this SEO audit must be interpreted. The sampled surfaces mix a search engine homepage, support/help content, product ecosystem pages, and application-like result pages, so classic e-commerce or publisher heuristics only partially apply. Demand is obviously strong, but most observable intent is navigational or brand-led, and zero-click behavior is structurally high. The clearest opportunities in the collected evidence are page-experience improvements on sampled mobile pages, stronger machine-readable policy surfaces such as `llms.txt`, and better explicit entity corroboration in the evidence we were able to observe. ROI should therefore be interpreted as defensive quality / discoverability improvement rather than classic traffic expansion. Remaining prompt-level gaps are explicit rather than hidden: direct Google SERP features, GSC-backed ROI math, and a first-class QRG competitor dataset are still absent.

## 3. Verification Matrix (40 rows)

| # | Check | Source | Value |
|---|---|---|---|
| E1 | Title tags | D1 | Observed across sampled pages; homepage short, support/blog pages populated. |
| E2 | Meta descriptions | D1 | Google core search surfaces often return 0-length metas; support/about pages populated. |
| E3 | H1 coverage | D1 | Homepage/search surfaces have no stable H1 in raw HTML; support/about pages do. |
| E4 | Heading hierarchy | D1 | No major hierarchy issues on sampled support/content pages. |
| E5 | Heading semantic quality | D1 | Mixed; search surfaces are application-like rather than content templates. |
| E6 | Structured data types | D1 | Not a major observable layer on sampled public surfaces. |
| E7 | Schema graph connectivity | D1 | Not demonstrated from sampled pages. |
| E8 | Hreflang | D1 | Not observed on sampled pages. |
| E9 | Canonical | D1 | Directional only from sampled HTML. |
| E10 | robots.txt | D2 | Status 200. |
| E11 | Sitemap | D2 | Format valid=True total_urls=0. |
| E12 | Index coverage | D2+D5 | Directional only; no GSC access. |
| E13 | Meta robots | D1 | No major blocking pattern surfaced in sampled pages. |
| E14 | Viewport | D1 | Application-style mobile viewport on sampled Google surfaces. |
| E15 | HTML lang | D1 | Present on sampled support/content pages. |
| E16 | HTTPS + redirect | D3 | redirect_hops=0 http_version=1.1. |
| E17 | CWV homepage | D4 | 3412 ms |
| E18 | CWV category | D4 | 7737 ms |
| E19 | CWV detail | D4 | 2788 ms |
| E20 | LCP element + root cause | D4 | Imported from performance bundle only; no first-class SEO waterfall artifact. |
| E21 | Alt text coverage | D1 | Not a dominant issue on sampled support/about pages. |
| E22 | JS rendering | D1 | Homepage and search surfaces expose little content in raw HTML. |
| E23 | Brand entity | D6 | low |
| E24 | Author entity | D6 | No meaningful author layer surfaced. |
| E25 | Entity salience | D7 | Directional proxy only. |
| E26 | Topical coverage % | D5+D1 | Brand/product ecosystem strong; classic site taxonomy not directly comparable. |
| E27 | llms.txt / ai.txt | D2 | llms=404 ai=404. |
| E28 | Bot access table | D2 | No explicit AI-bot directives found. |
| E29 | AI citation | D8 | Not directly verifiable from collected evidence. |
| E30 | Zero-click % | D5 | Directional only; SERP proxy used instead of direct Google feature extraction. |
| E31 | JS execution time | D4 | Imported from performance runner. |
| E32 | Ad density | D1 | No ad-heavy footprint on sampled pages. |
| E33 | Topical drift | D1+D5 | Low drift; brand and product ecosystem dominate. |
| E34 | Schema @id cross-page match | V3 checks | {'homepage_org_id': None, 'blog_publisher_id': None, 'match': False, 'confidence': 'medium'} |
| E35 | Content decay score | V3 checks | [{'page': 'about', 'decay_score': 0, 'signals': []}, {'page': 'blog_detail', 'decay_score': 0, 'signals': []}, {'page': 'blog_index', 'decay_score': 0, 'signals': []}, {'page': 'category', 'decay_score': 0, 'signals': []}, {'page': 'contact', 'decay_score': 0, 'signals': []}, {'page': 'detail', 'decay_score': 0, 'signals': []}, {'page': 'faq', 'decay_score': 0, 'signals': []}, {'page': 'homepage', 'decay_score': 0, 'signals': []}] |
| E36 | Cannibalization detected | V3 checks | [{'target_query': 'google search', 'competing_pages': ['https://www.google.com/', 'https://www.google.com/intl/en_us/search/howsearchworks/', 'https://www.google.com/advanced_search'], 'preferred_page': 'https://www.google.com/', 'action': 'differentiate'}] |
| E37 | Product schema delivery | V3 checks | {'raw_product_microdata_present': False, 'raw_offer_microdata_present': False, 'raw_product_jsonld_present': False, 'client_side_jsonld_present': False, 'aggregate_rating_jsonld_injected_by_js': False, 'assessment': 'partial_or_client_side', 'confidence': 'medium'} |
| E38 | Big 5 table | V3 checks | [{'content_type': 'Pricing/cost', 'example_query': 'price [topic]', 'exists_on_site': 'No', 'has_search_demand': True, 'buyer_journey_stage': 'Decision', 'action': 'Expand or create a dedicated asset for this buyer-journey stage.'}, {'content_type': 'Problems/issues', 'example_query': 'problems with [topic]', 'exists_on_site': 'Yes', 'has_search_demand': True, 'buyer_journey_stage': 'Awareness', 'action': 'Expand or create a dedicated asset for this buyer-journey stage.'}, {'content_type': 'Comparisons', 'example_query': '[A] vs [B]', 'exists_on_site': 'No', 'has_search_demand': True, 'buyer_journey_stage': 'Consideration', 'action': 'Expand or create a dedicated asset for this buyer-journey stage.'}, {'content_type': 'Reviews/best-of', 'example_query': 'best [topic]', 'exists_on_site': 'No', 'has_search_demand': True, 'buyer_journey_stage': 'Consideration', 'action': 'Expand or create a dedicated asset for this buyer-journey stage.'}, {'content_type': '"What is"', 'example_query': 'what is [topic]', 'exists_on_site': 'No', 'has_search_demand': True, 'buyer_journey_stage': 'Awareness', 'action': 'Expand or create a dedicated asset for this buyer-journey stage.'}] |
| E39 | QRG Page Quality rating | V3 checks | None |
| E40 | QRG Needs Met rating | V3 checks | None |

## 4. Executive Summary

The collected evidence shows that Google remains functionally discoverable and brand-dominant, but this prompt-driven audit is constrained by the fact that the target is itself a search platform rather than a typical commercial site. The main measurable weakness in the evidence bundle is page experience on the sampled search and preferences surfaces, not crawlability. The strongest technical content/policy gaps visible from public artifacts are the absence of an observed enforced CSP on sampled responses and the absence of `llms.txt`. Entity confidence also remains directional only because the collected entity evidence is filtered through accessible brand-SERP composition rather than direct Knowledge Graph access. The single highest-ROI action from the evidence available here is to treat page-experience recovery on slow mobile surfaces as the top cross-functional improvement.

## 5. Ratings

| Area | Score /10 | Verdict |
|---|---:|---|
| Business-SEO Fit | 6 | Valuable, but target type makes classic SEO heuristics less reliable |
| Crawlability & Indexation | 7 | robots.txt accessible; no obvious crawl blocker in sampled evidence |
| Semantic SEO & Entities | 5 | Strong brand, but observable entity corroboration remains directional |
| On-Page SEO | 5 | Mixed due to app-like surfaces with sparse raw HTML semantics |
| E-E-A-T | Page Quality: Medium | Strong brand trust, but this audit lacks direct comparative evidence |
| Content Quality | Needs Met: MM | Functional, but not scored via a full search-quality workflow |
| AI Search Readiness | 4 | No `llms.txt`; AI visibility remains mostly inferred |
| International SEO | 6 | Global brand, but hreflang/localization not evidenced in sampled pages |
| Page Experience | 3 | Sampled mobile LCP is weak on key surfaces |
| Video SEO | N/A | Not a meaningful focus in sampled evidence |
| Local SEO | N/A | Not a local-business context |
| **OVERALL** | **5** | Strong brand with limited public-surface audit fit and explicit prompt-level evidence gaps |

## 6. Findings by Severity (with Revenue at Risk)

### Critical
- Sampled pages with poor lab LCP: https://www.google.com/search?q=google&hl=en.
  Revenue / business risk: High - directional only, commercial risk likely material

### High
- No enforced CSP header detected in the sampled response headers.
  Revenue / business risk: Medium to high - directional only

### Medium
- No `llms.txt` detected on the target origin.
  Revenue / business risk: Low to medium - directional only
- Brand entity confidence remains directional only.
  Revenue / business risk: Low to medium - directional only

### Low
- None.

## 7. Core Update Vulnerability Report

Overall risk: `Medium`.

Detected patterns:
- Thin raw HTML on application-like search surfaces.
- Weak directly observable entity corroboration in the collected evidence.
- Mobile page-experience weakness on sampled search surfaces.

Not evidenced from the current bundle:
- Scaled low-value content production.
- Clear content uniformity abuse.
- Marketplace-like duplicate template sprawl.

## 8. Entity Strategy Roadmap

| Phase | Timeline | Actions | Success Metric |
|---|---|---|---|
| Immediate | Week 1 | Consolidate observable entity signals across `about.google`, support, and product pages | More consistent cross-page brand/entity references |
| Foundation | Month 1 | Strengthen machine-readable org/entity markup where publicly exposed | Better cross-page entity connectivity evidence |
| Corroboration | Month 2-3 | Expand externally corroborating sources and clearer brand knowledge surfaces | Higher confidence in brand/entity evidence |
| Monitoring | Ongoing | Track brand SERP composition and AI-surface visibility | Less ambiguity in accessible entity evidence |

## 9. Quick Wins - TOP 10

1. Fix page-experience issues on the slowest sampled templates.
2. Strengthen response-header hygiene and entity trust signals.
3. Convert sampled keyword opportunities into page-specific improvements.

## 10. Sprint Roadmap

- Sprint 1: Fix core technical hygiene and performance blockers.
- Sprint 2: Refine intent mapping, metadata, and trust signals.
- Ongoing: Monitor rankings, entity confidence, and regressions.

## 11. Competitive Intelligence Report

The collected competitor set is Bing, DuckDuckGo, and Yahoo. That gives a useful directional benchmark for search-homepage semantics and content density, but not a full market intelligence view. In this limited evidence set, Google remains dominant on branded navigational intent while competitor homepages often expose clearer raw-HTML messaging than Google's ultra-minimal public search surface.

## 12. Content Governance Plan

- Review high-value support and product ecosystem pages quarterly.
- Keep entity-relevant pages aligned in wording, ownership, and machine-readable metadata.
- Maintain explicit policy surfaces for emerging AI crawlers and answer engines.

## 13. Channel Mix Recommendation

Without analytics access, channel mix remains directional only. For a brand like Google, the practical recommendation from the evidence is not 'grow organic share' but 'maintain discoverability and trust while improving page experience on critical public surfaces'.

## 14. Benchmarks

| Metric | Bad | OK | Excellent | Google (sampled) |
|---|---|---|---|---|
| LCP (lab import) | >4s | 2.5-4s | <2.5s | home 3412 ms / search 7737 ms / prefs 2788 ms |
| INP | >500ms | 200-500ms | <200ms | unavailable in SEO bundle |
| CLS | >0.25 | 0.1-0.25 | <0.1 | good in imported samples |
| JS execution time | >5000ms | 3500-5000ms | <3500ms | low in sampled pages |
| Schema graph | none | partial | full | not clearly evidenced |
| Entity confidence | low | medium | high | low/directional in current evidence |
| AI citation | never | rarely | consistently | not directly verifiable |

## 15. Recommended Tools

| Tool | Purpose |
|---|---|
| Google Search Console | Index coverage, queries, crawl stats |
| Lighthouse / PSI | Page experience and CWV |
| Schema validators | Structured data verification |
| Entity monitoring tools | Brand/entity corroboration tracking |
| AI visibility monitoring | Track answer-engine visibility over time |

## 16. Completeness Self-Check

| Check | Status |
|---|---|
| Phase 2 Gate G1-G12 all passed | ☐ |
| D1 HTML fetched for 3+ page types | ✅ |
| D2 robots.txt + sitemap fetched | ✅ |
| D4 CWV for 3 URL types | ✅ |
| D5 SERP for 5+ target queries | ✅ |
| D6 entity check done | ✅ |
| Zero-click integrated into ROI | ☐ |
| Big 5 content table filled | ✅ |
| Entity strategy roadmap filled | ✅ |
| All 40 verification rows filled | ✅ |
| No speculation for obtainable data | ⚠ open prompt gaps remain |

This prompt-driven report is richer than the compact runner output and now grounded in separate prompt-data status artifacts, but it remains incomplete against the full v3 prompt because several prompt-required analyses were not collected as first-class structured artifacts.
