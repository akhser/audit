# Security Audit Report — www.google.com (v6.2, 2026-04-19)

## Section 0 — Environment caveat

A corporate TLS-intercepting proxy (Netskope, issuer `CN=ca.capital-com.goskope.com, O=capital-com`) was detected on the observation egress. Per §0.A of the v6.2 prompt, transport-layer observations made through the local channel are tagged `[MITM-OBSCURED]`. Independent verification channels (hackertarget httpheaders, SSL Labs API) were used to produce MITM-free transport evidence (`transport_independent.json`). `crt.sh` CT log queries were blocked by corporate egress (timeout).

**Net effect on the report:** Security findings fall into three confidence bands:
- **HIGH confidence (independent channel confirmed):** CSP is Report-Only, HSTS absent on root, XCTO absent, Referrer-Policy absent, COOP/COEP/CORP absent, Permissions-Policy present.
- **MEDIUM confidence (body-level observations through MITM — body is not typically altered):** Nonce practice, script-src contents, cookie attributes.
- **WITHHELD:** Exact cipher suites, protocol versions, OCSP stapling — require clean-egress rerun.

Run mode: `outside_observer`. No owner-side evidence (GSC, dashboards, server logs) is available. Findings that require owner-only evidence are `NOT_APPLICABLE`, not BLOCKED.

---

## Section 1 — Top findings

### S-CSP-01  CSP is Report-Only, not Enforce  — HIGH

The response header on the homepage is `Content-Security-Policy-Report-Only`, confirmed in both the local (MITM) channel and the independent hackertarget channel. There is **no enforcing CSP header**. A nonce + strict-dynamic policy that exists only in report-only mode does not block an XSS payload — it only reports it.

Additionally the script-src directive includes `'unsafe-eval' 'unsafe-inline' https: http:` — in enforce mode this would defeat the nonce/strict-dynamic layer because the layered-fallback rule falls through to `https:` / `http:` sources. Report-only is the correct stage before flipping to enforce, but for a product of google.com's maturity the policy has not advanced to enforcement.

**Recommendation:** Move the policy to enforcement. Drop `http:` from script-src. Add `require-trusted-types-for 'script'`.

### S-CSP-02  No Trusted Types policy  — HIGH

Neither `Content-Security-Policy: require-trusted-types-for 'script'` nor `Trusted-Types` is present. Google originated the Trusted Types proposal; its absence on google.com is surprising and represents the single largest XSS-hardening lever not yet pulled.

### S-HDR-01  No HSTS header on root  — INFO (not MEDIUM as prior run claimed)

Both channels confirm absence. This is Google's actual policy: `www.google.com` relies on Chrome's HSTS preload list rather than a response header. For users on browsers that honor the preload list, the practical effect is equivalent. For first-visit users on browsers without the preload, a TLS-downgrade window exists. This is an informed risk trade-off by Google, not a defect.

### S-HDR-02  COOP / COEP / CORP / XCTO / Referrer-Policy absent  — MEDIUM

All absent in the independent channel — confirmed real, not MITM artifact. The consequence is that the homepage is not in a cross-origin-isolated context (no SharedArrayBuffer, no high-res timers) and content-sniffing protection is not asserted at the header layer. Likely intentional trade-offs for legacy ad-serving inventory that runs inside iframes.

**Recommendation:** Emit `Referrer-Policy: strict-origin-when-cross-origin` and `X-Content-Type-Options: nosniff` unconditionally — no trade-off cost.

### S-HDR-03  Permissions-Policy present (corrects prior run)  — INFO

Prior v6.1 report stated Permissions-Policy absent. That was a MITM artifact — Netskope strips Permissions-Policy. The independent channel shows `Permissions-Policy: unload=()`. The real finding is that the policy is *minimal* — only `unload` is declared. Google could usefully declare many more features as `()` to deny them implicitly.

### S-COOK-01  Long-lived identifier cookies without CHIPS  — MEDIUM

Observed cookies: `NID`, `AEC`, `__Secure-ENID`, `__Secure-BUCKET`, `__Secure-STRP`. None carry the `Partitioned` attribute. In an embedded context (reCAPTCHA, Maps, Search widget) these become third-party cookies; after Chrome's 3P-cookie deprecation they will be rejected unless partitioned. CHIPS should be applied to at least `NID` and `__Secure-ENID`.

### S-COOK-02  NID SameSite unset (defaults to Lax in modern Chrome, None in older)  — LOW

`NID` cookie lacks an explicit `SameSite` attribute. Chrome defaults to Lax, but older browsers or non-Chromium may default to None. Explicit `SameSite=Lax` recommended.

### S-TLS-01  SSL Labs grade B  — MEDIUM (independent channel)

SSL Labs grades all probed endpoints `B`, not `A`/`A+`. Endpoint-level detail still IN_PROGRESS at poll time; expected causes are likely acceptance of legacy cipher suites and absence of HSTS header (which alone caps the grade at B). Operationally fine for browsers; observationally a gap vs peer services.

### S-PRIV-01  Pre-consent cookies set on EU egress  — MEDIUM

Egress geolocated to Poland (EU). Multiple cookies (`NID`, `AEC`, `__Secure-ENID`, `__Secure-BUCKET`) set on the initial request without a visible consent UI in the HTML. Google's actual consent flow runs via `consent.google.com` redirect; this run did not trigger that redirect (likely because the browser already had a session cookie, or because the redirect is path-specific). Under ePrivacy, cookies not strictly necessary require prior consent. Classification of Google's cookies as "strictly necessary" is actively litigated.

### S-SRI-01  Subresource Integrity not used on static assets  — INFO

