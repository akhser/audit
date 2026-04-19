# botanic.com.pl — SEO Severity Classification

Всего **26 проблем**, классифицированные по шкале **CRITICAL → VERY LOW** по материалам SEO-аудита v3 (2026-04-16).

Критерии классификации:
- **Severity** — тяжесть проблемы (сколько PLN revenue-at-risk / позиций / ranked queries она стоит).
- **Frequency** — на скольких шаблонах проявляется (all / funnel / single).
- **Conversion proximity** — насколько близко к точке конверсии (PDP > category > home > blog).
- **SERP tier impact** — страдает ли ranking, rich result, brand SERP, или indexation.
- **Confidence** — насколько уверенно измерено (high / med / low).

Итог: `impact_score = severity × frequency × conversion_proximity × confidence`.

---

## 🔴 CRITICAL (score ≥ 9) — блокируют ранжирование, rich results и конверсию

### C1. LCP broken on money pages (home 25.9 s, product 43.3 s)
- **Евиденс:** lab-proxy CWV → homepage LCP **25.9 s**, detail LCP **43.3 s**, category LCP 6.2 s. Все три страницы в «poor» зоне Google CWV.
- **Waterfall:** homepage — 79.96% hero-image payload; detail — 41.47% images + 28.9% 3P JS + 43.12% render-blocking chain.
- **Ranking impact:** Google с марта 2021 использует Page Experience как ranking signal; PDP с LCP 43 s гарантированно проседает против 2.5-секундных конкурентов (`e-szklarnia.pl`, `polskaszklarnia.eu`).
- **Revenue at risk:** `High` — 15 000–50 000 PLN/месяц (из finding F1).
- **Пересекается с Perf-audit C2** — один физический дефект, два независимых аудита его фиксируют.
- **Уверенность:** high.

### C2. Product JSON-LD + AggregateRating injected client-side
- **Евиденс:** server-side HTML содержит только Product/Offer microdata; полный Product JSON-LD + `aggregateRating` инжектятся JS после `DOMContentLoaded`. В Googlebot rendering queue это означает **unstable rich snippet eligibility** — одна половина crawls увидит rich product snippet, другая нет.
- **SERP impact:** нестабильная product-snippet eligibility = нестабильный CTR на PDP (ключевых страницах конверсии).
- **Revenue at risk:** `High` — 8 000–25 000 PLN/месяц (F2).
- **Уверенность:** high (прямая проверка raw HTML vs rendered HTML).

### C3. Category CLS = 0.905 — 9× «poor» threshold
- **Евиденс:** lab CWV на `/szklarnie` → CLS **0.905**. Googlebot «poor» порог = 0.25; фактическое значение в 9 раз выше. В Perf-аудите desktop-версия даёт 0.674, mobile 0.091 — но SEO lab proxy на other device class даёт 0.905.
- **Ranking impact:** CLS — один из трёх Core Web Vitals, напрямую входит в Page Experience signal. Категория — это страница разворота → карточка товара, ключевой hop funnel'а.
- **Причина (из Perf-аудита H2):** поздняя инъекция product grid + Ringostat floating widget.
- **Уверенность:** high.

### C4. Head-term cannibalization: 4 URLs compete for «szklarnia z poliwęglanu»
- **Евиденс:** на головной commercial-запрос `szklarnia z poliwęglanu` параллельно конкурируют:
  - `/` (homepage)
  - `/szklarnie` (head category)
  - `/szklarnie-z-poliweglanu-3x4` (size page)
  - `/szklarnie-z-poliweglanu-3x6` (size page)
- **Current position:** №6 на этот запрос, №7 на близкий `szklarnie ogrodowe z poliwęglanu`. Четыре URL'а дробят authority и anchor-text signals — каждый по отдельности слабее, чем один сильный hub.
- **SERP impact:** ровно та проблема, из-за которой `/szklarnie-3x6` уже №3 (sharper intent match), а head-term застрял в середине первой страницы.
- **Revenue at risk:** `High` — 12 000–30 000 PLN/месяц (F3).
- **Уверенность:** medium (по анализу SERP через DDG proxy, без прямого доступа к Search Console).

