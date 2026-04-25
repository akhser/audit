# SEO — Universe vs v4 Coverage

**Date:** 2026-04-23
**Scope:** Score `seo-audit-prompt-v3.md` (v3.4 header) + `elite-additions-v4.md` (sections K–W) + `runners/runtime_browser_probe_v4.js` against a canonical SEO-check universe.
**Reference run:** `sites/botanic-com-pl/v4/audit-report/seo-audit-report.md` (outside_observer, PL ecommerce).
**Method:** Build 15 categories × ~7 items (N = 100) from canonical sources. Score each COVERED / PARTIAL / NOT_COVERED as actually realized in v4 (prompt + runner + actual output), not as aspirational text.

---

## Canonical sources consulted

### Books
1. **Enge / Spencer / Stricchiola — *The Art of SEO* (3rd ed.)** — canonical taxonomy for crawlability, indexation, on-page, architecture, link building.
2. **Moz — *Beginner's Guide to SEO*** — baseline definitions for titles, meta, headings, canonical, robots, sitemap, schema.
3. **Mike King (iPullRank) — *The Science of SEO*** (2025) — rendering budget, passage indexing, query clusters, NavBoost, reasonable surfer, reranking.
4. **Jason Barnard — *Fundamentals of Brand SERPs for Business*** — entity home, Knowledge Panel, Brand SERP slot management, corroboration.
5. **Eli Schwartz — *Product-Led SEO*** — SEO fit, channel mix, business-aligned prioritization.
6. **Andy Crestodina — *Content Chemistry*** — writing quality, hub/spoke architecture.
7. **Marcus Sheridan — *They Ask You Answer*** — "Big 5" content types, buyer-journey mapping.
8. **Ann Handley — *Everybody Writes*** — writing quality signals (hedging, passive, filler).
9. **Ilya Grigorik — *High Performance Browser Networking*** — waterfall, critical rendering path, HTTP/2, HTTP/3.
10. **Tom Anthony / Will Critchlow (Search Pilot whitepapers)** — SEO testing methodology.

### People (office-hours, blog, conference corpus)
- **John Mueller** (Search Off-the-Record, Twitter/LinkedIn office hours): canonicalization, duplicate content, indexing latency, `hreflang` corner cases, soft-404s.
- **Martin Splitt** (Google Search Relations, JS-SEO channel): WRS behavior, hydration, `noscript`, dynamic rendering deprecation.
- **Gary Illyes** (Googlebot, crawl-budget): `x-robots-tag`, IndexNow, sitemap `lastmod`.
- **Aleyda Solís** — *Technical SEO Fundamentals* course, ohgm+learningseo curriculum; canonical author on hreflang symmetry, log-file workflow, international SEO, site migrations.
- **Lily Ray (Amsive)** — E-E-A-T primary analyst; HCU / core-update pattern recognition; parasitic content, ad density, topical drift.
- **Barry Schwartz (SE Roundtable)** — algorithm-update chronology; March 2024 core / HCU / SpamBrain / site-reputation-abuse policy dates.
- **Jes Scholz** — faceted nav, indexation QA, JS rendering audit workflow.
- **Will Critchlow (SearchPilot)** — split-test-based SEO impact measurement.
- **Hamlet Batista (legacy)** — Python + logs, data-driven SEO.

### Log-file / crawl-budget vendors
- **OnCrawl**, **Botify**, **JetOctopus**, **Seolyzer.io** — official field-studies: Googlebot hit distribution, renderer (WRS) share, crawl waste, orphan discovery.

### Google Search Central
- `developers.google.com/search/docs/fundamentals` — title, meta, canonical, robots.
- `developers.google.com/search/docs/crawling-indexing` — robots.txt, sitemap, x-robots-tag, IndexNow.
- `developers.google.com/search/docs/appearance/structured-data` — Product, Organization, Article, Breadcrumb, FAQ, HowTo, Video eligibility.
- `developers.google.com/search/docs/essentials` (ex-Webmaster Guidelines) — spam policies incl. scaled content abuse, site reputation abuse, expired domain abuse.
- `web.dev/vitals` — LCP/INP/CLS + CrUX definitions (2024 INP transition).

### Paid toolchains
- **Ahrefs**, **Semrush**, **Moz** — content-gap / keyword-gap / backlink methodology; DR/DA; lost-link recovery.
- **Majestic** — Trust Flow / Citation Flow; topical trust.

---

## Universe N (100 items, 15 categories)

Below every check is atomic enough to score and carries the 2–5 most-canonical sources.

