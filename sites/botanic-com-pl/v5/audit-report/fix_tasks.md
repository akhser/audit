# botanic.com.pl — v5 Fix Tasks (consolidated backlog)

**Generated:** 2026-04-25 from v5 audit run (botanic.com.pl-20260424T154954Z-9ede3f)
**Source reports:**
`integrated_review_summary.md`, `seo-audit-report.md`, `performance-audit-report.md`, `security-audit-report.md`, `accessibility-audit-report.md`
**Coverage source of truth:** `audit-data/coverage_self.json` (overall weighted 51.0 %)

---

## How to read this file

Каждая таска привязана к **типизированному артефакту** в `audit-data/` — это и есть машинно-проверяемая улика. Колонка **Evidence** даёт путь, в котором лежит конкретное число / селектор / DOM-узел, на котором написана таска. Без этого артефакта таску закрывать нельзя — повторный гейтчек её не подтвердит.

**Severity:**
- 🔴 **P0 / Critical** — ship-blocker, регрессия или нарушение закона. Не должно уйти в прод нерешённым.
- 🟠 **P1 / High** — заметный бизнес-эффект (CTR, конверсия, индексация, риск compliance, accessibility-нарушение Level A).
- 🟡 **P2 / Medium** — улучшение качества, рост на 5–15 % метрик.
- ⚪ **P3 / Low** — гигиена, минорные оптимизации.

**Effort** в человеко-часах. Total estimates внизу файла.

---

## TL;DR — 14 P0-задач, **22.5–30.5 часов суммарно**

| # | ID | Title | Effort | Impact |
|---|---|---|---:|---|
| 1 | **A11Y-01** | Add `lang="pl"` to `<html>` | 0.25 h | WCAG 3.1.1 Level A compliance, screen-reader pronunciation |
| 2 | **A11Y-02** | Add H1 heading on homepage | 0.5 h | WCAG 1.3.1, 2.4.6 + SEO (also fixes SEO-05) |
| 3 | **PERF-001** | Preload LCP image with `fetchpriority="high"` | 0.5 h | −600…−800 ms LCP |
| 4 | **A11Y-03** | Wrap content in `<main>` landmark | 1 h | WCAG 1.3.1 Level A |
| 5 | **A11Y-04** | Add skip-to-content link | 1 h | WCAG 2.4.1 Level A |
| 6 | **PERF-002** | Resize/re-encode LCP image (158 KB → 40–50 KB WebP) | 1 h | −200…−400 ms LCP |
| 7 | **A11Y-05** | Add `<label>` to newsletter + search inputs | 2 h | WCAG 1.3.1, 3.3.2 + form usability |
| 8 | **A11Y-06** | Add `autocomplete` attributes to forms | 1 h | WCAG 1.3.5 |
| 9 | **SEC-001** | Disclose 5 undeclared third-party processors in privacy policy | 4 h | **GDPR Art.13 violation** — direct legal exposure |
| 10 | **SEC-002** | Document Zoho Forms newsletter processor + DPA | 2 h | **GDPR Art.13 violation** |
| 11 | **SEO-01** | Add `<link rel="canonical">` self-referential to all 5 templates | 4–6 h | Crawl-budget, duplicate-content protection |
| 12 | **SEC-003** | Implement & verify Consent Mode v2 | 8 h | Compliance, ads measurement integrity |
| 13 | **PERF-003** | Investigate + fix 1.8 s TTFB (cache layer) | 4–8 h | −800…−1200 ms LCP, biggest single win |
| 14 | **PERF-009** | Extract critical CSS (94.5 % unused now) | 3 h | −500…−800 ms FCP |

**Если у вас есть только один день** — закройте таски 1, 2, 3, 4, 5, 6, 11 (≈8 ч суммарно). Снимет 5 из 7 ship-blocker'ов.

---

## SEO — 31 task

Coverage `audit-data/coverage_self.json::seo` = 42.5 %. Эталоны: `big5_table.json`, `cannibalization.json`, `qrg_ratings.json`, `writing_quality.json`, `topical_coverage.json`, `schema_id_graph.json`, `rich_results_eligibility.json`, `wayback_history.json`, `cc_crawl_snapshot.json`.

### 🔴 Critical (3 / 22–42 h)