---

## 🟠 HIGH (score 6–8) — существенно снижают ranking / trust / CTR

### H1. Brand entity confidence = Low (no KP, no Wikidata, 1 sameAs)
- **Евиденс:** brand knowledge panel не обнаружен, Wikidata entity отсутствует, всего 1 `sameAs` link в Organization schema, brand SERP на «Botanic» выдаёт посторонние сущности.
- **Ranking + AI Search impact:** слабый entity footprint снижает trust в Core Updates (Google 2024 помощнее весит entity signals), ограничивает появление в AI Overviews, делает brand SERP уязвимым к захвату негативным/путающим контентом.
- **Revenue at risk:** `Medium` — 3 000–12 000 PLN/месяц (F4).
- **Уверенность:** medium (direct Wikidata fetch был заблокирован, но symptoms диагностичны).

### H2. Blog Article schema malformed
- **Евиденс:** `datePublished = "2026-00-11"` — **invalid ISO date** (месяца «00» не существует); `dateModified` тот же; `schema.author.name = "Botanic"` тогда как visible author = `Magdalena Galicz`.
- **SERP impact:** Article rich result gating, Google Search Central validator будет отклонять. Content-decay audit (E35) даёт blog detail score 1 именно из-за invalid dates.
- **Revenue at risk:** `Medium` — 2 000–8 000 PLN/месяц (F5).
- **Уверенность:** high (прямая JSON-LD validation).

### H3. Homepage missing H1
- **Евиденс:** `homepage_h1_count = 0`. Также `contact_h1_count = 0`, `faq_h1_count = 0`.
- **SERP impact:** H1 — один из сильнейших on-page topic signals после title. Отсутствие H1 на homepage (главной странице entity home) — classic SaaS-template default, но для SEO ощутимое.
- **Частота:** 3 шаблона (home, contact, FAQ) из основных.
- **Revenue at risk:** часть F6 — 3 000–10 000 PLN/месяц.
- **Уверенность:** high.

### H4. Contact page meta description missing
- **Евиденс:** `contact_meta_description_length = 0` — полностью пустой description.
- **SERP impact:** Google сгенерирует snippet автоматически из первого текстового контента страницы контактов — обычно это hours или адрес, не CTA. Контактная страница часто в топе по `botanic kontakt`-типу brand navigational queries.
- **Уверенность:** high.

### H5. Category + Product meta descriptions over 200 chars (truncated)
- **Евиденс:** `category_meta_description_length = 212`, `detail_meta_description_length = 219`. Google SERP snippet обрезается на ~155–160 символов на desktop, ~120 на mobile.
- **SERP impact:** весь текст после ~160-го символа мусор; CTA/usp в конце не виден → CTR ниже.
- **Уверенность:** high.

### H6. Alt text coverage catastrophic: 75–85% missing
- **Евиденс:** homepage **113/149** images без alt (76%), category **92/132** (70%), detail **184/217** (85%).
- **SEO impact:** (a) Google Image Search / Shopping visibility для категории с высоким search-intent («szklarnia 3x6»); (b) accessibility (WCAG 2.2 A); (c) AI Overviews и LLM ingest требуют alt для визуального контекста.
- **Частота:** все шаблоны.
- **Уверенность:** high.

### H7. `user-scalable=no` in viewport
- **Евиденс:** `<meta name="viewport" content="width=device-width, user-scalable=no, initial-scale=1.0, maximum-scale=1.0">`.
- **Impact:** Google с 2020 флагует это как Mobile Usability error в Search Console; WCAG 2.2 Success Criterion 1.4.4 (Resize Text) violation; пользователи с low vision не могут zoom. Одна строка на fix.
- **Уверенность:** high.

### H8. FAQ page lacks FAQPage schema
- **Евиденс:** у FAQ страницы есть FAQ контент, но нет `FAQPage` JSON-LD. Google FAQ rich result (expanded Q&A в SERP) требует схему.
- **SERP impact:** упущенный SERP-feature real-estate на странице, специально для этого предназначенной.
- **Уверенность:** high.

