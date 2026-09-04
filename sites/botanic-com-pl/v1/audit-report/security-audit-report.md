# botanic.com.pl — Security Audit Report (v1)

**Prompt family:** `security-audit-prompt-v1.md` + `elite-additions-v1.md` + `global-review-criteria-v1.md`
**Pipeline:** v1 site-run (`sites/botanic-com-pl/v1/`), Phase 1 (deterministic runner) already complete; this report is the Phase 2 analyst write-up that replaces the six `security/*.json` `BLK-PASS` stubs with real, schema-valid evidence and synthesizes it.
**Generated:** 2026-09-04

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`)*

```
schema_version:  v1.0
generated_at:    2026-09-04T18:19:04Z
site:            botanic.com.pl
run_id:          botanic.com.pl-20260904T181904Z-606101
mode:            outside_observer
egress:          clean
sources_posture: open_internet_only
ceilings:
  outside                    65.0%
  plus_N                     72.0%
  owner                      80.0%
  absolute_this_posture      65.0%
```

Because `mode: outside_observer` and no `--allow-active-testing` / scope-authorization was granted for this run, every finding below is **passive** evidence: unauthenticated GETs, public open-data-source queries (Mozilla Observatory v2, Cloudflare DNS-over-HTTPS, OSV.dev), and a client-side Playwright/Chromium runtime trace of pages an ordinary visitor would load. Nothing here required credentials, active fuzzing, brute force, injection, HEAD-probing of config-leak paths, or GraphQL introspection — those categories are `§N`-gated and out of scope for this posture (per `elite-additions-v1.md §AA`).

---

## §0 — Environment / MITM probe

```
$ echo | openssl s_client -connect botanic.com.pl:443 -servername botanic.com.pl -showcerts 2>/dev/null | openssl x509 -noout -issuer -subject -dates
issuer=  C=PL, O=Shoper S.A., CN=Shoper DV TLS G2 R34 CA
subject= CN=www.botanic.com.pl
notBefore=Feb 18 23:04:02 2026 GMT
notAfter =Feb 18 23:04:01 2027 GMT
Protocol: TLSv1.3
Cipher:   AEAD-AES256-GCM-SHA384
```

The observed issuer (`O=Shoper S.A.`) is the legitimate hosting/e-commerce SaaS platform's own subordinate CA for its storefront tenants — it does **not** match any corporate-proxy MITM signature (`goskope.com`/Netskope, `zscaler.net`, `bluecoat.com`, `websense.com`, or a generic internal `ca.<company>.<tld>` pattern). **`possible_mitm_detected = false`.** No finding below is `[MITM-OBSCURED]`; all TLS/HSTS/header findings are treated as directly observed.

---

## Executive summary

botanic.com.pl is a Polish garden-greenhouse e-commerce storefront built on the **Shoper** SaaS platform (`server: DCSaaS/httpd`, `x-powered-by: DCSaaS`). Being a hosted SaaS storefront materially shapes this audit: there is no server/infra layer the site owner controls directly (headers, TLS, and platform hardening are largely Shoper's responsibility), but the **application-layer content the merchant controls — consent-mode wiring, privacy notice, forms, third-party tag configuration — is where this run found real, concrete problems.**

**Highest-confidence finding — consent-mode is declared but not enforced (`SEC-CONSENT-PRE-FIRING`).** The homepage correctly sets Google Consent Mode v2 defaults to `denied` for `ad_storage`, `ad_user_data`, `ad_personalization`, and `analytics_storage` before any other script runs (verified in the raw HTML at the very top of `<head>`). However, a live Playwright/Chromium trace of three real templates (home, category, product — `security/consent_mode_trace.json`) shows Google Ads and Google Analytics network beacons firing **before any consent `update` event** on all three pages, every time. A code comment left in the site's own HTML confirms this is a known, deliberate workaround: the native Shoper GTM integration (`GTM-5KCPK6FS`) has a leading-space typo in its container ID and silently fails to load, so a second, **unconditional**, directly-inlined `gtag('config', 'G-59ZWDP9ZH4')` script was added "globally on every page" to restore tracking — and that inline script has no consent gate at all. A Meta/Facebook Business Extension pixel (`pixelId 447975941356148`) is wired the same unconditional way. This is a genuine ePrivacy/GDPR Art. 7 exposure: the site *tells* the browser tracking is denied by default, then tracks anyway.

**Second finding — no security response headers at all (`SEC-HEADERS-MISSING`).** Mozilla Observatory v2 (independent open-source grader, this run) scores the site **grade F / 0**: no `Content-Security-Policy`, no `X-Frame-Options`, no Subresource Integrity on any externally-loaded script, and `Strict-Transport-Security: max-age=60` — 60 **seconds**, not 6 months, i.e. functionally no HSTS protection at all. `X-Content-Type-Options: nosniff` is present and correct. No CDN/WAF edge layer (Cloudflare, Akamai, Fastly, Sucuri, etc.) was fingerprinted in front of the origin from three independent header vantage points (direct GET, Mozilla Observatory's echoed headers, and the openssl handshake), so there is no compensating perimeter control standing in front of these origin-level gaps.

**Third finding — one dead privacy-policy link (`SEC-PRIVACY-LINK-BROKEN`).** The contact-form consent checkbox links to `/pl/i/Polityka-prywatnosci/6`, which 302-redirects to `/jak-kupic-na-raty` (an unrelated "buy on installments" page), not to the privacy policy. The actual privacy policy lives at a different, working URL (`/polityka-prywatnosci`) that is otherwise substantively complete (see below) — the footer/homepage link to it is fine; only the contact-form's inline link is broken. A user reading the consent checkbox text and clicking "policy prywatności" to review before submitting personal data lands on an unrelated page.

**Positive finding — the privacy notice itself is substantively strong.** `security/art13_completeness.json` finds 12 of 14 GDPR Art. 13 elements present at `/polityka-prywatnosci` with an explicit `art. 6 ust. 1 RODO` legal-basis citation per purpose, a stated retention rationale, all core data-subject rights (access, rectification, erasure, restriction, objection, withdraw-consent, complaint to the Polish DPA), and an explicit international-transfer disclosure naming the **EU-US Data Privacy Framework** as the transfer mechanism (the correct, current post-Schrems-II mechanism). Missing: an explicit "right to data portability" clause, and no named DPO/IOD contact (not necessarily required for a business this size). Completeness score: **85.7%**.

**Supply-chain / SBOM: no finding, genuine open-internet coverage limit.** No SBOM is served at any well-known path (all 404). Because the storefront ships as Shoper's proprietary, content-hashed JS bundle (no semver strings reachable from outside), no versioned open-source dependency could be identified to query against OSV.dev — `security/cve_exposure.json` is honestly `BLK-PASS` with zero queries rather than a fabricated "clean" result.

**Aggregate:** 3 negative findings (1 High — consent-mode bypass; 1 Medium — missing security headers; 1 Low — dead privacy link), 1 positive finding (Art. 13 privacy-notice completeness), 1 explicit coverage-limit (SBOM/CVE — platform is closed-source SaaS, not a scoring gap).

---

## §1 — Findings

### SEC-CONSENT-PRE-FIRING — Consent Mode v2 declared `denied` but ads/analytics fire before any update event — **HIGH**

- **Evidence:** `security/consent_mode_trace.json` (live Playwright trace, 3 templates: `home_mobile`, `category_mobile`, `product_mobile`). Every page: `default` consent event at `t_ms=0` with all four signals `denied`; `verdicts.ads_fired_before_update = true` and `verdicts.analytics_fired_before_update = true` on all three; no `update` event was ever observed (no consent-banner interaction was simulated — passive posture).
- **Corroborating evidence:** `audit-data/raw/home.html` line ~4946 carries the site's own explanatory comment: the native GTM container (`GTM-5KCPK6FS`) has a leading-space typo in its `id=` attribute and fails to load, so a second GA4 loader (`G-59ZWDP9ZH4`) was hard-coded "globally, on every page" with an unconditional `gtag('config', ...)` call and no consent check. A Facebook/Meta Business Extension pixel (`pixelId 447975941356148`) is also unconditionally present.
- **Why it matters:** Google Consent Mode's entire value proposition is that setting `analytics_storage: denied` should suppress (or reduce to a modeled ping) measurement until the visitor grants consent. A parallel, unconditional `gtag('config', ...)` call bypasses that gate entirely — the visible default-denied banner and the actual network behavior disagree. Under GDPR Art. 7(1) / ePrivacy Directive Art. 5(3), a non-essential tracking cookie/beacon fired before affirmative consent is a compliance gap regardless of what the consent banner displays.
- **Recommendation:** Fix the leading-space typo in the native GTM container ID so the platform-managed integration (which is consent-mode-aware by default) loads correctly, then remove the unconditional hard-coded `gtag`/pixel scripts, or at minimum gate them behind the same `consent==granted` check used for the default declaration.

### SEC-HEADERS-MISSING — No CSP, no X-Frame-Options, no effective HSTS, no SRI — **MEDIUM**

- **Evidence:** `audit-data/raw/headers_home.txt` (direct curl, this run) + Mozilla Observatory v2 independent scan (`audit-data/raw/mozobs.json`, grade **F**, score **0**, `tests_passed: 8/12`).
- Observed response headers: `strict-transport-security: max-age=60; includeSubdomains` (60 **seconds** — Observatory correctly flags this as `hsts-implemented-max-age-less-than-six-months`; in practice this is negligible protection), `x-content-type-options: nosniff` (present, correct), `x-xss-protection: 1; mode=block` (present but deprecated/no-op in modern browsers — harmless). **Absent:** `content-security-policy` (any mode), `x-frame-options`, `referrer-policy`, `cross-origin-opener-policy`, `cross-origin-embedder-policy`, `cross-origin-resource-policy`. Subresource Integrity is not used on any externally-loaded script (`sri-not-implemented-and-external-scripts-not-loaded-securely`).
- **Why it matters:** With no CSP and no X-Frame-Options, the site has no defense-in-depth layer against XSS or clickjacking beyond correct output-encoding practice (which was not independently verified this run — no active injection testing performed under this posture). `security/waf_fingerprint.json` additionally confirms no CDN/WAF edge layer is fronting the origin, so these gaps are directly exposed.
- **Recommendation:** Because this is a Shoper-hosted SaaS storefront, header configuration may be partially or fully platform-managed — the merchant should confirm with Shoper support whether a CSP/X-Frame-Options/HSTS-duration setting is exposed in the storefront admin panel, and if not, request it as a platform feature. At minimum, raise `Strict-Transport-Security` max-age to ≥ 6 months (15552000s) with `preload` eligibility once confirmed stable.

### SEC-PRIVACY-LINK-BROKEN — Contact-form privacy-policy link redirects to an unrelated page — **LOW**

- **Evidence:** `curl -sS -o /dev/null -w "%{http_code} %{url_effective}" -L "https://botanic.com.pl/pl/i/Polityka-prywatnosci/6"` → `200 https://botanic.com.pl/jak-kupic-na-raty` (this run). The contact form's consent checkbox text (`audit-data/raw/home.html`, `bn-ct__consent` class) links to exactly this URL: `<a href="/pl/i/Polityka-prywatnosci/6">politykę prywatności</a>`.
- **Why it matters:** A visitor who clicks through to review the privacy policy before submitting name/email/phone/message on the contact form lands on an unrelated "buy on installments" page instead. The footer/homepage link to `/polityka-prywatnosci` (the real, substantively complete policy — see SEC-PRIVACY-NOTICE-STRONG below) is unaffected; only this specific inline contact-form link is broken.
- **Recommendation:** Repoint the contact-form consent link to `/polityka-prywatnosci`.

