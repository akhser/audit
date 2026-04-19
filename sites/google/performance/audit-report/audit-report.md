# Performance Audit Report — www.google.com (v7.2, 2026-04-19)

## Section 0 — Environment

- Run mode: `outside_observer` (no PSI key, no CrUX key, no GSC/GA).
- PSI anonymous: BLOCKED (Google returned its generic captcha page, not the API response — confirms anonymous rate limit from this egress).
- CrUX anonymous: BLOCKED (key-required).
- WebPageTest public tier: BLOCKED (Cloudflare block page on anonymous endpoint from this corporate egress).
- Local Lighthouse v12: SUCCESS on 4 runs.
- Local TLS/transport observations: MITM-contaminated (Netskope). Independent channel: SSL Labs grade **B**.

Lab performance numbers below are MITM-neutral except for a small TTFB/handshake overhead from the proxy hop. Mobile was throttled via Lighthouse's standard simulated-slow-4G.

## Section 1 — Lab results

| Run | Perf score | FCP ms | LCP ms | TBT ms | CLS | SI ms | TTI ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| home desktop | 0.97 | 790  | 1155 | 0 | 0      | 854  | 1155 |
| home mobile  | 0.82 | 2442 | 3991 | 0 | 0      | 4299 | 3991 |
| prefs desktop| 1.00 | 384  | 384  | 0 | 0      | 384  | 384  |
| prefs mobile | 0.95 | 1699 | 2787 | 0 | 0.0011 | 2663 | 2787 |
| search desktop | — | — | — | — | — | — | — | *BLOCKED: /sorry captcha redirect* |
| search mobile  | — | — | — | — | — | — | — | *BLOCKED: /sorry captcha redirect* |

### Notable

- **Mobile home LCP = 3991ms**, above the 2500ms "Good" threshold.  This is the one number that might correspond to a real-field problem. Without CrUX or PSI field data we cannot confirm whether real-user p75 mobile LCP is actually poor — on a real device with real network, Google's LCP is generally sub-2s.
- **TBT = 0 ms everywhere, CLS = 0 everywhere.** Exemplary. The main thread is essentially idle after load.
- `/search` is unreachable by Lighthouse from this egress because the captcha redirect breaks both simulated and device measurements. This is a *scope* blocker, not a product defect.

## Section 2 — Multi-axis composite

| Axis | Status | Score |
|---|---|---:|
| Field (CrUX/PSI)   | BLOCKED | null |
| Lab (Lighthouse)   | SCORED  | 93 |
| Transport (TLS)    | BLOCKED | null |
| Assets (inventory) | SCORED  | 90 |
| **Overall 0–100**  | **null** | — |

Per the v7.2 / elite-additions-v2 §B.2 rule, `overall_0_100` is `null` when any axis is BLOCKED. Emitting a single "92" would imply confidence we do not have. The prior v7.1 run did exactly that and was correctly flagged by the expert panel.

## Section 3 — Observations by method

- **[GRIGORIK — High Performance Browser Networking]** HTTP/3 is advertised via `Alt-Svc: h3=":443"; ma=2592000`. Not verified in this run (would need h3 client).
- **[SOUDERS — High Performance Web Sites]** Static asset preconnect to `www.gstatic.com` observed in HTML. Inline critical CSS / SVG doodle pattern as expected for the homepage.
- **[OSMANI — Image Optimization]** Not deeply applicable on this shell — doodle is inline. Would need SERP rendering to assess result-thumbnail pipeline; that is `/search`, BLOCKED.
- **[KADLEC — Implementing Responsive Design]** Home page has a mobile-first layout; no observed CLS. Permissions-Policy present (`unload=()`) which helps bfcache eligibility.
- **[MEENAN — WebPageTest methodology]** Blocked. Would have enabled full waterfall + filmstrip.
- **[HOGAN — Designing for Performance]** Perf budget concept is implied by the 253KB gzipped transfer on home; a documented budget would be needed to say whether this is on plan.

## Section 4 — Gaps worth fixing

Caveat: "worth fixing for a typical client" — we are not actually proposing changes to Google's homepage. These are the findings an outside-observer audit *could* surface if the subject were a typical enterprise client with similar posture:

1. **Mobile home LCP 3.99s in Lighthouse's sim-mobile** — investigate whether the real-device field data corroborates. If it does, extract the LCP element and check for preload/priority hints.
2. **/search** not measurable by outside probes — add a synthetic warm-cookie authenticated probe from an allow-listed IP if the product wants lab coverage of the SERP path.
3. **Transport grade B (SSL Labs)** — investigate whether legacy TLS 1.0/1.1 acceptance or absent HSTS on root is the cause; both are defensible choices but cap the grade at B.

## Section 5 — Verdict

`Lab axis: PASS. Field axis: BLOCKED. Transport axis: BLOCKED. Assets axis: PASS.`
**Overall verdict: INCOMPLETE** — not a PASS (two axes BLOCKED), not a FAIL (no axis failed), INCOMPLETE per §8.2 gate logic.

The prior v7.1 run emitted a boolean `Passed: True, min_expert=9.1` despite identical environment blockers. v7.2 fixes the gate semantics so that honest absence of evidence no longer promotes to a synthetic PASS.