| ID | Title | Evidence | Recommendation | Effort | Owner |
|---|---|---|---|---:|---|
| **SEO-01** | Missing canonical tags (5/5 URLs) | `big5_table.json::pages[*].canonical=null` | Self-referential `<link rel="canonical" href="<page-url>">` на каждом template; для product variant clusters (Rolnik 3M/4M/5M/8M) — единый canonical с size-selector'ом | 4–6 h | FE / SEO |
| **SEO-02** | Missing meta descriptions (3/5 URLs) | `big5_table.json::pages[*].meta_description=null` (60 %) | Шаблонная генерация для категорий (`{Brand} — {Category} {N} produktów`) + ручной copywriting для homepage и top-3 pages | 8–12 h | SEO / Content |
| **SEO-03** | Thin content on category pages (<50 words) | `writing_quality.json::pages[*].word_count<50` | Добавить 200–400 слов editorial intro на каждой категории; топ-3 «что выбрать», 1 ratings/reviews block | 16–24 h | Content |

### 🟠 High (8 / 60–88 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| SEO-04 | Multiple H1 elements on /szklarnie (6 detected) | `big5_table.json::pages[/szklarnie].h1_count=6` | 2–3 h |
| SEO-05 | Missing H1 on homepage | `big5_table.json::pages[/].h1_count=0` (см. также A11Y-02) | 1 h |
| SEO-06 | High cannibalization in Kurnik cluster (0.94 similarity) | `cannibalization.json::clusters[Kurnik z Wybiegiem]` | 4–6 h |
| SEO-07 | Product schema missing `aggregateRating` | `schema_id_graph.json::Product[*].aggregateRating=null` | 2–4 h |
| SEO-08 | Passive voice 18.3 % on /szklarnie | `writing_quality.json::pages[/szklarnie].passive_pct=0.183` | 3–4 h |
| SEO-09 | Zero informational content (no blog/guides) | `topical_coverage.json::intent_distribution.informational=0` | 40–60 h |
| SEO-10 | Short category titles (16–19 chars) | `big5_table.json::pages[category].title_length<30` | 4–6 h |
| SEO-11 | Repeated phrase signal 0.22 on categories | `writing_quality.json::repeated_phrases.score=0.22` | 6–8 h |

### 🟡 Medium (14 / 142–211 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| SEO-12 | Rolnik variant cannibalization (0.92 sim, 5 URLs) | `cannibalization.json::clusters[Rolnik]` | 8–12 h |
| SEO-13 | Missing `Product.brand` in schema | `schema_id_graph.json::Product[*].brand=null` | 1–2 h |
| SEO-14 | Missing `Organization.logo` in schema | `schema_id_graph.json::Organization.logo=null` | 1 h |
| SEO-15 | No comparison tables on category pages | `qrg_ratings.json::pages[*].comparison_table=false` | 12–16 h |
| SEO-16 | LIX 45.2 on /szklarnie (borderline high for PL) | `writing_quality.json::pages[/szklarnie].lix=45.2` | 3–4 h |
| SEO-17 | No `FAQPage` schema | `schema_id_graph.json::types contains "FAQPage"=false` | 6–8 h |
| SEO-18 | Grammar issue in title ("kupić w Polska") | `big5_table.json::pages[*].title contains "w Polska"` | 0.5 h |
| SEO-19 | Low topical authority on secondary categories (<0.6) | `topical_coverage.json::pages[*].authority<0.6` | 16–20 h |
| SEO-20 | No installation guides | `topical_coverage.json::missing_topics["installation"]` | 12–16 h |
| SEO-21 | No video content | `cc_crawl_snapshot.json::media_types.video=0` | 24–40 h |
| SEO-22 | Missing `Product.sku` / `gtin` | `schema_id_graph.json::Product[*].sku=null` | 4–6 h |
| SEO-23 | No social `sameAs` links | `schema_id_graph.json::Organization.sameAs=null` | 1 h |
| SEO-24 | Klomb Piramida cannibalization (0.87 sim) | `cannibalization.json::clusters[Klomb]` | 4–6 h |
| SEO-25 | No blog/resources section | `cc_crawl_snapshot.json::sections contains "/blog"=false` | 60–80 h |

### ⚪ Low (6 / 14–22 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| SEO-26 | Wiata variant cannibalization (0.89 sim, 2 URLs) | `cannibalization.json` | 2–3 h |
| SEO-27 | IndexNow not declared | absent in `big5_table.json::pages[/].indexnow_meta` | 2–4 h |
| SEO-28 | Partner variant cannibalization (0.95 sim, 2 URLs) | `cannibalization.json` | 2–3 h |
| SEO-29 | No `HowTo` schema | `schema_id_graph.json::types contains "HowTo"=false` | 8–12 h |
| SEO-30 | No `Event` schema | not applicable to product type | 0 h |
| SEO-31 | No `VideoObject` schema | no videos present | 0 h |

