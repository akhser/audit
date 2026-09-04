# Integrated Review Summary — botanic.com.pl

**Run ID:** `botanic.com.pl-20260904T181904Z-606101` · **Date:** 2026-09-04
**Mode:** outside_observer · **Sources:** open_internet_only · **Egress:** clean (no MITM detected — Shoper's own `Shoper DV TLS G2 R34 CA`, confirmed independently by the performance, security and SEO domains)

This is the first full run of the **v1** methodology on botanic.com.pl — the consolidated
pipeline that replaced the old v2–v5 elite-additions lineage and the split
base+delta prompt files with one self-contained spec per domain
(`performance-audit-prompt-v1.md`, `security-audit-prompt-v1.md`,
`seo-audit-prompt-v1.md`, `accessibility-audit-prompt-v1.md`, plus
`elite-additions-v1.md` and `global-review-criteria-v1.md`). Phase 1
(`scripts/run_audit.sh` — real Playwright runtime probes + open-sources
fetchers) ran once as the deterministic runner; the four domains then ran as
**parallel Claude subagents** (the pipeline's normal `claude -p` subprocess
step was unavailable in this environment, so each domain ran as an
independent Task agent given the same prompt contract) against the shared
`sites/botanic-com-pl/v1/` evidence tree, followed by `tools/coverage_self_emit.py`
and `tools/gate_check.py` to close the run. Results are saved under
`sites/botanic-com-pl/v1/`, separate from the `rerun-2026-08-07/` run kept as
the prior reference point.

**Gate status: `tools/gate_check.py --mode outside_observer --check-evidence-map` → 23/23 gates pass, 0 failures.** Every one of the four domain reports carries a §Z evidence map with ≥ 6 canon-source rows, and none of the six mandatory `security/*.json`, nine `seo/*.json`, four `a11y/*.json`, or two `perf/*.json` gate artifacts remain in their Phase-1 `BLK-PASS` placeholder state.

---

## Top-line coverage

| Domain | Weighted coverage | FULL | PART | BLK-OWNER | NONE | / universe N |
|---|---:|---:|---:|---:|---:|---:|
| Performance | 97.4%¹ | 162 | 9 | 0 | 0 | 171 |
| SEO | 50.5% | 47 | 7 | 15 | 31 | 100 |
| Security | 16.3% | 24 | 0 | 38 | 87 | 150 |
| Accessibility | 100.0%¹ | 126 | 0 | 0 | 0 | 126 |
| **Overall (weighted)** | **67.2%** | — | — | — | — | 547 |

¹ **Read this before trusting the number.** `coverage_self_emit.py`'s per-item detection is a coarse existence check ("did the domain's gate artifacts get written and are they non-empty?"), not a per-item verification of depth. Both the performance and accessibility analysts flagged this explicitly and independently in their own reports:

- **Performance** built its own auditor-recomputed table (18 categories, weighted item-by-item against what evidence is actually on disk) and got **≈50%**, not 97.4% — the gap is entirely explained by single-URL/single-form-factor scope (no ≥3-page × 2-form-factor matrix), no independent Lighthouse-CLI cross-check, and several structurally-unmeasurable items (JS coverage, header-dependent checks) that the mechanical heuristic can't distinguish from "fully covered."
- **Accessibility** scored 100% only because all ten `a11y/*.json` artifacts now exist and are non-empty — the domain's own gate verdict on the *content* of that evidence is **`FAIL`** (see below). Existence of evidence and quality of what the evidence shows are two different axes, and 100% coverage next to a failing gate is exactly the discrepancy this run's own methodology is designed to surface, not hide.

For reference, the prior run (`rerun-2026-08-07`, same v1-lineage methodology, one generation back) landed at 50.5% weighted overall. This run's mechanical 67.2% is higher, but given the caveat above, the more honest read is that **performance and SEO delivered genuinely deeper evidence this run** (both domains populated previously-stubbed artifacts with real per-item data, e.g. performance's `lighthouse_variance.json`, SEO's nine `seo/*.json` gates), while **security's 16.3% is the most trustworthy of the four numbers as-is** — it is dominated by legitimate `BLK-OWNER` (infrastructure/code-access items no outside-observer pass can reach) rather than heuristic inflation.

---

## The eight findings that matter most

Ranked by business/legal impact, not by domain:

1. **[Security, HIGH] Consent Mode is declared `denied` but ads/analytics fire before consent anyway.** A typo in the site's GTM container ID (a leading space) silently breaks the platform-managed, consent-aware integration; the fix was a second, unconditional, hard-coded `gtag()`/Meta-pixel call added directly to the page with no consent gate. A real GDPR Art. 7 / ePrivacy Art. 5(3) exposure — the banner and the network traffic disagree, verified on all 3 sampled templates via a live Playwright trace.

2. **[Cross-domain: Security + Performance] The same broken GTM container is both a legal risk and a performance cost.** Because the native container fails, the site now loads **four separate Google-tag properties in parallel** (two distinct GA4 IDs, one Ads conversion ID, one dead GTM loader) — 345 ms of attributed script time, 26% of all captured long-animation-frame duration this run. One root cause, one fix (correct the container-ID typo, remove the duplicate hard-coded tags), two categories of finding resolved at once.

3. **[Performance, P0] LCP is Poor (6 396 ms p75 throttled) and looks execution-gated, not network-bound.** The hero image is already a modern, reasonably-sized WebP (71 KB) — the 31× gap between clean and throttled LCP points at the image request being queued behind ~2.2 s of main-thread work from the storefront's own JS bundle, not a transfer problem. Fixing the image-loading path (eager load outside the carousel's JS-gated mount) is the single highest-leverage lab-performance fix identified.

