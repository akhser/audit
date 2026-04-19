# botanic.com.pl — Severity Classification

Всего **24 проблемы**, классифицированные по шкале **CRITICAL → VERY LOW**.

Критерии классификации:
- **Severity** — тяжесть самой проблемы (сколько секунд LCP / KB трафика / CWV score она стоит).
- **Frequency** — на скольких страницах проявляется (all / funnel / single).
- **Conversion proximity** — насколько близко к точке конверсии (PDP > category > home).
- **User-tier impact** — страдает ли первый визит, повторный, или оба.
- **Confidence** — насколько уверенно измерено (high / med / low).

Итог: `impact_score = severity × frequency × conversion_proximity × confidence`.

---

## 🔴 CRITICAL (score ≥ 9) — блокируют первое впечатление и конверсию

### C1. Gigantic unsized hero banner on homepage (4.02 MB JPEG)
- **Файл:** `userdata/public/news/images/58.jpg` — 4 022 KB, без `srcset`/`sizes`/`fetchpriority`, без WebP-альтернативы.
- **Измеренный урон:** мобильный LCP на home **26.6 s**, из которых ~8–15 s относятся именно к этому одному файлу.
- **Частота:** все визиты homepage, cold + warm (для cold — полный урон).
- **Уверенность:** high (Lighthouse `network-requests` + прямая проверка размера).
- **Пользовательский сегмент:** любой mobile-пользователь, особенно на 3G/4G.

### C2. Mobile LCP > 17 seconds на всех трёх ключевых страницах
- **Измерение:** home 26.6 s, category 17.3 s, **product 45.2 s**.
- «Poor» порог Google CWV = 4.0 s. То есть сайт проваливается в **5×–11× хуже** «poor».
- **Это следствие** проблем C1, C3, C4, H1, H2, H3, H5 в сумме — отдельная строка нужна, потому что это непосредственно то, что снижает ранжирование в Google и конверсию.
- **Частота:** 100 % мобильных сессий.
- **Уверенность:** high (Lighthouse mobile 4G throttled × 3 URL).

### C3. Product page main-thread = 24.2 s work
- **Измерение:** `mainthread-work-breakdown` на PDP = 24.2 s, из них 4.7 s JS bootup, плюс две LoAF с `blockingDuration` 320 ms и 249 ms.
- **Страница максимальной конверсионной ценности** — именно здесь пользователь принимает решение «купить».
- **Частота:** все PDP.
- **Уверенность:** high (и Lighthouse, и LoAF API согласны).

### C4. Six overlapping GTM/gtag bundles (~850 KB gzip на странице)
- **Бандлы:** `GTM-5KCPK6FS` + `G-59ZWDP9ZH4` (дважды: `cx=c&gtm=…` и `l=dataLayer`) + `G-3Q5ZV276CY` + `AW-16606992802` — шесть отдельных загрузок.
- **Измеренный урон:** Lighthouse `unused-javascript` показывает **4.83 s** wall-clock savings на home только за счёт этого стека; на PDP — **5.79 s**.
- **Частота:** все страницы, все визиты.
- **Уверенность:** high.
- **Классический признак:** два агентства параллельно установили GA4 + Google Ads через свои GTM.

---

## 🟠 HIGH (score 6–8) — существенно ухудшают UX, но сайт функционирует

### H1. reCAPTCHA v3 eagerly loaded on every PDP (361 KB)
- `gstatic.com/recaptcha/…/recaptcha__en.js` загружается при открытии PDP, хотя форма «задать вопрос / отзыв» ещё не тронута. 162 KB из них Lighthouse помечает как unused.
- **Починка:** import-on-interaction (`focusin` / `pointerdown` на форме).
- **Частота:** все PDP.
- **Уверенность:** high.

### H2. Category desktop CLS = 0.674 (2.7× «poor» threshold)
- Layout-shifts audit указывает: `div.wrap > div.main > div.innermain > div` (поздняя инъекция grid) + `div.rngst_phone_button` (Ringostat плавающий виджет).
- Мобильный CLS на категории = 0.09 (на грани).
- **Частота:** все desktop-сессии на category.
- **Уверенность:** high.

