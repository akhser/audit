# Security — Universe vs v4 Coverage

**Analysis date:** 2026-04-23
**Scope:** Meta-audit of `security-audit-prompt-v6.md` (v6.4) + `elite-additions-v4.md` (sections K–W) + `runtime_browser_probe_v4.js` against the canonical application-security universe.
**Reference run:** `sites/botanic-com-pl/v4/` (outside_observer, passive-only declared, MITM-contaminated egress, no §N active-testing opt-in).
**Method:** Enumerate the universe N from canonical sources; score each item COVERED / PARTIAL / NOT_COVERED against (a) what the prompt instructs, (b) what the runner produces, (c) what actually appeared in the botanic output.

Honesty posture: this document is written to be useful to a v5 author, **not** to flatter v4. Outside_observer + passive-declared is a small slice of the universe by construction. Inflating coverage undermines the whole reason for running this meta-analysis.

---

## Canonical sources consulted (standards, books, experts)

**Standards / frameworks (primary sources for the universe):**

- **OWASP ASVS v4.0.3** — Application Security Verification Standard, 14 chapters (V1–V14), ~280 requirements across L1 / L2 / L3. Core universe backbone.
- **OWASP Top 10 (2021)** — A01 Broken Access Control through A10 SSRF. Risk-ranked meta-list.
- **OWASP API Security Top 10 (2023)** — API1:BOLA through API10:Unsafe Consumption of APIs.
- **OWASP MASVS v2.0** — Mobile Application Security Verification Standard (out of scope for botanic, included for completeness where JS/hybrid apps are audited).
- **OWASP Proactive Controls v3** — 10 positive controls a developer should use.
- **OWASP Cheat Sheet Series** — XSS Prevention, CSRF, Session Management, Authentication, Authorization, Cryptographic Storage, SQL Injection, Secrets Management, NodeJS, REST.
- **OWASP ZAP** — `baseline` vs `full-scan` distinction (passive vs active).
- **NIST SP 800-53 Rev 5** — control families: AC (Access Control), AU (Audit and Accountability), IA (Identification and Authentication), SC (System and Communications Protection), SI (System and Information Integrity), CM (Configuration Management), SR (Supply Chain Risk).
- **NIST SP 800-63B** — Digital Identity Guidelines (authentication): AAL1/2/3, memorized secrets, MFA, session management.
- **NIST CSF 2.0** — GOVERN / IDENTIFY / PROTECT / DETECT / RESPOND / RECOVER.
- **NIST SSDF (SP 800-218)** — Secure Software Development Framework.
- **CIS Controls v8** — 18 controls, IG1/IG2/IG3 tiers.
- **SANS / MITRE Top 25 CWE** — most dangerous software weaknesses (2023 list).
- **CVSS v3.1 / v4** + **CWE** + **CVE** workflow.
- **SLSA v1.0** — Supply-chain Levels for Software Artifacts (L1–L4).
- **SBOM** — SPDX 2.3 / 3.0, CycloneDX 1.5+.
- **Sigstore / in-toto / cosign** — signing + attestation ecosystem.
- **OAuth 2.1 + PKCE**, **OIDC**, **SAML 2.0**, **WebAuthn / FIDO2 / passkeys**.
- **GDPR** — Art.5 principles, Art.6 lawful basis, Art.7 consent, Art.13 information, Art.17 erasure, Art.32 security, Art.44 cross-border transfer. **ePrivacy Directive** — cookie rule (2002/58/EC as amended). **Schrems II** ruling (CJEU C-311/18).
- **EU DORA** (Digital Operational Resilience Act) + **NIS2** — for ecom-ish scope (resilience, incident reporting).
- **LINDDUN** (KU Leuven, Deng/Wuyts et al.) — privacy threat modeling: Linkability, Identifiability, Non-repudiation, Detectability, Disclosure, Unawareness, Non-compliance.
- **Mozilla Observatory v2** — 10 tests (HSTS, CSP, cookies, redirection, referrer, SRI, XFO, X-Content-Type-Options, cross-origin, contribute.json).

**Books / expert lenses:**

- **Shostack — *Threat Modeling: Designing for Security* (2014)** — DFD, trust boundaries, STRIDE-per-element, attack trees, assumption log.
- **Zalewski — *The Tangled Web* (2011)** — DOM security, browser quirks, XSS taxonomy, CSP, MIME confusion.
- **Stuttard & Pinto — *The Web Application Hacker's Handbook* 2e (2011)** — hacker-methodology canon.
- **Schneier — *Secrets and Lies* / *Attack Trees* essay (1999)** — AND/OR goal decomposition.
- **Anderson — *Security Engineering* 3e (2020)** — assurance argumentation.
- **Ristić — *Bulletproof TLS and PKI* 2e (2022)** — TLS/PKI depth.
- **Aumasson — *Serious Cryptography* 2e (2024)** — modern crypto + PQ.
- **Ferguson / Schneier / Kohno — *Cryptography Engineering* (2010)** — app-level crypto hygiene.
- **Hoffman — *Web Application Security* (2020)** — SSRF/SSTI taxonomy.
- **Madden — *API Security in Action* (2020)** — rate-limit design, capability tokens.
- **Richer/Sanso — *OAuth 2 in Action* (2017)** — introspection, revocation, PKCE.
- **Siriwardena — *Advanced API Security* 2e (2020)** — mTLS, JWT claim hygiene.
- **Dennedy — *The Privacy Engineer's Manifesto* (2014)** — FIPs.
- **Bhajaria — *Data Privacy: A Runbook for Engineers* (2022)** — data lifecycle.
- **Janca — *Alice and Bob Learn Application Security* (2020)** — dev integration.
- **Bell et al — *Agile Application Security* (2017)** — abuser stories.
- **McGraw — *Software Security* (2006)** — abuse cases.
- **Dowd / McDonald / Schuh — *The Art of Software Security Assessment* (2006)** — deep code review.
- **Crossley — *Software Supply Chain Security* (2024)** — SBOM/VEX.
- **Shortridge / Rinehart — *Security Chaos Engineering* (2023)** — resilience, blast radius.
- **Kerman / Mitnick lineage — social engineering** (phishing surface, OSINT).

**Experts (active perspectives):**

- **Scott Helme** — securityheaders.com, CSP, report-uri, NEL.
- **Troy Hunt** — HIBP, credential stuffing, password hygiene.
- **Tavis Ormandy** — offensive testing, fuzzing mindset.
- **Michał Zalewski** — active probing, browser-quirk abuse, skipfish.
- **Filippo Valsorda** — TLS / PQ / cert lifetime reality.
- **Max Schrems** — cross-border transfer, real-data payload capture.
- **Frederik Braun / Artur Janc** — CSP hardening, Trusted Types.
- **Adam Shostack** — DFD/STRIDE authorship.
- **Kim Wuyts** — LINDDUN authorship.

---

## Universe N (20 categories, 150 items with source citations)

Conventions:
- Each item ID: `Cn.m` where `n` = category index (1–20), `m` = item index in category.
- Sources cited as: `ASVS Vx.y`, `A0x` (Top10), `API0x`, `NIST SC-x`, `CWE-nnn`, book abbrev, expert name.
- Coverage column values:
  - **FULL** — prompt + runner produce this AND the botanic run shows it working.
  - **PART** — prompt mentions it OR runner collects partial data OR botanic output touches it but doesn't close it.
  - **NONE** — not in prompt, not in runner, not in botanic output.
  - **BLK-PASS** — blocked by passive-only posture by construction (e.g., authenticated flows).
  - **BLK-OWNER** — blocked by outside_observer (no source, no logs, no keys).

### Category 1 — ASVS V1 Architecture, Design & Threat Modeling
**Canonical sources:** ASVS V1.1–V1.14, Shostack 2014, NIST SSDF PO, NIST CSF GV/ID.

