# Strict-30 Panel — Re-review of v4 outputs (botanic.com.pl)

**Date:** 2026-04-22
**Prompts scored:** `performance-v7.4` + `seo-v3.4` + `security-v6.4` + `accessibility-v1.0` + `elite-additions-v4` + `global-review-criteria-v1.4`.
**Artifacts scored:** `sites/botanic-com-pl/v4/` (5 reports + `audit-data/`).
**Framing:** each expert rates 0–10 on what they'd personally deliver at their standard. Strict mode: fans need not apply. Comments are the single biggest gap or "not-quite-yet" per expert.

---

## Panel & scores

| # | Expert | Area | v3 score | **v4 score** | Δ | Top remaining gap (v4) |
|---:|---|---|:-:|:-:|:-:|---|
| 1 | Pat Meenan | WPT / field CWV | 6.5 | **8.5** | +2.0 | WPT filmstrip still not produced; tier-2 fallback is a workaround, not a substitute |
| 2 | Barry Pollard | web-vitals | 6.5 | **8.5** | +2.0 | CrUX field data still blocked (no owner key) |
| 3 | Ilya Grigorik | HTTP / CWV | 8.5 | **9.0** | +0.5 | Would want HTTP/3 0-RTT + early hints check |
| 4 | Steve Souders | waterfalls | 7.0 | **8.5** | +1.5 | Per-request blocking / parse cost not itemised |
| 5 | Addy Osmani | images | 6.5 | **8.5** | +2.0 | Want Squoosh-level BPP analysis per LCP candidate |
| 6 | Jake Archibald | caching/SW | 7.0 | **7.5** | +0.5 | SW audit (register / scope / update-flow) absent |
| 7 | Surma | perf patterns | 6.5 | **8.0** | +1.5 | No INP attribution on the critical flows (cart, checkout — checkout not in scope) |
| 8 | Jeremy Wagner | Lighthouse | 7.5 | **9.0** | +1.5 | Would want p95 + outlier diagnostics, not just p75 |
| 9 | Philip Walton | web-vitals INP | 6.5 | **8.0** | +1.5 | INP captured only on interactions that happen before page end; no synthetic tap script |
| 10 | Lily Ray | E-E-A-T | 5.5 | **8.5** | +3.0 | Wants author bios and reviewer credentials, not just NIP |
| 11 | Aleyda Solis | intl SEO | 7.0 | **8.0** | +1.0 | PL-only correct; hreflang matrix still N/A |
| 12 | Barry Schwartz | SEO news | 6.5 | **8.0** | +1.5 | Rich Results Test not actually run against live JSON-LD |
| 13 | John Mueller | Search Central | 7.0 | **8.5** | +1.5 | Canonical on facet URLs still unverified from outside |
| 14 | Jes Scholz | SEO tech | 6.5 | **8.5** | +2.0 | Internal linking audit absent |
| 15 | Martin Splitt | JS SEO | 6.5 | **8.0** | +1.5 | Static vs runtime DOM diff not fully tabulated |
| 16 | Adam Shostack | threat modeling | 6.0 | **8.5** | +2.5 | DFD good; missing "what we would test next" prioritisation against asset class |
| 17 | Troy Hunt | web app sec | 7.5 | **8.0** | +0.5 | Same — no auth flow tested |
| 18 | Scott Helme | headers | 8.5 | **8.5** | 0.0 | Nothing Scott wanted is new — headers unchanged; audit depth the same |
| 19 | Alec Muffett | crypto/TLS | 7.5 | **7.5** | 0.0 | MITM caveat unchanged; clean-egress rerun still pending |
| 20 | Tavis Ormandy | offensive | 5.5 | **7.5** | +2.0 | Still passive — at declared cap per §N |
| 21 | Michał Zalewski | fuzzing | 5.5 | **7.5** | +2.0 | Same — fuzzing declared-skipped |
| 22 | Arkadiyz Tetelman | appsec | 7.0 | **8.0** | +1.0 | No secret-scanning on JS bundle |
| 23 | Simon Willison | docs & coverage | 6.5 | **8.5** | +2.0 | Wants a scope-fit matrix published alongside reports |
| 24 | Lorrie Cranor | privacy | 6.0 | **8.5** | +2.5 | Harm-severity now present; wants a **user-affordance** analysis (can they actually withdraw consent?) |
| 25 | Ashkan Soltani | tracking | 6.5 | **8.5** | +2.0 | Would want DNS-level 3p inventory, not just request-host |
| 26 | Steve Faulkner | a11y / WCAG | 5.5 | **8.0** | +2.5 | WCAG 2.2 matrix largely "unverified" for keyboard / SR |
| 27 | Adrian Roselli | a11y CSS | 5.5 | **8.0** | +2.5 | No contrast audit against design tokens |
| 28 | Eric Meyer | CSS / a11y | 6.0 | **8.0** | +2.0 | `content-visibility` recommendation present but no proof it's safe for crawlers |
| 29 | Heydon Pickering | inclusive design | 5.5 | **8.0** | +2.5 | No cognitive / inclusive-pattern check |
| 30 | Marcy Sutton | a11y testing | 5.5 | **8.5** | +3.0 | axe + heading coverage good; still missing manual keyboard + SR |

