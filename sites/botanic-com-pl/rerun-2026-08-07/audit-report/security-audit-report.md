# Security Audit Report — botanic.com.pl

**Run ID:** botanic.com.pl-20260807T155802Z-65a076
**Date:** 2026-08-07 · **Mode:** outside_observer · **Sources:** open_internet_only · **Egress:** clean
**Spec:** security-audit-prompt-v6.5.md · **Coverage:** 16.7% weighted (25/150 FULL, 51 BLK-OWNER, 74 NONE)

## Executive summary

**Mozilla Observatory grade: F (score 0/100), unchanged since the 2026-04-21 baseline scan** — 3.5 months
with zero movement on response-header security posture. HSTS is present but functionally useless
(`max-age=60`, i.e. 60 seconds). No Content-Security-Policy, no Permissions-Policy, no X-Frame-Options.
TLS itself is strong (SSL Labs grade **A** on both origin IPs). Google Consent Mode v2 defaults are correctly
set to `denied` pre-interaction — but GA4 network activity was observed firing anyway before any consent
update, a nuance worth investigating (see §3).

## 1. Response-header posture (Mozilla Observatory v2, live scan)

| Site | Grade | Score | Tests passed |
|---|---|---:|---|
| **botanic.com.pl (target)** | **F** | 0 | 6/10 |
| garden-point.pl (peer) | F | 0 | 4/10 |
| gardenia.pl (peer) | D- | 25 | 5/10 |
| leroymerlin.pl (peer) | D+ | 40 | 5/10 |

The target's own scan history (`observatory_botanic.json`) shows an identical **F(0)** result on 2026-04-21 —
the same grade this run reproduced 3.5 months later. No regression, but also no remediation.

Missing/weak headers observed directly on the live response:
- `content-security-policy`: **not implemented**
- `permissions-policy`: not present
- `x-frame-options`: not present
- `strict-transport-security`: present but `max-age=60` — below any meaningful threshold (should be
  ≥ 31536000 / 1 year with `preload` once verified safe)
- `x-content-type-options: nosniff` — present (good)
- `x-xss-protection: 1; mode=block` — present (legacy header, harmless but obsolete; CSP is the real mitigation)

## 2. TLS

SSL Labs (`ssllabs_botanic.json`, live assessment, `status: READY`): **Grade A** on both resolved endpoints
(77.79.221.151, 77.79.221.183). No BEAST/Heartbleed/POODLE flags surfaced in the summary response. This is a
genuinely strong result and stands in contrast to the header-hardening gap above — TLS transport is solid,
application-layer response hardening is not.

`crt.sh` (CT-log enumeration) returned `HTTP 404` at request time — not independently retried; recorded as
unavailable rather than guessed.

## 3. Consent Mode v2 (real runtime capture, Playwright `dataLayer.push` interception)

Captured on 2 templates (home, product) before any user interaction with the consent widget:

- `default` event fires **before** any `update` — correct sequencing.
- Default values: `ad_storage: denied`, `analytics_storage: denied`, `ad_user_data: denied`,
  `ad_personalization: denied` — **all four correctly default to denied**, which is the compliant baseline.
- **However:** network requests matching Google's GA4 collect endpoint (`google-analytics.com/g/collect`)
  and Google Ads/DoubleClick domains were observed firing **before** any consent `update` event, on both
  templates tested.