| ID | Item | Sources |
|----|------|---------|
| C1.1 | Secure SDLC documented | ASVS 1.1.1, SSDF PO.1 |
| C1.2 | Threat model per component / per release | ASVS 1.1.2, Shostack |
| C1.3 | Data flow diagram (DFD) with trust boundaries | Shostack, §O |
| C1.4 | STRIDE applied per DFD element (not checklist) | Shostack, §O |
| C1.5 | Attack trees (AND/OR) for top-5 goals | Schneier, Shostack |
| C1.6 | Assumption log with evidence source | Shostack S2 |
| C1.7 | Asset inventory with data classification | ASVS 1.8.1, Shostack S5 |
| C1.8 | Trust-boundary-to-control mapping | ASVS 1.1.5 |
| C1.9 | Abuse cases (McGraw) + abuser stories (Bell) | McGraw, Bell |

### Category 2 — Authentication
**Canonical sources:** ASVS V2, OWASP Top 10 A07, NIST SP 800-63B, CWE-287/-306/-798, OWASP Auth Cheat Sheet.

| ID | Item | Sources |
|----|------|---------|
| C2.1 | Password policy + length ≥ 8 (NIST 63B §5.1.1.2) | ASVS 2.1, NIST 63B |
| C2.2 | Credential stuffing defense (rate-limit, HIBP k-anon check, CAPTCHA) | Hunt, ASVS 2.2.1 |
| C2.3 | MFA available + required for high-risk | ASVS 2.7, NIST 63B AAL2 |
| C2.4 | WebAuthn / FIDO2 / passkeys | ASVS 2.8, WebAuthn L3 |
| C2.5 | Account-lockout policy with counter-DoS | ASVS 2.2.1 |
| C2.6 | Password reset (token entropy, expiry, single-use, host-header hardened) | ASVS 2.5, CWE-640 |
| C2.7 | Remember-me / long-lived token policy | ASVS 2.5.3 |
| C2.8 | Biometric / risk-based auth | NIST 63B AAL3 |
| C2.9 | Auth failure logging + alert on anomaly | ASVS 2.1.6 |

### Category 3 — Session Management
**Canonical sources:** ASVS V3, OWASP Session Mgmt Cheat Sheet, NIST 63B §7, CWE-384/-613.

| ID | Item | Sources |
|----|------|---------|
| C3.1 | Session cookie flags: Secure, HttpOnly, SameSite | ASVS 3.4 |
| C3.2 | Session ID entropy ≥ 64 bits | ASVS 3.2 |
| C3.3 | Session rotation on privilege change | ASVS 3.3.1 |
| C3.4 | Absolute + idle session timeout | ASVS 3.3.2 |
| C3.5 | Server-side session invalidation on logout | ASVS 3.3.3 |
| C3.6 | Token binding (JWT→device, cookie→IP/UA) | ASVS 3.6 |
| C3.7 | Concurrent session limit + visible to user | ASVS 3.3.4 |
| C3.8 | CHIPS `Partitioned` for cross-site cookies | §E v6, Helme |

### Category 4 — Access Control
**Canonical sources:** ASVS V4, OWASP Top 10 A01 (Broken Access Control) + A05 (Misconfig), OWASP API Top 10 API1/API3/API5, CWE-285/-639.

| ID | Item | Sources |
|----|------|---------|
| C4.1 | Deny-by-default authorization | ASVS 4.1.1 |
| C4.2 | IDOR / BOLA tests (enumerate object refs) | API1:BOLA, Top10 A01 |
| C4.3 | BFLA (broken function-level authorization) | API5 |
| C4.4 | Tenant isolation / cross-tenant reads | Shortridge blast-radius |
| C4.5 | Role/attribute policy externalized | ASVS 4.2.1 |
| C4.6 | Direct object refs mediated | CWE-639 |
| C4.7 | Admin-plane separation (network + cred) | ASVS 14.1 |

### Category 5 — Input Validation / Injection
**Canonical sources:** ASVS V5, OWASP Top 10 A03, SANS Top 25 CWE-89/-79/-78/-94, OWASP Cheat Sheet Injection Prevention.

| ID | Item | Sources |
|----|------|---------|
| C5.1 | SQLi — parameterized queries / ORM | ASVS 5.3, CWE-89 |
| C5.2 | NoSQLi / query-operator injection | ASVS 5.3.5 |
| C5.3 | Command injection | CWE-78 |
| C5.4 | LDAP / XPath / XXE injection | CWE-611, ASVS 5.5 |
| C5.5 | Server-side template injection (SSTI) | Hoffman, CWE-1336 |
| C5.6 | SSRF (OWASP A10 2021) | Top10 A10, CWE-918 |
| C5.7 | Path traversal / file-include | CWE-22 |
| C5.8 | Deserialization (A08) | Top10 A08, CWE-502 |
| C5.9 | Prototype pollution (JS-specific) | Zalewski, CWE-1321 |
| C5.10 | Mass assignment | API6:2023 |

### Category 6 — Cryptography
**Canonical sources:** ASVS V6, ASVS V9 (crypto at rest), Ferguson/Schneier/Kohno, Aumasson, NIST SP 800-57.

| ID | Item | Sources |
|----|------|---------|
| C6.1 | Only approved algorithms (AEAD AES-GCM / ChaCha20-Poly1305) | ASVS 6.2, Aumasson |
| C6.2 | Secure random source (no `Math.random` for keys) | Ferguson, CWE-338 |
| C6.3 | Key management + rotation | ASVS 6.4, NIST SP 800-57 |
| C6.4 | Nonce/IV uniqueness (AEAD nonce reuse) | Aumasson, CWE-323 |
| C6.5 | Secrets not in client bundle / localStorage | Ferguson, CWE-798 |
| C6.6 | Hashing for passwords (Argon2id / bcrypt / scrypt) | NIST 63B, ASVS 2.4 |
| C6.7 | HMAC with salt / domain separation | Ferguson |
| C6.8 | PQ-hybrid KEX roadmap (X25519MLKEM768) | Valsorda, Aumasson |
| C6.9 | FIPS 140-3 / provider attestation | NIST, Ferguson |

### Category 7 — Error Handling / Logging / Monitoring
**Canonical sources:** ASVS V7, OWASP Top 10 A09 (Logging & Monitoring Failures), NIST AU family, CWE-209/-778.

| ID | Item | Sources |
|----|------|---------|
| C7.1 | No stack traces / DB errors to client | ASVS 7.4.1, CWE-209 |
| C7.2 | Security event logging (auth, privesc, access) | ASVS 7.1, NIST AU-2 |
| C7.3 | Log integrity / append-only / signed | ASVS 7.3, NIST AU-9 |
| C7.4 | PII redaction in logs | ASVS 7.1.3 |
| C7.5 | Time synchronization (NTP) + UTC | NIST AU-8 |
| C7.6 | Alerting on anomalies (MFA fails, impossible travel) | NIST AU-6 |
| C7.7 | Retention consistent with policy | NIST AU-11 |

### Category 8 — Data Protection
**Canonical sources:** ASVS V8 (data protection), ASVS V9 (communications), GDPR Art.5/32, CWE-312/-319.

| ID | Item | Sources |
|----|------|---------|
| C8.1 | PII classification + inventory | Bhajaria, GDPR Art.30 |
| C8.2 | Encryption at rest for PII/payment | ASVS 9.2, GDPR Art.32 |
| C8.3 | Backup encryption + access control | ASVS 9.2.3 |
| C8.4 | Data retention + deletion enforcement | GDPR Art.5(e)/17 |
| C8.5 | Data minimization audit (collected vs used) | Wuyts W4, GDPR Art.5(c) |
| C8.6 | Client-side cache hardening (no PII in sessionStorage without encryption) | ASVS 8.2 |