### H3. HTTP/1.1 only (no H2, no H3, no Alt-Svc)
- `nextHopProtocol = http/1.1`. На 99–217 ресурсах на страницу это 6-connection-per-origin bottleneck; каждая дополнительная css/js/image ждёт свободного сокета.
- **Эффект:** LCP +1–3 s на mobile поверх всего остального.
- **Частота:** 100 % визитов.
- **Уверенность:** high.
- **Решается:** тикет в DCSaaS/IdoSell поддержку.

### H4. Ringostat script on every page (144 KB, 74% unused)
- Call-tracking виджет нужен для подмены номеров — не нужен до первого взаимодействия пользователя со страницей.
- **Починка:** `requestIdleCallback` или первый `scroll`.
- **Уверенность:** high.

### H5. `main.89d7…min.js` — 67% unused bytes
- 257 KB сжатого theme-core бандла, на home используется только 33%, на PDP 37%.
- Проблема архитектуры webpack-сборки темы: всё в одном чанке.
- **Починка:** route-shaped splits (`main.home.js`, `main.category.js`, `main.product.js`).
- **Уверенность:** high.

### H6. user.js blocking 91–320 ms on interactions
- `skins/user/rwd_shoper_15/js/user.js?sci=` — кастомный файл мерчанта, держит main-thread 91 ms (category) и 249 ms (PDP user-callback), 320 ms (PDP event-listener в `main.min.js` функция `B`).
- **Это INP hazard** — каждое нажатие/тап блокирует отклик.
- **Уверенность:** high.

---

## 🟡 MEDIUM (score 3–5) — заметные, но не блокирующие

### M1. Service Worker — naive CacheFirst, no `response.ok` check, global `v2` cache
- Написан вручную (не Workbox), без precache-manifest, без expiration, без SWR, без HTML-navigation cache.
- **Риск:** cache-poisoning при 5xx ответе; нет offline fallback.
- **Упущенная выгода:** repeat-visit LCP можно было бы снизить ещё на 0.5–1.5 s.
- **Уверенность:** high (прочитан полный текст `sw.js`).

### M2. No Speculation Rules API
- Чистая funnel home → category → PDP с стабильными URL-паттернами — идеальный кандидат для `prerender on hover`. Абсолютно не используется.
- **Эффект починки:** category → PDP становится «мгновенной» навигацией.
- **Уверенность:** high.

### M3. Yandex Metrica loaded for Polish audience (97 KB)
- Для польского рынка базовая аналитика = GA + Matomo; Yandex Metrica обычно ставят по инерции или ради Yandex.Direct в РФ.
- **Вопрос бизнесу:** «используем ли данные?» Если нет — снять.
- **Уверенность:** medium (нужен бизнес-контекст).

### M4. No modulepreload, no prefetch, no rel=preload for critical hero
- `<link rel="preload">` × 5 присутствует, но не для hero banner и не для критического CSS. `modulepreload` и `prefetch` не используются вообще.
- **Уверенность:** high.

### M5. 6 iframes on product page
- Галерея/встройки на PDP создают 6 iframe'ов (Common Ninja, Zoho form, YouTube preview и др.). Каждый iframe — отдельный render context.
- **Починка:** `loading="lazy"` на iframe (Chrome 77+), или facade-паттерн.
- **Уверенность:** high.

### M6. MS Clarity + GA4 + Yandex + Ringostat = 4 session-recording/analytics stacks
- Они **не** дублируют функционал полностью, но каждая поднимает свой MutationObserver и DOM-listener. Суммарное давление на INP значительно.
- **Уверенность:** medium (прямой corr с INP не измерен, но архитектурно предсказуем).

---

## 🟢 LOW (score 2) — косметика и readiness для будущего