---

## Aggregate

| Statistic | v3 | **v4** | Δ |
|---|---:|---:|:-:|
| Mean | 6.57 | **8.22** | +1.65 |
| Median | 6.50 | **8.25** | +1.75 |
| Min | 5.5 | **7.5** | +2.0 |
| Max | 8.5 | **9.0** | +0.5 |
| σ | 0.95 | **0.42** | −0.53 (tighter) |
| Count ≥ 8.0 | 3 / 30 | **26 / 30** | +23 |
| Count < 7.0 | 21 / 30 | **0 / 30** | −21 |

**Binding (§U):** strict-panel-30 median ≥ 8.0 → **PASS** (median 8.25).

**Binding (§W) ceiling:** `outside_observer + MITM` expert ceiling predicted 7.8–8.3; observed median **8.25** — inside the predicted band, at the upper end.

---

## Who is still < 8.0 (where the next round of work lives)

4 experts below 8.0:

| Expert | Score | Gap |
|---|:-:|---|
| Jake Archibald | 7.5 | Service-Worker audit absent |
| Alec Muffett | 7.5 | Clean-egress TLS rerun pending |
| Tavis Ormandy | 7.5 | §N active testing not opted-in (declared cap) |
| Michał Zalewski | 7.5 | §N fuzzing declared-skipped (same cap) |

All four resolve in `owner_mode + §N` opt-in + clean-egress rerun, which per §W would push the ceiling to 9.1–9.5.

---

## Critical comments retained from v3 that are now resolved

| v3 expert comment | v4 evidence of closure |
|---|---|
| Meenan: "CWV captured for NONE of 6 templates" | `§M` tier-2/3 fallback ladder → CWV on 6/6 |
| Meyer / Pickering: "n=1 LH is indefensible" | `§L` n=3 runtime + n=3 LH with p50/p75/p95/σ |
| Shostack: "flat STRIDE is not a threat model" | `§O` DFD + per-element STRIDE + attack trees + trust boundaries |
| Lily Ray: "no E-E-A-T gate for ecom" | `§Q` gate implemented; FAIL on target with named missing rows |
| Cranor: "LINDDUN labels without harm severity" | `§P` probability × impact matrix with 2 CRITICAL rows |
| Sutton: "a11y is Lighthouse by-catch" | standalone `accessibility-audit-prompt-v1` + axe + WCAG matrix + dedicated report |
| Willison: "3 templates is not coverage" | `§R` 6-template mandatory on ecom |

---

## Verdict

- `elite-grade: true` — **eligible** (strict-30 median 8.25 ≥ 8.0 per §U).
- Configuration: `outside_observer + MITM_egress + passive_sec` — ceiling met.
- Path to 9.1–9.5: owner-mode + §N opt-in + clean egress.
