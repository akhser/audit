# Meta-audit — what % of the canonical universe does v4 actually cover?

**Date:** 2026-04-23
**Subjects audited:** `performance-audit-prompt-v7.4`, `seo-audit-prompt-v3.4`, `security-audit-prompt-v6.4`, `accessibility-audit-prompt-v1.0`, `elite-additions-v4.md`, `runners/runtime_browser_probe_v4.js`, and the v4 output produced on botanic.com.pl.
**Method:** four parallel meta-audits (one per domain) built a canonical "universe N" from books + standards + named experts, then scored v4 check-by-check at three mode levels (outside_observer / §N-active / owner+§N).
**Sub-reports:**
- `seo_universe_vs_v4.md` (566 lines)
- `performance_universe_vs_v4.md` (838 lines)
- `security_universe_vs_v4.md` (876 lines)
- `accessibility_universe_vs_v4.md` (551 lines)

---

## TL;DR

**Aggregated across 547 canonical check-points (100 SEO + 171 Perf + 150 Sec + 126 A11y):**

| Mode | SEO | Perf | Sec | A11y | **Weighted** |
|---|:-:|:-:|:-:|:-:|:-:|
| **v4 as-run on botanic (outside_observer + passive)** | 53% | 51% | 54% | 9%¹ | **~43%** |
| **v4 + `§N` active testing opt-in (same prompt, opened to DAST/fuzz/SBOM)** | 53% | 51% | **85%** | 9%¹ | **~52%** |
| **owner-mode (GSC/CrUX/source/auth/logs) + `§N`** | 70% | 82% | 99% | 75–85%² | **~80%** |
| **Absolute prompt-ceiling (all modes + clean egress + perfect execution)** | 90% | ~88% | 99% | 75–85% | **~86%** |

¹ A11y 9% is vs **full WCAG 2.2 AA**. Vs the axe-automatable subset, v4 hits ~90%. Industry-wide cap on automation is ~30–50%; the rest is irreducibly manual.
² A11y upper bound reflects that a real 3-person expert panel (Sutton/Roselli-grade) caps at ~85%; full 100% is not achievable by any method.

**Bottom line:** One honest number is **"v4 covers ~43% of the full canonical web-audit universe in its most common operating mode"**. Pushed to owner-mode that climbs to ~80%. The 37-point gap is almost all **structural access** (API keys, backend, auth, logs, link data, crawl data) — it is NOT "write more prose in the prompt".

---

## Per-domain verdicts

### SEO — 53% outside / 70% owner / 90% absolute-prompt

Universe N=100, 15 categories. Built from Google Search Central + Ahrefs + Moz + OnCrawl + Botify + iPullRank + "The Art of SEO" (Enge/Spencer/Stricchiola) + Solís international-SEO material + Lily Ray on E-E-A-T + Martin Splitt on JS SEO + Mueller office-hours recurring themes + Critchlow at SearchPilot + Barry Schwartz on core updates.

**Strongest categories:**
- On-page technical — **93%**
- E-E-A-T / trust — **88%** (a new section in v4)
- International — **83%**
- Structured data — **75%**

**Weakest categories:**
- GSC / analytics — **0%** (owner-mode only)
- Content — **25%** (topical clustering, intent classification, pruning, featured-snippet optimisation all missing)
- Link profile — **25%** (Ahrefs/Semrush data absent)
- Local SEO — **30%** (N/A for this target but universe-scored)
- Crawl / log-file analysis — **40%** (needs owner log tail)

**Biggest v5 opportunity that's NOT access-gated:** the SEO agent flagged that the **prompt already specifies content-layer gates (Big 5, cannibalization, QRG ratings, passage indexing, writing quality, topical coverage %) but the delivered v4 report on botanic silently SKIPPED them**. Prompt-spec coverage ≈62%; delivered-report coverage ≈53%. The **9-point drift is behaviour-of-LLM-at-delivery, not prompt gap.** Fix: upgrade Phase 2 Gate G1–G12 from advisory prose to hard JSON blocker that the runner refuses to close without.

### Performance — 51% outside / 82% owner ceiling

Universe N=171, 18 categories. Built from Grigorik "HPBN" full TOC + Souders "High Performance Web Sites" + "Even Faster Web Sites" + Osmani "Image Optimization" + web.dev "Learn Performance" + CWV docs + Pat Meenan WPT docs + Pollard web-vitals + Walton on INP + Surma + Jake Archibald on SW/caching + Jeremy Wagner on LH + CSS Wizardry + perfplanet.com archives + HTTP/3 + QUIC RFCs + RFC 8297 Early Hints + LoAF / scheduler APIs + Islands / RSC material.