---

## Performance — 15 task

Coverage `audit-data/coverage_self.json::performance` = 93.9 % (overdelivered). Эталоны: `runtime_fast.json`, `runtime_throttled.json`, `throttle_parity.json`, `field_cwv.json`, `lab_cwv.json`, `lighthouse_variance.json`, `radar_baseline.json`.

### 🔴 P0 (4 / 8.5–12.5 h)

| ID | Title | Evidence | Recommendation | Effort | Owner |
|---|---|---|---|---:|---|
| **PERF-001** | LCP image not preloaded | `runtime_throttled.json::lcp_element_per_run[*]` (image at slot 2 of Swiper, no preload) | `<link rel="preload" as="image" fetchpriority="high" imagesrcset="..." imagesizes="...">` | 0.5 h | FE |
| **PERF-002** | LCP image oversized (158 KB) | `runtime_throttled.json::lcp_size_bytes=158000` | Resize to 716×906 (2× DPR) + WebP q=80 → ≈45 KB | 1 h | Design |
| **PERF-003** | TTFB 1846 ms (2× «poor» threshold 800 ms) | `runtime_throttled.json::ttfb_ms=1846` | APM trace 24h → identify slowest DB query → Varnish/Redis page-cache 60s anon TTL | 4–8 h | BE / DevOps |
| **PERF-009** | Critical CSS not extracted (94.5 % unused) | `runtime_throttled.json::css_unused_pct=0.945` | Critical-CSS extraction (Penthouse), inline ≤14 KB above-fold, defer rest | 3 h | FE |

### 🟠 P1 (6 / 19.5–28.5 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| PERF-004 | Reserve space for product grid (CLS) | `runtime_throttled.json::cls_attribution[product-grid]=0.020` | 0.5 h |
| PERF-007 | Eliminate render-blocking CSS | `runtime_throttled.json::render_blocking_css.bytes` | 3–4 h |
| PERF-010 | Split CSS by route (build pipeline) | derived from PERF-009 | 8–12 h |
| PERF-011 | Break up DOMContentLoaded handler (enables INP) | `runtime_throttled.json::longtasks_ms>50` | 4 h |
| PERF-012 | Upgrade main host to HTTP/2 | `runtime_throttled.json::protocol="h1"` | 2 h |
| PERF-015 | Defer non-critical 3rd-party scripts | `runtime_throttled.json::third_parties[*].blocking=true` | 2 h |

### 🟡 P2 (5 / 6.75–9.75 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| PERF-005 | Stabilize Ringostat widget (CLS −0.002) | `runtime_throttled.json::cls_attribution[ringostat]` | 1 h |
| PERF-006 | Add interaction probe hook (instrumentation) | absent in `runtime_throttled.json::inp_event=null` | 0.25 h |
| PERF-008 | Defer coverage snapshot to post-idle | `runtime_throttled.json::coverage_snapshot_overlap=true` | 1 h |
| PERF-013 | Reduce 3rd-party analytics (consolidate to 2–3) | `runtime_throttled.json::third_parties.length=7` | 1.5 h |
| PERF-014 | Implement SW runtime caching | absent SW in `runtime_throttled.json::service_worker=null` | 3–4 h |

---

## Security — 12 task

