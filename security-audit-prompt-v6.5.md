# Security Audit System v6.5 — v5 Delta over v6.4

> **Binding:** This prompt is a **minor bump of `security-audit-prompt-v6.md`**
> and inherits **everything** from that file verbatim — Phase 0 / §0.A MITM
> probe, Phase 1 D1-D17 data collection, Phase 2 Blocks A–M, DFD threat model
> (§O of elite-additions-v4), LINDDUN severity matrix (§P), `peer_security_
> grades.json` requirement (v6.3), Trusted-Types runtime check, the ~90-row
> Verification Matrix, the 8 Completion Gates. Read v6 first; then apply the
> deltas below.
>
> **v6.5 exists for one reason:** close the outside_observer security gaps the
> v4 meta-audit flagged and realise the ~63 % passive-mode ceiling under the
> **open-internet-sources** constraint. v6.4 named many of the required
> passive probes in prose (SBOM, config leaks, GraphQL introspection, WAF
> fingerprint, consent-mode trace, Art.13 completeness, data minimization,
> CORS, JWT-in-cookie decode, CSRF posture, XSS canary). v6.5 converts the
> passive-safe subset of those into **hard JSON gates** with schemas under
> `schemas/`, enforced by `tools/gate_check.py`, and wires the open-internet
> fetchers (OSV.dev, Mozilla Observatory v2, SSL Labs, crt.sh,
> SecurityHeaders) through `tools/open_sources_fetchers.py`. Active-testing
> artifacts from §N stay behind `--allow-active-testing` exactly as in v6.4.
>
> **Open-sources constraint (2026-04-23):** No paid SCA tools, no commercial
> ZAP, no private SIEM, no owner-signed SBOM. Everywhere v6 referenced such
> a source, v6.5 either wires the open equivalent via
> `open_sources_fetchers.py` or stamps the item `BLK-OWNER` in
> `coverage_self.json` with an explicit reason — never silently drops it.
> Whitelist of 12 external hosts is in §AA.2 of `elite-additions-v5.md`.
>
> **Global gates:** This prompt MUST also satisfy
> `./global-review-criteria-v1.5.md` (mode + sources declaration, §8.4
> coverage-self row, §8.5 strict-panel cite rule) and
> `./elite-additions-v5.md` (§X gate blockers, §Y coverage-self, §Z evidence-
> map, §AA open-sources policy). A report that skips any v6.5 gate does not
> ship.
>
> **Stable outputs from v6 retained (unchanged names):** `expert_review.json`,
> `book_coverage.json`, `gap_register.json`, `iteration_log.json`,
> `dfd.mermaid`, `trust_boundaries.json`, `asset_inventory.json`,
> `stride_per_element.json`, `attack_trees.json`, `mitigations.json`,
> `linddun_severity.json`, `peer_security_grades.json`,
> `modern_web_platform_checks.json`, `privacy_inventory.json`. v6.5 ADDS the
> §X artifacts listed in Gate G-S1..G-S8 below.

---

## v6.5 Delta Index