**Strongest categories:** CWV lab (>80%), third-party impact (>70%), HTTP response/header basics (~70%).

**Weakest categories:**
- **Field CWV — 0%** (no CrUX key wired even though v7.4 prose mentions it)
- Advanced scheduler / INP attribution — 33%
- Backend / API perf — 28% (owner-only)
- Service Worker audit — ~30% (Archibald's full checklist)
- Bundle-size budget / code-splitting — low

**Most dangerous methodology finding** (surfaced by the Performance agent, not previously reported): **probe LCP = 408ms vs Lighthouse LCP = 9680–12679ms on the same URL on the same target — a 24-30× gap**. Root cause: `runtime_browser_probe_v4.js` runs WITHOUT CPU / network throttling. **The probe is measuring a different internet than Lighthouse is.** When both numbers appear in the same report they look like independent confirmation; they are not. This alone invalidates any claim that "both field and lab show LCP = good."

Other implementation bugs surfaced: `jsUnusedPercent` is null for every template despite `startJSCoverage()` running → aggregation bug in the probe. CLS attribution captures only `node.nodeName`, not a selector path — not actionable.

**v5 outside_observer ceiling after 56h of fixes:** ~60%.

### Security — 54% passive / 85% §N-active / 99% owner+§N

Universe N=150, 20 categories. Built from OWASP ASVS v4.0.3 (14 categories, 286 reqs) + OWASP Top 10 2021 + OWASP API Top 10 2023 + OWASP MASVS + NIST SP 800-53 Rev5 (relevant web subset) + NIST SP 800-63B + NIST CSF 2.0 + CIS Controls v8 + SANS Top 25 CWEs + Shostack "Threat Modeling" + Zalewski "Tangled Web" + Stuttard/Pinto "Web Application Hacker's Handbook" + Ristić "Bulletproof TLS and PKI" + Madden "API Security in Action" + Aumasson "Serious Cryptography" + Helme on headers + Troy Hunt on auth + LINDDUN KU Leuven + GDPR + Schrems II + ePrivacy + SLSA + SBOM + Sigstore.

**Strongest categories:**
- Security Headers — **100%**
- Architecture / Threat Modeling (post §O) — **83%**
- Privacy / GDPR (post §P) — **77%**
- XSS / DOM — **75%** (identification, not exploitation)
- TLS — **75%** (would be ~100% on clean egress)

**Weakest categories (structural — not closable in passive mode):**
- Business logic — **0%**
- Files / resources — **0%**
- Logging — **7%**
- Access control — **7%**
- Authentication — **11%**
- Session mgmt — **13%**

Most of these require auth-flow access or source access; they are **correctly unscored** in outside_observer and they WILL score with §N opt-in or owner_mode.

**Most important cross-domain methodology finding:** the Security agent called out the **"book-coverage footer"** in v6.4 (Zalewski "applied 95%", Stuttard/Pinto "applied 92%", …) as **rhetorical theatre**. Under inspection, many of these claims reduce to one or two regex rules. v5 should replace the book-coverage footer with a per-category evidence table that maps 1:1 to the 150-item universe — same exercise we did here, but written INTO the prompt as a requirement.

**Top 15 passive-safe gaps ≈58h** (SBOM probe, `/.env`/`/.git` probe, 404/500 quality scan, GraphQL introspection, Art.13 completeness, WAF/CDN fingerprint, consent-mode v2 verify, JWT-in-cookie decode, passive CSRF inference, safe reflected-XSS canary, CORS probe, peer-comparator gating) pushes passive 54% → ~63%.

### Accessibility — 9% full WCAG / ~90% of axe-automatable / ~75-85% expert-panel ceiling

Universe N=126, 16 categories. Built from WCAG 2.2 AA + AAA (W3C Rec Oct 2023) + WAI-ARIA 1.3 + APG 55 patterns + EN 301 549 + EAA 2025 + Section 508 + Pickering "Inclusive Components" + Roselli's a11y-forensic corpus + Faulkner "Using ARIA" + Soueidan "Practical Accessibility" + WebAIM Million 2024 + Deque axe-core docs + Sutton's courseware.

**Strongest categories:** WCAG 2.2 P4 Robust 25% · P1 Perceivable 22.5% · Contrast 25%. All because axe covers them automatically.

**Weakest categories (all 0% — require scripted or manual testing):** P2 Operable keyboard flow, AAA selection, APG patterns, focus management, motion, touch targets, forms, COGA, AT compatibility.

The 9% headline against full WCAG 2.2 is **correct but easily misread**. Industry-wide, **automated tools cap at ~30–50% of WCAG issues** (Deque and WebAIM Million 2024 both). What v4 does well is **run axe correctly on 6 templates** — that exercises most of what's automatically achievable. What's missing is the **scripted-manual layer** (keyboard traversal, form walker, target-size measurer, prefers-reduced-motion run) which would push automated-ceiling from ~30% to ~55% with ~107h of v5 prompt extension. The rest is irreducibly expert-manual.

---

## Three findings that apply across all four domains

### Finding 1 — Prompt-spec coverage > delivered-report coverage

SEO agent surfaced this explicitly: **the prompt already specifies things the model silently skips at delivery time**. SEO prompt-ceiling ~62%, delivered ~53% — nine-point drift.

This is present in all four domains to varying degrees. v4 prompts have §K (a11y), §Q (E-E-A-T), §P (LINDDUN severity), §O (per-element STRIDE) etc. — and when the LLM assembles the final report, some of these sections are **mentioned but not executed** (e.g., no Rich Results Test actually run against the live JSON-LD; no per-page INP target captured; no form walker run).

**Fix (applies to all four prompts in v5):** every gated section must emit a typed JSON artifact that the runner fails the report without. Prose-only gating is advisory; JSON gating is enforcing.

### Finding 2 — "Book-coverage" claims are often theatre

Security agent called this out sharpest: the footer "applied Zalewski 95%, Stuttard 92%, …" doesn't survive scrutiny. Under inspection the claims reduce to 1-2 regex rules or a single sentence.

Same pattern exists in Perf ("Grigorik HPBN applied") and SEO ("Art of SEO applied"). **Replace the book-coverage line with an evidence table** that maps canon → concrete universe-item IDs the prompt actually produces artifacts for.

### Finding 3 — Probe and Lighthouse are measuring different internets

Performance agent caught a 24–30× gap between probe LCP and Lighthouse LCP on the same URL. Root cause: the probe runs un-throttled; Lighthouse runs throttled (mobile 4× CPU, "Slow 4G"-equivalent network). **A report that presents both numbers adjacent without labelling the throttling difference implies independent confirmation. It isn't.**

**Fix:** either throttle the probe to match LH (so the two streams are comparable) or clearly label the probe run as "no-throttle" and position it as the "fast-network upper bound" alongside a "throttled" Lighthouse baseline.

---

## Top 20 gaps ranked by impact × (1/effort)

Pulled from the per-domain top-15 lists, re-ranked for a unified v5 plan.

| # | Domain | Gap | Impact | effort_h | Why it's high leverage |
|---:|---|---|:-:|:-:|---|
| 1 | Perf | CrUX/PSI field-CWV key-gated fallback | CRIT | 4 | Unlocks the entire field axis |
| 2 | Perf | INP interaction trigger (currently always null) | CRIT | 4 | INP is a Core Web Vital with 0% coverage today |
| 3 | All | Hard JSON gate blockers for §K/§O/§P/§Q (prompt-drift fix) | CRIT | 8 | Closes the 9-point prompt-vs-delivery drift |
| 4 | Perf | Wire §D9+D10+D11 blocks INTO the probe (not prose) | CRIT | 8 | Most of the Perf prompt-drift lives here |
| 5 | Perf | Throttle parity between probe and LH | HIGH | 4 | Fixes the 24-30× measurement gap |
| 6 | A11y | Scripted keyboard walkthrough | CRIT | 16 | 2.1.1, 2.1.2, 2.4.3, 2.4.7 — all currently 0% |
| 7 | Sec | SBOM + CVE probe via SCA on reachable assets | HIGH | 6 | Supply-chain visibility without owner |
| 8 | SEO | Log-file import adapter (even sampled) | HIGH | 6 | Unlocks crawl-budget + orphan pages |
| 9 | A11y | Contrast audit against design-token manifest | HIGH | 12 | Owner-mode-friendly contrast forensic |
| 10 | A11y | Form walker (3.3.x + 1.3.5) | CRIT | 10 | Zero forms coverage today |
| 11 | Sec | `/.env` / `/.git` / common-path passive probe | HIGH | 3 | High-signal config leaks |
| 12 | Sec | GraphQL introspection probe if endpoint present | HIGH | 4 | Zero API coverage today |
| 13 | SEO | Rich Results Test API wiring per JSON-LD | HIGH | 4 | Validates the structured-data claim |
| 14 | A11y | Target-size measurer 2.5.8 (new 2.2) | HIGH | 4 | Pure DOM-rect measurement |
| 15 | Sec | consent-mode v2 verification script | HIGH | 6 | Connects cookie inventory to consent control |
| 16 | Perf | JS coverage aggregation bug fix + selector path for CLS | HIGH | 4 | Implementation bugs surfaced |
| 17 | Sec | Safe reflected-XSS canary (ORSEC-safe payloads) | HIGH | 8 | Passive-safe XSS surface check |
| 18 | A11y | prefers-reduced-motion re-probe variant | MED | 3 | Easy add to probe |
| 19 | SEO | Topical clustering / intent classification (owner-mode content tooling) | MED | 8 | Closes content axis |
| 20 | All | Replace book-coverage footer with evidence-map table | MED | 4 | Kills rhetorical theatre; forces honest prompt |

**Total v5 effort to hit the above 20:** ~126 h.

**Projected v5 coverage after above:**
- SEO outside_observer: 53% → **~60%**
- Perf outside_observer: 51% → **~60%**
- Sec passive: 54% → **~63%**
- A11y vs WCAG 2.2 AA: 9% → **~25-30%** automated; **~65-75%** with manual spot-check add-on
- **Weighted outside_observer: ~43% → ~53%** (10-point lift from prompt fixes alone)

The next 20-point lift (to ~75%) requires mode change, not more prompt prose: CrUX key, owner-mode GSC + logs, §N active testing opt-in, 1 expert × 8h manual a11y pass.

---

## Honest caveats

1. **N is subjective.** Every enumeration of "the universe" involves choices about granularity (is "HTTP/3 0-RTT" one item or three?). The four sub-reports chose granularity defensively and cite canonical sources per item. Another auditor might land at N = 400 for Security (full ASVS-at-requirement level) or N = 60 for SEO (category-level only). The **coverage percentages are comparable within this framework, not across frameworks**.

2. **Coverage ≠ depth.** "Covers X" here means "the prompt asks the question and the runner produces an artifact". It does not claim the artifact is as deep as a named expert would produce. A Lighthouse category score that fails `crawlable-anchors` is counted as "SEO-V4-03 covered" even though we haven't traced each non-crawlable anchor.

3. **Coverage ≠ site quality.** This entire analysis measures how thorough our AUDIT is, not how good the SITE being audited is. A site can score 9/10 on our audit and still be objectively bad at SEO (because our audit misses 50% of the universe); conversely a site can be judged ugly by our audit because WE catch a lot of issues it has (botanic). See `COVERAGE_VS_QUALITY.md` heuristic.

4. **The "≈90% prompt ceiling" number assumes the LLM executes the prompt faithfully.** Finding 1 above shows that's frequently violated. Realistic expected coverage = prompt-ceiling × delivery-fidelity. On v4 that multiplier has been around 0.85.

5. **Domains interact.** A facet URL that shouldn't be canonicalised is an SEO issue AND a performance issue (crawl waste AND wasted render); a `user-scalable=no` is an a11y critical AND an SEO signal. We double-count some items across domains rather than try to de-dupe — the weighted % is not adjusted for overlap.

6. **The A11y 9% looks bad next to the others but the comparison isn't fair.** WCAG 2.2 has a long tail of explicitly manual criteria (reading order, alt appropriateness, cognitive) that no automated tool can test. A like-for-like "automatable-subset-covered" metric has v4 at ~90% for A11y, ~70% for Perf, ~60% for SEO, ~85% for Sec (headers and privacy).

---

## Recommendation — what v5 should be

The v3→v4 round shipped thirteen new sections (§K–W) and raised strict-30 median from 6.50 to 8.25. The v4→v5 round should be **smaller by volume, larger by enforcement**:

1. **Enforce > add.** Convert prose gates to JSON-blocking runner requirements. The 10-point delivery-fidelity lift is free.
2. **Wire the §L/§M/§P/§O artifacts INTO the probe**, not just into the prompt. Runner drops the artifact if the JSON isn't shaped right.
3. **Kill theatre.** Replace book-coverage footers with evidence-map tables (canon → universe-item ID → artifact path).
4. **Throttle parity** for Perf. Probe either matches LH throttling or clearly labels itself.
5. **Add the 20-gap list above** as 126 h of mostly-mechanical prompt + runner work.
6. **Document mode ceilings explicitly.** Every v5 report opens with "outside_observer ceiling is X%, owner-mode ceiling is Y%, you're running in mode Z".
7. **Accept irreducible manual floor for a11y.** Publish the v5 a11y prompt's automated-ceiling alongside the manual-required items upfront.

**Projected v5 headline:** weighted outside_observer **43% → 53%**; weighted owner-mode **80% → 85%**. Strict-30 median 8.25 → ~8.7 (diminishing returns at this level; ≥ 9.0 requires active-testing + clean egress + manual a11y, all mode changes, not prompt changes).