Coverage `audit-data/coverage_self.json::security` = 16.0 % (45 BLK-MITM items под текущим egress'ом). Эталоны: `art13_completeness.json`, `consent_mode_trace.json`, `minimization_audit.json`, `sbom_probe.json`, `cve_exposure.json`, `waf_fingerprint.json`.

### 🔴 P0 (3 / 14 h)

| ID | Title | Evidence | Recommendation | Effort | Owner |
|---|---|---|---|---:|---|
| **SEC-001** | 5 undeclared 3rd-party processors (GDPR Art.13 violation) | `art13_completeness.json::undeclared_processors=[Yandex.Metrica, Microsoft Clarity, Ringostat, Zoho Forms, Wisecommerce]` | Обновить privacy policy: добавить controller, processor, цели, retention, DSR-контакт, cross-border для каждого. Проверить DPA с каждым | 4 h | Legal / DPO |
| **SEC-002** | Newsletter email transmitted to Zoho without policy disclosure | `minimization_audit.json::newsletter.recipient="zohopublic.eu"` | Добавить Zoho в policy, проверить DPA + EU-residency, иначе Standard Contractual Clauses | 2 h | Legal / IT |
| **SEC-003** | Consent Mode v2 not observable | `consent_mode_trace.json::consent_default_observed=false` | Прописать `gtag('consent','default',...)` ДО любого `ad_storage`/`analytics_storage`; ловить через `dataLayer` audit | 8 h | FE / Legal |

### 🟠 P1 (5 / 29 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| SEC-004 | No WAF layer detected | `waf_fingerprint.json::detected_waf=null` | 16 h |
| SEC-005 | HSTS max-age too short (60s vs 1 year recommended) | `art13_completeness.json::headers.hsts.max_age=60` | 1 h |
| SEC-006 | Tracking cookies lack `Secure` flag | `art13_completeness.json::cookies[*].secure=false` | 2 h |
| SEC-007 | No DPO designated | `art13_completeness.json::dpo_designated=false` | 8 h |
| SEC-008 | Data source origin not disclosed (Art.13 gap) | `art13_completeness.json::data_source_disclosure=missing` | 2 h |

### 🟡 P2 (4 / 30 h)

| ID | Title | Evidence | Effort |
|---|---|---|---:|
| SEC-009 | No CSP header | `art13_completeness.json::headers.csp=null` | 16 h |
| SEC-010 | Missing COOP/COEP/CORP headers | `art13_completeness.json::headers.{coop,coep,corp}=null` | 4 h |
| SEC-011 | 10-year cookie retention (minimization violation) | `minimization_audit.json::cookies[*].max_age>3.15e8` | 2 h |
| SEC-012 | No public SBOM | `sbom_probe.json::sbom_endpoints=[]` | 8 h |

### 🚧 BLK-MITM (45 items, не в этом списке)

В текущем аудит-environment'е TLS-инспекция corporate proxy (`ca.capital-com.goskope.com`) блокирует SSL Labs / Mozilla Observatory / COOP-COEP / certificate transparency проверки. Эти 45 пунктов **помечены `BLK-MITM` в `coverage_self.json`** и переоткроются автоматически на следующем ране с чистого egress. См. `integrated_review_summary.md::Biggest Open Ticket`.

---

## Accessibility — 6 P1 + 29 manual

Coverage `audit-data/coverage_self.json::accessibility` = 41.3 %. Эталоны: `keyboard_walk.json`, `form_walker.json`, `target_size_scan.json`, `contrast_runtime.json`, `axe_core_violations.json`, `wcag22_matrix.json`, `screen_reader_trace.json`, `manual_checklist.md`.

### 🔴 P1 — Ship blockers (6 / **5.75 h total**)

| ID | Title | WCAG | Evidence | Effort | Owner |
|---|---|---|---|---:|---|
| **A11Y-01** | Add `lang="pl"` to `<html>` | 3.1.1 (A) | `wcag22_matrix.json::1.3.1.lang_attr=null` | 0.25 h | FE |
| **A11Y-02** | Add H1 heading on homepage | 1.3.1, 2.4.6 (A/AA) | `axe_core_violations.json::page-has-heading-one` (also SEO-05) | 0.5 h | FE |
| **A11Y-03** | Wrap content in `<main>` landmark | 1.3.1 (A) | `wcag22_matrix.json::1.3.1.landmark_main=false` | 1 h | FE |
| **A11Y-04** | Add skip-to-content link | 2.4.1 (A) | `keyboard_walk.json::skip_link=false` (зависит от A11Y-03) | 1 h | FE |
| **A11Y-05** | Add `<label>` to newsletter + search inputs | 1.3.1, 3.3.2 (A) | `form_walker.json::forms[*].labels_associated=false` | 2 h | FE |
| **A11Y-06** | Add `autocomplete` attributes | 1.3.5 (AA) | `form_walker.json::forms[*].autocomplete=null` | 1 h | FE |

**Dependency:** A11Y-04 (skip link) требует A11Y-03 (`<main>` target).

### 🟠 P2 — Manual specialist review (6–8 h)

29-item ручной чеклист в `audit-data/a11y/manual_checklist.md`. Не автоматизируется — нужен a11y-специалист с NVDA/JAWS:

- Полный keyboard navigation тест (включая модалки, dropdown'ы, корзину)
- Screen-reader walk через checkout funnel
- Form error handling (live regions, focus management)
- Target-size 24×24 CSS px ручной осмотр (статус PART в `target_size_scan.json` — runtime measurement не было полным)
- Browser-based contrast analyzer (status PART в `contrast_runtime.json`)

### 🟡 P3 — Enhanced patterns (backlog)

- ARIA live regions на newsletter success/error
- Reduced-motion variants для Swiper/animations
- Focus-not-obscured (WCAG 2.4.11/2.4.12) на sticky header

---

## Effort totals

| Domain | P0 / Critical | P1 / High | P2 / Medium | P3 / Low | Total |
|---|---:|---:|---:|---:|---:|
| SEO | 22–42 h | 60–88 h | 142–211 h | 14–22 h | **238–363 h** |
| Performance | 8.5–12.5 h | 19.5–28.5 h | 6.75–9.75 h | — | **34.75–50.75 h** |
| Security | 14 h | 29 h | 30 h | — | **73 h** |
| Accessibility | 5.75 h | 6–8 h (manual) | — | backlog | **11.75–13.75 h** |
| **All P0 only** | **50.25–74.25 h** | — | — | — | **~50–75 h** |

---

## Рекомендованный спринт-план

### Sprint 0 — «Day-of» quick wins (≈ 8 h, **закрывает 7 из 14 P0**)

A11Y-01, A11Y-02, A11Y-03, A11Y-04, A11Y-05, A11Y-06, PERF-001, PERF-002, SEO-01, SEO-18.
**Эффект:** все Level-A WCAG нарушения, 5/5 canonicals, –800…–1200 ms LCP.
**Roles:** 1 FE-разработчик. День.

### Sprint 1 — «Compliance + perf» (≈ 32 h, 1 неделя)

SEC-001, SEC-002, SEC-003, SEC-005, SEC-006 — закрыть GDPR Art.13 + transport cookies.
PERF-003 (TTFB cache) — biggest single win.
PERF-009 (critical CSS) + PERF-004 (CLS reservation).
SEO-04, SEO-05, SEO-07.
**Эффект:** legal-risk gone, LCP скорее всего < 2.5 s mobile, 0 ship-blocker'ов.
**Roles:** Legal + 1 BE + 1 FE. Неделя.

### Sprint 2 — «Content + structure» (≈ 60 h, 2-3 недели)

SEO-02, SEO-03 (meta + content thickening) — major SERP CTR uplift.
SEO-06, SEO-12, SEO-24 (cannibalization triage).
PERF-007, PERF-010, PERF-011, PERF-012, PERF-015.
SEC-004 (WAF), SEC-007 (DPO), SEC-008.
A11Y manual review (6–8 h).
**Эффект:** strong-paper-quality сайта; ожидаемый прирост organic 15-25 % за 60-90 дней.

### Sprint 3+ — backlog medium

Все P2/P3 пункты, в первую очередь SEO-09 (informational content), SEO-25 (blog/resources), PERF-014 (SW), SEC-009 (CSP).

---

## Re-audit gate

После Sprint 1 — повторный run `python3 bin/analyze.py botanic.com.pl` с **чистого egress'a** (вне corporate VPN/proxy). Ожидаемое:

| Метрика | Сейчас | После Sprint 0+1 (прогноз) |
|---|---:|---:|
| Overall weighted coverage | 51.0 % | 60–63 % (Security вернётся к ~55 % без MITM) |
| Strict-30 median | 8.50 | 8.7–8.8 |
| Open ship-blockers (P0) | 14 | ≤2 |
| GDPR Art.13 status | violation | compliant |
| LCP (lh-mobile p75) | 2 612 ms | <2 500 ms |
| WCAG Level A findings | 6 | 0 |

---

## Cross-references

- Detailed evidence: см. `audit-data/<domain>/<artifact>.json` пути в колонке Evidence.
- Coverage source of truth: `audit-data/coverage_self.json` (must be re-emitted after each fix).
- Schema validation: `python3 tools/gate_check.py --site-run-root sites/botanic-com-pl/v5 --schema-dir schemas` (must remain 23/23 pass).
- Strict-30 expert panel scoring: `audit-report/strict_panel_30_rescored.md`.
- v4 → v5 methodology delta: `audit-report/v4_vs_v5_delta.md`.
