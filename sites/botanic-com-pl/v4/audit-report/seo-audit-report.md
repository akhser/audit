# SEO Audit v4 — botanic.com.pl

**Prompt version:** v3.4 (bound by `elite-additions-v4.md` §L §Q §R §S §T)
**Scan date:** 2026-04-22
**Run mode:** `outside_observer` (no GSC / GA / owner access; MITM egress caveat as v3)
**Target type:** `ecommerce_niche_PL` (Polish garden greenhouses, DCSaaS/IAI-Shop)
**Scope-fit:** PASS
**Method changes vs v3:** (Q) E-E-A-T gate added for ecommerce — CRITICAL; (R) 6-template coverage vs 3 in v3; (L) Lighthouse SEO now reported with n=3 variance (stable); (T) per-finding effort_h.

---

## Executive summary

Lighthouse SEO stays at **0.92 mobile / 0.92 desktop** (n=3, σ=0) — same as v3, same single failing audit (`crawlable-anchors`). That number has not changed because it cannot change: it's a heuristic-surface score and it passes most of what it measures. What v3 could not surface, and what v4 explicitly introduces:

1. **§Q E-E-A-T gate — FAIL.** Ecommerce-specific: no `AggregateRating` schema, no NIP / VAT ID visible on home, no trust badges (Ceneo / Opineo / Zaufane Opinie). Polish ecom convention + Google product rich-result eligibility both missed.
2. **§R coverage revealed cross-template h1 problem.** v3 reported h1=0 on home only. v4 scans 6 templates: **h1=0 on 4 of 6** (home_mobile, home_desktop, filtered_category, cart) — it's a template-family issue, not a home-only issue. Only `/szklarnie` (category) and `/pl/p/...` (product) emit h1.
3. **§R filtered-category canonicalization unknown.** Static canonical meta not in the runtime DOM on the filtered URL `/szklarnie/ph/new/d` (facet path); Search Console canonicals cannot be verified from outside. Classic facet-duplication risk.
4. **SEO score is stable but misleading.** 0.92 is the fifth-place scorer out of six major signals we now track. It's not "SEO is fine"; it's "the heuristic audit Lighthouse runs is fine."

Promoted / new v4 findings: **SEO-EEAT-01 / 03 / 04** (E-E-A-T gate fail), **SEO-V4-H1-CROSS** (h1 = template family), **SEO-FACET-DUP** (facet canonicalization), **SEO-V4-RICH-EMPTY** (product rich results ineligibility, follows from missing AggregateRating).

---

## Lighthouse SEO (n=3 variance, §L)

| Form factor | p50 | p75 | min–max | σ | Failing audits |
|---|---:|---:|---|---:|---|
| mobile | 0.92 | 0.92 | 0.92–0.92 | 0.00 | `crawlable-anchors` |
| desktop | 0.92 | 0.92 | 0.92–0.92 | 0.00 | `crawlable-anchors` |

SEO score is **stable** across runs (unlike performance σ≈0.11). Safe to quote a single number.

---

## E-E-A-T gate (§Q, new in v4) — **FAIL**

Per `elite-additions-v4.md §Q` for `ecommerce_niche_PL`: gate evaluates manufacturer/VAT ID, return policy, product+aggregate-rating schema, physical address, trust badges, YMYL adjacency.

| Signal | Present? | Notes |
|---|:-:|---|
| Manufacturer or NIP/VAT ID on home | ❌ | Polish business law expects this in footer |
| REGON | ❌ | nice-to-have |
| KRS | ❌ | ditto |
| Physical address | ✅ | |
| Phone | ✅ | |
| Email | ❌ | only phone + form |
| Return policy link | ✅ | |
| Warranty info | ✅ | |
| Shipping info visible | ✅ | |
| `Organization` JSON-LD | ✅ | home |
| `BreadcrumbList` JSON-LD | ✅ | home |
| `AggregateRating` JSON-LD | ❌ | Product schema not confirmed on home; no ratings markup → no SERP stars |
| `FAQPage` JSON-LD | ❌ | |
| Trust badges (Ceneo / Opineo / Zaufane Opinie) | ❌ | Peer standard on PL market |
| Opening hours in Kontakt | ❌ | |
| Map embed in Kontakt | ❌ | |
| Cookie policy lists all trackers | ❌ (partial) | GA/Yandex/Clarity/FB listed; **retention periods missing**, some trackers possibly unlisted |

