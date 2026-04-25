# Security Audit — botanic.com.pl

**Prompt version:** v6.3 (bound by `elite-additions-v2.md` + `elite-additions-v3.md`)
**Scan date:** 2026-04-21
**Run mode:** `outside_observer` (no owner API / source / auth flow access)
**Egress:** MITM-contaminated (Netskope, `ca.capital-com.goskope.com`, CDP sctCount = 0) — header findings unaffected, TLS detail WITHHELD.
**Scope-fit:** PASS

---

## Executive summary

**Mozilla Observatory v2 grade: F (0 / 100).** Peer set (3 Polish garden-retail sites): Observatory F (garden-point), D- (gardenia), D+ (leroymerlin). Botanic is tied with garden-point for the lowest score in the peer set — and the entire segment sits below C. This is not "Botanic is uniquely bad" — it's "Polish e-commerce SaaS baselines are deeply behind 2026 norms, and Botanic inherits that baseline without override."

Four of ten Observatory tests fail: **no Content-Security-Policy**, HSTS max-age=60 (1 minute — ornamental), no X-Frame-Options, no Subresource Integrity on external scripts. The remaining items (Referrer-Policy, COOP/COEP/CORP, Permissions-Policy) are not graded as fails (Observatory treats "absent" as N/A for some) but are also missing and are surfaced as SEC-HDR findings.

Runtime evidence adds two concrete risk points not visible in headers alone: (1) Trusted Types is *available in the browser* but no policy is declared because CSP is entirely absent; (2) **13 cookies are set on landing before the consent banner is dismissed**, including Google Analytics, GTM, Microsoft Clarity, and **Yandex.Metrica** — the last is a material GDPR/ePrivacy concern on an EU site post-2022.

**Verdict:** `SCORED` with P1-level findings across T (tampering), I (information disclosure), and E (elevation of privilege) in the STRIDE model.

---

## Evidence artifacts

| Artifact | Path |
|---|---|
| Phase 0 scope | `audit-data/phase0_scope_check.json` |
| Environment notes + MITM | `audit-data/environment_notes.json` |
| Peer security grades (Observatory v2) | `audit-data/peer_security_grades.json` |
| Headers analysis | `audit-data/headers_analysis.json` |
| Modern web platform | `audit-data/modern_web_platform_checks.json` |
| Privacy inventory + LINDDUN | `audit-data/privacy_inventory.json` |
| STRIDE model | `audit-data/stride_model.json` |
| Raw Observatory JSONs | `audit-data/raw/observatory/mozobs_*_full.json` |
| Runtime probe (TLS per host) | `../performance/audit-data/runtime/*/tls_by_host.json` |

---

## Mozilla Observatory v2 peer grades

| Host | Grade | Score | Failed tests | Passed tests |
|---|---|---:|---:|---:|
| **botanic.com.pl** | **F** | **0** | 4 | 6 |
| garden-point.pl | F | 0 | 6 | 4 |
| gardenia.pl | D- | 25 | 5 | 5 |
| leroymerlin.pl | D+ | 40 | 5 | 5 |

**Ranking (low → high): garden-point (0, F) = botanic (0, F) < gardenia (25, D-) < leroymerlin (40, D+).**

Failing Observatory tests on botanic.com.pl:
1. `content-security-policy` — CSP header not implemented
2. `strict-transport-security` — max-age less than 6 months (currently 60 s)
3. `subresource-integrity` — no SRI on external scripts
4. `x-frame-options` — header not implemented

Passing: `x-content-type-options`, `redirection`, `cross-origin-resource-sharing` (restrictive), plus Observatory-N/A buckets (`cookies`, `referrer-policy`, `cross-origin-resource-policy`).

---

## Headers — observed and analyzed

```
Strict-Transport-Security: max-age=60; includeSubdomains  ← ornamental
X-XSS-Protection: 1; mode=block                            ← legacy / deprecated
X-Content-Type-Options: nosniff                            ← ok
Content-Type: text/html; charset="utf-8"
Server: DCSaaS/httpd                                       ← platform leak
X-Powered-By: DCSaaS                                       ← platform leak
X-Cache-Namespace: 21401
```

**Missing:** Content-Security-Policy (even Report-Only), X-Frame-Options, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy, Cross-Origin-Embedder-Policy, Cross-Origin-Resource-Policy.

---

## Findings

### SEC-HDR-01 — **HIGH** · HSTS max-age = 60 seconds