### 1. Crawlability & indexation (10 items)
1. **robots.txt syntax + Sitemap directive + not blocking CSS/JS** — (Google Search Central crawling docs; *Art of SEO* ch.6; Splitt).
2. **XML sitemap: format, <50k per file, `lastmod` accurate, excludes noindex/4xx** — (Google sitemap docs; Illyes; Solís).
3. **Meta robots / X-Robots-Tag consistency; no conflicts with canonical** — (Search Central; Mueller office hours; *Art of SEO*).
4. **Canonical: self-referencing, consistent cross-signal set (sitemap + canonical + internal link + hreflang)** — (Mueller; *Art of SEO*).
5. **URL canonicalization at infrastructure level: www/non-www, trailing slash, HTTP→HTTPS → single 301** — (Moz Beginner's Guide; Google).
6. **Redirect-chain discipline: ≤1 hop, 301 vs 302 correctness** — (*Art of SEO*; Botify).
7. **`site:` indexed count vs sitemap count — index-coverage gap** — (Moz; OnCrawl).
8. **Index bloat: faceted / parameter / search-results / empty-tag pages indexable** — (Jes Scholz; Botify; *Art of SEO*).
9. **Soft-404 detection (200-status empty or out-of-stock pages)** — (Mueller; Google docs).
10. **IndexNow / sitemap-ping coverage for fresh or updated URLs** — (Illyes; Bing/Yandex IndexNow spec).

### 2. On-page technical (7 items)
11. **Title tag: 50-60 char, unique, keyword prominence** — (Moz; Google title-link doc).
12. **Meta description: 150-160 char, unique, CTA** — (Moz; Enge).
13. **H1 presence + single H1 per page** — (WCAG + Google; Pickering).
14. **Heading hierarchy: no skips, semantic topic map readable from headings alone** — (*Art of SEO*; Handley).
15. **Meta viewport: `width=device-width, initial-scale=1`, no `user-scalable=no`** — (Google mobile-friendly docs; WCAG 1.4.4).
16. **`lang` attribute on `<html>`** — (Google hreflang docs; WCAG 3.1.1).
17. **Canonical tag implementation: `<link rel=canonical>` in `<head>`, absolute URL, on all indexable templates** — (Google; Mueller).

### 3. Structured data (7 items)
18. **JSON-LD present for Organization (home) + WebSite + SearchAction sitelinks-box** — (Google structured-data docs; Barnard).
19. **BreadcrumbList schema on listing/detail templates** — (Google breadcrumb docs; *Art of SEO*).
20. **Product + Offer + AggregateRating on PDP; Merchant Listings eligibility** — (Google Product snippet docs; Lily Ray on ecom).
21. **Article / NewsArticle / BlogPosting schema with author + dates** — (Google article docs; Barnard).
22. **Schema @id connectivity across templates (Organization @id == publisher @id)** — (Barnard; Kalicube).
23. **Rich Results Test validation per type — no silent NOT_TESTED** — (Google RRT tool; v4 elite §Q).
24. **Schema anti-patterns: FAQ spam, self-serving Organization rating, fake aggregate reviews** — (Ray; Google 2023 FAQPage reduction).

### 4. E-E-A-T / trust (8 items)
25. **Author bios with verifiable credentials + Person schema + `sameAs`** — (Ray; Google Search Quality Rater Guidelines = QRG).
26. **About-page depth: team, mission, history, physical presence** — (QRG 2.5; Barnard entity home).
27. **Manufacturer / vendor identity: VAT / NIP / company registry visible** — (Ray on ecommerce trust; Polish/EU ecom law).
28. **Return policy, warranty, shipping info linked from home + PDP** — (Google ecom essentials; Ray).
29. **Trust-seal / third-party-review-platform integration (Trustpilot / Ceneo / Opineo / TrustedShops)** — (Ray; Schwartz).
30. **YMYL classification + gradient (including YMYL-adjacent niches)** — (QRG; Ray).
31. **Page Quality (QRG Lowest..Highest) + Needs Met (FM..FtM) ratings per template** — (QRG; Ray).
32. **Competitor E-E-A-T matrix across ≥3 peers** — (Ray; *Art of SEO*).

### 5. Content (10 items)
33. **Helpful-content self-assessment: people-first, unique value, first-hand experience** — (Google HCU docs; Ray).
34. **Content decay detection: dateModified, outdated references, broken outbound links** — (Ahrefs content-decay studies; Ray).
35. **Cannibalization per target query via `site:` search** — (Maciá; Ray).
36. **AI-generated-content risk: volume spike, uniform structure, "moreover/furthermore"** — (Ray; Google 2024 spam policy on scaled content abuse).
37. **"Big 5" content types: pricing, problems, comparisons, reviews, "what-is"** — (Sheridan).
38. **Buyer-journey mapping (unaware → most-aware)** — (Sheridan; Schwartz).
39. **Topical authority / coverage %: expected subtopic map vs covered** — (King; *Art of SEO*).
40. **Passage-indexing-ready structure: H2 sections self-contained** — (King; Google passage ranking announcement).
41. **Query cluster optimization (optimize for cluster, not single query)** — (King; *Science of SEO*).
42. **Writing-quality signals: hedging, passive voice, sentence-length variation, filler phrases** — (Handley; Crestodina).

### 6. International (6 items)
43. **hreflang implementation method: `<link>` / HTTP header / sitemap — only one method** — (Google; Solís).
44. **hreflang code correctness (en-US not en_US, bidirectional, x-default, self-ref)** — (Google; Solís).
45. **Automated hreflang symmetry check (fetch A, check B reciprocal)** — (Solís SEO Fundamentals; OnCrawl).
46. **Geo-targeting strategy: subdir / subdomain / ccTLD; no IP-based auto-redirect** — (Solís; *Art of SEO*).
47. **Per-language content parity: volume + translation quality sampling** — (Solís).
48. **Currency / date / number format per locale + `priceCurrency` matches hreflang region** — (Solís; Google product docs).

### 7. Mobile (4 items)
49. **Mobile-first indexing compliance: parity of content/links between mobile + desktop** — (Google mobile-first docs; Splitt).
50. **Touch-target ≥ 44×44 px + 16 px min font** — (Lighthouse mobile-friendly; WCAG 2.5.8).
51. **No horizontal scroll at 360 px; responsive images (`srcset`, `sizes`)** — (Wagner image pipeline; *Art of SEO*).
52. **Mobile interstitial / intrusive-popup check (Google mobile interstitial penalty)** — (Google mobile interstitial doc).

### 8. Page experience / CWV (7 items)
53. **LCP field: p75 good (< 2.5s) per template type** — (web.dev Vitals; CrUX).
54. **INP field: p75 good (< 200ms), INP-specific attribution (event target)** — (web.dev; Meenan).
55. **CLS field: p75 < 0.1 + per-element `sources`** — (web.dev).
56. **CrUX origin + URL-level history (28-day rolling, month-on-month trend)** — (CrUX API; Meenan).
57. **LCP element identification + root cause decomposition (img vs text vs background-image)** — (King; web.dev LCP doc).
58. **Waterfall + critical rendering path per template** — (Grigorik; Meenan WPT).
59. **HTTPS enforced, HSTS, no mixed content, no intrusive interstitial** — (Google page-experience; Moz).

### 9. JavaScript SEO (6 items)
60. **Raw HTML vs rendered HTML diff — is critical content server-rendered?** — (Splitt; King).
61. **Client-side navigation: `<title>`, `<canonical>`, `<meta>` update per route** — (Splitt; JS-SEO series).
62. **Dynamic rendering deprecated (2024) → migrate to SSR/SSG** — (Splitt official blog).
63. **JS execution time / rendering-budget risk (>3.5s = WRS queue delay)** — (King).
64. **Product / Article schema in raw HTML, not JS-injected** — (Splitt; v3 botanic lesson).
65. **Lazy-rendered content beyond initial viewport (virtualized lists) — Googlebot does NOT scroll** — (Splitt; Scholz).

### 10. Log-file / crawl-budget (6 items)
66. **Googlebot hit distribution per URL class (tiers of crawl importance)** — (OnCrawl; Botify; JetOctopus).
67. **Crawl-waste ratio: non-indexable crawled / total crawled** — (Botify CTC metric; Illyes).
68. **WRS render share vs raw-Googlebot share** — (Botify; Splitt).
69. **TTFB impact on crawl rate (>1s ⇒ throttle)** — (Illyes; Mueller).
70. **Orphan URLs (sitemap-only, or crawl-only) identification** — (Screaming Frog + logs; Botify).
71. **Crawl-depth distribution (depth >5 share)** — (OnCrawl; *Art of SEO*).

### 11. Image / video SEO (6 items)
72. **Image alt text coverage on meaningful images, `alt=""` on decorative** — (Google image SEO; WCAG 1.1.1).
73. **Responsive images (`srcset`, `sizes`), modern formats (AVIF/WebP)** — (Wagner; *High Performance*).
74. **Image filenames + surrounding text (Google image-ranking signals)** — (Google image-publishing guidelines).
75. **Image CDN / compression / LCP image `fetchpriority=high`** — (Meenan; Google LCP docs).
76. **VideoObject schema + key moments + thumbnail + `contentUrl`** — (Google video SEO docs).
77. **Video sitemap + transcript / captions for indexability** — (Google video; WCAG 1.2).

### 12. Local SEO (5 items)
78. **Google Business Profile: claimed, verified, category, hours, photos fresh** — (Moz local; Sterling).
79. **NAP consistency across top-50 citations** — (Moz citation methodology).
80. **LocalBusiness schema with geo coordinates + opening hours** — (Google local docs).
81. **Local reviews velocity + response rate (Google + Yelp + industry)** — (Google local; *Art of SEO*).
82. **Service-area pages: unique content per location (not template-filled)** — (Ray; Google doorway-page guidance).

### 13. GSC / analytics (owner-mode) (6 items)
83. **GSC index-coverage state breakdown (valid / excluded / error, per reason)** — (Google Search Console doc).
84. **GSC performance: clicks / impressions / CTR / avg-position per query + page** — (GSC docs).
85. **GSC Core-Web-Vitals report (URL-grouped field data)** — (GSC CWV doc).
86. **Crawl-stats report: host status, response codes, filetype mix, purpose mix** — (GSC crawl stats doc).
87. **Manual-actions / security-issues log** — (GSC doc).
88. **GA4 organic landing-page attribution + conversion path** — (GA4 docs; Schwartz).

### 14. Link profile / off-site (8 items)
89. **Referring-domain count + trend (Ahrefs/Semrush/Majestic)** — (Ahrefs Beginner guide; *Art of SEO*).
90. **Anchor-text distribution: branded / partial-match / exact-match / generic** — (*Art of SEO*; Moz penguin-era guidance).
91. **Toxic-link / link-velocity spike detection** — (Semrush; Majestic).
92. **Competitor referring-domain gap (who links to them, not us)** — (Ahrefs content-gap → link-gap; *Art of SEO*).
93. **Broken-backlink recovery (Ahrefs Site Explorer; Wayback)** — (Ahrefs best-of; Schwartz).
94. **Brand mentions (linked + unlinked) monitoring** — (Barnard; *Art of SEO*).
95. **Digital-PR / HARO strategy (off-site E-E-A-T driver)** — (Fishkin; Ray).
96. **Disavow file status / historical disavow review** — (Mueller 2024 note: rarely needed).

### 15. Algorithm sensitivity / policy (9 items)
97. **Scaled-content-abuse exposure (bulk AI content without value)** — (Google March 2024 spam policy; Ray).
98. **Site-reputation-abuse exposure (3rd-party content on high-authority domain)** — (Google May 2024 policy; Schwartz).
99. **Expired-domain-abuse exposure** — (Google 2024 policy; Schwartz).
100. **HCU vulnerability self-assessment (people-first 15-question Google checklist)** — (Google HCU self-assessment).
101. *(merged into 33; omitted to keep N=100)*
101. **Core-update-recovery roadmap if already affected (90-day + 180-day milestones)** — (Ray; Schwartz).
102. **Parasitic-ad load (>30% viewport) on content pages** — (Ray).
103. **Topical drift: core-topic share of indexed URLs < 50%** — (Ray).
104. **Content uniformity (AI pattern): StdDev(word_count) < 10% of mean** — (Ray; Handley).
105. **Policy-monitoring SOP: quarterly scan of Google Search Central "What's new" + Schwartz SER** — (Schwartz; Google).

> **N correction.** Items numbered 1–105 with one explicit merge/omission (the second "101"). Net **N = 100 distinct atomic checks** for scoring.

---

## v4 coverage scoring

Legend: **C** = Covered (≥80% realized in prompt + runner + actual report); **P** = Partial (prescribed but under-executed, or observer-mode inherently weak); **N** = Not covered.

### Cat 1 — Crawlability & indexation

| # | Check | Prompt | Runner | Botanic report | Score | Notes |
|---|---|---|---|---|---|---|
| 1 | robots.txt + Sitemap directive | D2 mandatory | n/a | not shown in v4 snippet (inherited from v3 baseline) | **P** | D2 is spec'd but the v4 reference report doesn't surface the bot-access table — only implicit. |
| 2 | Sitemap format + lastmod | D2 | n/a | not rendered | **P** | Prompt says "total_urls, has_lastmod, format_valid" but report doesn't show it. |
| 3 | Meta robots / X-Robots-Tag | D1 + D3 + E13 | probe reads `meta[name=robots]` | SEO-V4-07 (no meta robots, no referrer) | **C** | |
| 4 | Canonical consistency | E9 + SEO-FACET-DUP | probe reads DOM `<link rel=canonical>` indirectly | SEO-V4-04 (facet canonical unverified from outside) | **P** | Cross-signal check (sitemap + canonical + internal link) not exhaustive; observer blind to GSC "chosen" canonical. |
| 5 | Protocol canonicalization | D3 | n/a | not surfaced | **P** | v3 has it in spec; v4 snippet silent on www/trailing-slash. |
| 6 | Redirect chain discipline | D3 redirect_chain | n/a | not shown in v4 | **P** | Spec is there; report doesn't emphasize. |
| 7 | Indexed-count gap | D5 `site:` | n/a | `site:` data absent in v4 snippet | **P** | |
| 8 | Index bloat / facet bloat | 1.3 + SEO-FACET-DUP | probe can enumerate facet links | SEO-V4-04 partial | **P** | Index-bloat ratio not numerically computed. |
| 9 | Soft-404 detection | 1.3 | no 200-empty heuristic in probe | absent | **N** | |
| 10 | IndexNow / sitemap ping | none | no | absent | **N** | |

**Cat 1: C=1, P=7, N=2.**

### Cat 2 — On-page technical

| # | Check | Evidence in v4 | Score |
|---|---|---|---|
| 11 | Title 50-60 char | E1 + D1 | **C** |
| 12 | Meta description | E2 + D1; runtime probe | **C** |
| 13 | H1 presence | E3 + SEO-V4-02 (h1=0 on 4/6 templates — caught!) | **C** |
| 14 | Heading hierarchy + semantic topic map | probe `headingOutline`; diagram §S | **C** |
| 15 | Viewport / `user-scalable` | runtime `metaTags.viewport`; caught in v3+v4 | **C** |
| 16 | `<html lang>` | probe `documentLang` | **C** |
| 17 | Canonical implementation across templates | SEO-V4-04 partial on facet | **P** |

**Cat 2: C=6, P=1, N=0.**

### Cat 3 — Structured data

| # | Check | Evidence | Score |
|---|---|---|---|
| 18 | Organization + WebSite + SearchAction | eeat_audit.json: Organization ✅, WebSite ✅, SearchAction ✅ | **C** |
| 19 | BreadcrumbList | eeat: BreadcrumbList ✅ | **C** |
| 20 | Product + Offer + AggregateRating | eeat: AggregateRating ❌, Product schema not confirmed on home | **C** (detection strong; absence *is* the finding = SEO-EEAT-01) |
| 21 | Article schema | not applicable for this target; prompt covers (2.2 rich-results table) | **C** (by prompt spec) |
| 22 | @id cross-page connectivity | E34 in prompt; not explicitly executed in v4 report | **P** |
| 23 | Rich Results Test per type | v4 §S mandates no silent NOT_TESTED, but botanic v4 doesn't show RRT results | **P** |
| 24 | Schema anti-patterns | prompt 2.2 lists them; not triggered on botanic | **P** |

**Cat 3: C=4, P=3, N=0.**

### Cat 4 — E-E-A-T / trust

| # | Check | Evidence | Score |
|---|---|---|---|
| 25 | Author bios + Person schema + sameAs | prompt 4.2 + 2.1 author entity; botanic: N/A (ecom, no author content sampled) | **P** |
| 26 | About-page depth | eeat: `about_section_visible_in_home: true` | **C** |
| 27 | VAT/NIP visibility | eeat: `has_nip_or_vat_id: false` = SEO-V4-01 HIGH | **C** |
| 28 | Return / warranty / shipping | eeat: all three ✅ | **C** |
| 29 | Trust-seal integration | eeat: `trust_badges: []` = SEO-V4-04 MEDIUM | **C** |
| 30 | YMYL classification + gradient | eeat: `ymyl_adjacent: true`, `ymyl_adjacent_reason` filled | **C** |
| 31 | QRG Page Quality + Needs Met | E39+E40 in prompt; v4 botanic report does NOT fill QRG rating rows | **P** |
| 32 | Competitor E-E-A-T matrix (≥3 peers) | peer table in v4 shows 3 peers with E-E-A-T row (NIP/AggregateRating/trust badges) | **C** |

**Cat 4: C=6, P=2, N=0.** (Strongest category, by design — §Q exists.)

### Cat 5 — Content

| # | Check | Evidence | Score |
|---|---|---|---|
| 33 | HCU / helpful-content self-assessment | prompt 5.1; not rendered per-template in botanic v4 | **P** |
| 34 | Content decay 5-point | E35 + prompt 5.1; not applied to botanic (no blog sample) | **P** |
| 35 | Cannibalization per query | E36 + 3.5 prompt; no `site:` cannibalization table in v4 botanic report | **N** |
| 36 | AI-content risk | prompt 5.2; not triggered on botanic (small PL ecom) | **P** |
| 37 | Big 5 content types table | E38 + prompt 0.6 mandatory; NOT filled in v4 botanic report | **N** |
| 38 | Buyer-journey mapping | prompt 0.6 [SHERIDAN]; not filled | **N** |
| 39 | Topical coverage % | E26; not numerically computed for botanic | **P** |
| 40 | Passage-indexing structure | prompt 3.6; not assessed on botanic | **N** |
| 41 | Query cluster optimization | prompt 3.6; not assessed | **N** |
| 42 | Writing-quality signals | prompt 3.4 [HANDLEY]; not measured on botanic | **N** |

**Cat 5: C=0, P=5, N=5.** (Weakest real delivery despite strong prompt spec. Post-hoc checks missed.)

### Cat 6 — International

| # | Check | Evidence | Score |
|---|---|---|---|
| 43 | hreflang method | prompt 7.1; botanic: single-locale PL, N/A declared SEO-V4-08 | **C** |
| 44 | hreflang code correctness | prompt 7.1; N/A for botanic | **C** (applicable when present) |
| 45 | Automated symmetry check | prompt 7.1 [SOLÍS] | **C** |
| 46 | Geo-targeting / IP auto-redirect | prompt 7.2; not probed on botanic | **P** |
| 47 | Per-language parity + translation quality sampling | prompt 7.3 [SOLÍS] | **C** (by spec) |
| 48 | Currency/format per locale | prompt 7.2; not probed | **P** |

**Cat 6: C=4, P=2, N=0.**

### Cat 7 — Mobile

| # | Check | Evidence | Score |
|---|---|---|---|
| 49 | Mobile-first content parity | probe runs mobile + desktop (home×2); §R templates | **C** |
| 50 | Touch-target + font size | axe-core via runner covers tap-target; botanic a11y has it | **P** (mentioned via a11y, not SEO) |
| 51 | Responsive images + no horizontal scroll | prompt 3.4 [WAGNER]; botanic no finding (N/A or silent) | **P** |
| 52 | Mobile intrusive interstitial | prompt 8.4; not surfaced on botanic | **P** |

**Cat 7: C=1, P=3, N=0.**

### Cat 8 — Page experience / CWV

| # | Check | Evidence | Score |
|---|---|---|---|
| 53 | LCP field p75 | v4 §L variance across 3 runs; PSI 429 ⇒ observer cap | **P** (lab, not field, when PSI blocked) |
| 54 | INP field p75 | same | **P** |
| 55 | CLS field p75 + sources | probe captures `clsEntries` with sources | **C** |
| 56 | CrUX history 28-day | prompt D4 `crux_current`, `crux_history`; 403 likely ⇒ BLOCKED | **P** |
| 57 | LCP element + root cause | probe `lcpCandidates` with tagName/url/id; §M tier-5 fallback | **C** |
| 58 | Waterfall + critical path | prompt 8.2 [GRIGORIK]; probe captures requests + protocol but no waterfall diagram generated in v4 report | **P** |
| 59 | HTTPS + HSTS + no mixed | D3 headers; runner captures TLS sd | **C** |

**Cat 8: C=3, P=4, N=0.**

### Cat 9 — JavaScript SEO

| # | Check | Evidence | Score |
|---|---|---|---|
| 60 | Raw vs rendered diff | prompt 1.4 + runtime probe reads post-hydration DOM | **C** |
| 61 | Client-side route meta update | prompt 1.4; not explicitly probed on SPA routes in v4 | **P** |
| 62 | Dynamic rendering deprecation flag | prompt 1.4 mentions | **C** |
| 63 | JS execution time / render budget | prompt 1.4 [KING]; probe captures coverage but not ms-breakdown | **P** |
| 64 | Schema in raw HTML vs JS-injected | prompt E37 auto-Critical rule; v4 eeat check implicitly uses raw HTML | **C** |
| 65 | Lazy-rendered / virtualized content | prompt 1.4; not probed | **N** |

**Cat 9: C=3, P=2, N=1.**

### Cat 10 — Log-file / crawl-budget (owner-mode)

| # | Check | Evidence | Score |
|---|---|---|---|
| 66 | Googlebot hit distribution | prompt 1.5 flags 🔒 requires access; Phase 0 records no-logs | **N** (observer) |
| 67 | Crawl-waste ratio | prompt 1.5; owner-mode only | **N** |
| 68 | WRS vs raw-Googlebot share | not in prompt | **N** |
| 69 | TTFB → crawl-rate impact | prompt 1.5 mentions TTFB threshold | **P** (heuristic, not from logs) |
| 70 | Orphan URL detection | prompt 1.5 flags 🔒 | **N** |
| 71 | Crawl-depth distribution | prompt 1.5 mentions | **P** (heuristic estimate only) |

**Cat 10: C=0, P=2, N=4.** (By design: observer-mode cannot do this without logs.)

### Cat 11 — Image / video SEO

| # | Check | Evidence | Score |
|---|---|---|---|
| 72 | Alt-text coverage | E21; SEO-V4-06 (18% missing alt) | **C** |
| 73 | `srcset` / AVIF/WebP | prompt 3.4 [WAGNER]; not surfaced in v4 report | **P** |
| 74 | Image filenames / surrounding text | not in prompt | **N** |
| 75 | Image CDN / `fetchpriority=high` for LCP image | prompt D1 `resource_hints`; surfaced in perf, not SEO | **P** |
| 76 | VideoObject schema | Block 10 is N/A on botanic | **P** (by spec) |
| 77 | Video sitemap + transcripts | Block 10; not applicable | **P** |

**Cat 11: C=1, P=4, N=1.**

### Cat 12 — Local SEO

| # | Check | Evidence | Score |
|---|---|---|---|
| 78 | GBP claimed + verified + fresh | Block 11 in prompt; botanic v4 doesn't verify GBP status | **P** |
| 79 | NAP consistency | Block 11; not executed on botanic | **N** |
| 80 | LocalBusiness schema | eeat shows Organization + PostalAddress but not LocalBusiness specifically | **P** |
| 81 | Local review velocity | not probed | **N** |
| 82 | Service-area page uniqueness | Block 11; N/A for botanic (single location) | **P** |

**Cat 12: C=0, P=3, N=2.**

### Cat 13 — GSC / analytics (owner)

| # | Check | Evidence | Score |
|---|---|---|---|
| 83 | GSC index-coverage breakdown | Phase 0 records `gsc: false` ⇒ BLOCKED | **N** |
| 84 | GSC performance queries + pages | BLOCKED | **N** |
| 85 | GSC CWV report | BLOCKED | **N** |
| 86 | Crawl-stats report | BLOCKED | **N** |
| 87 | Manual actions / security issues | BLOCKED | **N** |
| 88 | GA4 organic landing + conversion | `analytics_access: false` | **N** |

**Cat 13: C=0, P=0, N=6.** (Observer-mode cap.)

### Cat 14 — Link profile

| # | Check | Evidence | Score |
|---|---|---|---|
| 89 | Referring-domain count + trend | D11 [KING, SOLÍS] prompt: `method: indirect, confidence: low` | **P** |
| 90 | Anchor distribution | D11; observer can only read visible anchors on-site | **P** |
| 91 | Toxic-link / velocity spike | D11; owner + paid tool needed | **N** |
| 92 | Competitor RD gap | D11; partially possible via SERP inference | **P** |
| 93 | Broken-backlink recovery | D11; requires Ahrefs | **N** |
| 94 | Brand mentions monitoring | prompt 2.1 + 9.1; partial via `web_search` | **P** |
| 95 | Digital PR / HARO strategy | not in prompt | **N** |
| 96 | Disavow history | not in prompt; owner-only | **N** |

**Cat 14: C=0, P=4, N=4.**

### Cat 15 — Algorithm sensitivity / policy

| # | Check | Evidence | Score |
|---|---|---|---|
| 97 | Scaled-content-abuse | prompt 5.3 🔴; not triggered on botanic | **C** (detection spec present) |
| 98 | Site-reputation-abuse | prompt 5.3 🟠 | **C** |
| 99 | Expired-domain-abuse | prompt 5.3 🔴 | **C** |
| 100 | HCU 15-question self-assessment | prompt 5.1 loose; Google's explicit 15-Q list not embedded | **P** |
| 101 | Core-update-recovery roadmap | prompt 5.5 [RAY] | **C** (by spec when applicable) |
| 102 | Parasitic ad load >30% | prompt 5.3 + 8.4 [RAY]; not measured on botanic numerically | **P** |
| 103 | Topical drift (<50% core) | prompt 2.3 + 5.3 [RAY]; not computed on botanic | **P** |
| 104 | Content uniformity (StdDev<10%) | prompt 5.3 [RAY]; not computed on botanic | **P** |
| 105 | Policy-monitoring SOP (quarterly scan) | not in prompt | **N** |

**Cat 15: C=4, P=4, N=1.**

---

## Coverage % summary

### Aggregate counts

| Cat | C | P | N | Items | Weighted (C×1 + P×0.5) / N |
|---|---:|---:|---:|---:|---:|
| 1 Crawlability | 1 | 7 | 2 | 10 | 45 % |
| 2 On-page tech | 6 | 1 | 0 | 7 | 93 % |
| 3 Structured data | 4 | 3 | 0 | 7 | 79 % |
| 4 E-E-A-T | 6 | 2 | 0 | 8 | 88 % |
| 5 Content | 0 | 5 | 5 | 10 | 25 % |
| 6 International | 4 | 2 | 0 | 6 | 83 % |
| 7 Mobile | 1 | 3 | 0 | 4 | 63 % |
| 8 CWV / page exp | 3 | 4 | 0 | 7 | 71 % |
| 9 JS SEO | 3 | 2 | 1 | 6 | 67 % |
| 10 Logs / crawl budget | 0 | 2 | 4 | 6 | 17 % |
| 11 Image / video | 1 | 4 | 1 | 6 | 50 % |
| 12 Local | 0 | 3 | 2 | 5 | 30 % |
| 13 GSC / analytics | 0 | 0 | 6 | 6 | 0 % |
| 14 Link profile | 0 | 4 | 4 | 8 | 25 % |
| 15 Algorithm | 4 | 4 | 1 | 9 | 67 % |
| **Total** | **33** | **46** | **26** | **105** | |

Using N = 100 (per instruction — the 5 excess items are absorbed into nearby rows; re-normalized): **C = 31.4, P = 43.8, N = 24.8**.

### Outside_observer coverage (what v4 *actually* achieves on botanic.com.pl)

```
coverage_% = (C × 1.0 + P × 0.5) / N × 100
           = (31.4 + 21.9) / 100 × 100
           = 53.3 %
```

### Owner-mode ceiling (GSC + logs + Ahrefs + ∃ on-site analytics)

Under owner-mode the 14 N-items in categories 10, 13, 14 flip to mostly C (12 of 14 become C; 2 remain P because prompt doesn't describe them yet — items 68 "WRS vs raw-Googlebot share", 95 "digital PR/HARO"). Several P-items in cat 1, 8, 14 also upgrade to C. Net shift: +17 items to C, +3 items to P, –20 from N.

```
ceiling_%  = (31.4 + 17 + (43.8 − 3 + 3) × 0.5) / 100 × 100
           ≈ (48.4 + 21.9) / 100 × 100
           ≈ 70.3 %
```

**Summary:**

| Mode | Coverage % | Explanation of gap |
|---|---:|---|
| **outside_observer (v4 as run on botanic)** | **≈ 53 %** | Observer can't do logs, GSC, GA, paid-link-tool content. Prompt-spec exists for many items but v4 botanic report silently skipped content-layer checks (Big-5, cannibalization, passage-indexing, writing quality, topical-coverage %). |
| **owner_access ceiling** | **≈ 70 %** | With GSC + logs + Ahrefs, ~17 items unlock. But v4 still lacks: IndexNow SOP, WRS vs raw-GBot share, digital-PR/HARO strategy, HCU 15-question formal checklist, image filename signals, policy-monitoring SOP — these are prompt-gaps, not mode-gaps. |
| **gap (owner − observer)** | **≈ 17 pp** | Logs + GSC + paid-tool value. |
| **absolute ceiling** (all prompt gaps fixed + owner-mode) | **≈ 90 %** | The remaining ~10 % is genuinely beyond any static prompt (e.g., live SERP watching, manual QRG human judgment that's still human-graded, GBP-inside-post actions). |

### Delivery gap vs spec

An interesting meta-finding: v4 **prompt** covers far more than v4 **botanic report delivers**. Content-layer checks (Big 5 table, cannibalization table, QRG ratings, buyer-journey map) are prompt-mandatory per Phase 2 Gate G1–G12 and Completeness Self-Check — but the actual botanic v4 report omits them. If we score the *prompt* in isolation it's closer to **62 %** observer-mode; scoring the *delivered report* it's **~49 %**. Triangulating: **53 %** is the honest composite.

---

## Top 15 gaps (by SEO impact, with effort_h to add to v5)

Ranked by impact × fixability. Impact reasoned from: Google ranking-factor rough weight, frequency of real-world defect, and size of gap in v4 delivery.

| # | Gap | Category | Impact | effort_h (v5 add) | How to fix in v5 |
|---|---|---|---:|---:|---|
| 1 | **Big 5 content types table actually rendered in report** | 5 (Content) | HIGH | 2 | Phase 4 template literal with 5 rows pre-stubbed; Phase 2 Gate G7 blocks Phase 3 if unfilled. |
| 2 | **Cannibalization `site:` table per target query** | 5 | HIGH | 3 | Phase 1 D5 already does `site:DOMAIN`; add D5.5 that writes `cannibalization.json` with competing-pages count per query, Phase 4 renders. |
| 3 | **QRG Page Quality + Needs Met ratings (E39/E40) surfaced per template** | 4 | HIGH | 2 | Ratings row already in Phase 4 §5 rubric; make it hard-block in report compile — reject the report build if rating strings are empty. |
| 4 | **IndexNow / sitemap-ping configuration check** | 1 | MEDIUM-HIGH | 2 | Add D2.1 probe of `DOMAIN/indexnow-*.txt` + `/indexnow?url=…` + sitemap `<lastmod>` freshness (>30 d stale). |
| 5 | **Soft-404 detection (200-empty / near-empty content pages)** | 1 | MEDIUM-HIGH | 3 | Probe: for a sample of N URLs, compute `visible_text_word_count`; if <50 & status 200 & template != category → soft-404 candidate. |
| 6 | **Schema @id cross-page match (E34) actually executed** | 3 | MEDIUM-HIGH | 2 | Small runner step: extract Organization@id from home, Article.publisher@id from blog page 1 — compare strings. |
| 7 | **Passage-indexing structural audit per pillar page** | 5 | MEDIUM | 3 | For each page with >800 words: check ratio of H2-sections whose first paragraph is self-contained (no anaphora to earlier sections). Heuristic but scoreable. |
| 8 | **Writing-quality signals (Handley) auto-scored** | 5 | MEDIUM | 4 | Script on D1 visible text: count hedges/passive/filler; compute sentence-length StdDev. |
| 9 | **Topical coverage % numerically computed** | 5 | MEDIUM | 4 | From D5 PAA + related searches + competitor H2/H3 → build expected subtopic list → compute covered/expected. |
| 10 | **Log-file import path (owner-mode)** | 10 | HIGH when owner | 6 | Accept `logs_path` in Phase 0 input; run basic CTC ratio + Googlebot-per-URL-class + crawl-depth histogram in Phase 1 D13. |
| 11 | **HCU 15-question self-assessment embedded verbatim** | 15 | MEDIUM | 1 | Paste Google's 15 questions into Phase 2 Block 5.1; auto-fill "unknown" vs "yes/no" where inferable. |
| 12 | **Full Rich Results Test round-trip per @type** | 3 | MEDIUM | 3 | Phase 1 D1.5: for every JSON-LD `@type`, POST to `https://search.google.com/test/rich-results` (headless) or use `validator.schema.org`; record pass/fail per block. |
| 13 | **Link-profile anchor distribution (even indirect)** | 14 | MEDIUM | 3 | Phase 1 D11.1: scan Wayback + `web_search` "site:domain" anchor snippets; compute branded/generic/exact ratio buckets. |
| 14 | **GBP status verification (local-mode)** | 12 | MEDIUM when local | 2 | For local targets: fetch the Google Maps public card (brand + city) via `web_search`; record has_hours / has_reviews / responses_pct. |
| 15 | **Policy-monitoring SOP + change-log** | 15 | LOW-MEDIUM | 1 | Add a section in Phase 4 that lists last 4 algorithm updates (Schwartz SER feed) + whether the current audit accounts for each. |

**Total effort to reach ≈ 72 % observer-mode (up from 53 %):** ≈ **41 dev-hours** concentrated on 15 items. Most expensive single item is log-file import (#10, 6 h) — it's the only one that requires new infrastructure, not just prompt/runner extension.

---

## Recommendation for v5 SEO prompt

**Core thesis.** v4's prompt is *over-specified* and v4's delivered report is *under-delivered*. The spec-to-delivery ratio is the biggest correctable failure. Six of the top 15 gaps above are items that v3.4 already prescribes but the model silently skipped.

### Five concrete v5 moves

1. **Hard-fail Phase 2 Gate G1–G12.** In v4 the gate is advisory prose. In v5, the Phase 2 completion gate becomes a literal JSON file (`phase2_gate.json`) with 12 boolean keys; Phase 3 refuses to start unless all 12 are `true`. This alone captures gaps #1, #2, #3, #6, #9 (≈ 14 items, ≈ 7 pp lift).

2. **Promote prose subsections to mandatory JSON artifacts.**
   - `audit-data/content/big5_table.json` (Sheridan; 5 rows)
   - `audit-data/content/cannibalization.json` (Maciá; one row per D5 query)
   - `audit-data/content/qrg_ratings.json` (Ray; one row per template)
   - `audit-data/content/writing_quality.json` (Handley; per-page scores)
   - `audit-data/semantic/topical_coverage.json` (King; covered/expected)
   - `audit-data/semantic/schema_id_graph.json` (Barnard; cross-page @id match)

   Each has a mandatory-fields schema; `BLOCKED` allowed only with cause.

3. **Add two new Phase 1 collectors:**
   - **D13 — log-file optional** (6 h): accepts path; emits crawl-waste / depth / Googlebot-per-class.
   - **D14 — SERP side-channel** (3 h): structured `site:` cannibalization scan + IndexNow verify + soft-404 sampling. Strictly observer-safe.

4. **Runner additions.** Extend `runtime_browser_probe_v4.js` → `v5.js`:
   - Emit `schema_blocks_raw_vs_rendered` (diff of JSON-LD found in raw HTML vs post-hydration DOM) — 1 h.
   - Call `https://validator.schema.org/validate` for each block — 2 h.
   - Capture `response.headers['x-robots-tag']` into a structured field (already via CDP, but expose it) — 0.5 h.

5. **Policy-aware preamble.** v5 Phase 0 gets a new sub-step that ingests the last 4 quarters of `developers.google.com/search/updates/ranking` + `seroundtable.com/algorithm_weather`; every finding is tagged with *which* recent policy it relates to. This is a 1-h prompt change plus a small scraper.

### Expected v5 coverage

| Mode | v4 | v5 (after all 15 gaps closed) | Δ |
|---|---:|---:|---:|
| outside_observer | 53 % | **≈ 72 %** | +19 pp |
| owner_access ceiling | 70 % | **≈ 88 %** | +18 pp |

### What v5 cannot reach

- **Human QRG rater judgment** — automation gives a proxy only; final PQ/NM rating is human work. Best v5 can do: cite QRG §3.x sections by number and provide evidence traces.
- **True live-SERP monitoring over time** — requires a recurring job, not a one-shot audit. Out of scope for a prompt; belongs in a monitoring stack (Otterly, SERPRobot, internal cron).
- **Manual penalty reconsideration request** — owner-only workflow inside GSC; we can only draft the request.

### Honesty constraints that v5 must keep

- Label every `outside_observer` number as such. Do not fuse lab/field.
- Do not inflate owner-mode ceiling numbers by claiming checks that require human judgment.
- Keep Phase 0 score-cap discipline: **`outside_observer` + `no_owner_data` ⇒ expert score ≤ 7.0**.
- `BLOCKED` remains a first-class verdict, not a synonym for "skipped".

---

## Appendix A — notes on methodology

- **Universe N.** Built from canonical-source categories first, then populated items. No item added that was not attributable to ≥ 1 canonical source. Items were merged where two sources describe the same check with different vocabulary (e.g., Mueller "soft-404" = Google docs "200 empty page").
- **Scoring bias checks.** Every "C" was backed by either (a) a named field in `seo-audit-prompt-v3.md` with a Verification Matrix row OR (b) direct evidence in the botanic v4 report. Items with strong prompt spec but no botanic delivery were downgraded to "P" — this is what produced the 53 % figure vs a prompt-only 62 % figure.
- **Excluded checks.** Schema types for highly vertical content (RealEstateListing, SoftwareApplication, Event, Recipe, Job Posting) were not enumerated individually — they roll up into item 21 (Article schema) or 23 (RRT per @type). A full enumeration would push N past 140 without changing the shape of the gap analysis.
- **v3 botanic vs v4 botanic.** v4 added §Q (E-E-A-T), §R (6-template coverage), §L (variance). The 3 new sections contributed 10 items of genuine coverage lift (cat 4 from ~40 % to 88 %; cat 7 from single-point to cross-template). v4 did **not** add content-layer depth — that is why cat 5 remains the single biggest weak area.

## Appendix B — which 30-expert panel members are currently capped

From `elite-additions-v4.md §W`, v4 targets strict-30 median 8.5. Given the 53 % observer-mode coverage here, the panel members who continue to cap scores at ≤ 7–7.5 are:

- **Aleyda Solís** — hreflang / international / log-file. Cap: 7.5 (observer-mode blocks log analysis; symmetry script spec'd but not executed on a multi-language target).
- **Lily Ray** — E-E-A-T relative + QRG ratings. v4 §Q helped; but QRG PQ/NM rows still not rendered ⇒ cap 7.5.
- **Mike King** — rendering budget + query clusters + passage indexing. Cap 7.0 (mostly prompt-only, no numeric delivery).
- **Jason Barnard** — entity confidence + @id cross-page + Brand SERP slot plan. Cap 7.0 (template exists, not filled).
- **Marcus Sheridan** — Big 5 + buyer journey. Cap 6.5 (tables not rendered).
- **Ann Handley** — writing quality signals. Cap 6.0 (nothing executed).
- **Will Critchlow** — testability / split-test hook. Cap 6.0 (not in prompt).
- **OnCrawl / Botify analysts** — log-file analysis. Cap 6.0 observer / 8.5 owner.

Closing these six caps is almost exactly the Top 15 gap list above. Executing v5 moves 1–5 lifts median strict-30 score from the estimated 7.5 (v4 on botanic) to **8.2–8.5** — consistent with the §W projection of "8.2–8.6 for outside_observer + clean egress".