**YMYL gradient:** greenhouse installation is **YMYL-adjacent** (structural safety under snow/wind loads). Google applies a moderate-trust burden. The gate FAIL on ecom identity + missing AggregateRating hits both ranking signals and SERP presentation.

**Gate verdict: FAIL.** Per v4 §Q, findings flagged HIGH until fixed; expert Lily Ray would cap the overall SEO expert score ≤ 7.0 without §Q artifacts present.

---

## Cross-template signals (§R)

Per-template runtime DOM signals (post-hydration), 6 URLs × mobile (home also × desktop):

| Template | h1 count | headings depth | Observed issue |
|---|:-:|:-:|---|
| home_mobile | **0** 🔴 | 33 | no h1; heading ladder starts H3 |
| home_desktop | **0** 🔴 | 33 | same |
| category (/szklarnie) | 1 ✅ | normal | (only the first heading's text is empty — needs inspection) |
| filtered_category (/szklarnie/ph/new/d) | **0** 🔴 | n/a | facet page; no h1 to anchor topic |
| product (/pl/p/.../75) | 1 ✅ | normal | |
| cart (/pl/basket) | **0** 🔴 | n/a | less critical SEO-wise (usually noindex) but confirms template family |

**Interpretation.** The h1 is attached to **page-specific content** (category name, product name) but **missing on layouts that don't have such content by default** (home, filtered, cart). v3 treated this as a home-only bug; v4 shows it's how the template family is wired.

---

## Findings v4

### SEO-V4-01 — **HIGH** · E-E-A-T gate FAIL on home

Three gate rows missing (see §Q table above). Rich-result eligibility for product ratings is lost; Polish shoppers cannot verify seller legitimacy at a glance (NIP absent).

- `effort_h`: 6
- `owner_team`: seo + legal (NIP copy) + cms
- Fix: add NIP/VAT ID to footer template; add `<script type="application/ld+json">` carrying `AggregateRating` fed by the opinions module; include Ceneo/Opineo trust widgets (both have official PL certifications).

### SEO-V4-02 — **HIGH** · Missing `<h1>` on 4 of 6 templates (was "1 of 1" in v3)

Evidence: `runtime.h1Count = 0` on home_mobile, home_desktop, filtered_category, cart.

- `effort_h`: 4 (one template-family change — most templates share a layout header)
- `owner_team`: frontend
- Fix: add a semantic H1 slot in the shared layout; per-template override. For home: `<h1>Szklarnie ogrodowe z poliwęglanu od producenta Botanic</h1>`. For filtered: compose from active facets.

### SEO-V4-03 — **MEDIUM** · Lighthouse `crawlable-anchors` fails (unchanged from v3)

Non-crawlable anchors still on mobile + desktop. Unchanged from v3 — no deployment observed.

- `effort_h`: 8
- Fix: replace `href="#"` / `href="javascript:"` nav hooks with real slug URLs + progressive-enhancement click handlers.

### SEO-V4-04 — **MEDIUM** · Filtered-category canonicalization unverified (SEO-FACET-DUP)

Facet URL `/szklarnie/ph/new/d` likely crawlable. No canonical or robots meta observed in the runtime DOM probe. Risk: thin duplicates across facet permutations consume crawl budget and dilute category-page signal. Cannot confirm from outside whether Search Console treats the bare category as canonical.

- `effort_h`: 6
- `owner_team`: seo + frontend
- Fix: emit `<link rel="canonical" href="https://botanic.com.pl/szklarnie/">` on all facet URLs (or a specific subset if owner wants certain facets indexed). Add `<meta name="robots" content="noindex,follow">` on deep facet combinations. If IAI-Shop has a native "facet canonical" setting, use it.

### SEO-V4-05 — **MEDIUM** · No rich-result eligibility without AggregateRating (SEO-V4-RICH-EMPTY)

Follows from SEO-V4-01. Organization+BreadcrumbList schemas present but **product rating markup missing** → SERP listings never get stars. Opinie/reviews keywords present in HTML but are not structured.

- `effort_h`: 5
- Fix: expose the review module data via `AggregateRating` on `/pl/p/<slug>` and propagate to Product category listings on home.

### SEO-V4-06 — **LOW** · 18% of images missing `alt` (unchanged from v3)

148 `<img>` static, 121 with alt. Template-level audit still needed.

- `effort_h`: 8

### SEO-V4-07 — **LOW** · No meta robots, no meta referrer (unchanged from v3)

- `effort_h`: 1

### SEO-V4-08 — **INFO** · Single-locale PL-only (unchanged from v3)

No hreflang; correct for a PL-only seller. Re-evaluate on expansion.

---

## Peer comparison (v4 — expanded with E-E-A-T row)

| Metric | botanic.com.pl | gardenia.pl | garden-point.pl | leroymerlin.pl |
|---|---|---|---|---|
| viewport blocks zoom | **YES** | no | no | no |
| h1 count (home) | **0** | 1 | 0¹ | 1 |
| cookies on landing (v4 p75 desktop) | **30** | n/a² | n/a² | n/a² |
| AggregateRating on product | **no** | owner needed | owner needed | yes (known) |
| NIP/VAT visible | **no** | yes | yes | yes |
| trust badges | **none** | Opineo | none | ceneo |

¹ garden-point.pl serves a minimal shell to unauthenticated crawls.
² v4 re-ran the full cookie inventory only for the target (peer cookie baselines from v3 remain valid).

Botanic is **the only** site in the set missing NIP visibility. On a PL ecom comparison that is the single strongest E-E-A-T differentiator.

---

## Diagram (§S) — heading outline on home (mobile)

```mermaid
graph TD
  A[HTML] --> H3a["(empty H3)"]
  A --> H3b["Opinie klientów"]
  A --> H3c["Szklarnie ogrodowe"]
  A --> H3d["(28 more H3/H4)"]
  note["NO H1 — page starts at H3"]
```

Heading ladder is flat: 33 H3/H4 siblings, zero H1, zero H2. Screen readers cannot announce a top-level section; ranking signals lose their primary on-page anchor.

---

## 90-day priority (v4, with effort_h rollup)

**Week 1 (19 h):**
- SEO-V4-02 h1 across templates (4 h)
- SEO-V4-01 NIP + AggregateRating + trust badges (6 h)
- PERF-V4-cross SEO-V4-04 facet canonical (6 h)
- SEO-V4-07 meta robots/referrer (1 h)
- Re-run Rich Results Test + Lighthouse SEO (2 h)

**Week 2–3 (13 h):**
- SEO-V4-03 crawlable-anchors (8 h)
- SEO-V4-05 AggregateRating feed to product pages (5 h)

**Month 2 (8 h):**
- SEO-V4-06 alt-text template sweep (8 h)

**Target after all above:** Lighthouse SEO ≥ 0.95 on every template; E-E-A-T gate PASS; h1 on every indexable template; Rich Results Test passes for Product + AggregateRating + Breadcrumb on the product template.

---

## Scope limitations (unchanged from v3)

- GSC impressions + CTR + canonicalization confirmation → owner access needed.
- GA traffic attribution → owner access needed.
- Clean-egress rerun for TLS/header cross-check still pending.