| Delta | Section | Purpose |
|:--|:--|:--|
| D-6.5-1  | §6.5-Mode | Mode + open-sources declaration block at head of report |
| D-6.5-2  | §6.5-G-S1 | Passive SBOM probe + runtime Retire.js fingerprint → `sbom_probe.json` |
| D-6.5-3  | §6.5-G-S2 | OSV.dev cross-reference per dependency → `cve_exposure.json` |
| ~~D-6.5-4~~  | ~~§6.5-G-S3~~ | **Removed 2026-04-24 (legality):** config-leak probe of `/.env`, `/.git/HEAD`, `/backup.sql`, `/phpinfo.php` etc. Targeted probing of files the owner manifestly never intended public sits in the grey zone of Art. 267 KK (PL) / CFAA §1030 / EU Dir. 2013/40 without explicit owner scope-auth. Now §N-only: requires `--allow-active-testing --scope-auth <signed-file>` and is emitted by the separate `tools/owner_config_leak.py` only when those flags are on. |
| ~~D-6.5-5~~  | ~~§6.5-G-S4~~ | **Removed 2026-04-24 (legality):** GraphQL introspection POST probe. `{"query":"{__schema{...}}"}` is an active write-verb request; same legal framework as G-S3. §N-only via `--allow-active-testing --scope-auth`. |
| D-6.5-6  | §6.5-G-S5 | Passive WAF / CDN fingerprint (read-only response-header inspection) → `waf_fingerprint.json` |
| D-6.5-7  | §6.5-G-S6 | Google Consent Mode v2 trace → `consent_mode_trace.json` |
| D-6.5-8  | §6.5-G-S7 | Data-minimization audit (Wuyts W4) → `minimization_audit.json` |
| D-6.5-9  | §6.5-G-S8 | GDPR Art.13 completeness → `art13_completeness.json` |
| D-6.5-10 | §6.5-FETCH | Open-sources fetcher wiring (OSV / Observatory / SSL Labs / crt.sh / SecurityHeaders) |
| D-6.5-11 | §6.5-PASSIVE-EXTRAS | 6 prose-only probes tightened (404/500 quality, JWT-in-cookie decode, CSRF posture, CORS surface, IndexNow-independent push beacon, source-map leak) |
| D-6.5-12 | §6.5-N | §N opt-in ergonomics: single `--allow-active-testing` flag + scope-auth file |
| D-6.5-13 | §6.5-E | Evidence-map table replaces book-coverage footer |
| D-6.5-14 | §6.5-A | Artifact contract + schemas + gate_check.py binding |
| D-6.5-15 | §6.5-C | Smoke-test command (reproducible one-liner) |
| D-6.5-16 | §6.5-U | v6 binding (nothing removed) |
| D-6.5-17 | §6.5-W | v5 security ceiling statement |

---

## §6.5-Mode — Mode + Open-Sources Declaration Block

Every `audit-report.md` produced by this prompt MUST open with the block below
(mirrors `audit-data/mode_declaration.json` exactly — single source of truth):

```
mode:              outside_observer | outside_observer+§N | owner | owner+§N
egress:            clean | mitm-detected
sources_posture:   open_internet_only
ceilings:          passive=~63% / §N=~88% / owner=absolute
declared_coverage: this_run=<R>%  (see audit-data/coverage_self.json)
active_testing:    authorized=false | true  (see run_mode + --allow-active-testing)
mitm_state:        clean | possible_mitm_detected  (from §0.A)
```

When `mitm_state=possible_mitm_detected`, every TLS / HSTS / COOP / COEP /
CORP / Referrer-Policy / X-CTO finding MUST be labeled `[MITM-OBSCURED]` and
withheld from the numeric score (v6.1 rule — preserved).

When `active_testing.authorized=false`, experts `tavis_ormandy` and
`michal_zalewski` are capped at ≤ 7.5 by construction (v6.4 rule — preserved).

---

## §6.5-G-S1..G-S8 — Hard JSON Gates (passive-safe)

v6 / v6.4 required these eight artifacts in prose only. v6.5 converts them
to typed JSON files, each validated by its own JSON-Schema in `schemas/`,
enforced by `tools/gate_check.py`. Present-but-blocked (`status:"BLK-*"` with
empty-but-present collections) is allowed and **mandatory** when the probe
cannot complete — a silent absence is rejected.

| Gate | Path | Schema | Blocking? | What it answers |
|:--|:--|:--|:--:|:--|
| **G-S1** | `audit-data/security/sbom_probe.json` | `sbom_probe.schema.json` | ✅ | Passive SBOM discovery (`/sbom.json`, `/.well-known/sbom`, `/.well-known/cyclonedx.json`) + public `package.json` / `composer.json` / `requirements.txt` + runtime Retire.js asset fingerprint |
| **G-S2** | `audit-data/security/cve_exposure.json` | `cve_exposure.schema.json` | ✅ | Per-dependency OSV.dev lookup, severity rollup, KEV-flagged CVEs |
| ~~**G-S3**~~ | ~~config_leak_probe~~ | — | — | **Removed 2026-04-24 on legality grounds.** Moved to §N-only (owner scope-auth required). Do not emit in default pipeline. |
| ~~**G-S4**~~ | ~~graphql_introspection~~ | — | — | **Removed 2026-04-24 on legality grounds.** Moved to §N-only. |
| **G-S5** | `audit-data/security/waf_fingerprint.json` | `waf_fingerprint.schema.json` | ✅ | Header-pattern inspection: `cf-ray`, `x-akamai-*`, `x-amz-cf-id`, `x-served-by`, `x-cache`, `via` (Wappalyzer-style OSS rules) |
| **G-S6** | `audit-data/security/consent_mode_trace.json` | `consent_mode_trace.schema.json` | ✅ | `window.dataLayer` pre/post-consent trace — verifies default → update lifecycle for `ad_storage` / `analytics_storage` / `ad_user_data` / `ad_personalization` |
| **G-S7** | `audit-data/security/minimization_audit.json` | `minimization_audit.schema.json` | ✅ | Scripted compare of D1 `form_fields` × D17 API surface (Wuyts W4) |
| **G-S8** | `audit-data/security/art13_completeness.json` | `art13_completeness.schema.json` | ✅ | Privacy / cookie-policy HTML fetch → GDPR Art.13 element checklist (controller, processors, purposes, retention, DSR, cross-border) |