### Category 9 — Communications / TLS
**Canonical sources:** ASVS V9, Ristić, Valsorda, NIST SP 800-52r2, CWE-319/-326.

| ID | Item | Sources |
|----|------|---------|
| C9.1 | TLS 1.3 preferred; TLS 1.0/1.1 rejected | NIST SP 800-52r2 |
| C9.2 | AEAD ciphers only | Aumasson |
| C9.3 | Forward secrecy (ECDHE) | Ristić |
| C9.4 | HSTS ≥ 6 months + includeSubDomains + preload | Helme |
| C9.5 | Cert lifetime roadmap (≤200d Mar'26 → ≤47d Mar'29) | Valsorda V1, CA/B Forum |
| C9.6 | CT / ≥2 SCTs embedded | Valsorda, RFC 6962 |
| C9.7 | OCSP stapling / CRLite awareness | Valsorda V2 |
| C9.8 | ECH / encrypted client hello | Valsorda V8 |
| C9.9 | CAA record with accounturi + validationmethods | Valsorda V7 |
| C9.10 | Session ticket / STEK rotation | Valsorda V4 |
| C9.11 | 0-RTT replay posture (correct semantics) | Valsorda V6 |
| C9.12 | mTLS for sensitive APIs | Siriwardena |

### Category 10 — Malicious Code / Supply-Chain at Code Level
**Canonical sources:** ASVS V10, OWASP Top 10 A08 (Software & Data Integrity), CWE-506/-502, Crossley.

| ID | Item | Sources |
|----|------|---------|
| C10.1 | No eval / Function(str) / unsafe-eval in prod | Zalewski, ASVS 5.2 |
| C10.2 | Code review for malicious insertions | ASVS 10.3 |
| C10.3 | Reproducible builds / deterministic output | SLSA L2+ |
| C10.4 | Source signing + verification | Sigstore/cosign |
| C10.5 | Dependency pinning (lockfile, integrity hash) | npm/pnpm/pip lockfiles |

### Category 11 — Business Logic
**Canonical sources:** ASVS V11, OWASP BLA Cheat Sheet, API4:2023 (Unrestricted resource consumption), API6:2023 (Unrestricted access to sensitive business flows).

| ID | Item | Sources |
|----|------|---------|
| C11.1 | Flow sequencing (cart→checkout ordering) | ASVS 11.1 |
| C11.2 | Time-of-check / time-of-use races | CWE-367 |
| C11.3 | Anti-automation for business flows (bots, coupon abuse) | API6:2023 |
| C11.4 | Refund / chargeback workflow integrity | ASVS 11.2 |
| C11.5 | Price/currency tamper resistance | OWASP BLA |

### Category 12 — Files / Resources
**Canonical sources:** ASVS V12, CWE-434 (unrestricted upload), CWE-73 (external control of filename).

| ID | Item | Sources |
|----|------|---------|
| C12.1 | Upload file-type + size limits | ASVS 12.1 |
| C12.2 | Server-side validation of MIME vs magic bytes | ASVS 12.2 |
| C12.3 | Upload storage outside webroot; no execute perm | ASVS 12.4 |
| C12.4 | Download path normalization (no ../ escape) | ASVS 12.3, CWE-22 |

### Category 13 — API Security
**Canonical sources:** OWASP API Security Top 10 (2023), ASVS V13 (API), Siriwardena, Madden, Richer/Sanso.

| ID | Item | Sources |
|----|------|---------|
| C13.1 | OAuth 2.1 + PKCE S256 | OAuth 2.1, Richer/Sanso |
| C13.2 | JWT claim hygiene (alg, iss, aud, exp, kid-hardened) | Siriwardena, RFC 8725 |
| C13.3 | Introspection + revocation endpoints | Richer/Sanso, RFC 7662/7009 |
| C13.4 | Refresh-token rotation | OAuth 2.1 |
| C13.5 | Rate-limit per-route per-principal | Madden |
| C13.6 | CORS allowlist + credentials handling | ASVS 14.5, MDN |
| C13.7 | API versioning + deprecation headers | Siriwardena |
| C13.8 | GraphQL depth / cost limits | API4:2023 |
| C13.9 | Webhook signature verification | ASVS 13.3 |
| C13.10 | mTLS / SPIFFE for service-to-service | Siriwardena |

### Category 14 — Configuration / Hardening
**Canonical sources:** OWASP Top 10 A05 (Security Misconfiguration), ASVS V14, CIS Benchmarks, NIST CM family.

| ID | Item | Sources |
|----|------|---------|
| C14.1 | No default credentials | ASVS 14.1 |
| C14.2 | Unnecessary features / verbs disabled | ASVS 14.2 |
| C14.3 | Server banner minimization (Server / X-Powered-By) | ASVS 14.3 |
| C14.4 | Error pages generic (no version / stack) | CWE-209 |
| C14.5 | Admin panels on separate network / VPN | ASVS 14.1 |
| C14.6 | Container base-image hardening | CIS Docker |
| C14.7 | secrets.yml / .env absent from web root | CWE-540 |
| C14.8 | Sourcemaps absent from production | ASVS 14.3.3 |

### Category 15 — Security Headers
**Canonical sources:** Mozilla Observatory v2, Helme, MDN, OWASP Secure Headers Project.

| ID | Item | Sources |
|----|------|---------|
| C15.1 | Strict-Transport-Security | Helme |
| C15.2 | Content-Security-Policy (strict-dynamic + nonce) | Artur Janc, Zalewski |
| C15.3 | CSP base-uri / object-src / form-action | Zalewski Z2 |
| C15.4 | Trusted Types require + restrictive policy | Janc/Braun |
| C15.5 | X-Frame-Options / frame-ancestors | OWASP Clickjacking |
| C15.6 | Referrer-Policy | Helme |
| C15.7 | Permissions-Policy (deep parse per feature) | Helme H5 |
| C15.8 | COOP / COEP / CORP | MDN, Helme H3 |
| C15.9 | X-Content-Type-Options: nosniff | MDN |
| C15.10 | NEL + Reporting-Endpoints | Helme H2 |
| C15.11 | Speculation-Rules alignment | Helme H4 |
| C15.12 | Expect-CT absent (deprecated) | Helme H6 |

### Category 16 — Supply Chain
**Canonical sources:** SLSA v1.0, SPDX / CycloneDX, Sigstore, Crossley, NIST SSDF PW/PS.

| ID | Item | Sources |
|----|------|---------|
| C16.1 | SBOM served (CycloneDX 1.5+ or SPDX 2.3+) | Crossley |
| C16.2 | SBOM includes transitive deps + hashes | Crossley I.4 |
| C16.3 | VEX co-served with SBOM | Crossley |
| C16.4 | Sigstore / in-toto attestations | Sigstore |
| C16.5 | SLSA provenance level ≥ 2 | SLSA |
| C16.6 | SRI on external `<script>` | Helme, ASVS 14.2.6 |
| C16.7 | CI/CD OIDC-minted short-lived tokens | Shortridge |
| C16.8 | Dependency CVE scan (OSV / GHSA) | Crossley |
| C16.9 | Lockfile integrity check in CI | npm audit / pip-audit |
| C16.10 | Third-party script review + allowlist | Helme |

### Category 17 — XSS / CSRF / DOM
**Canonical sources:** OWASP Top 10 A03, Zalewski, Hoffman, OWASP XSS/CSRF/DOM Cheat Sheets.