This is not necessarily a violation on its own — GA4's Consent Mode "cookieless pings" are a known, documented
Google behavior that can fire even under `denied` state (anonymized modeled pings, not user-identifying hits)
— but it was **not independently verified which kind of request this was** (a real collect payload vs. a
consent-mode ping). This is flagged as a `review`, not a confirmed violation, and is exactly the kind of item
that needs a payload-level inspection (out of scope for a passive network-URL-pattern match) before being
escalated. The consent-accept button itself was not successfully triggered by this probe (selector guesses
didn't match the live widget), so the *post-consent* `update` event lifecycle was not captured this run.

## 4. GDPR Art.13 privacy-notice completeness

Parsed directly from the live `/polityka-prywatnosci` page (122KB of real text, not a summary):

| Element | Present | Evidence |
|---|---|---|
| Controller identity | ✅ | "BOTANIC S.C., ul. Usługowa 33, 15-521 Zaścianki (Białystok), NIP 9662185546, REGON 526871549" |
| Controller contact | ✅ | botanic.agro@gmail.com + postal address |
| DPO contact | ❌ | No "Inspektor Ochrony Danych" / IOD mention anywhere in the policy |
| Purposes of processing | ✅ | Full table: order fulfilment, support, reviews, accounting, newsletter, analytics, marketing |
| Legal basis | ✅ | Each purpose cites Art. 6(1)(a)/(b)/(c)/(f) RODO explicitly |
| Recipients of data | ✅ (medium confidence) | Załącznik 1 names Google Analytics, Google Ads, Shoper, Facebook/Instagram, YouTube |
| International transfers | ✅ | Explicit third-country transfer disclosure citing the EU-US Data Privacy Framework |
| Retention period | ✅ (medium confidence) | Purpose-linked general rule + accounting-law retention + explicit 18-month newsletter-inactivity rule |
| Data subject rights | ✅ | Full Art.15–21 list + explicit right to complain to the Polish DPA (Prezes UODO) |
| Automated decision-making | ✅ | Explicit statement: no Art.22 profiling with legal effect occurs |

**Completeness: 8/10 elements present (80%).** The one clear, unambiguous gap is the missing DPO
contact/statement — for a business this size a DPO may not be legally required under Art. 37, but the policy
should say so explicitly rather than being silent on it.

## 5. Dependency / SBOM surface

No SBOM served at any well-known path (`/sbom.json`, `/.well-known/sbom`, `/.well-known/cyclonedx.json`,
`/package.json`, `/.well-known/security.txt` — all `404`). The storefront runs on Shoper's closed-source
"DCSaaS" platform (`server: DCSaaS/httpd`); every script asset is a custom content-hashed bundle
(`storefrontApp.BUK2K7zq.min.js`) with no version strings, and a grep for common OSS fingerprints (jQuery,
Swiper, Bootstrap, FontAwesome version comments) found none client-side. **Dependency surface is genuinely
opaque from the outside** — not a probe failure, a real characteristic of the platform. Consequently OSV.dev
CVE lookup (`security/cve_exposure.json`) has nothing concrete to check this cycle.

## 6. WAF/CDN fingerprint

No CDN/edge-WAF response-header markers (`cf-ray`, `x-akamai-*`, `x-amz-cf-id`, `x-served-by`, `x-cache`) were
observed on the origin response — traffic appears to hit the DCSaaS/Shoper origin directly rather than through
an edge WAF/CDN layer. If accurate, this removes a common layer of DDoS/bot mitigation that competitors
running behind Cloudflare/Akamai/Fastly would have by default.

## 7. Prioritized recommendations

| # | Finding | Fix | Effort | Priority |
|---|---|---|---|---|
| 1 | Mozilla Observatory F(0), unchanged in 3.5 months | Implement CSP (start report-only), Permissions-Policy, X-Frame-Options | 4–8h | P0 |
| 2 | HSTS `max-age=60` | Raise to ≥31536000 once CSP/mixed-content is verified clean | 15m | P0 |
| 3 | GA4/Ads requests observed before consent `update` | Verify with payload-level inspection whether these are cookieless pings (compliant) or real collect hits (non-compliant) | 2–4h | P1 |
| 4 | No DPO statement in privacy policy | Add an explicit line even if the answer is "no DPO required under Art. 37" | 30m | P2 |
| 5 | No CDN/WAF layer detected | Evaluate putting the origin behind a CDN/WAF for baseline DDoS/bot protection | — | P2 (business decision) |

## Coverage & evidence map

Weighted universe coverage for this domain: **16.7%** (25 FULL / 51 BLK-OWNER / 74 NONE of 150 canonical
items). The 51 BLK-OWNER items are the largest single block — server-side logs, WAF rule configs, internal
SIEM/vuln-scan data, and active-testing items (CSRF/XSS canaries, GraphQL introspection) that require either
owner access or `--allow-active-testing --scope-auth` (not enabled this run). None were silently dropped —
see `audit-data/coverage_self.json`.