### G-S1 — Passive SBOM Probe

**Step 1 (discovery):** HEAD + conditional GET (≤ 100 KB cap) against:
- `/sbom.json`
- `/.well-known/sbom`
- `/.well-known/cyclonedx.json`
- `/package.json`, `/composer.json`, `/requirements.txt`, `/Gemfile.lock`,
  `/go.mod` (public-served-only, HEAD first; only fetch body on 200 <100 KB)

**Step 2 (parse):** If CycloneDX or SPDX → extract `{ecosystem, name, version,
purl}` tuples; `format` field in schema records which.

**Step 3 (runtime fallback):** For every JS asset the probe already loaded
(from `runtime_browser_probe_v5.js` → `network_log`), run Retire.js OSS rules
locally against the URL pattern + file content. Append results with
`source: "retire_js_fingerprint"`.

**Step 4 (emit):** Write `sbom_probe.json` conforming to the schema. Even when
no SBOM is served and zero JS assets fingerprint, emit `status:"BLK-PASS"`
with `probes:[]` and `dependencies:[]` — **not an absent file**.

### G-S2 — OSV.dev Cross-Reference

For every dependency in `sbom_probe.json.dependencies`, call
`tools/open_sources_fetchers.py::fetch_osv(ecosystem, name, version)`. The
fetcher handles OSV.dev API (rate-limited at 0.3 rps, 24 h disk cache per
§AA.1). Emit `cve_exposure.json` conforming to
`cve_exposure.schema.json`. Each CVE row MUST include:
- `osv_id` / `cve_id` / `ghsa_id` (whichever OSV returns)
- `severity` (OSV numeric + CVSS v3 vector when available)
- `is_kev` boolean (cross-reference CISA KEV catalog — open data, cacheable)
- `fix_available` boolean

If OSV lookup fails for any dependency (network error, rate-limit), record
`status:"PART"` and list the skipped dependency names in `reason`. Partial
coverage is still a valid artifact; silent skip is not.

### ~~G-S3 — Config-Leak Probe~~ — REMOVED 2026-04-24

**Legality gate:** Targeted HEAD probes against `/.env`, `/.git/HEAD`,
`/backup.sql`, `/phpinfo.php`, `/.DS_Store`, `/config.json`,
`/server-status`, `/server-info`, `/.vscode/*`, `/.idea/*`, `/composer.json`,
`/package.json` single out files the owner demonstrably did not intend
to be served. Running such probes against a third party without explicit
signed scope-auth sits in the grey zone of:

- Art. 267 § 1 Kodeksu karnego (PL) — unauthorised access to information
- CFAA §1030(a)(2) (US) — intentionally accessing without authorisation
- EU Directive 2013/40 — attacks against information systems

The default v5 pipeline therefore **does not** emit
`config_leak_probe.json`. Owners who want this coverage run
`tools/owner_config_leak.py` (created on demand) behind
`--allow-active-testing --scope-auth <signed-file>`; the tool then emits
an artifact conforming to a §N-gated schema in `schemas/_owner_only/`.

gate_check no longer demands `config_leak_probe.json` in any mode.
Categories `C12` and `C14` of the 547-item universe map to
BLK-OWNER with reason `legality_scope_auth_required`.