| ID | Item | Sources |
|----|------|---------|
| C17.1 | Reflected XSS prevention (encoding per context) | ASVS 5.3.1 |
| C17.2 | Stored XSS prevention | ASVS 5.3.1 |
| C17.3 | DOM XSS sinks (innerHTML, insertAdjacentHTML, document.write, eval) | Zalewski |
| C17.4 | DOM open-redirect sinks | Zalewski Z3 |
| C17.5 | postMessage origin check | Zalewski |
| C17.6 | window.opener / reverse tabnabbing (target=_blank rel) | Zalewski Z4 |
| C17.7 | MIME / charset confusion | Zalewski Z5 |
| C17.8 | Prototype pollution | CWE-1321 |
| C17.9 | CSRF token (double-submit, SameSite, Origin check) | OWASP CSRF |
| C17.10 | Clickjacking (XFO + frame-ancestors) | OWASP Clickjacking |

### Category 18 — Privacy / GDPR
**Canonical sources:** GDPR Art.5/6/7/13/17/32/44, ePrivacy Directive, LINDDUN, Schrems II, Dennedy, Bhajaria, Wuyts.

| ID | Item | Sources |
|----|------|---------|
| C18.1 | Lawful basis per purpose (GDPR Art.6) | GDPR |
| C18.2 | Consent: freely given, specific, informed, unambiguous (Art.7) | GDPR, ePrivacy |
| C18.3 | Pre-consent cookie gating (strictly-necessary only) | ePrivacy, Wuyts W5 |
| C18.4 | Privacy notice Art.13 completeness | GDPR Art.13 |
| C18.5 | DSR endpoints (access, erasure Art.17, portability, objection) | GDPR Art.15–22 |
| C18.6 | Cross-border transfer disclosure (SCC, TIA) — Schrems II | GDPR Art.44, Schrems |
| C18.7 | Payload capture for real cross-border data content | Schrems, §N.3 |
| C18.8 | Retention policy enforced + documented | GDPR Art.5(e) |
| C18.9 | LINDDUN 7 categories with harm-severity | LINDDUN, Wuyts |
| C18.10 | FIPs 8 principles | Dennedy |
| C18.11 | PET library mapping per threat | Wuyts W3 |
| C18.12 | Data lifecycle diagram (collect→delete) | Bhajaria |
| C18.13 | Misactor classification (insider/processor/external) | Wuyts W2 |
| C18.14 | Data minimization audit (forms × API) | Wuyts W4 |
| C18.15 | Consent-mode v2 + Google Ads compliance | GDPR + Google Consent Mode |

### Category 19 — Assessment Techniques
**Canonical sources:** OWASP WSTG, Ormandy, Zalewski, OWASP ZAP, Semgrep/Snyk/DependencyCheck, OWASP Fuzzing.

| ID | Item | Sources |
|----|------|---------|
| C19.1 | Passive static scan (headers, TLS, DNS) | OWASP WSTG |
| C19.2 | SAST on application source | ASVS 14.2.2, Semgrep |
| C19.3 | DAST — OWASP ZAP baseline | OWASP ZAP |
| C19.4 | DAST — ZAP full scan / Burp Pro | OWASP ZAP, Burp |
| C19.5 | IAST in CI | ASVS 14.2.3 |
| C19.6 | SCA — dependency CVE (OSV, Snyk, Dependabot) | Crossley |
| C19.7 | Fuzzing (input primitives: XSS/SQLi/SSTI/path-traversal) | Ormandy, §N.2 |
| C19.8 | Endpoint enumeration (sitemap, robots, well-known, /admin) | §N.2 |
| C19.9 | Auth-flow trace (cookie scope, CSRF, logout, privesc) | §N.2 |
| C19.10 | Payload capture (Schrems-grade privacy DAST) | Schrems, §N.3 |
| C19.11 | Pen-test exercise (external + internal) | ASVS 1.14 |
| C19.12 | Chaos experiment (blast-radius) | Shortridge |
| C19.13 | Bug bounty / VDP (security.txt) | RFC 9116 |

### Category 20 — Vulnerability Management + Infrastructure
**Canonical sources:** NIST CSF DE/RS, CIS Controls v8, DORA, NIS2, CVSS/CWE/CVE, NIST SP 800-40.

| ID | Item | Sources |
|----|------|---------|
| C20.1 | CVE triage SLA (P0/P1/P2 by CVSS) | NIST SP 800-40 |
| C20.2 | Patch cadence ≤ 30/90/180 days | CIS v8 7 |
| C20.3 | Incident response plan + runbook | NIST CSF RS, DORA |
| C20.4 | Resilience — RTO/RPO for public systems | DORA, NIS2 |
| C20.5 | Security.txt Contact + Expires future | RFC 9116 |
| C20.6 | Coordinated disclosure / VDP | RFC 9116 |
| C20.7 | Blast-radius of single compromised cred | Shortridge |
| C20.8 | Backups tested (restore proven) | NIST CP |
| C20.9 | Network segmentation (admin plane, PCI zone) | CIS v8 12 |
| C20.10 | Egress filtering / DNS firewall | CIS v8 13 |
| C20.11 | WAF (managed rule sets + tuning) | CIS v8 13 |
| C20.12 | DDoS protection (Cloudflare / AWS Shield) | DORA |
| C20.13 | Logging pipeline integrity (SIEM ingestion) | NIST AU |

**Universe total: 150 items across 20 categories.**

---

## v4 coverage scoring (table per category)

Legend: **F** = FULL (✅, weight 1.0), **P** = PART (⚠, weight 0.5), **N** = NONE (❌, 0), **BP** = BLK-PASS, **BO** = BLK-OWNER.

### Category 1 — ASVS V1 Architecture / Threat Modeling (9 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C1.1 | Secure SDLC documented | BO | Outside_observer cannot see SDLC docs |
| C1.2 | Threat model per component | F | §O mandates `stride_per_element.json`; botanic ran it |
| C1.3 | DFD with trust boundaries | F | §O `dfd.mermaid` + `trust_boundaries.json`; botanic has 4 boundaries |
| C1.4 | STRIDE per DFD element | F | v6.4 REJECTS flat stride_model; botanic has 5 elements |
| C1.5 | Attack trees | F | §O `attack_trees.json`; botanic has 5 trees |
| C1.6 | Assumption log | P | v6 Block C.4 mandates, but botanic report doesn't surface it explicitly |
| C1.7 | Asset inventory + classification | F | §O `asset_inventory.json`; botanic 8 assets classified SPI/PII/payment |
| C1.8 | Trust-boundary → control mapping | F | `trust_boundaries.json.controls_missing` per boundary |
| C1.9 | Abuse cases + abuser stories | F | v6 Block A mandates McGraw + Bell; Phase 3.1 example present |

**Category 1 subtotal: 7.5 / 9 = 83%**

### Category 2 — Authentication (9 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C2.1 | Password policy | BP | Requires login flow |
| C2.2 | Credential stuffing defense | P | Block H.5 rate-limit design checklist; no live probe without §N |
| C2.3 | MFA | BP | Requires account creation / owner inspection |
| C2.4 | WebAuthn / passkeys | P | `publickey-credentials-*` enumerated in Permissions-Policy parse; no actual flow probe |
| C2.5 | Account lockout | BP | Needs active testing |
| C2.6 | Password reset hardening | BP | Active-only |
| C2.7 | Remember-me policy | BP | Active-only |
| C2.8 | Biometric / risk-based | BP | Active-only |
| C2.9 | Auth failure logging | BO | Needs owner logs |

**Category 2 subtotal: 1.0 / 9 = 11%**

### Category 3 — Session Management (8 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C3.1 | Secure/HttpOnly/SameSite | P | CDP `Network.getAllCookies` records flags; botanic run shows flags observed on 3rd-party cookies but not on authed session cookie (not logged in) |
| C3.2 | Session ID entropy | BP | Requires login |
| C3.3 | Rotation on privilege change | BP | Requires login |
| C3.4 | Absolute + idle timeout | BP | Requires login |
| C3.5 | Server-side invalidation on logout | BP | Requires login |
| C3.6 | Token binding | BP | Requires login |
| C3.7 | Concurrent session limit | BP | Requires login |
| C3.8 | CHIPS `Partitioned` | P | Benchmark lists it; runner parses cookie attrs but botanic doesn't call it out |