**Evidence:** `headers_analysis.json#observed.Strict-Transport-Security = "max-age=60; includeSubdomains"`

A 60-second HSTS window means the protection expires before a typical second page view on mobile networks. It does NOT qualify for HSTS preload (minimum 6 months). Observatory scores this as a fail.

**Fix:** `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`

### SEC-HDR-02 — **CRITICAL** · No Content-Security-Policy

**Evidence:** Observatory test `content-security-policy: pass=False` + curl shows no CSP header in either enforce or Report-Only mode.

Any cross-site-scripting primitive (stored in a product review, reflected in a search query, or a DOM-sink in the PWA bundle) leads directly to full-page script execution with access to session cookies. There is no mitigation layer.

**Fix:** Start with CSP Report-Only carrying: `script-src 'self' <hash-list-of-trusted-CDNs>; object-src 'none'; base-uri 'self'; frame-ancestors 'self'; report-uri /csp-report`. After 2 weeks of report review, promote to enforce-mode. Add `require-trusted-types-for 'script'` to close DOM-XSS sinks (Trusted Types is browser-supported — see `modern_web_platform_checks.json`).

### SEC-HDR-03 — **HIGH** · No X-Frame-Options / frame-ancestors

**Evidence:** `headers_analysis.json#observed.X-Frame-Options = null` + Observatory `x-frame-options: pass=False`

Site can be framed by any origin. Clickjacking primitives for cart, login, and checkout pages are trivially constructible.

**Fix:** `X-Frame-Options: SAMEORIGIN` *or* `Content-Security-Policy: frame-ancestors 'self'`. Prefer both for transition.

### SEC-HDR-04 — **HIGH** · No Referrer-Policy

**Evidence:** `headers_analysis.json#observed.Referrer-Policy = null` + Observatory `referrer-policy: pass=None`

Full URL (including search queries like `?q=szklarnia+ogrodowa+rolnika`, cart tokens, promo codes) leaks via the `Referer` header to all 33 third-party hosts on a product page.

**Fix:** `Referrer-Policy: strict-origin-when-cross-origin`

### SEC-HDR-05 — **MEDIUM** · No Permissions-Policy

**Fix:** `Permissions-Policy: camera=(), microphone=(), geolocation=(self), interest-cohort=(), payment=(self)`

### SEC-HDR-06 — **MEDIUM** · No COOP / COEP / CORP

Runtime probe confirms: `crossOriginIsolated = false`, `sharedArrayBuffer = false`. Cross-origin isolation unavailable; some modern perf + security features disabled.

**Fix:** `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: require-corp` (once verified against the 24–33 third-party embed graph — likely needs YouTube + Clarity + GA fixes first).

### SEC-HDR-07 — **LOW** · X-XSS-Protection legacy

`X-XSS-Protection: 1; mode=block` — deprecated since Chrome 78; can enable XS-Leaks in some paths.

**Fix:** remove header; rely on CSP (once SEC-HDR-02 is deployed).

### SEC-HDR-08 — **LOW** · Server + X-Powered-By leak platform

Both `Server: DCSaaS/httpd` and `X-Powered-By: DCSaaS` announce the platform, aiding reconnaissance.

**Fix:** strip at reverse-proxy.

### SEC-HDR-09 — **HIGH** · No Subresource Integrity on CDN scripts

External scripts from `cdnjs.cloudflare.com` and `cdn.jsdelivr.net` load without `integrity="sha384-..."`. Any CDN compromise (historical precedent: polyfill.io 2024, event-stream 2018) executes in Botanic's origin context.

**Fix:** Pin versions; generate SRI hashes via `openssl dgst -sha384 -binary | openssl base64 -A`; add `integrity` + `crossorigin="anonymous"` per `<script>`.

### SEC-CSP-RT-01 — **HIGH** · Trusted Types available, not enforced

**Evidence:** `modern_web_platform_checks.json#trusted_types.browser_support = true` + `scriptsWithNonce = 0 of 40`

Browser supports Trusted Types; no policy declared because no CSP. Can't be enforced without SEC-HDR-02 landing first, but should land together.

### PRIV-01 — **HIGH** · 13 cookies set before consent

**Evidence:** `privacy_inventory.json#pre_consent_cookies.observed_count_on_landing = 13` + `consent_banner_keywords_detected = ['cookie','akceptuję','zaakceptuj']`

A consent banner's presence without actual gating is the textbook ePrivacy failure. Polish UODO and the EDPB have issued guidance and fines on this pattern. Cookies from GA, GTM, Clarity, and Yandex.Metrica were observed on initial landing without user interaction.