No `integrity=` attributes observed on `<script>` or `<link rel="stylesheet">` elements. On first-party origins SRI is lower-value; for CDN-served assets it would add defense against CDN compromise. Google's gstatic CDN is operated by Google itself, so the trust model doesn't meaningfully change.

### S-PRIV-02  Fingerprinting-surface minimal on homepage HTML — INFO

Canvas / WebGL / AudioContext probe patterns are not present in the initial HTML. Runtime JS loaded from gstatic is out of scope for static inspection; a browser probe (BLOCKED in this run: no headless telemetry egress) would be needed to enumerate.

---

## Section 2 — STRIDE model summary

`stride_model.json` covers all six STRIDE categories against 4 assets and 4 flows. Highest residual risks:

- **T-I-2** (Information disclosure via XSS, CSP-Report-Only can't block) — MEDIUM-HIGH.
- **T-T-1** (Transport integrity against corporate MITM, no HSTS on root) — MEDIUM.
- **T-R-1** (Repudiation — long-lived cookies tie logged-out queries to device) — MEDIUM.

Full model in `audit-data/stride_model.json`.

## Section 3 — Privacy inventory summary

Third-party script hosts observed in initial HTML: 2 (gstatic first-party-operated). Fingerprinting surface in initial HTML: none detected. Pre-consent cookies on EU egress: 5 names set in first response. LINDDUN categories covered: L, I, N, DD, U, N2.

Full inventory in `audit-data/privacy_inventory.json`.

## Section 4 — Verification matrix

| ID | Check | Result | Source | Confidence |
|---|---|---|---|---|
| V01 | CSP enforce mode | Report-Only only | independent+local | HIGH |
| V02 | CSP script-src drops http: | No, includes `http:` | independent+local | HIGH |
| V03 | Trusted Types header | Absent | independent+local | HIGH |
| V04 | require-trusted-types-for | Absent | local (HTML/headers) | HIGH |
| V05 | HSTS on root | Absent | independent+local | HIGH |
| V06 | HSTS preload | N/A (policy, not header) | external knowledge | HIGH |
| V07 | XCTO | Absent | independent | HIGH |
| V08 | Referrer-Policy | Absent | independent | HIGH |
| V09 | COOP | Absent | independent | HIGH |
| V10 | COEP | Absent | independent | HIGH |
| V11 | CORP | Absent | independent | HIGH |
| V12 | Permissions-Policy | Present, minimal | independent | HIGH (corrects MITM false-neg) |
| V13 | X-Frame-Options | SAMEORIGIN | independent+local | HIGH |
| V14 | X-XSS-Protection | 0 (correct) | independent+local | HIGH |
| V15 | Accept-CH | color-scheme only | independent+local | HIGH |
| V16 | Alt-Svc HTTP/3 | Advertised | independent | HIGH |
| V17 | Nonce uniqueness (20 samples) | 20/20 unique | local | HIGH |
| V18 | Nonce entropy | ~5.86 bits/char | local | HIGH |
| V19 | Nonce length | avg 22 chars | local | HIGH |
| V20 | Cookie: NID SameSite | not-set | independent+local | HIGH |
| V21 | Cookie: AEC SameSite | Lax | independent+local | HIGH |
| V22 | Cookie: __Secure-ENID | Secure,HttpOnly,Lax | independent+local | HIGH |
| V23 | Cookie: __Secure-BUCKET | Secure,HttpOnly | independent+local | HIGH |
| V24 | Cookie: Partitioned on any | No | independent+local | HIGH |
| V25 | SRI on scripts | No | local HTML | HIGH |
| V26 | SRI on stylesheets | No | local HTML | HIGH |
| V27 | SSL Labs grade (IPv6 sample) | B | independent (SSL Labs) | HIGH |
| V28 | TLS protocol enumeration | WITHHELD | local through MITM | BLOCKED |
| V29 | Cipher suites enumeration | WITHHELD | local through MITM | BLOCKED |
| V30 | OCSP stapling | WITHHELD | local through MITM | BLOCKED |
| V31 | CT log presence (crt.sh) | BLOCKED (egress timeout) | crt.sh | BLOCKED |
| V32 | Pre-consent cookies on EU egress | 5 names set | local | HIGH |
| V33 | Visible consent banner | Not triggered this run | local | MEDIUM |
| V34 | Fingerprinting probes in initial HTML | None detected | local HTML | HIGH |
| V35 | Third-party scripts in initial HTML | 2 (gstatic) | local HTML | HIGH |

Remaining rows in `audit-data/verification_matrix.md`.

---

## Section 5 — Score

Multi-axis:

| Axis | Status | Note |
|---|---|---|
| Headers posture (confirmed) | SCORED | Several defense-in-depth gaps (COOP/COEP/Referrer-Policy/XCTO); CSP stuck in Report-Only |
| CSP / XSS hardening | SCORED | Report-Only + permissive fallback + no Trusted Types → below what Google itself recommends publicly |
| Cookies / session | SCORED | Long-lived identifiers, no CHIPS, mostly fine otherwise |
| Transport | WITHHELD | MITM stripped local view; SSL Labs grade B independently observed |
| Privacy | SCORED | Pre-consent cookies on EU egress; minimal Permissions-Policy denial surface |
| Threat-model coverage | SCORED | All 6 STRIDE categories addressed |
| Overall 0–100 | **null** | Per §B.2, `overall_0_100` is null when any axis is BLOCKED/WITHHELD |

**Verdict: FAIL on enforcement-mode CSP + Trusted Types adoption (two high items); otherwise a strong posture with expected world-class fundamentals.**