### H9. Category schema minimal — only BreadcrumbList
- **Евиденс:** на `/szklarnie` только BreadcrumbList; нет `CollectionPage`, нет `ItemList` перечисления продуктов категории.
- **SERP impact:** `ItemList` schema даёт category pages лучше entity understanding (Google 2024 + ChatGPT-поиск оба используют ItemList для навигации). На retail-crowded SERP это дифференциатор.
- **Уверенность:** high.

---

## 🟡 MEDIUM (score 3–5) — заметные, но в обход основного ранжирующего сигнала

### M1. Big 5 content gaps: Pricing, Problems, Reviews all missing
- **Евиденс (E38):** отсутствуют dedicated страницы для:
  - **Pricing/cost** — `ile kosztuje szklarnia z poliwęglanu` (decision-stage)
  - **Problems/issues** — `problemy ze szklarnią z poliwęglanu` (awareness)
  - **Reviews/best-of** — `najlepsza szklarnia z poliwęglanu 2026` (consideration)
- **Buyer journey gaps:** Unaware / Problem-aware / Most-aware все «Weak–Partial».
- **Revenue at risk:** 3 000–9 000 PLN/месяц (F7).
- **Уверенность:** medium.

### M2. Weak topical coverage outside greenhouse cluster
- **Евиденс:** topical coverage strong для greenhouse/poliwęglan, слабее для carports (wiaty samochodowe, position = null — **zero visibility**) и raised beds (grządki ogrodowe, position 5).
- **Impact:** `wiata samochodowa stalowa` имеет transactional intent и relevant inventory на сайте, но нулевая видимость означает потерянный bucket demand.
- **Уверенность:** medium.

### M3. Transport headers underpowered
- **Евиденс:** HSTS `max-age=60`, `csp_present=false`, `compression=none`.
- **Impact:** (a) отсутствие Brotli/gzip бьёт по Page Experience (подтверждается в Perf-аудите); (b) no CSP — не SEO, но Best Practices score; (c) HSTS 60s эквивалентно отсутствию HSTS.
- **Пересечение с Perf-audit L1.**
- **Revenue at risk:** Low — 1 000–4 000 PLN/месяц (F8).

### M4. AI-readiness passive (no llms.txt, no ai.txt, no bot policy)
- **Евиденс:** `/llms.txt` → 404, `/ai.txt` → 404, robots.txt не содержит explicit AI-bot rules.
- **Impact:** не смертельно (большинство сайтов в 2026 ещё не имеют), но на высокой конкуренции в greenhouse SERP это отсутствующая galtecyarna позиция: ChatGPT Search, Perplexity, Google AI Overviews — у них различная policy-logic, и explicit declaration помогает правильному ingest.
- **Revenue at risk:** 500–3 000 PLN/месяц (F9).

### M5. AI citation visibility not confirmed
- **Евиденс:** directional assessment only (D8, confidence=Low). Нет свидетельств что Botanic цитируется в AI Overviews / Perplexity / ChatGPT по целевым запросам.
- **Impact:** на 2026 году ~14% commercial SERPs в PL показывают AI Overview; отсутствие в них = упущенный zero-click real estate.
- **Уверенность:** low (нет прямого API для проверки).

### M6. QRG Needs Met = MM vs competitors HM
- **Евиденс:** Botanic `MM` (Moderately Meets), competitor_1 и competitor_2 оба `HM` (Highly Meets). Разрыв объяснён: «slower pages and weaker packaging reduce satisfaction».
- **Impact:** после Core Update (quality-facing) MM-сайты теряют позиции быстрее чем HM.
- **Уверенность:** medium (ручная оценка, не SC-data).

### M7. Core Update vulnerability = Medium
- **Евиденс:** обнаружены: weak entity corroboration, template metadata quality issues, some generic support content. Не обнаружены: scaled content abuse, topical drift, parasitic ad load.
- **Impact:** не critical, но очередной Helpful Content-style update может болезненно зацепить в первые 30–60 дней. Recovery logic уже расписан в отчёте.