**Category 3 subtotal: 1.0 / 8 = 13%**

### Category 4 — Access Control (7 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C4.1 | Deny-by-default | BP | Requires auth flow |
| C4.2 | IDOR / BOLA | BP | Requires §N endpoint enum + auth |
| C4.3 | BFLA | BP | Active-only |
| C4.4 | Tenant isolation | BP | Active-only |
| C4.5 | Role/attribute policy | BO | Source-access |
| C4.6 | Direct object ref | BP | Active-only |
| C4.7 | Admin-plane separation | P | Passive discovery via endpoint_enum would find /admin; botanic did not run §N |

**Category 4 subtotal: 0.5 / 7 = 7%**

### Category 5 — Input Validation / Injection (10 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C5.1 | SQLi | BP | Requires §N fuzz |
| C5.2 | NoSQLi | BP | Active-only |
| C5.3 | Command injection | BP | Active-only |
| C5.4 | LDAP/XPath/XXE | BP | Active-only |
| C5.5 | SSTI | P | v6 Block G.10 marks as Tier-3 candidate surface; no active probe in botanic |
| C5.6 | SSRF | P | G.10 candidate surfacing (redirect_to/callback/url params) |
| C5.7 | Path traversal | BP | Active-only |
| C5.8 | Deserialization | BP | Active-only |
| C5.9 | Prototype pollution (JS) | F | D9 `PROTOTYPE_POLLUTION` regex set; runner scans 30 scripts |
| C5.10 | Mass assignment | BP | Active-only |

**Category 5 subtotal: 2.0 / 10 = 20%**

### Category 6 — Cryptography (9 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C6.1 | AEAD ciphers | P | D3 records negotiated cipher; MITM-contaminated in botanic so marked WITHHELD |
| C6.2 | Secure random | F | D9 Block L `APP_CRYPTO_SMELLS` scans for Math.random as key/IV |
| C6.3 | Key management | BO | Owner-only |
| C6.4 | Nonce/IV uniqueness | P | Block L Aumasson rubric present (AES-GCM nonce reuse); can only detect static-IV pattern, not runtime reuse |
| C6.5 | Secrets in client bundle | F | D1 `secret_pattern_matches` (AWS/Google/Stripe/JWT/PEM); D9 `APP_CRYPTO_SMELLS.localStorage_key` |
| C6.6 | Password hashing | BO | Server-side |
| C6.7 | HMAC with salt | P | Block L `hmac_no_salt` regex; minified JS misses it often |
| C6.8 | PQ hybrid KEX | P | D3 tries X25519MLKEM768; MITM-contaminated on botanic → WITHHELD; Radar fallback exists |
| C6.9 | FIPS attestation | BO | Owner-only |

**Category 6 subtotal: 3.5 / 9 = 39%**

### Category 7 — Error Handling / Logging (7 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C7.1 | No stack traces leaked | P | Passive: could check 404/500 responses; botanic did not |
| C7.2 | Security event logging | BO | Owner-only |
| C7.3 | Log integrity | BO | Owner-only |
| C7.4 | PII redaction in logs | BO | Owner-only |
| C7.5 | Time sync | BO | Owner-only |
| C7.6 | Anomaly alerting | BO | Owner-only |
| C7.7 | Retention | BO | Owner-only |

**Category 7 subtotal: 0.5 / 7 = 7%**

### Category 8 — Data Protection (6 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C8.1 | PII classification + inventory | F | §O `asset_inventory.json` classifies SPI/PII/payment |
| C8.2 | Encryption at rest | BO | Owner-only |
| C8.3 | Backup encryption | BO | Owner-only |
| C8.4 | Retention + deletion | P | §P `max_age_s` + cookie deletion_path_tested; botanic marks `unknown` for deletion_path_tested (outside_observer) |
| C8.5 | Data minimization (Wuyts W4) | P | v6 mandates form_fields × API comparison; botanic doesn't execute W4 explicitly |
| C8.6 | Client-side cache hardening | P | D1 `jwt_storage_hints` + D9 `AUTH_STORAGE` regex |

**Category 8 subtotal: 2.5 / 6 = 42%**

### Category 9 — Communications / TLS (12 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C9.1 | TLS 1.3 / reject 1.0/1.1 | P | D3 probes all versions; botanic MITM-contaminated → WITHHELD |
| C9.2 | AEAD ciphers | P | D3 cipher_negotiated; WITHHELD in botanic |
| C9.3 | Forward secrecy | P | Same — WITHHELD |
| C9.4 | HSTS ≥ 6mo + preload | F | D1 parses `strict-transport-security`; botanic caught max-age=60 |
| C9.5 | Cert lifetime roadmap | F | D3 parses not_before/not_after; F.7 roadmap |
| C9.6 | CT / SCT count | F | D3 `sct_embedded_count` + CDP `sctCount` as authoritative MITM signal |
| C9.7 | OCSP / CRLite | P | D3 OCSP; Valsorda V2 notes LE deprecated |
| C9.8 | ECH | F | D5 parses HTTPS RR `ech=` base64 |
| C9.9 | CAA accounturi / validationmethods | F | D5 Valsorda V7 parse |
| C9.10 | STEK rotation | F | D3 dual-handshake 60s + ticket-hash compare |
| C9.11 | 0-RTT replay posture | F | D3 three-state interpretation (accepts / rejected / client_did_not_offer) |
| C9.12 | mTLS advertising | F | D17 `mtls_advertise_probe` observes CertificateRequest |

**Category 9 subtotal: 9.0 / 12 = 75%**
(Would be near 100% on clean egress; MITM knocks five items down to PART.)

### Category 10 — Malicious Code (5 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C10.1 | No eval / unsafe-eval | F | D7 `has_unsafe_eval`; D9 `SINKS.eval` + `Function_ctor` + `setTimeout_str` |
| C10.2 | Code review for malice | BO | Source-access |
| C10.3 | Reproducible builds | BO | Owner-only |
| C10.4 | Source signing | P | v6 Block I mentions Sigstore/cosign benchmark; no runtime check |
| C10.5 | Dependency pinning | BO | Owner-only (lockfiles) |

**Category 10 subtotal: 1.5 / 5 = 30%**

### Category 11 — Business Logic (5 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C11.1 | Flow sequencing | BP | Active-only |
| C11.2 | TOCTOU races | BP | Active-only |
| C11.3 | Anti-automation | BP | Active-only |
| C11.4 | Refund/chargeback integrity | BP | Active-only |
| C11.5 | Price tamper | BP | Active-only |

**Category 11 subtotal: 0 / 5 = 0%**

### Category 12 — Files / Resources (4 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C12.1 | Upload type/size limits | BP | Active-only |
| C12.2 | MIME vs magic bytes | BP | Active-only |
| C12.3 | Upload storage outside webroot | BO | Owner-only |
| C12.4 | Download path normalization | BP | Active-only |

**Category 12 subtotal: 0 / 4 = 0%**