### SEC-PRIVACY-NOTICE-STRONG — Art. 13 privacy notice is substantively complete — **POSITIVE**

- **Evidence:** `security/art13_completeness.json`, live-fetched from `/polityka-prywatnosci` (340KB, 200 OK) this run. 12 of 14 tracked elements present: controller identity, contact details, purposes, explicit `art. 6 RODO` legal basis per purpose, retention rationale, rights of access/rectification/erasure/restriction/objection/consent-withdrawal, right to lodge a complaint with the Prezes UODO (Polish supervisory authority), and an explicit international-transfer disclosure citing the EU-US Data Privacy Framework.
- **Gaps:** No explicit "right to data portability" clause found; no named DPO/IOD contact (plausibly not legally required at this business's scale — Art. 37 GDPR DPO-appointment triggers were not independently assessed this run).
- **Processor reconciliation:** declared processors (Google, Meta/Facebook, Ringostat, Shoper, Stripe, InPost) were cross-checked against what was actually observed loading on the homepage this run (Google tag stack, Meta pixel, Ringostat, Shoper platform assets) — all observed processors are declared; Stripe and InPost (payment/shipping partners) were declared but not observed, consistent with them only activating at checkout, which this passive homepage-only run did not exercise.

### SEC-SBOM-NOT-APPLICABLE — No SBOM served; no versioned OSS dependency identifiable — **coverage limit, not a finding**

- **Evidence:** `security/sbom_probe.json` — `/sbom.json`, `/.well-known/sbom`, `/.well-known/cyclonedx.json`, `/package.json`, `/composer.json`, `/composer.lock` all `404`. `security/cve_exposure.json` — `status: BLK-PASS`, zero OSV.dev queries, with an explicit reason: the storefront's JS ships as content-hashed, minified proprietary Shoper bundle chunks with no recoverable semver strings from a passive outside-observer GET, so there is nothing meaningful to query. This is recorded honestly as a scope limitation of the SaaS platform's closed build, not silently passed as "no CVEs found."

---

## §2 — WAF / CDN / origin fingerprint

`security/waf_fingerprint.json` (`status: FULL`): origin is the Shoper DCSaaS platform itself (`server: DCSaaS/httpd`, `x-powered-by: DCSaaS`, TLS issued by Shoper's own `Shoper DV TLS G2 R34 CA`). No third-party CDN/WAF/DDoS-scrubbing header fingerprint (`cf-ray`, `x-akamai-*`, `x-amz-cf-id`, `x-served-by`, `via`, `fastly-debug`, `x-azure-ref`, `x-sucuri-id`) was observed across two independent vantage points (direct GET + Mozilla Observatory's echoed `response_headers`). A third planned vantage point, `securityheaders.com`, returned an HTTP 403 Cloudflare interstitial challenge when queried this run — that reflects Cloudflare protecting `securityheaders.com` itself, not a WAF signal for the target, and is recorded as a failed source rather than treated as evidence either way.

---

## §Z-E — Evidence map

Universe reference: `universe/v1_universe.json::domains.security` (`universe_N = 150`, categories `C1`–`C20`). This table cites the universe item IDs this run's six security artifacts substantively support, per `universe/detection_rules.json`'s existing evidence-path routing plus this run's own cross-checks.

| Canon source | Universe item(s) | Artifact | Gate status |
|---|---|---|---|
| Crossley (SBOM) | C16.1–C16.7 | `security/sbom_probe.json` | PART (probes ran FULL; dependency graph limited by closed SaaS bundle — see reason field) |
| Crossley (CVE scan / OSV.dev) | C16.8 | `security/cve_exposure.json` | BLK-PASS, reasoned (no versioned OSS packages to query) |
| CIS v8 (WAF/CDN fingerprint) | C20 | `security/waf_fingerprint.json` | FULL |
| GDPR + Google Consent Mode | C18.2 | `security/consent_mode_trace.json` | FULL — real Playwright trace, 3 templates |
| GDPR Art.13 | C18.1, C18.3–C18.12 | `security/art13_completeness.json` | FULL — 85.7% completeness, processor reconciliation performed |
| Wuyts (data minimization) | C8.1–C8.5 | `security/minimization_audit.json` | PART (forms fully captured; first-party API surface not observed — no form was submitted under this passive posture) |
| Helme (security headers) | C15 (headers family) | `audit-data/raw/headers_home.txt` + `audit-data/raw/mozobs.json` (Mozilla Observatory v2, independent source) | Observed directly (folded into §1 Findings above; not a standalone schema-gated artifact in this v1 pipeline) |
| Valsorda (TLS/PKI) | C9 (TLS/PKI family) | `§0` above (openssl s_client, this run) | Observed directly — TLS 1.3, `AEAD-AES256-GCM-SHA384`, Shoper-issued cert, no MITM |

Every remaining `C1`–`C7`, `C10`–`C14`, `C17`, `C19` category item retains whatever status `audit-data/coverage_self.json` already carries from Phase 1 (predominantly `BLK-OWNER` for code/infra/auth-flow rows that require owner-side access, and `NONE` for rows this outside-observer, open-internet-only pass had no scripted probe for). This report does not alter those rows; `coverage_self.json` itself will be re-emitted by a later pipeline phase per the task's working rules and is not hand-edited here.

---

## §3 — Methodology / legality note

Per `elite-additions-v1.md §AA` and this run's `mode_declaration.json` (`sources_posture: open_internet_only`, no `--allow-active-testing`), this audit performed **only**:

- Unauthenticated `GET` requests to public pages (home, one category, one product, the privacy-policy page) with a declared, honest User-Agent.
- Public open-data-source queries: Mozilla Observatory v2 (`observatory-api.mdn.mozilla.net`), Cloudflare DNS-over-HTTPS, OSV.dev (queried against zero packages this run — see SEC-SBOM-NOT-APPLICABLE).
- A client-side Playwright/Chromium runtime trace (`runners/consent_probe.js`) of the same pages an ordinary visitor's browser would execute — no credentials, no injected payloads, no fuzzing, no brute force.
- Well-known-path probes limited to genuinely public SBOM discovery locations (`/sbom.json`, `/.well-known/sbom`, `/.well-known/cyclonedx.json`, `/package.json`, `/composer.json`, `/composer.lock`) — **not** the config-leak family (`/.env`, `/.git`, `/backup.sql`) or GraphQL introspection, both of which are `§N`-gated and correctly excluded from this pipeline since the 2026-04-24 legality cleanup.

No form was submitted, no consent-banner button was clicked, and no authentication was attempted. All six `security/*.json` gate artifacts validate against their `schemas/*.schema.json` definitions (`python3 tools/gate_check.py --site-run-root sites/botanic-com-pl/v1 --schema-dir schemas --mode outside_observer` — 23/23 gates pass, 0 failures).