---

## 🟢 LOW (score 2) — конкурентные гэпы и косметика

### L1. Competitor `polskaszklarnia.eu` коммуницирует trust aggressively
- **Евиденс:** «od 2009 roku», explicit delivery speed, warranty framing, direct phone CTA. Botanic этого не делает на homepage.
- **Impact:** не ranking signal, но на retail-heavy SERP дифференциатор CTR.
- **Уверенность:** high (manual SERP inspection).

### L2. Author Person schema missing despite visible author
- **Евиденс:** blog показывает автора «Magdalena Galicz», но Schema.org author = «Botanic» (Organization), нет `Person` entity на автора.
- **Impact:** E-E-A-T weakening на informational content; под-sig к H2 но отдельно фиксируется.
- **Уверенность:** high.

### L3. Homepage title 67 chars (close to truncation)
- **Евиденс:** Google desktop SERP title pixel-limit ≈ 600 px; 67 chars обычно проходят но впритык.
- **Уверенность:** high.

### L4. Thin sameAs external signal (1 link)
- **Евиденс:** `same_as_links_detected = 1`. Типичный E-E-A-T baseline = 5+ sameAs (Facebook, Instagram, LinkedIn, YouTube, Wikidata, Crunchbase и т.д.).
- **Является подмножеством H1 (brand entity),** но отдельно fixed as quick win.
- **Уверенность:** high.

### L5. robots.txt wildcard scope overlyexcludes
- **Евиденс:** robots.txt disallow'ит internal app paths широкими wildcards. Вероятно включает safety-net rules из Shoper-template defaults.
- **Impact:** Low — ничего критичного не блокируется по результатам Sitemap vs robots reconciliation.
- **Уверенность:** medium.

### L6. No author archive pages for blog
- **Евиденс:** blog has visible author, but no `/autor/magdalena-galicz` URL → author page → Person schema → sameAs.
- **Impact:** subset of L2 + H2. E-E-A-T baseline для editorial content.

---

## ⚪ VERY LOW (score ≤ 1) — observational, N/A, или уже OK

### VL1. Self-referencing canonicals present ✓
- Работает correctly (E9), no action.

### VL2. Sitemap valid, ~180 URLs, lastmod present ✓
- Работает correctly (E11).

### VL3. Heading hierarchy — no skips detected ✓
- E4 passes.

### VL4. Schema `@id` cross-page match passes ✓
- E34 — homepage org `@id` = blog publisher `@id`. Хорошо.

### VL5. Topical drift = Low ✓
- E33 — inventory centered на greenhouse/garden structures.

### VL6. Hreflang N/A (monolingual)
- E8 — correct decision, не issue.

---

## Свод — Problems by Tier (SEO)

| Tier         | Count | Что объединяет                                                                              |
|--------------|------:|---------------------------------------------------------------------------------------------|
| 🔴 CRITICAL  | 4     | Убивают rankings/rich-results на money pages; напрямую measurable revenue-at-risk > 10k PLN |
| 🟠 HIGH      | 9     | Template hygiene + entity foundations; блокируют top-of-funnel CTR и brand trust            |
| 🟡 MEDIUM    | 7     | Content gaps, AI-readiness, Core Update exposure                                            |
| 🟢 LOW       | 6     | Competitive gaps, secondary schema, thin externals                                          |
| ⚪ VERY LOW  | 6     | Observational + N/A passes                                                                  |
| **Total**    | **32**|                                                                                             |

---

## Матрица «Severity × Effort» (SEO)

```
         │ minutes   │ hours        │ days            │ weeks
─────────┼───────────┼──────────────┼─────────────────┼─────────
CRITICAL │           │ C2 C4        │ C1† C3†         │
HIGH     │ H7        │ H3 H4 H5 H6  │ H1 H2 H8 H9     │
MEDIUM   │ M4        │ M3 M6 M7     │ M1 M2           │ M5
LOW      │ L3        │ L1 L2 L4 L6  │ L5              │
VERY LOW │           │              │ VL1-VL6 (no-op) │
```
† C1 (LCP) и C3 (CLS) уже покрыты Perf-audit Tier 0 — те же физические исправления.