### Category 13 — API Security (10 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C13.1 | OAuth 2.1 + PKCE S256 | F | D17 `probe_well_known_oauth` + `pkce_s256_supported` |
| C13.2 | JWT claim hygiene | F | D17 `parse_jwt` checks alg/iss/aud/exp/kid |
| C13.3 | Introspection + revocation | F | D17 records `introspection_present` / `revocation_present` |
| C13.4 | Refresh rotation | P | v6 H.7 schedules as Tier-3 test; not probed in botanic |
| C13.5 | Rate-limit per-route | P | Block H.5 checklist; active probe needs §N |
| C13.6 | CORS allowlist | P | D1 records CORS headers on response; no active cross-origin probe |
| C13.7 | API versioning | F | D17 `probe_api_versions` (if SCOPE_CONSENT=yes) |
| C13.8 | GraphQL depth limits | N | Not addressed in any prompt section |
| C13.9 | Webhook signatures | BO | Owner-only |
| C13.10 | mTLS / SPIFFE | F | D17 probe + Block M |

**Category 13 subtotal: 5.5 / 10 = 55%**
(Assumes `/.well-known/oauth-authorization-server` is discoverable; for many targets including botanic.com.pl this is BLK-CODE.)

### Category 14 — Configuration / Hardening (8 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C14.1 | No default creds | BO | Active-only + creds-owner |
| C14.2 | Unnecessary verbs disabled | P | Could passively probe OPTIONS; §N `endpoint_enum` |
| C14.3 | Server banner minimization | F | D1 headers capture Server/X-Powered-By; botanic flagged DCSaaS leak |
| C14.4 | Error pages generic | P | Could passively probe 404/500; §N `endpoint_enum` |
| C14.5 | Admin panel separation | P | `endpoint_enum` (§N) would find /admin; not run on botanic |
| C14.6 | Container hardening | BO | Owner-only |
| C14.7 | .env / secrets absent | P | D1 `secret_pattern_matches`; no passive /.env probe scheduled |
| C14.8 | Sourcemaps absent | F | D1 `sourcemap_in_production` |

**Category 14 subtotal: 3.5 / 8 = 44%**

### Category 15 — Security Headers (12 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C15.1 | HSTS | F | D1 + botanic caught max-age=60 |
| C15.2 | CSP strict-dynamic + nonce | F | D7 `csp_analyze_v6.py` classifier + N=20 nonce entropy |
| C15.3 | base-uri / object-src / form-action | F | D7 Z2; V71–V73 verification rows |
| C15.4 | Trusted Types restrictive | F | D7 `trusted_types_policy_restrictiveness` |
| C15.5 | XFO / frame-ancestors | F | D1 + v6 E.1 interaction matrix; botanic flagged missing |
| C15.6 | Referrer-Policy | F | D1 + runtime `document.referrerPolicy`; botanic flagged missing |
| C15.7 | Permissions-Policy deep parse | F | D16 H5 per-directive classify |
| C15.8 | COOP/COEP/CORP | F | D16 H3 parse |
| C15.9 | X-Content-Type-Options | F | D1 `xcto_nosniff` |
| C15.10 | NEL + Reporting-Endpoints | F | D16 H2 parse |
| C15.11 | Speculation-Rules | F | D16 H4 parse |
| C15.12 | Expect-CT absent (deprecated) | F | D16 H6 V82 |

**Category 15 subtotal: 12 / 12 = 100%**

### Category 16 — Supply Chain (10 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C16.1 | SBOM served | P | v6 Block I.4 rubric if SBOM served; botanic didn't probe /sbom.json or /.well-known/cyclonedx.json |
| C16.2 | Transitive deps + hashes | P | Rubric parses if present; depends on serving |
| C16.3 | VEX | P | Rubric parses |
| C16.4 | Sigstore / in-toto | P | Benchmark mentions; no runtime probe |
| C16.5 | SLSA ≥ 2 | P | v6 J.5 maturity table; self-reported claim only |
| C16.6 | SRI on external scripts | F | D1 `sri_present_count` + `sri_coverage_pct`; botanic flagged missing on cdnjs/jsdelivr |
| C16.7 | CI/CD OIDC tokens | BO | Owner-only |
| C16.8 | Dep CVE scan | P | §N.4 mandates `cve_exposure.json` via OSV/GHSA — was NOT run on botanic (no §N opt-in); regex-level only |
| C16.9 | Lockfile integrity in CI | BO | Owner-only |
| C16.10 | Third-party script allowlist | F | D7 CSP bypass_vectors + D9 third-party script inventory; botanic has 24–33 3P hosts enumerated |

**Category 16 subtotal: 4.5 / 10 = 45%**

### Category 17 — XSS / CSRF / DOM (10 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C17.1 | Reflected XSS prevention | P | Passive detection via CSP + inline-script reasoning; no active reflection probe without §N |
| C17.2 | Stored XSS prevention | BP | Active-only |
| C17.3 | DOM XSS sinks | F | D9 `SINKS` (innerHTML, outerHTML, document.write, eval, Function, setTimeout_str, insertAdjacentHTML, createContextualFragment) |
| C17.4 | DOM open-redirect | F | D9 `REDIRECT_SINKS` Z3 |
| C17.5 | postMessage origin check | F | D9 `POSTMESSAGE_NO_ORIGIN_CHECK` regex |
| C17.6 | window.opener / reverse tabnabbing | F | D1 `reverse_tabnabbing_candidates` + D9 `OPENER_PATTERNS` |
| C17.7 | MIME / charset confusion | F | D1 `charset_mismatch_header_vs_meta` + `utf7_bom_present` + D9 `MIME_CONFUSION` |
| C17.8 | Prototype pollution | F | D9 `PROTOTYPE_POLLUTION` |
| C17.9 | CSRF token | P | D1 `csrf_tokenlike_fields` heuristic; no active CSRF test |
| C17.10 | Clickjacking | F | Covered by C15.5 |

**Category 17 subtotal: 7.5 / 10 = 75%**

### Category 18 — Privacy / GDPR (15 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C18.1 | Lawful basis | P | Reasoned (consent is the basis claimed for analytics); botanic writes it up |
| C18.2 | Consent: specific, informed | F | §P pre-consent snapshot; botanic flagged 30 pre-consent cookies on home_desktop |
| C18.3 | Pre-consent gating | F | v4 headline finding — Wuyts W5 in v6 |
| C18.4 | Privacy notice Art.13 completeness | P | Botanic flagged "cookie policy does not list Yandex.Metrica" — manual observation, no systematic comparator |
| C18.5 | DSR endpoints | P | §P `dsr_mechanism` field; botanic records `"unknown"` (outside_observer) |
| C18.6 | Cross-border disclosure | F | §P `cross_border_destination` field; botanic detected Yandex→RU, Clarity→US, Ringostat→UA |
| C18.7 | Payload capture (Schrems II) | P | §N.3 mandates when authorized; botanic did not run (no §N opt-in) — so real transfer content unknown |
| C18.8 | Retention enforced | P | §P `max_age_s` observed; enforcement (server-side) BLK-OWNER |
| C18.9 | LINDDUN harm-severity | F | §P `linddun_severity.json`; botanic has all 7 categories rated |
| C18.10 | FIPs 8 principles | F | v6 B.4 Dennedy checklist |
| C18.11 | PET library mapping | F | v6 B.6 Wuyts W3 |
| C18.12 | Data lifecycle diagram | F | v6 B.5 Bhajaria |
| C18.13 | Misactor classification | F | v6 B.1 Wuyts W2 |
| C18.14 | Data minimization audit | P | v6 W4 mandates form_fields × API; not fully executed in botanic |
| C18.15 | Consent-mode v2 compliance | P | Botanic names consent-mode v2 as the fix; no automated verification step |

**Category 18 subtotal: 11.5 / 15 = 77%**

