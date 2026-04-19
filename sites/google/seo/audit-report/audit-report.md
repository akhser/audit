# SEO Audit Report — www.google.com (v3.2, 2026-04-19)

## Section 0 — Scope

**Run mode: `outside_observer`.** We have no GSC, no GA, no server logs. We have the public HTML, headers, robots, sitemap, and peer-category comparison against Bing, DuckDuckGo, and Yandex.

**Target type: `search_engine`.** Conventional SEO-indexation logic is inverted for this target. Google is not a tenant in a discovery graph — Google *is* the discovery graph. Classical canonical/hreflang/indexation questions therefore map poorly. The useful comparison is against peer search engines whose homepages face the same strategic choices.

**`/search` surface BLOCKED:** returns a 90KB JS-only shell to non-browser clients and redirects headless probes to /sorry captcha. Out-of-scope for this run.

**Self-referential:** auditing Google is a competitor-audits-incumbent exercise. Findings framed accordingly — not as "things to fix" but as "things that are observable-signal gaps relative to peer baseline."

## Section 1 — Competitor-normalized signal table

| Signal | Google | Bing | DuckDuckGo | Yandex | Peer median |
|---|:---:|:---:|:---:|:---:|:---:|
| meta description    | ✗ | ✓ | ✓ | ✓ | ✓ |
| canonical link      | ✗ | ✗ | ✓ | ✗ | ✗ |
| og:title            | ✗ | trivial | ✓ | ✓ | ✓ |
| og:image            | ✗ | ✓ | ✓ | ✓ | ✓ |
| twitter:card        | ✗ | ✗ | ✓ | ✗ | ✗ |
| viewport meta       | ✗ | ✓ | ✓ | ✗ | ✓ |
| JSON-LD             | 0 | 0 | 0 | 0 | 0 |
| hreflang count      | 0 | 0 | 38 | 11 | 5.5 |
| h1 count            | 1 | 1 | 2 | 0 | 1 |
| lang attr on html   | pl | pl | en-US | en | — |

**Google is the lowest of the four on observable-SEO-signal density.** This is strategic, not accidental.

## Section 2 — Findings

### SEO-OBS-01  No OG tags on homepage  — Strategic gap

Result: when google.com is shared on Slack / Facebook / LinkedIn / Discord, the unfurled preview uses defaults (URL + favicon + nothing else). Peers (Bing, DDG, Yandex) render richer social cards.

Severity for Google: LOW (the google.com link is rarely shared). Severity if this finding were on a client site: HIGH.

### SEO-OBS-02  No meta description  — Strategic gap

When peer search engines (Bing, DDG, Yandex) render a result for "Google" their snippet is constructed by their own algorithms from observable text. Lack of a meta description means the snippet quality is fully outsourced to the indexer. For Google itself this is fine (their brand-SERP slot is a Knowledge Panel). For a client this would be a clear defect.

### SEO-OBS-03  No viewport meta on homepage  — SURPRISING

None of `<meta name="viewport">` was observed. Mobile adaptation is CSS + UA-sniff only. Bing and DuckDuckGo both declare viewport; Yandex does not. This is likely deliberate (Google's UA-sniff machinery is more capable than most) but it is a departure from modern best-practice.

### SEO-OBS-04  Regional variant exposes egress location

`<html lang="pl">` on home, `<html lang="en-PL">` on /search and /preferences despite `hl=en`. The server decided Polish UI based on IP geolocation — user agent + cookies + accept-language were overridden. This is a product choice (geolocation wins over accept-language) but for an SEO audit it means that *what the observer saw* is not *what the audit intended*; a clean-egress rerun from a US IP would show different values.

### SEO-OBS-05  Hreflang not declared  — Peer divergence

DDG declares 38 hreflang alternates; Yandex declares 11. Google declares 0 — relying on server-side geo dispatch (e.g. google.com → google.pl). Declarative hreflang is more robust for: crawlers that don't geolocate (LLM crawlers, archive-grade crawlers), and for accessibility tools. Google's choice is defensible but is the outlier.

### SEO-OBS-06  robots.txt forbids most bot-specific crawlers from /search

`robots.txt` (observed, 6.5KB) explicitly forbids Googlebot from `/search`, `/sorry`, `/imgres`, and many other paths. AI bots (GPTBot, ClaudeBot, PerplexityBot, CCBot, Google-Extended) fall through to the catch-all `User-agent: *` rule, which similarly excludes `/search`. Peer category: Bing, DDG, Yandex all also exclude their own `/search` in robots.txt — parity.

### SEO-OBS-07  sitemap.xml exists but is product-family index, not homepage sitemap

`https://www.google.com/sitemap.xml` returns a sitemap *index* (1.8KB) pointing to product family sitemaps — not a standard URL sitemap. This is consistent with the "Google is the graph" posture.

## Section 3 — Per-book coverage

| Book | Applied | Evidence |
|---|---|---|
| Enge/Spencer/Stricchiola/Fishkin — Art of SEO | 70% | Peer comparison methodology applied; entity-graph inversion noted |
| Eli Schwartz — Product-Led SEO | 25% | Not deeply applicable to a homepage that IS the product |
| Jason Barnard — Brand SERPs | 60% | Brand SERP owned via Knowledge Panel (external knowledge, not measurable from this egress) |
| Mike King — Science of SEO | 55% | Rendering/budget not measurable on /search (blocked) |
| Dixon Jones — Entity SEO | 70% | Entity strategy inverted: Google is the entity graph |
| Cindy Krum — Mobile Marketing | 40% | Viewport meta absence flagged; beyond that, mobile-entity depth requires /search |

## Section 4 — Verdict

**Verdict: `ENV_UNFIT`** (new v1.2 state) — the target-type/run-mode combination (search_engine × outside_observer × no-server-logs) means a conventional SEO scorecard is not meaningful. Peer-comparison findings above are the best we can do.

The prior v3.1 run said `PASS (SEO-INCOMPLETE)` which was closer to the truth than a boolean PASS but lacked the peer comparison that v3.2 now forces. The v3.2 output is strictly richer — we know *where Google differs from peers*, not just that Google is hard to audit.

## Appendix — Observable signal gap summary

Google is the **most minimalist** public search engine homepage in terms of declarative SEO signals. For Google itself this is consistent with its market position. For a client at the Google tier, we would flag:

1. No OG/Twitter social cards (share-preview quality).
2. No meta description (outsourced snippet quality).
3. No viewport meta (mobile-rendering brittleness on non-Chromium UAs).
4. No declarative hreflang (IP-geo dispatch only).
