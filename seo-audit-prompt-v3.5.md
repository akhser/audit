# SEO Audit System v3.5 — v5 Delta over v3.4

> **Binding:** This prompt is a **minor bump of `seo-audit-prompt-v3.md`** and
> inherits **everything** from that file verbatim (Phase 0 / 1 / 2 / 3 / 4, the
> Entity Strategy Roadmap, the QRG rating requirement, the Big 5 table, the
> Schema @id connectivity gate, the Verification Matrix, E-E-A-T, filtered-
> listing canonicalization, peer-comparison chart, §R template coverage, §T
> finding-quality fields, etc.). Read v3 first; then apply the deltas below.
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
> silently drops it**. See §AA of `elite-additions-v5.md` for the whitelist.
>
> **Global gates:** This prompt MUST also satisfy
> `./global-review-criteria-v1.5.md` (mode + sources declaration, coverage-self
> row, strict-panel cite rule) and `./elite-additions-v5.md` (§X gate blockers,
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
| D-3.5-13 | §3.5-W | v5 SEO ceiling statement |

---

## §3.5-Mode — Mode + Open-Sources Declaration Block

Every `audit-report.md` produced by this prompt MUST open with the block below.
It is the single source of truth for every downstream integrity check — the
strict panel, `coverage_self.json` weighting, book-coverage rows, and the
"No coverage claim above X%" rules in §7 of `global-review-criteria-v1.5.md`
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
by `runtime_browser_probe_v5.js` — see the `page.evaluate` JSON-LD extractor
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
`elite-additions-v5.md`) keyed on canonical sources ↔ universe items ↔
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

Every gate file MUST carry `schema_version: "v5.0"`, ISO-8601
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
  --prompt seo-audit-prompt-v3.5.md
```

Under the hood this script MUST:

1. Emit `audit-data/mode_declaration.json` first.
2. Run the unified probe (`runners/runtime_browser_probe_v5.js`) — supplies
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

## §3.5-W — v5 SEO ceiling statement

v5 SEO weighted coverage (from `coverage_self.json` on a reference site in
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