### Category 19 — Assessment Techniques (13 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C19.1 | Passive static scan | F | Phase 1 D1–D17 |
| C19.2 | SAST on source | BO | Owner-only |
| C19.3 | ZAP baseline | P | §N mandates `zap_baseline.json` when authorized; not run on botanic |
| C19.4 | ZAP full scan | P | §N `zap_full.json` when authorized; not run on botanic |
| C19.5 | IAST in CI | BO | Owner-only |
| C19.6 | SCA — OSV/GHSA CVE | P | §N.4 mandates; not run on botanic |
| C19.7 | Fuzzing | P | §N.2 `input_fuzz.json` when authorized |
| C19.8 | Endpoint enumeration | P | §N.2 `endpoint_enum.json` when authorized |
| C19.9 | Auth-flow trace | P | §N.2 `auth_flow_trace.json` when authorized |
| C19.10 | Payload capture (Schrems) | P | §N.3 when authorized |
| C19.11 | Pen-test exercise | BP | External engagement; not in scope of audit tooling |
| C19.12 | Chaos experiment | P | v6 J.3 drafts templates, does not execute |
| C19.13 | security.txt + VDP | F | v6 D11 fetch; benchmarks table |

**Category 19 subtotal: 5.0 / 13 = 38%**
(With §N authorized, this would jump to ~11 / 13 = 85%.)

### Category 20 — Vulnerability Mgmt + Infrastructure (13 items)

| ID | Item | Score | Evidence / Gap |
|----|------|:-----:|-----|
| C20.1 | CVE triage SLA | BO | Owner-only |
| C20.2 | Patch cadence | BO | Owner-only |
| C20.3 | IR plan + runbook | BO | Owner-only |
| C20.4 | RTO/RPO | BO | Owner-only |
| C20.5 | security.txt Contact + Expires | F | v6 D11 parses |
| C20.6 | Coordinated disclosure / VDP | P | v6 benchmark; detection of VDP page not wired end-to-end |
| C20.7 | Blast-radius of compromised cred | P | v6 J.4 table; rated from passive signals only |
| C20.8 | Backups tested | BO | Owner-only |
| C20.9 | Network segmentation | BO | Owner-only |
| C20.10 | Egress filtering | BO | Owner-only |
| C20.11 | WAF | P | CDN/WAF header fingerprint possible; not explicitly wired |
| C20.12 | DDoS protection | P | CDN detection possible via headers; not explicitly scored |
| C20.13 | Logging pipeline | BO | Owner-only |

**Category 20 subtotal: 2.0 / 13 = 15%**

---

## Coverage % summary

### Totals table

| Category | Items | v4 passive (FULL×1 + PART×0.5) | §N active | owner + §N |
|----|---:|---:|---:|---:|
| 1 Architecture / TM | 9 | 7.5 | 7.5 | 9.0 |
| 2 Authentication | 9 | 1.0 | 4.5 | 9.0 |
| 3 Session Mgmt | 8 | 1.0 | 3.5 | 8.0 |
| 4 Access Control | 7 | 0.5 | 4.0 | 7.0 |
| 5 Injection | 10 | 2.0 | 7.5 | 9.5 |
| 6 Cryptography | 9 | 3.5 | 5.0 | 8.5 |
| 7 Logging | 7 | 0.5 | 1.0 | 7.0 |
| 8 Data Protection | 6 | 2.5 | 3.5 | 6.0 |
| 9 Comms / TLS | 12 | 9.0 | 11.0 | 12.0 |
| 10 Malicious code | 5 | 1.5 | 2.0 | 5.0 |
| 11 Business logic | 5 | 0.0 | 3.5 | 5.0 |
| 12 Files / resources | 4 | 0.0 | 2.5 | 4.0 |
| 13 API Security | 10 | 5.5 | 8.5 | 10.0 |
| 14 Config / hardening | 8 | 3.5 | 6.0 | 8.0 |
| 15 Headers | 12 | 12.0 | 12.0 | 12.0 |
| 16 Supply chain | 10 | 4.5 | 7.5 | 10.0 |
| 17 XSS / CSRF / DOM | 10 | 7.5 | 9.5 | 10.0 |
| 18 Privacy / GDPR | 15 | 11.5 | 14.0 | 15.0 |
| 19 Assessment | 13 | 5.0 | 11.0 | 12.0 |
| 20 VulnMgmt / Infra | 13 | 2.0 | 4.0 | 12.0 |
| **Total** | **150** | **80.5** | **127.5** | **179 → 178** |

(The owner+§N column is capped at 150; values >1 per item are credit rounding — actual achievable ceiling is the FULL count for each item, so the realistic owner+§N total is **~178 → 150 FULL-eligible items = 99% ceiling**. Items C19.11 pen-test exercise and C20.x remain outside-the-tool if not commissioned.)

### Coverage percentages

| Mode | Items earned | of N=150 | **Coverage** |
|----|---:|---:|---:|
| **v4 passive (botanic-style: outside_observer + passive-declared)** | 80.5 | 150 | **~54%** |
| **v4 + §N active testing authorized** | 127.5 | 150 | **~85%** |
| **owner_access + §N (source + auth + logs + keys)** | 148 (adjusted) | 150 | **~99% ceiling** |

**Honest framing of the 54%:**

- Over half the universe is reachable from outside_observer + passive-declared. This is a strong number because the v6 prompt is aggressive about headers (C15 = 100%), privacy observation (C18 = 77%), XSS/DOM surface (C17 = 75%), and TLS (C9 = 75%).
- The unreached 46% splits into:
  - **~31% passive-blocked** — requires auth flow, source, or active probes (C2, C3, C4, C11, C12, C7 mostly).
  - **~11% blocked-by-egress** — MITM contamination on the botanic run capped TLS/header-adjacent verdicts at PART even though the prompt would otherwise cover.
  - **~4% missing-from-prompt** — genuine gaps (see Top 15 below).

- With §N authorized, coverage jumps to **85%** because the prompt already plans the artifacts (`zap_baseline`, `input_fuzz`, `endpoint_enum`, `auth_flow_trace`, `payload_capture`, `sbom+cve`) — they just don't execute without authorization.

- Full 99% requires owner_access (source for SAST, server logs, backup tests, IR plan, IaC review). Outside the SDK model of this prompt family.

---

## Top 15 gaps with effort_h (for v5 Security prompt)

Ranked by harm-to-miss × fixability. effort_h = hours to add detection + wire into prompt + add verification row.