### ~~G-S4 — GraphQL Introspection Probe~~ — REMOVED 2026-04-24

**Legality gate:** Introspection via POST is a write-verb request crafted
to elicit a schema dump. While idempotent at the data layer, it is not
"passive observation of published content" — it is directed testing of
a specific endpoint. Same legal framework as G-S3.

Owners may enable introspection probing via `tools/owner_graphql_introspect.py`
behind `--allow-active-testing --scope-auth`. Default pipeline emits
nothing for this item; universe category `C13` maps to BLK-OWNER.

### G-S5 — WAF / CDN Fingerprint

No HTTP requests beyond what Phase 1 already emitted. Inspect every response
header collected in `audit-data/runtime/*/probe_summary.json::network_log`
and `audit-data/http/*` for the following patterns (Wappalyzer-style OSS
rules, local only):

- **Cloudflare:** `cf-ray`, `cf-cache-status`, `server: cloudflare`
- **Akamai:** `x-akamai-*`, `x-akamai-transformed`, `akamai-grn`
- **AWS CloudFront:** `x-amz-cf-id`, `x-amz-cf-pop`, `via: *CloudFront*`
- **Fastly:** `x-served-by: cache-*`, `fastly-debug`
- **Azure Front Door:** `x-azure-ref`, `x-fd-healthprobe`
- **Imperva / Incapsula:** `x-iinfo`, `x-cdn: Incapsula`
- **Sucuri:** `x-sucuri-id`, `x-sucuri-cache`

Emit `waf_fingerprint.json` with a `providers_detected` array. Absence of any
matches → `providers_detected: []` with `status:"BLK-PASS"`.

### G-S6 — Google Consent Mode v2 Trace

`runtime_browser_probe_v5.js` has an init-script that wraps `window.dataLayer`
push to capture every `gtag('consent', 'default'|'update', {...})` event with
monotonic timestamps. For each template page, emit a row with:

- `consent_events[]`: raw sequence
- `verdicts.has_default_before_update`: `true` iff a `default` event
  precedes any `update`
- `verdicts.ad_storage_default` / `analytics_storage_default`: value set
  in that first `default`
- `verdicts.ad_user_data_declared` / `ad_personalization_declared`: whether
  these Consent Mode v2 (since 2024) keys appear at all
- `verdicts.ads_fired_before_update` / `analytics_fired_before_update`: did
  any third-party tag actually fire before the user interacted with the
  consent banner? (Cross-reference `network_log` for
  `googletagmanager.com` / `google-analytics.com` / `facebook.net` requests
  pre-consent.)

A `true` on either of the `*_fired_before_update` verdicts is a
`SEC-CONSENT-PRE-FIRING` finding (Critical on EU targets).

### G-S7 — Data Minimization (Wuyts W4)

Emit `minimization_audit.json` conforming to `minimization_audit.schema.json`
with three top-level collections:

- **`forms[]`** — every `<form>` observed on public pages (from Phase 1 D1
  runtime DOM). Each row: `{url, form_id, action?, fields[]}` where each
  field is `{name, type, required?, autocomplete?}`.
- **`api_surface[]`** — every distinct `(endpoint, method)` pair observed in
  `network_log` (from `runtime_browser_probe_v5.js`), plus
  `request_keys_seen[]` (JSON body / query-string key union).
- **`findings[]`** — one row per evaluated field with `verdict ∈ {used,
  overcollected, transmitted_to_3p, purpose_unclear}` and, when applicable,
  `third_party_hosts[]`.

Derivation:
- A `forms[*].fields[*].name` present nowhere in `api_surface[*].request_
  keys_seen` → verdict `overcollected`.
- A field name observed transmitted to a host outside the first-party
  origin → verdict `transmitted_to_3p` with the receiving hosts listed.
- A field whose declared purpose (from Art.13 cross-check, G-S8) does not
  match its observed transmission pattern → verdict `purpose_unclear`.

### G-S8 — GDPR Art.13 Completeness

Fetch every page linked as privacy-policy / cookie-policy / data-processing
(heuristic: anchor text match `/prywatność|privacy|polityka|cookies/i`).
Parse HTML, strip to plain text. Emit `art13_completeness.json` conforming
to `art13_completeness.schema.json`:

- **`policy_urls[]`** — every URL actually fetched
- **`elements`** — an OBJECT (not array) with one entry per Art.13 element
  key; each entry is `{present: bool, evidence: str|null, confidence: low
  |medium|high}`. Minimum keys to populate:
  `controller_identity`, `dpo_identity`, `purposes_of_processing`,
  `legal_basis_per_purpose`, `legitimate_interests`, `recipients_processors`,
  `cross_border_transfer`, `retention_periods`, `data_subject_rights`,
  `complaint_right`, `source_of_personal_data`.
- **`processor_reconciliation`** — `{declared_processors[],
  observed_processors[], declared_not_observed[], observed_not_declared[]}`.
  Observed set comes from `network_log` third-party hosts classified as
  "data-processor-class" (GA, GTM, Meta Pixel, Hotjar, Intercom, Segment,
  Klaviyo, Mailchimp, etc.). Declared set is parsed from the privacy-policy
  text.
- **`completeness_score_pct`** — integer 0–100, computed as
  `(#elements with present=true) / 11 * 100`.

An `observed_not_declared` array with ≥ 1 processor → `SEC-ART13-UNDECLARED-
PROCESSOR` finding (Critical on EU targets).

---

## §6.5-FETCH — Open-sources fetcher wiring

All external calls made by v6.5 security probes MUST go through
`tools/open_sources_fetchers.py`. Direct `requests.get()` / `fetch()` is a
§9.8 shortcut and rejects the run. Mapping:

| v6.5 need | fetcher function | host (whitelisted §AA.2) |
|:--|:--|:--|
| OSV.dev per-package CVE | `fetch_osv(ecosystem, name, version)` | `api.osv.dev` |
| Mozilla Observatory v2 grade (target + ≥3 peers) | `fetch_mozilla_observatory(host)` | `observatory-api.mdn.mozilla.net` |
| SSL Labs grade (MITM-independent, v6.3 mandate) | `fetch_ssl_labs(host)` | `api.ssllabs.com` |
| crt.sh CT-log subdomain enumeration | `fetch_crtsh(domain)` | `crt.sh` |
| SecurityHeaders.com grade | `fetch_security_headers(host)` | `securityheaders.com` |

All fetchers respect the 24 h disk cache in
`audit-data/open_sources_cache/<source>/*.json` (§AA.1) and the per-host rate
limits declared at the top of the module. Quota-exhaust → the fetcher returns
a `FetchResult` with non-200 status and the calling probe emits `status:
"BLK-OWNER"` with `reason: "<source>_quota_exhausted"` — **not an absent
file**.

`peer_security_grades.json` (from v6.3 — unchanged) MUST use
`fetch_mozilla_observatory` for the target and for ≥ 3 peers. Hard-coding a
URL instead of using the fetcher is a §9.8 shortcut.

---

## §6.5-PASSIVE-EXTRAS — 6 prose-only probes tightened

These six probes are v6.4 prose items that stay as findings (not §X
artifacts) but v6.5 specifies executable methods so they stop being
skippable:

1. **404 / 500 quality scan.** GET `/nonexistent-audit-{uuid4}`, `/.json`,
   `/%2e`, `/%00`. On 4xx/5xx, inspect body for stack-trace, framework
   signature (`Symfony`, `Rails`, `ASP.NET`, `Spring`, `Express`, `Django`,
   etc.), version string. Findings: `SEC-ERR-VERSION-LEAK`,
   `SEC-ERR-STACKTRACE-LEAK`.
2. **JWT-in-cookie decode.** For every cookie matching `^(jwt|token|auth|
   access_token|id_token)$`, base64-url-decode the header + claims (NO
   signature verification — passive only). Record `alg`, `kid`, `iss`,
   `aud`, `exp`, `nbf`, `iat`, custom claims count. Findings:
   `SEC-JWT-ALG-NONE` (alg=none), `SEC-JWT-LONG-LIFETIME` (exp - iat >
   30 days), `SEC-JWT-MISSING-AUD`.