4. **[Accessibility, gate-failing] 247 of 319 keyboard focus stops (77%) have no visible focus indicator**, on all 10 templates audited — a single global `outline: none` CSS reset with no `:focus-visible` replacement. Combined with 233/449 (52%) interactive targets under the WCAG 2.2 24×24px minimum (86% of those concentrated in one footer link-list pattern) and 31 icon-only links with no accessible name (header Kontakt/Zaloguj/Koszyk + footer icons), these three each resolve with one shared-component fix apiece — none require a per-page pass.

5. **[SEO, Critical] The homepage's only `<h1>` is the empty-shopping-cart string** ("Twój koszyk jest pusty."), not any brand/topic heading — confirmed in raw HTML, and 8 of 11 sampled pages carry 2–4 `<h1>`s from the same cart-widget bleed-through. This is the same heading-structure area accessibility's `page-has-heading-one` (home) and `heading-order` findings independently flag — two domains converging on the same template defect from different evidence paths (SEO: wrong content; accessibility: no live `<h1>` at scan time, a plausible carousel-timing race).

6. **[Security, MEDIUM] No security response headers at all** — Mozilla Observatory grade F/0: no CSP, no X-Frame-Options, no SRI, and an `Strict-Transport-Security: max-age=60` that is 60 **seconds**, not 6 months. No CDN/WAF sits in front of the origin to compensate. SEO's own header spot-check independently corroborates the same 60-second HSTS value.

7. **[SEO, High] Product JSON-LD is fragmented across up to 17 `<script>` blocks sharing one relative, non-dereferenceable `@id`,** and the organization node's `@id` is an opaque hex string rather than a URI — parses fine today (0 validator errors) but the entity graph never connects into something a Knowledge Graph or cross-page reference can anchor to. A platform/theme-level fix, not a per-page one.

8. **[Accessibility, P0] 3 body-copy text nodes fail WCAG contrast** (2.52:1 and a marginal 4.49:1 against a 4.5:1 minimum) — all one shared "light gray metadata text" pattern (date stamps, an "Opcjonalne" form hint), recurring identically across the home and blog templates. One CSS token change closes all three instances.

**One clear positive, worth stating as prominently as the findings above:** Product/Offer/price/availability/SKU schema is server-rendered in raw HTML, not injected by client-side JS — this specifically avoids the AUTO-CRITICAL severity escalation the SEO spec mandates for JS-only e-commerce schema, and `robots.txt` deliberately allows AI-answer-citation bots (Perplexity, ChatGPT-User, Claude-*) while blocking AI-*training* bots (GPTBot, ClaudeBot, CCBot) — a genuinely current, deliberate 2026-era policy choice, not a template default. Keyboard skip-links, full landmark coverage, and 200%-text-resize reflow are also honored cleanly on all 10 accessibility templates.

---

## Cross-domain corroboration (independent signals agreeing)

- **Platform identification, 3-for-3:** performance, security, and SEO each independently fingerprinted the **Shoper SaaS platform** via the same TLS certificate issuer (`Shoper DV TLS G2 R34 CA`) and `/userdata/public/…`/`/application/assets/storefront/` asset paths — a consistent, corroborated environmental fact, not an assumption carried from one domain to the next.
- **HSTS misconfiguration, 2-for-2:** security's full header audit and SEO's incidental header spot-check both independently observed `max-age=60`.
- **Heading-structure defect, 2-for-2:** SEO (wrong H1 content) and accessibility (`page-has-heading-one` / `heading-order` failures) both flag the homepage/shared-template heading outline from different tooling, converging on the same area of the page.

---

## What this run could not verify (stated once, not repeated per domain)

All four domains ran **outside_observer / open_internet_only**, no `--allow-active-testing`: no form was submitted, no account created, no order placed, no injection/introspection/config-leak probing performed. Concretely out of scope this cycle: field CWV (PSI unkeyed quota exhausted, confirmed via two independent live retries), a multi-URL/multi-form-factor performance matrix (homepage only), competitor benchmarking (all four domains), GSC/analytics-verified SEO signals, the real checkout/payment flow (blocked behind an empty-cart state this passive run intentionally did not change), and any code-level or infrastructure-level security check that requires owner access (dominant driver of security's 87 `NONE` rows). None of these are silently assumed — each domain report names them explicitly in its own "not run this cycle" section.

---

## Recommended next step

Two small pipeline fixes surfaced by this run, worth closing before the next site-run rather than treating as one-off report footnotes:

1. `universe/detection_rules.json` needs real per-item recipes for the performance domain (currently falls back to the coarse existence-check default, which is what produced the misleading 97.4%/100% mechanical numbers above).
2. `coverage_self.json` is a Phase-1 artifact that predates the domain agents' real evidence and is only re-emitted once, after all four finish — by design, per this run's working rules — but it means anyone reading `coverage_self.json` in isolation without also reading the four analyst reports' own §0 coverage-integrity notes will see an optimistic, partially stale picture. This integrated summary exists precisely to close that gap.