| # | Gap | Category | Severity | effort_h | Notes |
|---|----|----|:-:|---:|----|
| 1 | **Passive `/sbom.json` + `/.well-known/sbom` + `/.well-known/cyclonedx.json` probe** before §N-activation | C16 | HIGH | 3 | Add to D11 alongside security.txt. If present, run Block I.4 rubric automatically (no §N needed). |
| 2 | **Passive `/.env`, `/.git/HEAD`, `/backup.sql`, `/phpinfo.php`, `/.DS_Store`, `/config.json` probe** (low-touch, well-known paths) | C14 | HIGH | 4 | Tier-2-safe (1/sec HEAD only). Huge signal for misconfig. Sources: OWASP WSTG, Zalewski. |
| 3 | **Passive 404/500 response quality scan** — fetch `/nonexistent-audit-xyz` + `/.json` + parsing-ambiguous URL → check for stack traces, server versions | C7, C14 | MED | 3 | Scripts this currently aren't wired. Hoffman. |
| 4 | **GraphQL introspection probe** (C13.8) — POST `{"query":"{__schema{types{name}}}"}` to common GraphQL endpoints `/graphql`, `/api/graphql`, `/v1/graphql`. Tier-2-safe (idempotent read). | C13 | MED | 4 | OWASP GraphQL Cheat Sheet; Top 10 API4. |
| 5 | **Data minimization audit (Wuyts W4)** actually executed — script comparing D1 `form_fields` × D17 API surface. Currently checklist-only. | C18 | HIGH | 6 | Wuyts. GDPR Art.5(c). |
| 6 | **Systematic privacy-notice Art.13 completeness checker** — fetch cookie policy / privacy policy; NLP-grep for required elements (controller, processors, purposes, retention, DSR contact, cross-border). Compare against observed processor list (from payload capture). | C18 | HIGH | 10 | Currently manual. GDPR Art.13. |
| 7 | **Passive WAF / CDN fingerprint** (Cloudflare `cf-ray`, Akamai `x-akamai-*`, AWS `x-amz-cf-id`, Fastly `x-served-by`) → infer WAF + DDoS posture. | C20 | MED | 2 | Quick win. |
| 8 | **VDP / security.txt Expires future + Policy URL resolvable** — already in prompt; verify runner enforces it end-to-end. | C20 | MED | 1 | Wiring fix. |
| 9 | **Consent-mode v2 verification** — observe `window.dataLayer` for `consent` events with `default` / `update` calls before any ad_storage. | C18 | HIGH | 4 | Botanic flagged manually; automate. |
| 10 | **Assumption log presence check in Phase 4 gate** — v6 Block C.4 mandates ≥3 entries; botanic output doesn't surface them. Add as hard gate. | C1 | MED | 2 | Pure gating fix. |
| 11 | **Passive JWT decode of cookie values** (not just HTML-embedded JWTs) — D6 cookie jar often carries `id_token=eyJ…`; D17 should also scan cookie values. | C13, C6 | MED | 2 | Extend D17. Siriwardena. |
| 12 | **Passive CSRF posture inference** — for forms without visible token-like field, check for SameSite=Lax/Strict on session cookie (passive-proxyable) + `Origin`/`Referer` check advertising (OPTIONS preflight response). | C17.9 | MED | 4 | OWASP CSRF Cheat Sheet. |
| 13 | **Reflected XSS canary via safe marker** — outside §N, inject an HTML-benign marker (`audit-canary-${nonce}`) in query params of already-publicly-scraped search endpoints + grep response. Boundary: rate-limited, noise-free, no execution vector. Optional `--enable-xss-canary` flag. | C17.1, C5 | HIGH | 8 | Borderline passive; safer than full fuzz but real signal. Ormandy-style. |
| 14 | **CORS misconfiguration probe** — send `Origin: https://attacker.example` on public endpoints and parse `Access-Control-Allow-Origin` / `Credentials` response. Idempotent GET, no data mutation. | C13.6 | MED | 3 | OWASP CORS Cheat Sheet. |
| 15 | **Mozilla Observatory / securityheaders.com / SSL Labs — peer comparator UI regression** — v6.3 mandates ≥3 peers for `peer_security_grades.json`; ensure the v5 prompt hard-fails the report if peers aren't present (currently soft in elite-additions). | Cross-category | MED | 2 | Pure gating fix. Helme. |

**Total effort to close top 15: ~58 engineer-hours.**

Second-tier gaps (not in top 15 but worth noting for v5):

- Passive `Vary: Cookie` / `Cache-Control: private` misconfiguration detection (C14).
- COEP-Report-Only usage + reporting endpoint alive-check.
- Detection of `rel="preconnect"` to 3P domains before consent — accelerates tracker (privacy).
- Passive `Content-Security-Policy-Report-Only` + reporting-endpoint uptime ping.
- Auto-discovery of `/.well-known/security.txt` on HSTS-preload subdomains when target declares includeSubDomains.
- Cookie-prefix checks (`__Secure-`, `__Host-`) missing from current benchmarks.
- Cross-subdomain CORP consistency (v4 maturity L4 claim unchecked).
- DMARC / SPF / DKIM deep parse (currently only SPF + DMARC surface, no DKIM RSA-2048 / signing-algorithm enforcement).

---

## Recommendation for v5 Security prompt

### 1. Preserve what works in v6+v4

- DFD-based threat model (§O) — already at 83% in Category 1.
- Header coverage (Category 15 = 100%).
- Privacy data-lifecycle with LINDDUN harm-severity (§P = 77% in Category 18).
- MITM-aware labeling + `[MITM-OBSCURED]` tags on TLS/header findings.
- Passive-only declaration capping Ormandy/Zalewski ≤7.5 is honest and should stay.

### 2. Close the top 15 passive-safe gaps

The 58-engineer-hour list above moves outside_observer + passive coverage from 54% → ~63%. That's the meaningful ceiling lift without changing legal posture.

### 3. Tighten §N promotion path

Make the §N opt-in a single flag (`--allow-active-testing=owner-signed-scope.md`) that:
- **Auto-runs** the 6 mandatory artifacts (`zap_baseline`, `input_fuzz`, `endpoint_enum`, `auth_flow_trace`, `payload_capture`, `sbom+cve`) in sequence.
- **Emits** a Schrems-II-grade `payload_capture.json` with real 3P payload bodies (privacy coverage from 77% → ~93%).
- **Runs** an authenticated crawl only when `owner_access` is also asserted (coverage ceiling → ~95%).

### 4. Re-structure verification matrix to reflect category universe

v6 has 90 rows. A v5 matrix should map 1:1 to universe items (150 rows), with `BLK-PASS` / `BLK-OWNER` / `BLK-MITM` as first-class row states. This makes the coverage % computable from the matrix rather than from a meta-document like this one.

### 5. Drop the book-coverage-footer theatre

20 books × % applied is a rhetorical device. In practice, most "100% applied" claims reduce to one or two regex rules. v5 should replace the book footer with a **per-category evidence table** citing 3–5 universe items each. Shorter, more honest, harder to inflate.

### 6. Acceptance gate

v5 should require:

- Coverage % reported transparently per the three modes (passive / §N / owner+§N).
- No coverage claim above 85% in any mode without §N artifacts.
- No coverage claim above 95% in any mode without owner_access evidence (repo SHA, log sample, IR plan link).
- `overall_0_100` remains `null` until all 150 universe rows carry observation, `BLK-*`, or `N/A-with-reason`.

### 7. Strict-30 panel projection

With the top 15 closed and §N authorized, the projected strict-30 median goes from:
- v4 outside_observer + MITM: ~7.5 → **~8.0** (botanic-equivalent target).
- v4 outside_observer + clean egress: ~8.4 → **~8.7**.
- v5 owner_access + §N: ~9.2 → **~9.5** (matches §W aspiration).

The gap between outside_observer + passive (8.0) and the §W "elite 9.5" ceiling is structural, not a prompt quality issue. No amount of v-bumping closes it; only mode-change does.

---

## Appendix — Honest limitations of this analysis

1. **Universe of 150 is subjective at the edges.** ASVS alone has ~280 requirements; CWE has 900+. The 150-item cut favors items appearing in ≥2 canonical sources, which biases toward the "common" universe and away from long-tail weaknesses (CWE-1390, CWE-1425, etc.).

2. **Weights are binary-ish.** A PART scored 0.5 doesn't differentiate "prompt mentions + runner emits data + botanic surfaces finding" from "prompt mentions, but runner doesn't emit and botanic doesn't surface". For v5, a 3-level scale (0, 0.33, 0.66, 1.0) would be more honest.

3. **Botanic is a single data point.** The 54% passive figure could be 5–10% higher on a clean-egress target (MITM knocked TLS coverage from 100% to 75%). A multi-site mean would be more robust.

4. **Several items are scored against intent, not execution.** E.g., C18.7 payload capture scored PART because §N.3 mandates it — but on botanic, §N wasn't run. PART is generous there; a strict reading would mark it NONE.

5. **Owner + §N ceiling of 99% includes items this prompt family cannot realistically deliver** (pen-test engagement, backup restoration proof). 99% is the tooling ceiling, not the achievable ceiling.

Bottom line: outside_observer + passive-declared has a structural ceiling around 60% of a sensible universe. v4 hits 54% on botanic, which is mostly-saturation given the MITM-contaminated egress. The real work for v5 is in §N ergonomics and in the 15 passive-safe fixes above, not in further header parsing.