3. **Passive CSRF posture.** For every stateful form (`<form method="post">`
   or AJAX POST observed in `network_log`), check for `SameSite=strict|lax`
   on the session cookie AND presence of a `csrf` / `_csrf` / `X-CSRF-Token`
   /  `anti-csrf` field or header. Negative → `SEC-CSRF-POSTURE-WEAK`
   (High).
4. **CORS surface probe.** For every distinct API host in
   `network_log`, send `OPTIONS` with `Origin: https://evil.example` and
   record response `Access-Control-Allow-Origin` + `Access-Control-Allow-
   Credentials`. `ACAO: *` with `ACAC: true` → `SEC-CORS-CRED-WILDCARD`
   (Critical).
5. **Push-beacon / telemetry surface.** Grep `network_log` for `sendBeacon`
   / `navigator.sendBeacon` destinations + `Content-Type:
   application/reports+json` endpoints. Cross-reference against declared
   processors in G-S8. Undeclared beacon host →
   `SEC-REPORTING-UNDECLARED-HOST`.
6. **Source-map leak.** For every JS asset in `network_log`, check whether
   `<asset_url>.map` returns 200. If yes, fetch the first 4 KB, parse JSON,
   record `sources[]` count + any absolute filesystem paths exposed (e.g.
   `/home/deploy/app/src/...`). Findings: `SEC-SOURCEMAP-EXPOSED`,
   `SEC-SOURCEMAP-FS-PATH-LEAK`.

None of the six requires a new schema — they fold into `findings.json`. They
DO require entries in `coverage_self.json` (one universe-item row each)
otherwise they are invisible to the gate.

---

## §6.5-N — §N Active-Testing Ergonomics

v6.4 opt-in stays. v6.5 tightens the CLI surface:

```bash
# Passive-only (default):
bash scripts/run_audit.sh --site <domain> --mode outside_observer \
  --sources open_internet_only --prompt security-audit-prompt-v6.5.md

# With §N active testing (requires scope-auth file):
bash scripts/run_audit.sh --site <domain> --mode outside_observer+§N \
  --sources open_internet_only --prompt security-audit-prompt-v6.5.md \
  --allow-active-testing \
  --scope-auth ./audit-data/scope_auth.json
```

`scope_auth.json` MUST contain `{allowed_hosts[], allowed_paths[],
rate_limit_rps, expiry_iso8601, signed_by}`. Missing or expired → the runner
refuses to execute §N tools (`zap_baseline`, `input_fuzz`, etc.) and falls
back to passive with a loud log message. Silently running active probes
without a valid scope-auth file is a §9.3 integrity failure.

**Removed 2026-04-24 on legality grounds:** the reflected-XSS canary
(`--enable-xss-canary`) previously plantable via `--allow-active-testing`.
Injecting any payload — even an HTML-benign marker — into a live third-party
endpoint constitutes a Computer-Misuse offence under Art. 267 KK (PL),
CFAA §1030(a)(5) (US), and EU Dir. 2013/40. The scope-auth model here is
not sufficient: an audit prompt should not ship an XSS injector by default
at all, not even behind a flag. Removed from the runner, the prompt, and
the elite-additions catalogue. Operators needing pen-test depth engage a
licensed pen-test with separate rules of engagement.

---

## §6.5-E — Evidence-Map Table (replaces book-coverage footer)

Replaces the v6.4 "applied Zalewski 95 %, HPBN 92 %, Tangled Web 92 %" footer
with an evidence-map table keyed on canonical sources ↔ universe items ↔
artifact paths ↔ gate status. Minimum **6** distinct canon-source rows:

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|:--|:--|:--|:--|
| Shostack, *Threat Modeling* | SEC.TM.1 .. SEC.TM.8 | `dfd.mermaid` + `stride_per_element.json` + `attack_trees.json` | §O FULL |
| Wuyts et al., LINDDUN GO | SEC.PRIV.1 .. SEC.PRIV.7 | `linddun_severity.json` + `minimization_audit.json` | §P + G-S7 FULL |
| OWASP ASVS 4.0.3 | SEC.AUTHN.*, SEC.SESS.*, SEC.CRYPTO.* | Verification Matrix (~90 rows) | v6 completion gates FULL |
| Google Consent Mode v2 spec (2024) | SEC.CONSENT.1 .. SEC.CONSENT.6 | `consent_mode_trace.json` | G-S6 FULL |
| GDPR Art.13 | SEC.GDPR.1 .. SEC.GDPR.11 | `art13_completeness.json` | G-S8 FULL |
| OSV.dev / CISA KEV | SEC.SUPPLY.1 .. SEC.SUPPLY.6 | `sbom_probe.json` + `cve_exposure.json` | G-S1 + G-S2 FULL |
| Zalewski, *Tangled Web* (404 behaviour, response parsing) | SEC.WEB.3 .. SEC.WEB.8 | `findings.json` (passive 404/500 parsing) | §PASSIVE-EXTRAS FULL (config-leak sub-items moved to BLK-OWNER — see G-S3 note) |
| Mozilla Observatory v2 + SSL Labs docs | SEC.TRANSPORT.1 .. SEC.TRANSPORT.5 | `peer_security_grades.json` + SSL Labs JSON cache | v6.3 FULL |