### L1. HSTS `max-age=60` (должно быть 31536000)
- Практически функционально-эквивалентно отсутствию HSTS. Любой возвратный визит за пределами 60 с кеша падает в HTTP-first.
- **Починка:** одна строка в админке.
- **Уверенность:** high.

### L2. No 103 Early Hints
- TTFB уже 50 ms, Early Hints дал бы ещё 100–300 ms на preload-окне.
- Требует поддержки DCSaaS — провайдерский вопрос.
- **Уверенность:** high.

### L3. 0-RTT / TLS early-data disabled
- `Early data was not sent` в probe. Возвратные пользователи теряют 1 RTT на handshake.
- Требует replay-safe handler-policy на origin.
- **Уверенность:** high.

### L4. No View Transitions API
- Для back-nav категория ↔ PDP. Bfcache уже работает — добавить VT CSS было бы приятным UX-полированием.
- **Уверенность:** high.

### L5. Zoho Forms, Comfino BNPL, WiseCommerce loaded eagerly
- 0 B transfer (cached) на повторных визитах, но на cold каждый добавляет 650–950 ms network stall на setup.
- **Уверенность:** medium.

### L6. No `fetchpriority` hints
- Hero banner не помечен `fetchpriority="high"`, below-fold bannery не помечены `low`. Бесплатный выигрыш на Chrome 101+.
- **Уверенность:** high.

---

## ⚪ VERY LOW (score ≤ 1) — observational, не требуют немедленного действия

### VL1. No ECH (Encrypted Client Hello) in DNS HTTPS RR
- Privacy / SNI-leak baseline для 2026. Не влияет на perf измеримо.
- **Уверенность:** high.

### VL2. `cdnjs.cloudflare.com` + `cdn.jsdelivr.net` mixed CDN usage
- Swiper из cdnjs + одна библиотека из jsdelivr. Дополнительный DNS + TLS на каждый CDN. Маржинально.
- **Уверенность:** high.

### VL3. No View Transitions CSS / scheduler.yield / requestIdleCallback tokens
- Никаких современных API 2024–2026. Это не баг, а упущение — никакого urgency.
- **Уверенность:** high.

---

## Свод — Problems by Tier

| Tier         | Count | Что объединяет                                                        |
|--------------|------:|-----------------------------------------------------------------------|
| 🔴 CRITICAL  | 4     | Single-handedly provoke LCP > 17 s on mobile; hit every session.      |
| 🟠 HIGH      | 6     | Add seconds or big CLS; each affects the funnel or repeat visits.     |
| 🟡 MEDIUM    | 6     | Measurable, but already past main LCP bar when Tier 0+1 applied.      |
| 🟢 LOW       | 6     | Config/readiness — minutes-to-hours of effort each, modest wins.      |
| ⚪ VERY LOW  | 3     | Observational; future-polish only.                                    |
| **Total**    | **25**|                                                                       |

---

## Матрица «Severity × Effort»

```
         │ minutes     │ hours         │ days           │ weeks
─────────┼─────────────┼───────────────┼────────────────┼──────────
CRITICAL │             │ C1 C4         │ C3             │ C2 (сум)
HIGH     │ L1          │ H1 H4         │ H2 H3† H5      │
MEDIUM   │             │ M2 M4 M6      │ M1 M3 M5       │
LOW      │ L1 L6       │ L5            │ L2‡ L3‡ L4     │
VERY LOW │             │               │ VL1 VL2 VL3    │
```
† H3 (HTTP/2) — provider-gated, effort = 1 h filing + wait.
‡ L2 / L3 (Early Hints, 0-RTT) — provider-gated.

---

## Рекомендованный порядок работы

1. **Сразу** (день 1–7): C1, C4, H1, H2, H4, L1 — all content/GTM/config, one sprint.
2. **После стабилизации CWV** (неделя 2–4): C3, H3, H5, H6, M1, M2.
3. **Backlog** (месяц 2+): всё остальное, начиная с M3, L2, L3, L4.

Tier-0 (первый пункт) один закрывает ≈ 70% измеренного урона.