**Fix:**
1. Gate GA/GTM/Clarity/Yandex/Ringostat/ad-network cookies behind the banner's "Accept" action.
2. Use the GTM consent-mode v2 integration if GTM remains.
3. Implement Consent Mode defaults: `ad_storage=denied`, `analytics_storage=denied` until affirmative consent.

### PRIV-02 — **MEDIUM** · Yandex.Metrica on EU-facing site

**Evidence:** host_stats shows `mc.yandex.com` and `mc.yandex.ru` (5 requests home-desktop). Yandex data residency is Russian Federation.

Since 2022, EU supervisory authorities (including Polish UODO) have increased scrutiny of Russia-hosted analytics under GDPR Schrems-II successor guidance.

**Fix:** Evaluate legal basis and DPIA. Consider removal or substitution with an EU-hosted equivalent (e.g., Matomo on EU infra, Plausible EU, etc.).

### PRIV-03 — **MEDIUM** · YouTube embed on product page without privacy-enhanced mode

**Evidence:** `host_stats.json#product_mobile` shows 104 requests to `www.youtube.com` → this is `youtube.com`, not `youtube-nocookie.com`.

**Fix:** Swap embed URL from `youtube.com/embed/X` to `youtube-nocookie.com/embed/X`; gate video loader behind a click-to-play facade.

---

## STRIDE — top-priority items

From `stride_model.json`:

| ID | Category | Severity | Threat | Control |
|---|---|---|---|---|
| **T-1** | Tampering | **CRITICAL** | No CSP → any XSS primitive elevates to full-script | Deploy CSP Report-Only → enforce |
| **I-2** | Info disclosure | **HIGH** | No Referrer-Policy → URLs leak to ad nets | `Referrer-Policy: strict-origin-when-cross-origin` |
| **T-2** | Tampering | **HIGH** | Clickjacking — no XFO, no frame-ancestors | XFO: SAMEORIGIN |
| **S-1** | Spoofing | **HIGH** | CDN scripts without SRI | Pin + integrity attributes |
| **E-1** | Elevation of privilege | **HIGH** | No Trusted Types policy | require-trusted-types-for 'script' (depends on T-1) |

---

## LINDDUN — privacy highlights

| Category | Severity | Key evidence |
|---|---|---|
| Linkability | HIGH | GA + GTM + Clarity + Yandex + YouTube all drop identifiers pre-consent |
| Unawareness | HIGH | Consent banner present but cookies set BEFORE user click |
| Non-compliance | HIGH | Likely ePrivacy breach on pre-consent tracking |
| Disclosure | HIGH | 33 3rd-party hosts on product page |
| Identifiability | MEDIUM | 13-cookie pseudonym carries across sessions |
| Detectability | MEDIUM | Clarity + 3 ad nets expose session activity |
| Non-repudiation | LOW | N/A for a frontend ecommerce session |

---

## Transport / TLS

CDP-level observation from the browser verifier is contaminated by corporate MITM:
- `issuer = ca.capital-com.goskope.com` (Netskope)
- `protocol = TLS 1.3`, `cipher = AES_256_GCM`
- `sctCount = 0` → authoritative MITM signal per v3 §G.3

Real upstream Botanic cert chain is therefore WITHHELD. Rerun from clean egress (or use SSL Labs / hackertarget) to confirm upstream issuer and SCT count. The other security findings are **not** affected by MITM because header verdicts are consistent between the local view and Mozilla Observatory's independent egress.

---

## Recommendation priority (90-day)

1. **Week 1** — PRIV-01 (gate cookies behind consent) + SEC-HDR-01 (HSTS max-age 6 months).
2. **Week 2** — SEC-HDR-04 (Referrer-Policy) + SEC-HDR-03 (X-Frame-Options). Two one-line changes.
3. **Week 3–4** — SEC-HDR-02 Report-Only CSP deploy + SEC-HDR-09 SRI on CDN scripts.
4. **Month 2** — CSP → enforce mode + Trusted Types + SEC-HDR-05/06/07/08.
5. **Month 3** — PRIV-02 (Yandex legal review) + PRIV-03 (YouTube-nocookie) + clean-egress re-audit.

Realistic Observatory grade after items 1–4: **B (70)** — clearing ~70 points of the 100-point algorithm. Reaching A+ requires full CSP with nonces + Trusted Types enforce mode.