Every claim in the final audit that asserts book / spec coverage MUST cite a
row in this table. A claim without a row is a §9.6 shortcut.

---

## §6.5-A — Artifact Contract (v6.5 ground truth)

Under `audit-data/` for this prompt:

```
audit-data/
  mode_declaration.json             § Mode; blocking
  coverage_self.json                § Y; blocking
  scope_auth.json                   § 6.5-N; required iff active_testing=true
  security/
    # v6 artifacts preserved — unchanged names:
    dfd.mermaid
    trust_boundaries.json
    asset_inventory.json
    stride_per_element.json
    attack_trees.json
    mitigations.json
    linddun_severity.json
    peer_security_grades.json
    modern_web_platform_checks.json
    privacy_inventory.json
    # v6.5 NEW — §X gates:
    sbom_probe.json                 G-S1 blocking
    cve_exposure.json               G-S2 blocking
    # config_leak_probe.json        G-S3 — REMOVED 2026-04-24 (legality; §N-only)
    # graphql_introspection.json    G-S4 — REMOVED 2026-04-24 (legality; §N-only)
    waf_fingerprint.json            G-S5 blocking
    consent_mode_trace.json         G-S6 blocking
    minimization_audit.json         G-S7 blocking
    art13_completeness.json         G-S8 blocking
    # Active-testing only (§N) — present iff --allow-active-testing + --scope-auth:
    zap_baseline.json               §N  (baseline only; full-scan removed on legality)
    # Owner-only §N tools (invoked separately, NOT by run_audit.sh):
    # owner_config_leak.json        §N + scope-auth
    # owner_graphql_introspect.json §N + scope-auth
    # XSS canary REMOVED 2026-04-24 (no flag re-enables it)
    auth_flow_trace.json            §N
    payload_capture.json            §N
  open_sources_cache/
    osv/*.json
    observatory/*.json
    ssl_labs/*.json
    crtsh/*.json
    security_headers/*.json
```

Every gate file MUST carry `schema_version: "v5.0"`, ISO-8601 `generated_at`,
and `status ∈ {FULL, PART, BLK-PASS, BLK-OWNER, BLK-MITM, NONE}`. Status is
counted by `tools/coverage_self_emit.py` and flows into `coverage_self.json`.

---

## §6.5-C — Smoke-test command

```bash
bash scripts/run_audit.sh \
  --site <domain> \
  --mode outside_observer \
  --sources open_internet_only \
  --prompt security-audit-prompt-v6.5.md
```

Script order:

1. Emit `audit-data/mode_declaration.json`.
2. Run §0.A MITM probe → stamp `mitm_state` in the mode declaration.
3. Run `runners/runtime_browser_probe_v5.js` — supplies `network_log`,
   runtime DOM, consent-mode trace, form fields, JS assets for Retire.js.
4. Run the passive-probe pipeline (G-S1 → G-S8 + §PASSIVE-EXTRAS).
5. Call open-sources fetchers (OSV × every dep, Observatory target + peers,
   SSL Labs, crt.sh, SecurityHeaders).
6. Render `dfd.mermaid`, `stride_per_element.json`, `attack_trees.json`,
   `linddun_severity.json` (unchanged from v6).