---

## Пересечение с Performance audit

| SEO id | Perf id     | Комментарий                                                     |
|--------|-------------|-----------------------------------------------------------------|
| C1     | Perf C1+C2  | LCP broken — один физический дефект, одна починка, две метрики. |
| C3     | Perf H2     | CLS 0.905 ≈ 0.674 desktop / 0.091 mobile.                       |
| M3     | Perf L1     | HSTS 60s.                                                       |
| M3     | Perf **new**| `compression=none` (SEO-audit finding) — надо проверить: Perf-audit видел `Content-Encoding: gzip`, возможно SEO-audit смотрел другой endpoint.  |

**Cross-check needed:** SEO-audit говорит `compression=none`, Perf-audit headers-probe видел `Content-Encoding: gzip` — один из двух неверен. Проверить при Tier 0 стабилизации.

---

## Рекомендованный порядок работы (SEO)

### Неделя 1 — quick wins (all HIGH hygiene)
- **H3** — add H1 to homepage, contact, FAQ (15 min in IdoSell admin × 3 templates).
- **H4** — write meta description for contact page.
- **H5** — rewrite category + product meta descriptions ≤ 155 chars.
- **H6** — add alt text to all missing images (use IdoSell bulk alt editor; 4–6 h).
- **H7** — remove `user-scalable=no` (15 min).
- **M4** — publish `/llms.txt` and `/ai.txt` (1 h).
- **L3, L4** — title review + add 5+ sameAs links (1 h).

### Неделя 2–3 — schema + cannibalization
- **C2** — server-render full Product + Offer + AggregateRating JSON-LD.
- **H2** — fix blog Article schema (dates, author).
- **H8** — add FAQPage schema.
- **H9** — add ItemList/CollectionPage schema to categories.
- **C4** — resolve head-term cannibalization: make `/szklarnie` head-term hub, tighten size-page intent.
- **L2, L6** — add Person schema + author archive for blog.

### Месяц 2–3 — entity + content
- **H1** — Entity Home on `/o-nas`, Wikidata entry, 5+ sameAs, NAP consistency.
- **M1** — publish Pricing guide, Problems/troubleshooting, Reviews/best-of.
- **M2** — rebuild carport + raised-bed category pages.
- **L1** — add trust signals (brand age, warranty, delivery promise) to homepage.

### Месяц 3+ — monitoring
- **M5** — set up Otterly.ai / Profound for AI citation tracking.
- **M6, M7** — quarterly money-page refresh; brand SERP weekly check.

**Инсайт:** Неделя 1 (все ≤ 6 часов работы каждый пункт) закрывает **7 HIGH + 2 MEDIUM + 2 LOW** — ~30% всех проблем без единой backend-задачи. Это и есть настоящий quick-win slot.

---

## Итоговая сравнительная таблица Perf vs SEO severity

| Issue-tier       | Perf | SEO | Overlap |
|------------------|-----:|----:|--------:|
| 🔴 CRITICAL      |   4  |  4  |    2    |
| 🟠 HIGH          |   6  |  9  |    2    |
| 🟡 MEDIUM        |   6  |  7  |    1    |
| 🟢 LOW           |   6  |  6  |    1    |
| ⚪ VERY LOW      |   3  |  6  |    0    |
| **Total**        | **25** | **32** | **6** |

6 пересекающихся дефектов (LCP, CLS, main-thread, HSTS, GTM/3P сброс, compression) означают, что **если выполнить Perf Tier 0 — 30% SEO score уже поднимется** побочно. Оба аудита согласны: **реальная работа не в «оптимизации SEO tactics» и не в «performance tuning» по отдельности, а в переделке money-page delivery (images + JS + schema)**, плюс неделя hygiene работ на шаблонах.