7. Emit `coverage_self.json` via `tools/coverage_self_emit.py`.
8. Run `tools/gate_check.py` — **exit 0 required**.
9. If `--allow-active-testing` + valid `scope_auth.json` → run §N tools.
10. Render `audit-report.md`.

Failure at any step: the step name is the work ticket. `coverage_self.json`
must honestly record the BLK-* status. Do not paper over with prose.

---

## §6.5-U — v6 binding (what v6.5 does NOT remove)

v6.5 removes **nothing** from v6 / v6.1 / v6.2 / v6.3 / v6.4. Specifically
retained unchanged:

- §0.A MITM / corporate-egress probe (v6.1 mandate).
- `[MITM-OBSCURED]` label + score-withhold rule.
- Matrix-completeness hard gate (no `overall_0_100` with unfilled rows).
- BLOCKED schema for `expert_review.json` / `book_coverage.json`.
- Passive-surface vs owner-surface separation (outside_observer → owner-only
  rows are auto-`BLK-OWNER`, never default-PASS).
- Phase 1 D1–D17 collection steps (D1 extended parser, D3 TLS multi-
  handshake + PQ fallback, D5 CAA + ECH parse, D6 consent-event logging,
  D7 CSP nonce verification, D9 static scan DOM-redirect / window.opener /
  MIME / Semgrep, D16 reporting + CORP + speculation-rules + Permissions-
  Policy deep, D17 JWT claim parse + API version + mTLS advertising).
- Phase 2 Blocks A–M (abuse cases, privacy + PII, DFD numbering, attack
  trees, headers, TLS, web threats, auth, supply chain, maturity + resilience,
  negative interactions, app-level crypto, API depth).
- DFD-based threat model (`dfd.mermaid`, etc.) as required artifacts —
  flat STRIDE checklist REJECTED (caps `adam_shostack` ≤ 7.0).
- LINDDUN severity matrix (harm tree probability × impact).
- Trusted Types runtime-enforcement check.
- `peer_security_grades.json` (target + ≥ 3 peers) as P0 mandatory.
- Cloudflare Radar PQ fallback when openssl can't negotiate.
- Ratings weights v6 (11 areas, total 100 %).
- 90-row Verification Matrix.
- 8 Completion Gates v6.

Anything v6 / v6.4 marks "mandatory" stays mandatory. v6.5 **adds** the §X
gate discipline on top — it does not subtract.

---

## §6.5-W — v5 security ceiling statement

v5 security weighted coverage (from `coverage_self.json` on a reference site
in `outside_observer + open_internet_only`) ceiling after the 2026-04-24
legality cleanup: **~59 %** (v4 as-run: ~54 %; baseline universe: 150
items). The ~4 pp haircut versus the pre-cleanup ~63 % ceiling reflects
that `config_leak_probe` (C12, C14) and `graphql_introspection` (C13) now
resolve to BLK-OWNER instead of FULL in default outside_observer mode.

With `§N` active testing (scope-auth on file) the ceiling becomes ~84 %
(vs pre-cleanup ~88 %). The ZAP full-scan and XSS-canary routes are gone
outright — operators needing that depth engage a licensed pen-test.

The remaining gap to the absolute 100 % under open-sources is:

- 18 pp: owner / source / IaC items → BLK-OWNER (by design).
- 10 pp: owner-scope-auth-gated items (ZAP baseline, input fuzz,
  endpoint enum, auth-flow trace, payload capture, owner_config_leak,
  owner_graphql_introspect) → §N + scope-auth, not passive.
- 6 pp: IR / DR / backup-restore proof → BLK-OWNER (still no open equivalent).
- 7 pp: items that would have been covered by the removed XSS-canary
  / ZAP full-scan paths — now permanently BLK-OWNER on legality grounds.
- 4 pp: SIEM / detection-coverage items → BLK-OWNER.
- 3 pp: future work (BOM signature verification via open PKI only, supply-
  chain build-attestation public-verifier integration) → NONE with §V
  regression tickets.

A run reporting > 63 % weighted under `outside_observer + open_internet_only`
without a corresponding mode upgrade or `--allow-active-testing` is a §9.7
integrity failure and MUST be rejected in the strict-panel rescore.

---

### End of v6.5 delta — v6.md remains authoritative for everything not
### redefined above.
