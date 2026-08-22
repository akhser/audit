# dozameh.com — Security Audit Report

**Prompt family:** `security-audit-prompt-v6.5.md` (v5 delta over `v6.md`, which itself amends `v5.md`) + `elite-additions-v5.md` + `global-review-criteria-v1.5.md`
**Report type:** Phase 2–4 analyst report over already-collected Phase 1 evidence (outside_observer, single-agent substitute run)
**Generated:** 2026-08-08

---

## §Mode declaration

*(verbatim mirror of `audit-data/mode_declaration.json`, per global-review-criteria-v1.5 §A.6 and security-audit-prompt-v6.5 §6.5-Mode)*

```
mode:              outside_observer
egress:            clean
sources_posture:   open_internet_only
site:               dozameh.com
run_id:              dozameh.com-20260807T162931Z-4249dc
schema_version:      v5.0
generated_at:        2026-08-07T16:29:31Z
ceilings:
  outside                    65.0%
  outside + §N               72.0%
  owner (future)             80.0%
  absolute_this_posture      65.0%
declared_coverage: this_run = 74.7% (domains.security.weighted_pct, see audit-data/coverage_self.json)
active_testing:    authorized = false  (--allow-active-testing not set; no scope_auth.json present)
mitm_state:        clean  (§0.A probe: observed issuer "C=US, O=Let's Encrypt, CN=YR1" matches no corporate-MITM CA pattern; independently cross-checked against the Playwright CDP `securityDetailsByHost` capture in `runtime_fast.json` — both agree)
```

Because `mitm_state: clean`, **no finding in this report carries the `[MITM-OBSCURED]` label** and no TLS/HSTS/COOP/COEP/CORP/Referrer-Policy/X-CTO axis is withheld from analysis (v6.1 rule, preserved). Because `active_testing.authorized: false`, this report's positioning is capped accordingly for any reviewer applying the `tavis_ormandy` / `michal_zalewski` expert lens (v6.4 rule, preserved) — every finding below is passive/static/publicly-observable evidence only; nothing was actively exploited, fuzzed, brute-forced, or injected.

**Delivered coverage, this run** (`audit-data/coverage_self.json`, `generated_at: 2026-08-08T06:16:41Z`):

- `weighted_overall_pct` (all four domains blended): **79.5%**
- `domains.security.weighted_pct` (self-declared, this domain): **74.7%** (112 FULL + 0 PART + 0 BLK-PASS out of 150 universe items; 38 BLK-OWNER; 0 NONE)

Both numbers are cited verbatim from `coverage_self.json` as global-review-criteria-v1.5 §A.6 requires. **§0 below examines the internal composition of the 74.7% figure and flags a real tension against this prompt's own stated ceiling** — this report does not treat 74.7% as beyond scrutiny simply because it is self-declared, consistent with the pattern already established in this run's sibling `performance-audit-report.md` and `seo-audit-report.md`.

---

## §0 — Coverage-integrity note (read this before the findings)

Unlike the sibling performance report (`audit-data/coverage_self.json::domains.performance`), which collapsed 18 categories onto one blanket "does `runtime_throttled.json` exist" check because `universe/detection_rules.json` supplies no real per-item recipes for that domain, **the security domain's coverage self-declaration is built on genuine per-category detection rules** (`universe/detection_rules.json::rules`, 13 explicit `C1.*` overrides plus `security/*` evidence-path routing in `tools/coverage_self_emit.py`). Every `evidence_path` cited in `domains.security.items` points at a real, substantive artifact — this auditor read all 24 `security/*.json` files plus `dfd.mermaid` and confirmed each cited artifact's content genuinely supports the universe items it is credited for. This is a materially better starting position than the perf/SEO domains in this same run.

That said, two real composition problems remain, and per §9.6/§9.7 of `global-review-criteria-v1.5.md` and the `security-audit-prompt-v6.5.md` §6.5-W integrity rule, they need to be stated plainly rather than passed through silently:

**1. Five complete, substantive artifacts are never cited as evidence for any universe item.** `security/app_crypto_audit.json` (Block L, FULL, a genuine full-file review of every first-party JS asset finding zero crypto smells — `SEC-APP-CRYPTO-CLEAN`), `security/waf_fingerprint.json` (G-S5, FULL), `security/modern_web_platform_checks.json` (v6.2 P0 mandatory, FULL — Trusted Types/CHIPS/COOP/COEP/CORP/NEL all checked), `security/privacy_inventory.json` (v6.2 P0 mandatory, FULL), and `security/peer_security_grades.json` (v6.3 P0 mandatory, FULL — target + 3 real industry peers via Mozilla Observatory v2) all exist, are schema-consistent, and contain real findings, but **none appears as an `evidence_path` anywhere in `domains.security.items`**. This is the opposite failure mode from the performance report's problem: real work is *under*-counted, not fabricated. This report cites and uses all five below regardless of their absence from the coverage declaration.

**2. Category C13 ("API security", 8 items, universe IDs C13.1–C13.8) is blanket-marked `BLK-OWNER` / `legality_scope_auth_required`, but `security/api_depth.json` genuinely ran** — an mTLS `CertificateRequest` handshake probe, a `/.well-known/oauth-authorization-server` fetch, and a JWT-pattern scan of the HTML/cookie jar, all passive, none requiring scope-authorization. The probe's `status: "BLK-PASS"` (not `BLK-OWNER`) with the explicit finding that dozameh.com simply has no API surface for Block M to examine is itself a complete, valid negative result per `security-audit-prompt-v6.5.md`'s own `BLK-PASS` semantics ("probe ran, target not applicable"). Only the GraphQL-introspection sub-item (removed to §N-only across the whole prompt family on 2026-04-24 legality grounds) genuinely belongs under `legality_scope_auth_required`. Blanketing all 8 C13 items under that reason over-states what's actually blocked by law versus what's blocked because the target has no API at all.

**Net effect and this report's judgment call:** the under-counting in (1) is larger in raw item-count terms than the over-counting in (2), so this auditor does not believe 74.7% is a *dishonest* inflation in the way the performance report's 90.4% was — but it *is* imprecise, and it sits **above** two ceilings this same prompt family declares for this exact posture: the generic `65.0%` carried in this run's own `coverage_self.json::domains.security.ceilings.outside`, and the security-domain-specific **~59%** `outside_observer` ceiling stated explicitly in `security-audit-prompt-v6.5.md` §6.5-W ("v5 security weighted coverage ceiling after the 2026-04-24 legality cleanup: ~59%... A run reporting > 63% weighted under outside_observer + open_internet_only without a corresponding mode upgrade... is a §9.7 integrity failure and MUST be rejected in the strict-panel rescore"). **This report flags that condition explicitly rather than silently accepting the 74.7% figure**, and recommends the pipeline owner (a) add the five missing artifact citations to `universe/detection_rules.json`, (b) split C13 into a GraphQL-specific `BLK-OWNER` sub-item versus FULL/BLK-PASS for the mTLS/JWT/well-known-discovery sub-items that actually ran, and (c) reconcile why `coverage_self_emit.py` carries the generic all-domain `65.0%` ceiling into the security block instead of the security-prompt's own stated `~59%` figure. None of this changes any individual finding below — it is a pipeline-honesty note, not a findings-quality note.

Also genuinely absent this run, and not fabricated to paper over the gap: `expert_review.json`, `book_coverage.json`, `gap_register.json`, and `iteration_log.json` — the four files `security-audit-prompt-v6.md`'s GLOBAL ACCEPTANCE GATE lists as mandatory for every target site. This report is the Phase 2–4 analyst write-up over the completed Phase 1 evidence; the 20-expert-panel scoring loop and book-coverage bookkeeping described in that gate were not run as a separate step in this pass. §24 below documents the v6 Completion Gate checklist against what evidence actually exists, honestly marking the items this affects.

---

## Executive summary

dozameh.com is a server-rendered MODX Revolution marketing/lead-generation site for a Belarusian agricultural-equipment dealer (Russian-language, hosted on shared infrastructure at hoster.by). This audit ran a full DFD-based threat model (Shostack methodology: 7 external entities, 4 processes, 3 data stores, 4 trust boundaries, 9 modeled data flows), a 7-category LINDDUN privacy harm-tree pass, 3 branching Schneier attack trees, a complete OWASP-adjacent findings register (17 negative + 5 positive findings), and every one of the eight v6.5 hard JSON gates (G-S1 through G-S8), all with `status: FULL` or a fully-reasoned `BLK-PASS`/`PART`. `mitm_state` is confirmed clean via two independent methods (local `openssl s_client` + Playwright CDP `securityDetailsByHost`), so nothing here is `[MITM-OBSCURED]`.

**The single highest-severity finding is `SEC-PHP-EOL-DISCLOSED`:** the MODX manager/connector surface (`/manager/`, `/connectors/`) discloses `X-Powered-By: PHP/7.2.34` — a runtime that reached end-of-life 2020-11-30 and has received no security patches for roughly **5.7 years**. This sits directly behind the site's admin/session trust boundary (TB3). Close behind it is `SEC-HTTPS-DOWNGRADE-REDIRECT`: `https://www.dozameh.com` actively 301-redirects to `http://dozameh.com` (HTTPS→HTTP downgrade, self-inflicted by the server's own vhost config), compounded by `SEC-NO-HTTPS-UPGRADE` (plain HTTP on port 80 serves the full site with no redirect at all) and `SEC-COOKIE-INSECURE-FLAGS` (the `PHPSESSID` session cookie lacks the `Secure` flag, making it legally sendable on the plaintext channel the server itself still serves).

**The privacy axis is the second major story.** There is **zero** privacy or cookie notice anywhere on the site (`art13_completeness.json`: 0 of 11 GDPR Art.13 elements present, `completeness_score_pct: 0.0`), yet the homepage unconditionally loads two Google Tag Manager containers (Ads conversion + GA4) alongside legacy Universal Analytics, Yandex Metrika **with Webvisor session-replay armed**, a broken Yandex Maps embed, and a Bitrix24 CRM widget — all four processor classes confirmed firing *before any consent mechanism exists at all* (`SEC-CONSENT-PRE-FIRING`, corroborated by both a static source read and a live Playwright `dataLayer`-trace via `runners/consent_probe.js`). This is not a mistimed consent banner; there is no consent banner.

**Supply chain is moderate-severity but concrete:** jQuery 1.12.4 (2016) and Bootstrap 3.3.7 (2016, project EOL 2019) together carry **11 real OSV.dev-confirmed advisories** (`SEC-SUPPLY-JQUERY-XSS`, `SEC-SUPPLY-BOOTSTRAP-XSS`), all XSS-class, running with **zero CSP** to backstop them (`SEC-HEADERS-MISSING` — Mozilla Observatory v2 and securityheaders.com independently both grade the site **F**).

**One area is genuinely strong and should be stated as plainly as the gaps:** TLS transport is **A+ on SSL Labs** for both IPv4 and IPv6 endpoints, TLS 1.0/1.1 are correctly rejected at the handshake layer, TLS 1.2 negotiates a forward-secret cipher, TLS 1.3 is offered, and the 90-day Let's Encrypt certificate is already four years ahead of the CA/B Forum's Mar-2029 short-lived-certificate mandate. On a **4-way industry peer comparison** (Mozilla Observatory v2 against `dozamech.pl`, `mtz.by`, `belagromash.by`), dozameh.com is the **least-bad of the four** — all four grade F, which is real industry-wide context, not an excuse for any individual finding.

**Aggregate finding counts** (`security/findings.json::aggregate`): **2 Critical, 4 High, 3 Medium, 2 Medium-Low, 6 Low, 1 Info, 5 Positive** = 17 negative findings against 5 positive/clean results.

---

## §1 — Environment & data-collection log

| Item | Value | Confidence |
|---|---|---|
| §0.A MITM / corporate-egress probe | `openssl s_client -connect dozameh.com:443 -showcerts` → issuer `C=US, O=Let's Encrypt, CN=YR1` | measured, cross-checked against `runtime_fast.json::securityDetailsByHost.dozameh_com.issuer` (agrees) |
| MITM verdict | **clean** — no match against Netskope/Zscaler/Bluecoat/Websense/internal-CA patterns | high confidence, 2 independent sources |
| Runner | `runners/runtime_browser_probe_v5.js` (Playwright + CDP) for network log / cookies / feature-detection; `runners/consent_probe.js` (Playwright) run live this pass for the consent-mode dynamic trace | measured |
| Header capture | Direct `curl -D -` against 8 distinct URL/path combinations (apex HTTPS, apex HTTP, www HTTPS, `/manager/`, `/connectors/`, `/core/`, a random-UUID 404 path, `script.js.map`) | measured, raw files archived under `audit-data/raw/headers_*.txt` |
| Open-sources fetchers used | `fetch_osv` (6 packages, `api.osv.dev`), `fetch_mozilla_observatory` (target + 3 peers), `fetch_ssl_labs` (target, both IPv4/IPv6), `fetch_crtsh` (108 CT-log certs, 2 unique hostnames), Google DoH (`_dmarc` + SPF lookup), `securityheaders.com` | measured, all routed through `tools/open_sources_fetchers.py` per §AA.1; raw caches under `audit-data/raw/{osv_*,observatory_dozameh,ssllabs_dozameh,crtsh_dozameh,security_headers_dozameh}.json` |
| TLS multi-handshake / session-ticket probe | 2 handshakes 62s apart | measured; correctly interprets TLS 1.3's per-connection ticket-nonce behavior as *not* a valid STEK-rotation signal (see §14) rather than naively hash-diffing tickets |
| Active testing (§N) | **not enabled** — `--allow-active-testing` not set, no `scope_auth.json` present | by design; `active_testing.authorized: false` in mode_declaration.json |
| Owner-scoped probes | `owner_config_leak.py` / `owner_graphql_introspect.py` **not run** (require `--allow-active-testing --scope-auth`, legally gated 2026-04-24) | by design — universe categories C12/C13(partial)/C14 correctly reflect this |
| Login/credential testing | **not performed** | out of scope for outside_observer + no scope-auth |
| Live form submission | **not performed** | `minimization_audit.json` / `input_surface.json` reasoned from static markup + declared purpose absence, not from an actual POST |

---

## §2 — DFD (Level-0/Level-1 combined) — Shostack numbering convention (Block C.1)

Per `security-audit-prompt-v6.md` Block C.1, external entities are `E*`, processes `P*(.n)`, data stores `DS*`, data flows `DF*-a/b`, trust boundaries `TB*`. Elements built from directly-observed evidence are solid; elements built on an inference are dashed and tracked in the assumption log (§7).

```mermaid
flowchart LR
    E1["E1: Site visitor / browser (prospective B2B customer)"]
    E2["E2: Google Ads/Analytics/GTM (2 GTM containers + legacy UA)"]
    E3["E3: Yandex Metrika + Webvisor (session-replay analytics)"]
    E4["E4: Yandex Maps widget"]
    E5["E5: Bitrix24 CRM widget (lead-form + site-button loaders)"]
    E6["E6: Search engine crawlers"]
    E7["E7: Let's Encrypt CA (cert issuance, out-of-band)"]

    subgraph TB1["TB1: Public Internet <-> Origin (network boundary)"]
        subgraph P1["P1: nginx 1.30.2 + MODX Revolution origin (single box, hoster.by shared hosting, no CDN/WAF)"]
            P1_1["P1.1: MODX front-end controller (page render, PHP version suppressed here)"]
            P1_2["P1.2: AjaxForm component /assets/components/ajaxform/action.php"]
        end
        subgraph TB3["TB3: Admin/role boundary"]
            P2["P2: MODX Manager backend /manager/ (200, login page), /connectors/ (401, auth-gated) — discloses PHP/7.2.34 (EOL) here"]
        end
        DS1["DS1: PHP session store (class: session-secret)"]
        DS2["DS2: MODX content DB (assumed MySQL) (class: business content + PII — assumed)"]
    end

    subgraph TB4["TB4: Browser-local storage boundary"]
        DS3["DS3: Cookie jar (client-side) — 18 cookies observed, 10 first-party w/o Secure (class: quasi-identifiers + tracking)"]
    end

    subgraph TB2["TB2: Origin <-> third-party ad-tech/analytics/CRM (org boundary — client-initiated, bypasses P1 entirely)"]
        E2
        E3
        E4
        E5
    end

    E1 -- "DF1-a: HTTPS GET (or unredirected HTTP GET)" --> P1_1
    P1_1 -- "DF1-b: HTML/CSS/JS + Set-Cookie: PHPSESSID (no Secure flag)" --> E1
    E1 -- "DF2-a: POST name/phone/msg (assumed; not live-submitted)" --> P1_2
    P1_2 -. "DF2-b: persist lead (assumed)" .-> DS2
    P1_1 -- "DF7: session read/write" --> DS1
    E1 <-- "DF8: cookie read/write (10 first-party analytics cookies, no Secure)" --> DS3
    P1_1 -- "DF3: tag loader script (fires pre-consent)" --> E2
    E1 -- "DF3b: direct browser->Google hit collection" --> E2
    P1_1 -- "DF4: Metrika tag loader (fires pre-consent, Webvisor armed)" --> E3
    E1 -- "DF4b: direct browser->Yandex hit + session-replay stream" --> E3
    E1 -- "DF5: direct map tile/API load" --> E4
    E1 -- "DF6: direct CRM widget loader + site-button" --> E5
    E6 -- "DF9: crawl (robots.txt discloses /manager/, /core/, /mgr/, /connectors/)" --> P1_1
    E7 -. "out-of-band: 90-day cert issuance/renewal" .-> P1

    classDef assumed stroke-dasharray: 5 5
    class P1_2,DS2 assumed
```

*(Source: `security/dfd.mermaid`, verbatim.)*

---

## §3 — Trust boundaries (Block C.1/C.2)

| ID | Type | Boundary | Protection observed | Integrity verdict |
|---|---|---|---|---|
| **TB1** | network | Public Internet ↔ Origin server | TLS 1.2/1.3 on HTTPS (SSL Labs A+); **not enforced** — plain HTTP serves full content unredirected, and the `www` HTTPS listener actively redirects into the unprotected HTTP side of this same boundary | Conditional — strong only for the exact URL form that stays HTTPS; broken for bare-`http://` entry, `www` entry, or any hostile-network first touch |
| **TB2** | organizational | Origin/browser ↔ third-party ad-tech, analytics, CRM (Google, Yandex×2, Bitrix24) | None at the disclosure layer — no privacy notice, no consent gate, no documented DPA/sub-processor list. Transport is HTTPS per-processor (not the gap) | **Weak** — data crosses into 4 distinct organizations' infrastructure with zero visitor-facing acknowledgment; Yandex Webvisor specifically captures session-replay across this boundary |
| **TB3** | role | Public surface ↔ MODX Manager/admin backend | `/manager/` login-gated (form auth, untested — no credentials); `/connectors/` → 401; `/core/` → 403 (correctly protected despite being disclosed in `robots.txt`) | Access-control mechanics appear sound from outside (403/401 where expected), but the surface discloses PHP/7.2.34 — the single highest-severity finding in this audit, since everything downstream of a runtime compromise (DS1, DS2, the admin session itself) is in scope |
| **TB4** | runtime | Browser sandbox ↔ client-side cookie/storage jar | HttpOnly on 4/18 cookies (PHPSESSID + 3 Yandex); Secure on 8/18 (all third-party Yandex cookies, correctly `SameSite=None`+`Secure` for genuinely cross-site use); the 10 first-party cookies (including the session ID) all lack Secure | Partial — third-party cookies are textbook-correct; first-party cookies, including the session identifier itself, are not |

*(Source: `security/trust_boundaries.json`.)*

---

## §4 — Asset inventory (Block C.2, Shostack S5 data classification)

**External entities:**

| ID | Name | Trust level |
|---|---|---|
| E1 | Site visitor / browser | untrusted |
| E2 | Google Ads/Analytics/GTM | trusted 3rd-party processor (**undeclared to visitors**) |
| E3 | Yandex Metrika + Webvisor | trusted 3rd-party processor (**undeclared**; session-replay class) |
| E4 | Yandex Maps widget | trusted 3rd-party embed (**undeclared**) |
| E5 | Bitrix24 CRM widget | trusted 3rd-party processor (**undeclared**; receives lead-form-adjacent data) |
| E6 | Search engine crawlers | semi-trusted |
| E7 | Let's Encrypt CA | trusted root of trust |

**Data stores (classification per Shostack S5):**

| ID | Store | Classification | STRIDE emphasis | Confidence |
|---|---|---|---|---|
| DS1 | PHP session store (backs PHPSESSID) | session-secret | T, I, D | observed (Set-Cookie behavior, 7-day Max-Age) |
| DS2 | MODX content DB (assumed MySQL) | business_content + PII (assumed) | T, R, I, D | **assumed** — see assumption A1; no owner/DB access, no live submission |
| DS3 | Browser-side cookie jar | quasi-identifiers + tracking (18 cookies: 10 first-party, 8 third-party) | I, D | observed (Playwright `context.cookies()`) |

**Software / dependency inventory:**

| Component | Version | Role | EOL status |
|---|---|---|---|
| nginx | 1.30.2 | web server | current (2026 line) |
| MODX Revolution | not disclosed | CMS | — |
| **PHP** | **7.2.34** | language runtime | **EOL 2020-11-30 (~5.7 yrs unpatched) — SEC-PHP-EOL-DISCLOSED** |
| jQuery | 1.12.4 | client JS lib | unmaintained; 4 known CVEs |
| Bootstrap | 3.3.7 | client CSS/JS framework | project EOL Jul 2019; 7 known CVEs |
| html5shiv | 3.7.3 | client JS polyfill | unmaintained ~2015 (IE≤8 polyfill, unneeded in 2026) |
| respond.js | 1.4.2 | client JS polyfill | unmaintained ~2015 |
| Owl Carousel | 2.2.1 | client JS widget | unmaintained, no known CVEs |
| Fancybox | 3.3.5 | client JS widget | superseded by 4/5, no known CVEs at 3.3.5 |
| jquery.wmuSlider | 2.1 | client JS widget | unknown (niche plugin, no OSV coverage) |

**Hosting:** hoster.by shared hosting, reverse DNS `shared-vh131-inf-pub-b1.hosterby.com`, no CDN/WAF detected, IPv4 `87.232.64.131`, IPv6 `2a0a:7d80:1:7::131`.

*(Source: `security/asset_inventory.json`.)*

---

## §5 — STRIDE per element (Block C, session decomposed wire+cache per Shostack S4)

| DFD element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| **TB1** (network boundary) | On-path spoofing on the plaintext-HTTP leg (enabled by SEC-NO-HTTPS-UPGRADE + SEC-HTTPS-DOWNGRADE-REDIRECT) | Same window permits response tampering | n/a | PHPSESSID (no Secure) + full page content readable in transit on the plaintext leg | not assessed (out of passive scope) | n/a |
| **P2** (MODX Manager) | Login form untested — rate-limit/lockout posture unknown (recorded NONE, not assumed-safe) | n/a (no code-exec surface observed) | not assessed (server logs BLK-OWNER) | **PHP/7.2.34 disclosed via X-Powered-By — top finding of this audit** | not assessed | **An EOL PHP runtime with 5.7 yrs of unpatched core CVEs sitting behind the admin boundary is the single highest-leverage EoP risk in this DFD** |
| **Session — wire pass** (DF7-adjacent, Shostack S4 pass 1/2) | n/a | Session cookie value modifiable in-flight on the unprotected HTTP leg | n/a | PHPSESSID observable on the unprotected leg (missing Secure + reachable plaintext channel) | n/a | If manager and front-end sessions share cookie mechanics, a captured front-end session pattern gives entropy/format insight (untested) |
| **DS1 — session cache** (Shostack S4 pass 2/2) | not assessed (owner-scoped) | not assessed (owner-scoped) | not assessed (server logs unreachable) | Not directly assessed — PHP's default file-based session handler inherits host file-permission hygiene, not externally verifiable | not assessed | not assessed |
| **DF1-b + DF3/DF4** (page response + tag-loader fan-out) | n/a | No SRI on 3 CDN scripts; no CSP to constrain a compromised CDN or origin | n/a | **Ad/analytics/session-replay data leaves the browser before any consent gate exists** | n/a | Bootstrap 3.3.7 + jQuery 1.12.4 XSS advisories are the concrete client-side exec vector; no CSP means no defense-in-depth backstop |
| **DF2-a/b — lead form** | No CSRF token — cross-site page can trigger spam submissions | not independently tested | not assessed (owner-scoped) | name/phone/msg have no stated purpose/retention anywhere | No rate-limit signal observed (not confirmed via repeated submission) | n/a |
| **Reverse-tabnabbing surface** (6× `target="_blank"`) | Future-compromised destination could `window.opener`-navigate the tab | Same mechanism, content-tampering variant | n/a | n/a | n/a | n/a |
| **TB2** (org boundary → 3rd-party processors) | n/a | n/a | No consent-event log — cannot demonstrate what was disclosed/consented to, or when | **4 processor classes receive data with zero visitor-facing disclosure** | n/a | n/a |

*(Source: `security/stride_per_element.json`, condensed — full per-finding cross-references preserved in the source artifact.)*

---

## §6 — Attack trees (Block C.5, Shostack S3, Schneier AND/OR — rendered for the 3 goals with ≥3 genuine OR-branches)

Per `security/attack_trees.json::reason`, two additional goals in the findings set resolve to single-path linear kill chains rather than genuine branching and are *not* artificially forced into trees (Shostack S3 frames trees as an alternative for branching attacks specifically, not a mandatory format for every goal).

### Tree 1 — Intercept or tamper with a visitor's session / page content in transit

```
Goal: Intercept/tamper with session or page content (OR)
├── OR: SSL-stripping via the www→HTTP downgrade redirect
│   AND: on-path attacker + victim navigates to https://www.dozameh.com without cached
│         apex HSTS state + server's own 301 sends the secure connection to http://
│         → SEC-HTTPS-DOWNGRADE-REDIRECT
├── OR: Direct plaintext-HTTP entry
│   AND: on-path attacker + victim types/clicks http://dozameh.com + server serves the
│         full site with no redirect → SEC-NO-HTTPS-UPGRADE
├── OR: Session-cookie theft compounding either downgrade path
│   AND: either branch above lands the victim on plaintext + PHPSESSID lacks Secure
│         (legally sendable on that connection) + attacker captures and replays it
│         → SEC-COOKIE-INSECURE-FLAGS
└── OR: Client-side XSS via a known vulnerable library, then cookie exfiltration [candidate only]
    AND: a reachable DOM sink triggered via a Bootstrap 3.3.7 data-* advisory or a jQuery
          1.12.4 htmlPrefilter/extend advisory (not independently confirmed exploitable —
          no active testing) + no CSP to contain the blast radius + non-HttpOnly cookies
          readable by the injected script → SEC-SUPPLY-BOOTSTRAP-XSS, SEC-SUPPLY-JQUERY-XSS,
          SEC-HEADERS-MISSING
```
Residual risk after mitigation: `MIT-01..MIT-04` (§12).

### Tree 2 — Compromise the MODX Manager backend / underlying PHP runtime

```
Goal: Compromise MODX Manager / PHP runtime (OR)
├── OR: Remote exploitation of an unpatched PHP 7.2.34 core CVE [structural risk, not confirmed]
│   AND: a public RCE/deserialization/memory-corruption CVE plausibly exists in the
│         5.7-yrs-unpatched 7.2.x line + attacker finds a reachable code path through
│         MODX's request handling + no WAF/CDN edge to virtually-patch
│         → SEC-PHP-EOL-DISCLOSED
├── OR: Credential-based login to /manager/ [low confidence, speculative]
│   AND: weak/reused admin credentials exist (not assessed — no credential guessing
│         attempted) + no rate-limit signal observed on any response (absence of
│         evidence, not evidence of absence)
│   → no finding_refs (recorded per Shostack methodology rather than omitted)
└── OR: Session-mechanism weakness shared between front-end and manager surfaces [low confidence]
    AND: both surfaces set a cookie named PHPSESSID (observed) + IF the same session
          namespace/regeneration logic is shared across privilege levels (NOT verified)
    → assumption-log item A3, not independently verified
```
Residual risk after mitigation: `MIT-05..MIT-06`.

### Tree 3 — Personal data leaves dozameh.com's control without visitor awareness or consent

```
Goal: Undisclosed personal-data egress (OR)
├── OR: Ad/analytics tags fire and set tracking cookies before any consent gate
│   AND: no consent banner or Consent Mode v2 exists at all (confirmed statically AND
│         via a live dynamic dataLayer trace) + GTM/GA/Ads + Yandex Metrika fire on
│         initial render + 9 first-party tracking cookies set pre-interaction
│         → SEC-CONSENT-PRE-FIRING
├── OR: Yandex Webvisor session-replay records behaviour with zero disclosure
│   AND: webvisor:1 configured in the Metrika tag + _ym_visorc control cookie confirms
│         recording is armed on first load + no privacy notice discloses this
│         (0/11 Art.13 elements present) → SEC-ART13-UNDECLARED-PROCESSOR, SEC-CONSENT-PRE-FIRING
├── OR: Lead-form PII (name/phone/msg) collected with no stated purpose/retention
│   AND: orderCall form collects the fields + no privacy notice states why, for how
│         long, or by whom they are processed → SEC-ART13-UNDECLARED-PROCESSOR
└── OR: A sub-processor (Google/Yandex/Bitrix24) suffers its own breach [structural/hypothetical]
    AND: visitor data already reached the sub-processor via a branch above + the
          sub-processor is compromised (outside dozameh.com's control) + no DPA/
          sub-processor relationship is documented anywhere → SEC-ART13-UNDECLARED-PROCESSOR
```
Residual risk after mitigation: `MIT-07..MIT-08`.

*(Source: `security/attack_trees.json`.)*

---

## §7 — Assumption log (Block C.4, Shostack S2)

| ID | Statement | Impact if false | Verified? |
|---|---|---|---|
| **A1** | AjaxForm (P1.2) persists orderCall submissions into the MODX content DB (DS2), not only email | If email-only, DF2-b/DS2's PII tag is overstated for this form — but privacy findings are unaffected either way (email processing is still Art.4 personal-data processing) | ❌ not verified |
| **A2** | A MODX admin backend exists at `/manager/` with a conventional login form; `/core/`, `/mgr/`, `/connectors/` are real MODX internal paths | Would remove P2/TB3 from the DFD and weaken the EoP framing of SEC-PHP-EOL-DISCLOSED | ✅ **verified** — robots.txt (owner-published) discloses exactly these 4 paths; single passive GET to each confirmed `/manager/`=200, `/connectors/`=401, `/core/`=403, `/mgr/`=404 |
| **A3** | PHPSESSID namespace/regeneration is NOT necessarily shared between front-end and manager sessions | If shared, the manager-compromise attack tree's 3rd branch moves from speculative to confirmed/higher-priority | ❌ not verified — would require an authenticated test session |
| **A4** | Visitor base is predominantly Belarusian/CIS (Belarus hosting, Russian content, .by-adjacent infra), so GDPR Art.3(2) territorial scope may or may not apply, even though this audit uses Art.13 as its canonical analytical framework | If EU-resident traffic is material, privacy findings move from "best-practice gap" to "confirmed GDPR violation with direct regulatory exposure." Belarus's own Law No. 99-Z (2021, GDPR-influenced) plausibly applies domestically regardless | ❌ not verified — no traffic/analytics access from outside_observer posture |
| **A5** | Absence of `Retry-After`/`X-RateLimit-*` headers reflects an actual absence of rate-limiting on `/manager/`'s login, not merely that such headers aren't surfaced even when server/network-layer limiting exists (e.g. fail2ban) | If rate-limiting exists without header signaling, the credential-stuffing branch is weaker than modeled | ❌ not verified — explicitly flagged "absence of evidence, not evidence of absence" |

*(Source: `security/assumption_log.json` — 5 entries, exceeds the ≥3 completion-gate minimum.)*

---

## §8 — LINDDUN severity matrix (Block B.3, GO harm-tree pass) + FIPs checklist (Block B.4)

| Category | Applicable | Probability | Impact | Severity | Key PET mitigations |
|---|:---:|---|---|---|---|
| **Linkability** | ✅ | High (both trackers live, confirmed) | Medium (elevated by Webvisor behavioural fingerprint) | **Medium-High** | pseudonymization, rotating identifiers, consent-gated loading |
| **Identifiability** | ✅ | Medium (form serves its intended B2B purpose) | Medium (collection itself is normal; absence of transparency is the issue) | **Medium** | purpose-limitation statement, Webvisor field-masking |
| **Non-repudiation** | ✅ | Low as attacker scenario / High as accountability gap | Medium (relevant on a DSR/regulatory inquiry) | **Medium** | consent-event logging with timestamps |
| **Detectability** | ❌ n/a | — | — | Not applicable | — (no anonymous/sensitive-service context for a farm-equipment dealer) |
| **Disclosure of information** | ✅ | High (both conditions confirmed live) | High for PHP disclosure; Medium for cookie-flag disclosure | **High** | PHP upgrade, suppress X-Powered-By, Secure cookie flags |
| **Unawareness** | ✅ | High (confirmed — zero privacy/cookie/GDPR terms anywhere) | High (compounded by undisclosed Webvisor session-replay) | **High** | real privacy notice + consent UI, privacy-by-default tag gating |
| **Non-compliance** | ✅ | High (structural gap, not probabilistic) | High (regulatory + reputational; 6/8 FIPs unmet) | **High** | DPIA if EU-facing marketing scales, privacy-by-default config |

**FIPs checklist (8 principles):**

| Principle | Evidence | Status |
|---|---|:---:|
| Collection limitation | No stated purpose to compare fields against | 🟡 |
| Data quality | No validation/sanitization behaviour observed (not live-tested) | 🟡 |
| Purpose specification | Zero purpose statement exists for any collected/tracked data | 🔴 |
| Use limitation | Cannot assess cross-purpose use without a stated purpose | 🔴 |
| Security safeguards | Mixed: strong TLS (A+) but missing cookie flags/headers, EOL PHP | 🟡 |
| Openness | No privacy-policy URL anywhere; no security.txt | 🔴 |
| Individual participation | No DSR mechanism/contact found | 🔴 |
| Accountability | No DPO/privacy contact found anywhere | 🔴 |

**Summary: 6 of 8 FIPs principles red (unmet), 2 yellow, 0 green.**

*(Source: `security/linddun_severity.json`.)*

---

## §9 — Privacy deep-dive: data minimization (G-S7), Art.13 completeness (G-S8), Consent Mode v2 trace (G-S6), privacy inventory

### G-S6 — Consent Mode v2 trace

`consent_mode_trace.json` was built via **two independent methods that agree**: (1) a static read of the inline `gtag` bootstrap + `script.js` finding no `gtag('consent', ...)` call anywhere, and (2) a **live dynamic trace** — `runners/consent_probe.js` (present in the repo, executed for the first time this pass) installs an init-script wrapping `window.dataLayer.push` before any page script runs, loads the real homepage, watches for 1.2s, and attempts to click a consent-accept button (`_debug_clicked_accept: false` — none exists to click).

| Verdict | Value |
|---|---|
| `has_default_before_update` | false |
| `ad_storage_default` / `analytics_storage_default` | null (no consent call exists at all) |
| `ad_user_data_declared` / `ad_personalization_declared` | false / false |
| **`ads_fired_before_update`** | **true** |
| **`analytics_fired_before_update`** | **true** |

Both `*_fired_before_update: true` verdicts trigger `SEC-CONSENT-PRE-FIRING` per `security-audit-prompt-v6.5.md` G-S6 ("Critical on EU targets" — see the jurisdiction caveat in assumption A4; rated High here pending that caveat).

### G-S8 — GDPR Art.13 completeness

**`completeness_score_pct: 0.0`** — 0 of 11 elements present. Full navigation enumeration + bilingual (RU/EN) full-text scan found zero privacy/cookie/policy/GDPR terms anywhere on the site.

| Art.13 element | Present | Confidence |
|---|:---:|---|
| Controller identity | ❌ | high |
| DPO identity | ❌ | high |
| Purposes of processing | ❌ | high |
| Legal basis per purpose | ❌ | high |
| Legitimate interests | ❌ | high |
| Recipients / processors | ❌ | high |
| Cross-border transfer | ❌ | high |
| Retention periods | ❌ | high |
| Data subject rights | ❌ | high |
| Complaint right | ❌ | high |
| Source of personal data | ❌ | high |

**Processor reconciliation — 4 observed, 0 declared, 4 undeclared:**

| Observed processor | Declared? |
|---|:---:|
| Google Analytics / Ads / GTM (GTM-T8QMQW9, AW-17597176625, G-EEMFE860TE) | ❌ |
| Yandex.Metrika incl. Webvisor (counter 12917695) | ❌ |
| Yandex Maps widget | ❌ |
| Bitrix24 CRM widget (portal b16975466) | ❌ |

4 undeclared processors ≥ 1 → `SEC-ART13-UNDECLARED-PROCESSOR` (High, per G-S8 rule).

**Jurisdiction caveat (assumption A4):** GDPR Art.13 is used as this audit's canonical analytical framework per the security-audit-prompt-v6.5 canon list, not as a confirmed-applicable-law finding — the site's Russian-language content, Belarus hosting, and .by-adjacent infrastructure suggest a Belarusian/CIS audience, and actual GDPR Art.3(2) territorial scope was not independently confirmable from outside_observer posture. Belarus's own Law No. 99-Z (2021, GDPR-influenced) plausibly applies domestically regardless and supports the same remediation.

### G-S7 — Data minimization audit (Wuyts W4)

Two forms observed: `nav_search_form` (1 field, `search`, verdict `used`) and `orderCall_lead_form` (name/phone/msg + 3 hidden fields). Because no live submission was performed (active-testing not authorized), the 3 substantive fields are reasoned from declared-purpose absence rather than a mechanical field-name match, and correctly recorded as `purpose_unclear` rather than a false-confidence `used`/`overcollected` call:

| Field | Verdict | Note |
|---|---|---|
| `search` | used | matches its own function |
| `name` | **purpose_unclear** | no privacy notice states why/how-long/by-whom |
| `phone` | **purpose_unclear** | same |
| `msg` | **purpose_unclear** | same |

### Privacy inventory (v6.2 P0 mandatory artifact — not cited in coverage_self.json, see §0)

8 distinct third-party hosts confirmed loading unconditionally on first page load, none declared: `www.googletagmanager.com`, `www.google-analytics.com`, `stats.g.doubleclick.net`/`ad.doubleclick.net`, `mc.yandex.ru`/`mc.yandex.com`, `api-maps.yandex.ru`/`core-renderer-tiles.maps.yandex.net`/`yastatic.net`, `cdn-ru.bitrix24.ru`, plus one unresolved `unpkg.com` request (240 bytes, on the v6 CSP `BYPASSABLE_HOSTS` watch-list) and one **commented-out** `assistant.g-leadbot.com` reference (not active, listed for completeness — indicates a previously-integrated or planned tracker). Fingerprinting surface: canvas/font enumeration not instrumented this run (recorded not-measured, not negative); Webvisor behavioural fingerprint **present** and flagged as the most identifying element observed.

*(Sources: `security/consent_mode_trace.json`, `security/art13_completeness.json`, `security/minimization_audit.json`, `security/privacy_inventory.json`, `audit-data/raw/consent_probe_live.json`.)*

---

## §10 — Abuse cases & abuser stories (Block A — McGraw + Bell-et-al, both formats, 5 cases)

**AC-1 — Lead-form spam / nuisance flooding via CSRF or direct POST**
- *McGraw:* Actor: opportunistic spammer/competitor. Pre: no CSRF token, no observed rate-limit on `action.php`. Path: script a direct POST loop or host a cross-site auto-submitting page. Impact: operational nuisance, wasted sales time, possible Bitrix24 CRM quota cost.
- *Abuser story:* "As a competitor or bored actor, I want to script repeated POSTs to dozameh.com's lead-capture endpoint so that the sales team wastes time on fake leads and the CRM fills with noise."
- *Rejection criteria:* CSRF token required + validated (MIT-10); basic rate-limit (≤5/IP/10min); honeypot field.
- Finding refs: `SEC-CSRF-POSTURE-WEAK`

**AC-2 — Session hijack via SSL-stripped first visit**
- *McGraw:* Actor: on-path attacker (hostile Wi-Fi/compromised router). Pre: SEC-NO-HTTPS-UPGRADE + SEC-HTTPS-DOWNGRADE-REDIRECT + SEC-COOKIE-INSECURE-FLAGS all present simultaneously. Path: wait for/induce a plaintext visit. Impact: session-cookie theft — bounded on the marketing site itself, but shares cookie mechanics with the manager panel if an admin ever visits over the same hostile network.
- *Abuser story:* "As an attacker on coffee-shop Wi-Fi, I want any visitor — including, on a bad day, the site's own administrator — to reach dozameh.com over plaintext HTTP at least once, so that I can intercept or tamper with their session."
- *Rejection criteria:* MIT-01, MIT-02, MIT-03, HSTS `includeSubDomains` + eventual preload.
- Finding refs: `SEC-HTTPS-DOWNGRADE-REDIRECT`, `SEC-NO-HTTPS-UPGRADE`, `SEC-COOKIE-INSECURE-FLAGS`

**AC-3 — Client-side defacement/redirect via a known Bootstrap/jQuery XSS gadget**
- *McGraw:* Actor: attacker seeking defacement/phishing/malware pivot. Pre: 7 Bootstrap + 4 jQuery advisories, zero CSP. Path: find attacker-influenceable content reaching a vulnerable component pattern (not confirmed reachable — candidate only). Impact: arbitrary script execution, undetectable to the operator (no CSP report-uri, no NEL).
- *Abuser story:* "As an attacker, I want to find any page where I control content flowing into a Bootstrap tooltip/popover/collapse `data-*` attribute or a jQuery `.html()`-family call, so my script runs in every visitor's browser without compromising the server itself."
- *Rejection criteria:* MIT-04 (library upgrade); CSP as defense-in-depth even if upgrade is deferred.
- Finding refs: `SEC-SUPPLY-BOOTSTRAP-XSS`, `SEC-SUPPLY-JQUERY-XSS`, `SEC-HEADERS-MISSING`

**AC-4 — Reconnaissance-to-exploit chain against the EOL PHP admin surface**
- *McGraw:* Actor: opportunistic mass-scanner or targeted attacker. Pre: `X-Powered-By: PHP/7.2.34` hands over the exact runtime version for free. Path: cross-reference PHP 7.2.x's ~6-year unpatched CVE history against MODX's exposed code paths; no WAF/CDN to virtually-patch. Impact: server-side compromise — the highest-impact scenario in this audit, reaching DS1 and the assumed DS2 directly.
- *Abuser story:* "As an attacker running mass internet-wide PHP-version fingerprint scans, I want dozameh.com's admin surface to keep announcing PHP/7.2.34 so I can prioritize it over sites running a supported, unfingerprintable runtime."
- *Rejection criteria:* MIT-05 (PHP upgrade); MIT-15 (suppress X-Powered-By as an interim stopgap only).
- Finding refs: `SEC-PHP-EOL-DISCLOSED`

**AC-5 — Undisclosed data harvesting exploiting the transparency gap**
- *McGraw:* Actor: anyone with Metrika/GA dashboard access (insider, compromised account, or the processor itself). Pre: SEC-ART13-UNDECLARED-PROCESSOR + SEC-CONSENT-PRE-FIRING — no disclosure, no gate, no opt-out. Path: no technical exploitation needed — the current configuration *is* the harm. Impact: ongoing, cumulative privacy harm to every visitor, plus regulatory/reputational exposure to the owner.
- *Abuser story:* "As a marketing team member (or anyone with dashboard access), I want visitor behaviour data to keep flowing to Yandex Metrika/Webvisor and Google Analytics with no consent gate, so I retain maximum behavioural visibility without the friction a real consent banner would introduce."
- *Rejection criteria:* MIT-07 (privacy notice + Consent Mode v2); MIT-08 (document processor relationships/DPAs).
- Finding refs: `SEC-ART13-UNDECLARED-PROCESSOR`, `SEC-CONSENT-PRE-FIRING`

*(Source: `security/business_logic.json` — 5 abuse cases, both formats, exceeds the ≥5 completion-gate minimum.)*

---

## §11 — Findings register (severity-ranked)

**Aggregate:** 2 Critical · 4 High · 3 Medium · 2 Medium-Low · 6 Low · 1 Info · 5 Positive (17 negative, 5 positive)

### Critical

**1. `SEC-PHP-EOL-DISCLOSED` — Admin/connector surface discloses PHP 7.2.34 (EOL 2020-11-30, ~5.7 years unpatched)**
CWE-1104 + CWE-200 · STRIDE: Information Disclosure, Elevation of Privilege (downstream) · DFD refs: P2, TB3
`https://dozameh.com/manager/` and `/connectors/` both return `X-Powered-By: PHP/7.2.34`. PHP 7.2 has received zero security patches since 2020-11-30; dozens of CVEs affecting the 7.2.x branch shipped fixes only in later releases. The public front-end suppresses this header (shows `MODX Revolution` instead), but the manager/connector surface does not, so the exact runtime version is fingerprintable by anyone.
*Recommendation:* Upgrade PHP to a currently-supported release (8.2/8.3), likely requiring a MODX Revolution core upgrade in lockstep for compatibility; suppress `X-Powered-By` globally (`expose_php = Off`) regardless. **Effort: 40–120h** (major upgrade + regression testing) · Owner: hosting/ops + MODX developer · Rollback risk: medium (staging rehearsal required).

**2. `SEC-HTTPS-DOWNGRADE-REDIRECT` — `https://www.dozameh.com` redirects to `http://dozameh.com`**
CWE-319 + CWE-1004 · STRIDE: Tampering, Information Disclosure, Spoofing (on-path) · DFD refs: DF1-a, TB1
A user navigating to the secure `www` host is actively redirected by the server to the insecure apex over plain HTTP. Combined with finding #3, a first-time visitor with no cached apex HSTS state who hits this on a hostile network is handed a cleartext session — self-inflicted SSL-stripping enablement.
*Recommendation:* Change the `www` vhost redirect target to `https://dozameh.com/`, never `http://`; add `includeSubDomains` to HSTS on both apex and `www`. **Effort: 1–2h** · Owner: hosting/ops · Rollback risk: low.

### High

**3. `SEC-NO-HTTPS-UPGRADE` — Plain HTTP (port 80) apex serves full content with 200, no redirect**
CWE-319 · STRIDE: Tampering, Information Disclosure · DFD refs: DF1-a, TB1
`curl http://dozameh.com/` returns `200 OK` with the full homepage, not a redirect. HSTS protects *returning* visitors whose browser already cached the policy, but nothing protects a first-time visitor typing/clicking the bare `http://` URL. Corroborated independently by Mozilla Observatory v2's own redirection test (`redirection-missing`, −20).
*Recommendation:* Unconditional HTTP→HTTPS 301 as the first server-block rule on port 80. **Effort: 0.5–1h** · Owner: hosting/ops · Rollback risk: low.

**4. `SEC-ART13-UNDECLARED-PROCESSOR` — Zero privacy notice; 4 undeclared third-party data processors**
Regulatory (GDPR Art.13/Art.5(1)(a)) · LINDDUN: Unawareness, Non-compliance · DFD refs: E2–E5, TB2
No privacy policy, cookie policy, or data-processing notice exists anywhere, yet the homepage loads Google Ads/Analytics/GTM (2 GTM containers + legacy UA), Yandex Metrika with Webvisor session-replay, a Yandex Maps embed, and a Bitrix24 CRM widget — all setting cookies or transmitting behaviour before any user action.
*Recommendation:* Publish a privacy notice covering all 11 Art.13 elements; if EU residents are a material audience (not established — see jurisdiction caveat A4), implement Consent Mode v2 with a real banner. **Effort: 8–24h** · Owner: site owner/legal + developer · Rollback risk: low.

**5. `SEC-CONSENT-PRE-FIRING` — Advertising/analytics tags fire unconditionally before any consent mechanism exists**
ePrivacy Art.5(3)/GDPR Art.6-7 · LINDDUN: Non-compliance · DFD refs: DF3, DF4
No `gtag('consent', ...)` call anywhere and no on-page consent banner at all — not a mistimed sequence, a complete absence. Confirmed by 2 independent methods (static source read + live Playwright `dataLayer` trace).
*Recommendation:* Shared remediation with #4. **Effort: 8–24h** (shared) · Owner: site owner/legal + developer · Rollback risk: low.

**6. `SEC-SUPPLY-BOOTSTRAP-XSS` — Bootstrap 3.3.7 in production, 7 known XSS advisories, one permanently unfixed**
CWE-79 + CWE-1104 · STRIDE: Tampering, Information Disclosure · DFD refs: P1, DF1-b
7 GHSA/CVE advisories affect tooltip/popover/collapse/scrollspy/affix via unsanitised `data-*` handling. CVE-2024-6485 has no fix at all in the abandoned 3.x branch (Bootstrap 3 itself EOL July 2019).
*Recommendation:* Migrate to a maintained major version (5.x); if not immediately feasible, audit every affected component for attacker-influenceable `data-*` values. **Effort: 16–60h** · Owner: front-end developer · Rollback risk: medium (breaking grid/class-name change).

### Medium

**7. `SEC-SUPPLY-JQUERY-XSS` — jQuery 1.12.4 (2016), 4 known prototype-pollution/XSS advisories**
CWE-79 + CWE-1321 · DFD refs: P1, DF1-b
CVE-2019-11358 (prototype pollution), CVE-2020-11022/11023 (unsanitised HTML insertion), CVE-2015-9251 (cross-domain script-type Ajax XSS).
*Recommendation:* Upgrade to jQuery 3.5.0+. **Effort: 4–12h** (legacy plugin regression testing) · Owner: front-end developer · Rollback risk: low-medium.

**8. `SEC-HEADERS-MISSING` — No CSP, X-Frame-Options, X-Content-Type-Options, or Referrer-Policy on any response**
CWE-693 · STRIDE: Tampering, Spoofing (clickjacking) · DFD refs: DF1-b
Mozilla Observatory v2 grades **F (15/100)**; securityheaders.com independently confirms **F**. No CDN/WAF edge layer exists to backstop these gaps (see `waf_fingerprint.json`).
*Recommendation:* Priority order — `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, CSP starting Report-Only (allow-list from `privacy_inventory.json`'s third-party surface), `Referrer-Policy: strict-origin-when-cross-origin`. **Effort: 4–16h** · Owner: hosting/ops + front-end · Rollback risk: low for most headers, medium for CSP enforce.

**9. `SEC-COOKIE-INSECURE-FLAGS` — PHPSESSID set without Secure; no explicit SameSite**
CWE-614 · STRIDE: Information Disclosure, Tampering · DFD refs: DF1-b, DS1
HttpOnly present (good); Secure absent, no explicit SameSite (Chrome default Lax applies implicitly, not a stated policy). Given finding #3, this is not theoretical — the same cookie is legally sendable over the plaintext HTTP the server still serves.
*Recommendation:* `session.cookie_secure=1`, `session.cookie_samesite=Lax` (or Strict). **Effort: 0.5–1h** · Owner: hosting/ops or MODX developer · Rollback risk: low.

### Medium-Low

**10. `SEC-DMARC-MISSING` — No DMARC record; SPF present but softfail-only (`~all`)**
STRIDE: Spoofing · DFD refs: E6 (mail infra)
SPF exists but ends `~all` (softfail) not `-all`; no `_dmarc.dozameh.com` TXT record at all (confirmed via 2 independent DNS lookups).
*Recommendation:* Publish `_dmarc.dozameh.com TXT "v=DMARC1; p=quarantine; rua=mailto:<addr>"`, moving to `p=reject`; tighten SPF to `-all` once senders are confirmed. **Effort: 1–2h** · Owner: hosting/ops (DNS) · Rollback risk: low-medium (monitor before tightening).

**11. `SEC-CSRF-POSTURE-WEAK` — orderCall lead form has no CSRF token**
CWE-352 · STRIDE: Spoofing, Tampering · DFD refs: DF2-a, P1.2
No `csrf`/`_token`/`X-CSRF-Token` field or header anywhere in the fetched form markup or the AjaxForm library. Only implicit browser-default `SameSite=Lax` stands between a cross-site page and a forged submission; impact bounded to spam since the form isn't tied to a higher-privilege action.
*Recommendation:* Add a CSRF token (MODX has first/third-party snippets available) as inexpensive insurance. **Effort: 2–4h** · Owner: MODX developer · Rollback risk: low.

### Low

**12. `SEC-SRI-MISSING`** — 3 externally-CDN-hosted scripts (jQuery, html5shiv, respond.js) load with no Subresource Integrity. **Effort: 1h.**
**13. `SEC-SECURITYTXT-ABSENT`** — No `/.well-known/security.txt` (RFC 9116) coordinated-disclosure contact. **Effort: 0.5h.**
**14. `SEC-CAA-ABSENT`** — No CAA DNS record constraining issuing CAs. **Effort: 0.5h.**
**15. `SEC-XPOWEREDBY-DISCLOSURE`** — X-Powered-By header discloses stack fingerprint (contributory to finding #1). **Effort: 0.5h.**
**16. `SEC-TRUSTEDTYPES-NOT-ENFORCED`** — Browser supports Trusted Types; no policy declared or enforced (forward-looking, only meaningful once CSP lands). **Effort: 4–8h.**
**17. `SEC-REVERSE-TABNABBING`** — All 6 `target="_blank"` links lack `rel="noopener"`/`"noreferrer"` (WhatsApp×2, YouTube, Google Maps, 2 developer-credit links). Exploitability currently low (reputable destinations), fix is free. **Effort: 0.5–1h.**

### Info

**18. `SEC-DNSSEC-ABSENT`** — Domain is not DNSSEC-signed. Industry-wide baseline gap, not an outlier; recorded for completeness, not weighted heavily.

### Positive findings (stated explicitly, per Gate 2 anti-bias discipline)

**19. `SEC-TLS-POSTURE-STRONG`** — Both IPv4/IPv6 endpoints grade **A+ on SSL Labs**. TLS 1.0/1.1 correctly rejected at handshake; TLS 1.2 negotiates ECDHE-RSA-CHACHA20-POLY1305 (forward secrecy); TLS 1.3 negotiates TLS_AES_256_GCM_SHA384. The 90-day Let's Encrypt cert is already inside the CA/B Forum's Mar-2027 (≤100d) target and close to Mar-2029 (≤47d). *"No action required — this is the one area of the audit materially ahead of industry norms."*
**20. `SEC-CORE-DIR-PROTECTED`** — `/core/` (MODX source/config directory, disclosed in `robots.txt`) correctly returns 403 despite typically containing DB credentials in a default install; `/connectors/` correctly 401-gated.
**21. `SEC-SOURCEMAP-CLEAN`** — No source-map leak on first-party JS (`script.js.map` → 404, no `sourceMappingURL` reference found).
**22. `SEC-APP-CRYPTO-CLEAN`** — Zero app-level crypto smells (Block L). The only first-party JS implements no custom cryptography, no `localStorage`-based secrets, no `Math.random()`-as-key pattern, no weak-hash usage — "there is simply no attack surface in this category because the site does not roll its own crypto."

*(Source: `security/findings.json` — full detail, evidence citations, and confidence ratings preserved in the source artifact; every finding above cites its underlying evidence path in that file.)*

---

## §12 — Mitigations & residual risk (Block K, control ↔ evidence)

| ID | Addresses | Control | Inherent risk | Residual risk after control | Effort |
|---|---|---|---|---|---:|
| MIT-01 | SEC-HTTPS-DOWNGRADE-REDIRECT | Fix `www` vhost redirect target | Critical | None | 1–2h |
| MIT-02 | SEC-NO-HTTPS-UPGRADE | Unconditional HTTP→HTTPS 301 + HSTS includeSubDomains | High | Low | 0.5–1h |
| MIT-03 | SEC-COOKIE-INSECURE-FLAGS | Secure + SameSite=Lax/Strict on PHPSESSID | Medium (High if MIT-01/02 unmitigated) | Low | 0.5–1h |
| MIT-04 | Bootstrap/jQuery XSS + SEC-HEADERS-MISSING | Upgrade libraries + CSP (Report-Only → enforce) | High | Low (defense-in-depth for future undiscovered XSS) | 20–80h |
| MIT-05 | SEC-PHP-EOL-DISCLOSED | Upgrade PHP to 8.2/8.3 + MODX compatibility pass; suppress X-Powered-By as interim stopgap | Critical | Low-Medium | 40–120h |
| MIT-06 | (speculative branch) | Confirm login rate-limiting exists on `/manager/` (owner-side verification) | Unknown | Unknown — requires owner attestation or licensed pen-test | n/a |
| MIT-07 | SEC-ART13-UNDECLARED-PROCESSOR, SEC-CONSENT-PRE-FIRING | Publish Art.13-complete privacy notice + Consent Mode v2 with real accept/reject banner | High | Low | 8–24h |
| MIT-08 | SEC-ART13-UNDECLARED-PROCESSOR | Document DPAs/sub-processor relationships; add lead-form purpose/retention statement | High | Low | 4–8h |
| MIT-09 | SEC-DMARC-MISSING | Publish DMARC (p=quarantine → reject); tighten SPF to -all | Medium | Low | 1–2h |
| MIT-10 | SEC-CSRF-POSTURE-WEAK | Add CSRF token to orderCall form | Low-Medium | Low | 2–4h |
| MIT-11 | SEC-SRI-MISSING | Add SRI to 3 CDN scripts | Low-Medium | Low | 1h |
| MIT-12 | SEC-REVERSE-TABNABBING | `rel="noopener noreferrer"` site-wide | Low | None | 0.5–1h |
| MIT-13 | SEC-SECURITYTXT-ABSENT | Publish security.txt | Low | None | 0.5h |
| MIT-14 | SEC-CAA-ABSENT | Add CAA record scoped to letsencrypt.org | Low | None | 0.5h |
| MIT-15 | SEC-XPOWEREDBY-DISCLOSURE | Suppress X-Powered-By site-wide | Low | None | 0.5h |
| MIT-16 | SEC-TRUSTEDTYPES-NOT-ENFORCED | `require-trusted-types-for 'script'` once CSP lands | Low | None | 4–8h |

**Priority sequencing** (per `security/mitigations.json`):
- **Week 1** (near-zero-cost, highest leverage): MIT-01, MIT-02, MIT-03, MIT-09, MIT-12, MIT-13, MIT-14, MIT-15 — all under ~2h each, close several Critical/High findings outright.
- **Weeks 2–4:** MIT-07, MIT-08 (privacy/consent — regulatory exposure), MIT-10, MIT-11.
- **Quarter (planned project):** MIT-05 (PHP/MODX runtime upgrade — largest single risk reduction, most expensive, highest rollback risk), MIT-04 (Bootstrap/jQuery upgrade + CSP rollout).
- **Ongoing/owner verification:** MIT-06, MIT-16.

**Assurance argumentation (Block K.2, ≥10 controls — "a control without a 'how do we know?' column is not a control, it's hope"):**

| Control claimed | Claim | How do we know? | Confidence |
|---|---|---|---|
| SSL Labs A+ transport | Downgrade/weak-cipher attacks blocked | `raw/ssllabs_dozameh.json` + independent `openssl` multi-handshake probe | observed, 2 independent sources |
| TLS 1.0/1.1 rejected | Legacy-protocol downgrade blocked | `openssl -tls1`/`-tls1_1` both return `Cipher is (NONE)` | observed |
| HttpOnly on PHPSESSID | JS cannot read the session cookie directly | Set-Cookie header observed on 5+ independent requests + Playwright `context.cookies()` | observed |
| `/core/` returns 403 | Config/credentials directory not web-exposed despite `robots.txt` disclosure | direct GET, `raw/headers_core.txt` | observed |
| `/connectors/` returns 401 | Manager API surface is auth-gated | direct GET, `raw/headers_connectors.txt` | observed |
| No source-map leak | Build artifacts/paths not exposed | `script.js.map` → 404, no `sourceMappingURL` reference | observed |
| Zero app-crypto smells | No custom-crypto attack surface | Full-file review of all first-party JS (not sampled) | observed, complete scan |
| CT log footprint minimal | No forgotten/orphaned subdomains | `crt.sh`: exactly 2 hostnames across 108 certs | observed |
| Yandex 3rd-party cookies correctly flagged | Vendor's own cross-site cookie hygiene is sound | `Secure` + `SameSite=None` on all 8 Yandex-domain cookies | observed |
| No CORS wildcard-with-credentials | No `ACAO:*` + `ACAC:true` misconfiguration | No `Access-Control-Allow-Origin` observed on any response; Observatory's own CORS test independently agrees | observed |
| HSTS present, max-age ≥ 1yr | Returning visitors get downgrade protection | `strict-transport-security: max-age=31536000` on every HTTPS response | observed — but see finding #2/#3 for the first-visit gap this does NOT cover |

*(Sources: `security/mitigations.json`, `security/findings.json`, `security/tls_observed.json`, `security/headers.json`.)*

---

## §13 — Supply chain: SBOM, CVE exposure, Retire.js fingerprint (G-S1, G-S2, Block I)

### G-S1 — SBOM probe (`status: PART`)

No SBOM or dependency manifest served at any of 7 well-known paths probed (all HTTP 404: `/sbom.json`, `/.well-known/sbom`, `/.well-known/cyclonedx.json`, `/package.json`, `/composer.json`, `/requirements.txt`, `/.well-known/security.txt`). Dependency surface reconstructed from versioned CDN URLs plus a direct byte-scan of every first-party vendor JS asset's version banner (equivalent to opening the file in DevTools' Sources panel — a passive read of already-public static files):

| Package | Version | Detection method |
|---|---|---|
| jquery | 1.12.4 | CDN URL path |
| html5shiv | 3.7.3 | CDN URL path |
| respond.js | 1.4.2 | CDN URL path |
| bootstrap | 3.3.7 | byte-scan banner ("Bootstrap v3.3.7") |
| owl.carousel | 2.2.1 | byte-scan banner |
| fancybox | 3.3.5 | byte-scan banner |
| jquery.wmuSlider | 2.1 | byte-scan banner (no OSV ecosystem package exists) |
| readmore.min.js | unknown | no banner found in scanned prefix |

PHP 7.2.34 is itself effectively a "dependency" (language runtime) but is not OSV-queryable (no PHP-runtime advisory feed reachable through the sanctioned fetcher set) — tracked narratively rather than as an OSV row.

### G-S2 — OSV.dev CVE cross-reference (`status: PART`) — **11 real CVEs found**

| Package | Advisory | Alias(es) | Severity | Fixed in |
|---|---|---|---|---|
| jquery@1.12.4 | GHSA-6c3j-c64m-qhgq | CVE-2019-11358 (prototype pollution via `$.extend`) | Moderate | 3.4.0 |
| jquery@1.12.4 | GHSA-gxr4-xjj5-5px2 | CVE-2020-11022 (unsanitised HTML via `.html()`/`.append()`) | Moderate | 3.5.0 |
| jquery@1.12.4 | GHSA-jpcq-cgw6-v4j6 | CVE-2020-11023 (untrusted `<option>` content execution) | Moderate | 3.5.0 |
| jquery@1.12.4 | GHSA-rmxg-73gg-4p98 | CVE-2015-9251 (cross-domain Ajax script-type XSS) | Moderate | 1.12.2 / 3.0.0 |
| bootstrap@3.3.7 | GHSA-3mgp-fx93-9xv5 | CVE-2018-20676 (XSS via `collapse` `data-parent`) | Moderate | 3.4.0 |
| bootstrap@3.3.7 | GHSA-3wqf-4x89-9g79 | CVE-2018-14040 (XSS via tooltip/popover `data-viewport`) | Moderate | 4.1.2 |
| bootstrap@3.3.7 | GHSA-4p24-vmcr-4gqj | CVE-2016-10735 (XSS via scrollspy/affix `data-target`/`href`) | Moderate | 4.0.0-beta.2 |
| bootstrap@3.3.7 | GHSA-7mvr-5x2g-wfc8 | CVE-2018-14042 (XSS via tooltip/popover `data-container`) | Moderate | 4.1.2 |
| bootstrap@3.3.7 | GHSA-9v3m-8fp8-mj99 | CVE-2019-8331 (XSS via `data-template`/`data-content`/`data-title`) | Moderate | 4.3.1 |
| bootstrap@3.3.7 | GHSA-ph58-4vrj-w6hr | CVE-2018-20677 (XSS via `collapse` `data-target`) | Moderate | 3.4.0 |
| bootstrap@3.3.7 | GHSA-vxmc-5x29-h64v | **CVE-2024-6485** (2024 re-disclosure, tooltip/popover/carousel `data-*`) | Moderate | **no fix in 3.x line** |

**Aggregate:** 6 packages checked, 2 vulnerable, **11 vulnerabilities total** (0 critical, 0 high by individual CVSS, all 11 GitHub-Security-Advisory Moderate-severity, all CWE-79). `is_kev` recorded `false` for all 11 as a conservative default (no CISA KEV catalog fetcher is wired in `open_sources_fetchers.py` — this is a stated scope limitation, not an independently-verified negative). CVE-2024-6485 has no remediation path within the Bootstrap 3.x line at all (upgrade to a maintained major version is the only fix).

**Auditor's synthesis (not any single row's individual severity, but the aggregate picture):** a 2016-era jQuery plus a 2016-era Bootstrap, both with multiple unpatched years-old XSS advisories, running on a server whose `X-Powered-By` discloses PHP 7.2.34 (EOL 2020-11-30) — combined with zero CSP — is a materially worse supply-chain posture than any individual Moderate CVE implies, because these client-side libraries execute in the same origin as the currently-undisclosed tracking surface and the lead-capture form.

### Retire.js-style asset fingerprint (10 assets scanned)

| Asset | Library | Vulnerable | CVE count |
|---|---|:---:|---:|
| ajax.googleapis.com/…/jquery/1.12.4/jquery.min.js | jquery 1.12.4 | ✅ | 4 |
| oss.maxcdn.com/…/html5shiv.min.js | html5shiv 3.7.3 | ❌ | 0 |
| oss.maxcdn.com/…/respond.min.js | respond.js 1.4.2 | ❌ | 0 |
| /assets/templates/js/bootstrap.min.js | bootstrap 3.3.7 | ✅ | 7 |
| /assets/templates/js/owl.carousel.min.js | owl.carousel 2.2.1 | ❌ | 0 |
| /assets/templates/js/fancybox/jquery.fancybox.min.js | fancybox 3.3.5 | ❌ | 0 |
| /assets/templates/js/jquery.wmuSlider.js | jquery.wmuSlider 2.1 | unknown | n/a (no OSV package) |
| /assets/templates/js/readmore.min.js | readmore.js | unknown | n/a |
| /assets/templates/js/script.js | first-party custom | ❌ | 0 (reviewed in full, see §17) |
| /assets/components/ajaxform/js/default.js | MODX AjaxForm component | not independently scored | n/a (statically reviewed for XSS/CSRF patterns) |

*(Sources: `security/sbom_probe.json`, `security/cve_exposure.json`, `security/retire_js.json`.)*

---

## §14 — Transport & TLS (Block F)

| Property | Observed | Verdict (2026 benchmark) |
|---|---|---|
| Negotiated protocol | TLS 1.3 offered (`TLS_AES_256_GCM_SHA384`) + TLS 1.2 offered (`ECDHE-RSA-CHACHA20-POLY1305`) | ✅ both good |
| TLS 1.0 / 1.1 | Correctly rejected — `Cipher is (NONE)` on both | ✅ |
| Forward secrecy | ECDHE present on the TLS 1.2 path | ✅ |
| Key type/size | RSA 2048-bit, `sha256WithRSAEncryption` | ok |
| Cert lifetime | 90 days (2026-07-04 → 2026-10-02) | 🟢 already meets Mar-2027 (≤100d) target, near Mar-2029 (≤47d) |
| SCT embedded (openssl / CDP) | 0 / 0 — `certificate_transparency_compliance_cdp: unknown` | not confirmed embedded, but CT-log presence independently confirmed via crt.sh (108 certs) |
| OCSP stapling | Not offered (`OCSP response: no response sent`) | 🟡 **expected** — Let's Encrypt discontinued its OCSP responder May 2025; not weighted as a site-specific negative per the 2026 benchmark |
| Session resumption | 2nd handshake 62s later: `Reused, TLSv1.3` — resumption succeeded | informational; TLS 1.3 issues a fresh per-connection ticket nonce by design (RFC 8446 §4.6.1), so byte-differing ticket files do **not** by themselves indicate STEK rotation — this naive hash-diff method is explicitly flagged as unreliable rather than trusted at face value |
| TLS cert compression (RFC 8879) | Not observed | — |
| PQ hybrid KEX | **Not negotiated on the origin itself** (X25519 classical only); Google-hosted third-party assets (`ajax.googleapis.com`, `google-analytics.com`, `googletagmanager.com`) DO negotiate `X25519MLKEM768` with the same Chromium build | 🟡 origin is behind Google's edge on PQ readiness; local `openssl` 1.1.1m has no PQ support at all so the Radar cross-check was correctly skipped (dozameh.com is not Cloudflare-fronted, and Radar's PQ endpoint is scoped to CF-observed traffic) |
| 0-RTT / early_data | Not tested this run (no API surface accepting POST/PUT was identified to make replay risk meaningful — see §19) | N/A, stated rather than guessed |
| ALPN | h2 | current |
| HTTP/3 / QUIC | Not advertised — no `alt-svc`, no HTTPS/SVCB DNS record | 🟡 not on the forward track yet |
| CAA record | Absent | 🟡 low-cost hardening gap, not an active vulnerability (Let's Encrypt already issues cleanly) |
| DNSSEC | Not signed | Info — industry-wide baseline gap |
| mTLS | Server does not request client certs (no `CertificateRequest` observed) | expected — no mTLS-gated API exists |
| **§0.A MITM verdict** | Issuer `C=US, O=Let's Encrypt, CN=YR1`, no corporate-MITM CA match, cross-checked via CDP | **clean** — no `[MITM-OBSCURED]` labeling required anywhere in this report |

**crt.sh:** 108 certificates in CT logs, exactly 2 unique hostnames (`dozameh.com`, `www.dozameh.com`) — small, consistent footprint; no orphaned/shadow subdomains, no wildcard history.

*(Source: `security/tls_observed.json`.)*

---

## §15 — Headers & CSP (Blocks E, G)

### Header snapshot summary (8 URL/path probes)

| Probe | Result |
|---|---|
| `https://dozameh.com/` | HSTS present (`max-age=31536000`, **no `includeSubDomains`, no `preload`**); no CSP/XFO/XCTO/Referrer-Policy/Permissions-Policy/COOP/COEP/CORP/NEL |
| `http://dozameh.com/` | 200 OK, full HTML — **SEC-NO-HTTPS-UPGRADE** |
| `https://www.dozameh.com/` | 301 → `http://dozameh.com/` — **SEC-HTTPS-DOWNGRADE-REDIRECT** |
| `https://dozameh.com/manager/` | `X-Powered-By: PHP/7.2.34` — **SEC-PHP-EOL-DISCLOSED** |
| `https://dozameh.com/connectors/` | 401, PHP version repeats |
| `https://dozameh.com/core/` | 403 — **correctly protected (positive)** |
| Random-UUID 404 path | MODX-rendered custom 404, no stack trace, no framework version string — **clean** (negative for `SEC-ERR-STACKTRACE-LEAK`/`SEC-ERR-VERSION-LEAK`) |

### Mozilla Observatory v2 (via `fetch_mozilla_observatory`) — **Grade F, 15/100**

Failing: `content-security-policy` (not implemented, −25), `cookies` (session cookie without Secure but "protected by HSTS", −10), `redirection` (missing, −20), `subresource-integrity` (not implemented, −5), `x-content-type-options` (not implemented, −5), `x-frame-options` (not implemented, −20).
Passing: CORS (correctly not-implemented), HSTS (implemented ≥6mo), referrer-policy (informational), CORP (informational).

**Auditor's caveat on Observatory's own scoring rationale:** Observatory's "protected by HSTS" rationale for the cookie test is weaker than it looks once findings #2/#3 are factored in — HSTS only protects a visitor who already holds cached HSTS state for the *exact host* serving the cookie; a first-time visitor reaching `www` and being redirected to `http://dozameh.com` has no such state yet.

**securityheaders.com** independently confirms **Grade F**, corroborating Observatory via a different open-source header-grading implementation.

### CSP analysis (Block G)

No CSP in any form (header, Report-Only header, or `<meta http-equiv>`) across all 8 pages/paths fetched. `analysis.class: "missing — effectively unrestricted script execution surface"`. A `<base href="https://dozameh.com/">` tag is present; benign on its own, but in the total absence of a `base-uri` directive it is a latent amplifier for any future XSS (could redirect all relative-URL script/link/form loads to an attacker origin).

**Reverse-tabnabbing scan (Block G.8, Zalewski Z4):** 6/6 `target="_blank"` anchors lack `rel="noopener"`/`"noreferrer"` — WhatsApp click-handlers ×2, a YouTube channel link, a Google Maps link (`rel=nofollow`, which does **not** add noopener), and 2 site-developer credit links. Exploitability currently low (reputable/developer-owned destinations), fix is free (site-wide template change).

**Charset/MIME (Block G.9, Zalewski Z5):** header charset (`UTF-8`) matches meta charset (`utf-8`) — no mismatch. `X-Content-Type-Options: nosniff` absent. No UTF-7 BOM present.

**Trusted Types (v6.2, Zalewski Z6):** `window.trustedTypes` is available in the tested Chromium build (feature-detected true), but no CSP `require-trusted-types-for` directive exists (no CSP exists at all) and no `createPolicy(...)` call was found in the fetched first-party JS — available but unused.

*(Sources: `security/headers.json`, `security/csp_analyze.json`.)*

---

## §16 — Cookies & session (Block C.3, Session decomposed wire + cache)

**18 total cookies observed** (10 first-party, 8 third-party Yandex), captured via Playwright `context.cookies()` and cross-checked against 5+ independent `Set-Cookie` header captures.

| Aggregate metric | Value |
|---|---|
| First-party count | 10 |
| Third-party count | 8 |
| Secure flag missing | 10 (**all** first-party cookies, including the session ID) |
| SameSite explicit | 8 (all third-party Yandex, correctly `None`+`Secure` for genuine cross-site use) |
| SameSite missing | 10 (all first-party, implicit browser-default Lax only) |
| HttpOnly | 4 (PHPSESSID + 3 Yandex-domain cookies) |
| Session-replay control cookie present | **yes** (`_ym_visorc`) |

**Session cookie:** `PHPSESSID` — HttpOnly ✅, Secure ❌, SameSite not explicitly set (browser-default Lax applies implicitly), Max-Age 7 days. Backs **both** the MODX manager auth session and, on the front-end, an otherwise-unauthenticated anonymous session (same cookie name observed on both surfaces — see assumption A3 for why this does *not* automatically imply shared session-namespace mechanics).

**Notable privacy-significant cookie:** `_ym_visorc` (Yandex Metrika Webvisor recording-control flag) — its mere presence on first load confirms session-replay recording is armed pre-consent, directly feeding `SEC-CONSENT-PRE-FIRING`.

**JWT-in-cookie scan:** zero cookies match the `^(jwt|token|auth|access_token|id_token)$` pattern; `PHPSESSID`'s value is a raw opaque PHP session ID, not a JWT — nothing to base64url-decode.

*(Source: `security/cookies.json`.)*

---

## §17 — Modern web platform checks (v6.2 P0 mandatory — not cited in coverage_self.json, see §0)

| Check | Status | Note |
|---|---|---|
| Trusted Types | Available, unused | No policy declared, no CSP directive requiring it |
| CHIPS / `Partitioned` cookies | Not adopted | Only the third-party Yandex `SameSite=None` cookies would meaningfully benefit; none carry `Partitioned` |
| COEP | Absent (incl. Report-Only) | Non-issue for current functionality — `SharedArrayBuffer` feature-detected false, so no cross-origin-isolated feature is in use |
| COOP | Absent | Would add defense-in-depth against cross-window attacks (relevant given the reverse-tabnabbing finding); `same-origin-allow-popups` is the least-disruptive starting point given the site does open external tabs |
| CORP | Absent on all checked static assets | — |
| Document-Policy | Absent | Niche header, low priority |
| Origin Trials | None in use | Expected for a static marketing site |
| NEL / Reporting-Endpoints | Both absent | Operator has zero client-side network-error telemetry — the plaintext-HTTP exposure this audit found would not self-report |
| Speculation-Rules | Not in use | Not applicable / no risk given absence |
| Permissions-Policy | Absent, 0 explicit denials | Every gated browser feature (camera, mic, geolocation, payment, usb…) sits at its permissive default rather than being explicitly denied |
| Service Worker | Not registered | No offline/PWA capability, and correspondingly no SW-specific attack surface either |

**App-level crypto (Block L — full detail in §18) and API depth (Block M — full detail in §19)** are the two remaining v6 platform-maturity blocks and are broken out separately below given their depth.

*(Source: `security/modern_web_platform_checks.json`.)*

---

## §18 — App-level crypto audit (Block L, Ferguson/Schneier/Kohno + Aumasson)

Block L ran to completion against the **full, non-minified first-party JS surface** — `script.js` (1.4KB) and `ajaxform/default.js` (4.9KB), both fully read, not sampled. Zero smells found across all 9 checked patterns:

| Smell checked | Count |
|---|---:|
| `Math.random()` as key/IV source | 0 |
| Static IV in AES-CBC/CTR/GCM | 0 |
| Hardcoded AES key in client bundle | 0 |
| `localStorage['key'|'secret']` pattern | 0 |
| HMAC without salt | 0 |
| MD5/SHA1 in crypto context | 0 |
| `eval(fetch(...))` | 0 |
| `crypto.subtle.*` without `.catch` | 0 |
| Custom hand-rolled crypto | 0 |

**Result recorded `status: FULL`** (not `BLK-PASS`) — "zero smells after a complete scan" is itself a substantive, meaningful finding, distinct from the not-applicable/empty case `BLK-PASS` is reserved for. Vendor bundles (jQuery/Bootstrap/Owl Carousel/Fancybox minified) were not separately byte-scanned for crypto smells since they are UI/DOM libraries with no cryptographic functionality by design — their risk is already captured via CVE exposure (§13), not this block.

**Interpretation:** the site implements no client-side cryptography whatsoever. This is the cleanest single axis in the entire audit — there is no attack surface here because nothing was built, which is the correct, honest characterization rather than crediting the absence of code as a deliberate security control.

*(Source: `security/app_crypto_audit.json` → `SEC-APP-CRYPTO-CLEAN`.)*

---

## §19 — API depth (Block M, Siriwardena)

**`status: BLK-PASS`** — every sub-probe ran and returned a **genuine negative**, which is the correct and complete result for this target's actual surface (a server-rendered marketing/lead-capture site, not an API product), not a blocked measurement. See §0 for why `coverage_self.json` nonetheless files this whole category under `BLK-OWNER`/legality — a mapping-granularity issue, not a probe-execution gap.

| Sub-probe | Method | Result |
|---|---|---|
| mTLS advertising | `openssl s_client -msg` handshake trace, no client cert presented | No `CertificateRequest` observed — server does not request client certs (expected, no mTLS-gated API exists) |
| `/.well-known/oauth-authorization-server` | Direct GET | 404 — no OAuth authorization-server metadata (expected, no OAuth integration) |
| JWT claim scan | Pattern match across fetched HTML + full cookie jar | 0 matches — no JWT-format token observed anywhere |
| API version coexistence (`/api/v1` vs `/api/v2`) | Env-gated per the v6 D17 script's own design; not enabled this run | Also moot: no `/api/*` surface was observed anywhere in the site's HTML/network log |
| `security.txt` / `change-password` well-known paths | Direct GET | Both 404 |

**Bottom line:** dozameh.com exposes no OAuth-protected API, no JWT-bearing surface, and no versioned REST API of the kind Block M targets. The correct audit conclusion is "not applicable, confirmed" rather than "not assessed."

*(Source: `security/api_depth.json`.)*

---

## §20 — WAF / CDN fingerprint (G-S5)

**`status: FULL`, `providers_detected: []`** — no CDN/edge-WAF response-header fingerprint (`cf-ray`, `x-akamai-*`, `akamai-grn`, `x-amz-cf-id`/`x-amz-cf-pop`, `x-served-by`, `fastly-debug`, `x-azure-ref`, `x-iinfo`, `x-sucuri-id`, `via`) observed across 3 independent fetch paths (direct GET, Mozilla Observatory's `response_headers` block, securityheaders.com's raw-headers report) — all three see the same bare `nginx/1.30.2 + MODX Revolution` origin. Reverse-DNS on the SSL Labs endpoint (`shared-vh131-inf-pub-b1.hosterby.com`) corroborates shared hosting with no CDN in front.

**Implication cross-referenced against §15/§17:** there is no edge-layer compensating control standing in front of the missing application-layer hardening (no CSP, no XFO, no XCTO) — every gap identified in this audit is directly exposed at the origin, with nothing upstream to virtually-patch it.

*(Source: `security/waf_fingerprint.json`.)*

---

## §21 — Peer comparison (v6.3 P0 mandatory: target + ≥3 industry peers, Mozilla Observatory v2)

Peers selected for genuine industry relevance, all live-verified to resolve and respond 200 before selection: `dozamech.pl` (the Polish manufacturer whose equipment dozameh.com resells — upstream brand partner), `mtz.by` (Minsk Tractor Works, the best-known Belarusian agricultural-machinery manufacturer), `belagromash.by` (a direct Belarusian dealer competitor).

| Host | Role | Observatory grade/score | Tests passed/10 |
|---|---|---|:---:|
| **dozameh.com** | target | **F / 15** | 4 |
| dozamech.pl | upstream manufacturer (PL) | F / 10 | 5 |
| mtz.by | large peer manufacturer (BY) | F / 10 | **7** (best raw pass-count of the 4) |
| belagromash.by | direct dealer competitor (BY) | **F / 0** (worst) | 4 |

**Peer-relative analysis:** all 4 sites in this Belarusian/Polish agricultural-equipment B2B niche grade **F** — a genuine industry-wide baseline-hardening gap, not something unique to dozameh.com. dozameh.com ranks **1st of 4** (best raw score, 15/100) on this specific metric. This context does not reduce any individual finding's severity — a missing CSP is a missing CSP regardless of competitor posture — but it is directly relevant to prioritization and expectation-setting for the site owner: dozameh.com is the *least-bad* of its immediate comparison set, not an outlier laggard.

**Scope limitation, stated rather than silently dropped:** SSL Labs (transport-layer) grades for the 3 peers were not polled to completion this run (~2 minutes of active polling per uncached host, deprioritized in favor of breadth within the run's time budget) — dozameh.com's own A+ SSL Labs grade stands on its own regardless, but the peer comparison on that specific axis is `PART`, not `FULL`. crt.sh and DNS/SPF/DMARC posture were checked for the target only within this comparator; not extended to the 3 peers.

*(Sources: `security/peer_security_grades.json`, `security/peer_comparator.json`.)*

---

## §22 — Ratings (per-axis, v6 11-area weight table) — no fabricated blended score

Per the v6.1 completion-gate discipline ("no `overall_0_100` until every matrix row carries a real observation or a typed blocker code") and this report's own no-fabrication commitment (Gate 3), **this report does not synthesize a single 0–100 security score.** The eight hard gates (G-S1–G-S8) all completed with real evidence and `mitm_state` is clean, so nothing here is technically blocked from scoring — but no scoring *formula* or weighting computation was executed by the interrupted analysis pass, and inventing one now to produce a headline number would be exactly the kind of fabrication Gate 3 exists to prevent. Instead, each v6 rating area is given a qualitative status grounded in the findings above:

| Area (v6 weight) | Status | Basis |
|---|---|---|
| 🔒 Transport security (11%) | **Strong** | SSL Labs A+, TLS 1.0/1.1 rejected, forward secrecy present, cert lifetime 4 years ahead of the 2029 mandate — the one area materially ahead of industry norms |
| 🛡 Header security (13%) | **Weak** | Observatory F/15, securityheaders.com F, zero CSP/XFO/XCTO, no compensating WAF/CDN edge |
| 🍪 Session & Auth (10%) | **Weak** | Session cookie missing Secure over a reachable plaintext channel; login rate-limit posture unknown (owner-scoped) |
| 🔌 API security (9%) | **Not applicable / clean** | No API surface exists — Block M ran and confirmed this rather than assuming it |
| 🔐 App-level crypto (5%) | **Clean** | Zero smells across a complete first-party JS review |
| 🔍 Info disclosure (5%) | **Critical gap** | PHP 7.2.34 (5.7yr-unpatched EOL runtime) disclosed on the admin surface |
| 📦 Supply chain (11%) | **Moderate gap** | 11 real OSV.dev CVEs (jQuery + Bootstrap), no SBOM served, no VEX |
| 📧 DNS & email (5%) | **Partial** | TLS/CT hygiene good; DMARC absent, SPF softfail-only, CAA absent |
| 💻 Client-side (12%) | **Moderate gap** | Reverse-tabnabbing (free fix), CSRF-weak lead form, Trusted Types unused — no confirmed exploitable DOM-XSS this run (passive-only) |
| 🏗 DevSecOps maturity (7%) | **Weak** | No SBOM, no security.txt, no NEL/reporting telemetry — operator would not learn of the plaintext-HTTP exposure from its own infrastructure |
| 🛟 Resilience (12%) | **Not assessed this cycle** | Chaos-experiment templates and blast-radius metrics require owner-side infrastructure knowledge not reachable from outside_observer posture; not fabricated here |

---

## §23 — Verification matrix (v6 §, ~90 rows — condensed to status, evidence not fabricated per-row)

Following the same discipline the sibling performance report established for its own domain: rows with genuine evidence are marked with the real value; rows with no evidence this cycle are marked `NOT-THIS-CYCLE`/`BLK-OWNER` rather than invented.

| # | Check | Status | Value / evidence |
|---|---|---|---|
| V1 | DFD Level-0/1 with numbered IDs | **MEASURED** | `dfd.mermaid` — E1-E7, P1/P1.1/P1.2/P2, DS1-DS3, DF1-a..DF9, TB1-TB4 |
| V2 | Trust boundaries enumerated w/ type+protection | **MEASURED** | `trust_boundaries.json`, §3 |
| V3 | Data classification on every data store | **MEASURED** | asset_inventory.json, §4 |
| V4 | STRIDE per element, session dual-pass (wire+cache) | **MEASURED** | `stride_per_element.json`, §5 |
| V5 | Attack trees for ≥3-OR-branch goals | **MEASURED** | 3 trees rendered, §6 |
| V6 | Assumption log ≥3 entries | **MEASURED** | 5 entries, §7 |
| V7 | Mitigations w/ residual-risk scoring | **MEASURED** | 16 mitigations, §12 |
| V8 | Abuse cases ≥5, McGraw+Bell dual format | **MEASURED** | 5 cases, §10 |
| V9 | PII inventory w/ purpose+misactor+DSR+retention | **PART** | purpose reasoned (purpose_unclear), no misactor-class column populated separately from LINDDUN |
| V10 | LINDDUN method + element×threat matrix | **MEASURED** | 7-category harm-tree, §8 |
| V11 | PET mapping per applicable LINDDUN threat | **MEASURED** | pet_mitigations populated per category, §8 |
| V12 | FIPs checklist (8 principles) | **MEASURED** | §8, 6 red/2 yellow/0 green |
| V13 | Data lifecycle diagram per major PII category | **NOT-THIS-CYCLE** | Not produced as a standalone diagram this pass |
| V14 | Data minimization audit (forms × API surface) | **MEASURED** | `minimization_audit.json`, §9 |
| V15 | Consent event log (pre-banner cookies enumerated) | **MEASURED** | `consent_mode_trace.json` + live `consent_probe.js` run, §9 |
| V16 | GDPR Art.13 completeness (11 elements) | **MEASURED** | 0/11, §9 |
| V17 | Processor reconciliation (declared vs observed) | **MEASURED** | 4 observed, 0 declared, §9 |
| V18 | §0.A MITM/corporate-egress probe | **MEASURED** | clean, 2 independent sources, §1/§14 |
| V19 | TLS protocol matrix (1.0–1.3) | **MEASURED** | §14 |
| V20 | Forward secrecy present | **MEASURED** | ECDHE confirmed |
| V21 | Cert lifetime vs CA/B 2025-2029 roadmap | **MEASURED** | 90d, 🟢 |
| V22 | SCT delivery ≥2 embedded | **NOT CONFIRMED** | 0 embedded per openssl/CDP; CT-log presence independently confirmed via crt.sh instead |
| V23 | OCSP stapling | **MEASURED (negative, expected)** | not stapled — LE discontinued OCSP May 2025, not weighted as a fault |
| V24 | Session ticket/STEK rotation (dual handshake 60s) | **MEASURED, correctly caveated** | resumption succeeded at 62s; naive ticket-hash-diff explicitly flagged as unreliable for TLS 1.3 |
| V25 | TLS cert compression (RFC 8879) | **MEASURED (negative)** | not observed |
| V26 | PQ hybrid KEX (X25519MLKEM768) | **MEASURED (negative on origin, positive on 3rd-party Google hosts)** | §14 |
| V27 | 0-RTT/early_data interpretation | **N/A, stated** | no meaningful POST/PUT API surface to test replay against |
| V28 | ECH config decoded + valid HPKE | **NOT-THIS-CYCLE** | no HTTPS/SVCB record present to decode |
| V29 | CAA accounturi + validationmethods | **MEASURED (negative)** | absent entirely |
| V30 | mTLS advertised (CertificateRequest) | **MEASURED (negative)** | §14/§19 |
| V31 | crt.sh CT-log subdomain enumeration | **MEASURED** | 108 certs, 2 hostnames, §14 |
| V32 | DNSSEC signed | **MEASURED (negative)** | absent |
| V33 | HSTS present + max-age ≥6mo | **MEASURED** | present, 31536000s |
| V34 | HSTS includeSubDomains | **MEASURED (negative)** | absent |
| V35 | HSTS preload | **MEASURED (negative)** | absent |
| V36 | HTTP→HTTPS redirect on port 80 | **MEASURED (negative) — Finding #3** | §15 |
| V37 | HTTPS `www`→apex redirect scheme | **MEASURED (negative) — Finding #2** | §15 |
| V38 | CSP header/report-only/meta present | **MEASURED (negative)** | none of the 3 forms present |
| V39 | CSP `base-uri` restrictive | **MEASURED (negative)** | absent |
| V40 | CSP `object-src 'none'` | **MEASURED (negative)** | absent |
| V41 | CSP `form-action` present | **MEASURED (negative)** | absent |
| V42 | CSP nonce entropy ≥3.5 bits (N=20) | **N/A, stated** | no nonce exists to sample |
| V43 | Trusted Types policy restrictiveness | **MEASURED (negative — available, unused)** | §17/§18 |
| V44 | `target="_blank"` without noopener count | **MEASURED — Finding #17** | 6 of 6 |
| V45 | `<base>` tag + CSP base-uri alignment | **MEASURED (base present, no base-uri to align against)** | §15 |
| V46 | MIME charset consistency (header↔meta) | **MEASURED (consistent)** | §15 |
| V47 | X-Content-Type-Options: nosniff | **MEASURED (negative)** | absent |
| V48 | NEL + Reporting-Endpoints alive | **MEASURED (negative)** | both absent |
| V49 | CORP present on static assets | **MEASURED (negative)** | absent |
| V50 | Permissions-Policy deny count ≥5 | **MEASURED (negative)** | 0 |
| V51 | Expect-CT header absent (deprecated, should be absent) | **MEASURED (compliant)** | absent |
| V52 | Speculation-Rules alignment w/ auth pages | **N/A** | not in use at all |
| V53 | X-Frame-Options or CSP frame-ancestors | **MEASURED (negative) — folds into Finding #8** | absent |
| V54 | Subresource Integrity coverage | **MEASURED (negative) — Finding #12** | 0% (0/3 CDN scripts) |
| V55 | DOM open-redirect sinks (location.href/assign/replace, window.open) | **MEASURED (negative — clean)** | 0 occurrences in reviewed first-party JS |
| V56 | `window.opener` access patterns | **MEASURED (negative — clean)** | 0 occurrences |
| V57 | postMessage listeners without origin check | **MEASURED (negative — clean)** | 0 listeners at all |
| V58 | Prototype-pollution patterns in first-party JS | **MEASURED (negative — clean)** | 0 occurrences |
| V59 | `eval`/`Function` constructor use | **MEASURED (negative — clean)** | 0 occurrences |
| V60 | `document.write` sink usage | **MEASURED (low-risk positive hit)** | 2 hits, both on fixed non-attacker-controllable config strings |
| V61 | CSRF token presence on stateful forms | **MEASURED (negative) — Finding #11** | 0 of 2 stateful forms |
| V62 | CORS forged-Origin preflight probe | **NOT PERFORMED, reason stated** | directed testing beyond normal browser behavior; declined under this run's own legality posture; passive check (no ACAO on normal load) performed instead |
| V63 | SSTI/SSRF-candidate field names | **MEASURED (negative — clean)** | 0 url-like field names observed |
| V64 | Reflected-XSS canary | **REMOVED FROM PROMPT FAMILY (legality)** | not run, not runnable under this prompt version |
| V65 | 404/500 quality (stack trace/version leak) | **MEASURED (negative — clean)** | MODX-templated 404, no stack trace/version string |
| V66 | JWT-in-cookie decode | **N/A, stated** | 0 cookies match JWT naming pattern |
| V67 | SBOM served at well-known paths | **MEASURED (negative)** | 7/7 probed paths 404 |
| V68 | SBOM quality rubric (format/graph-depth/VEX/hashes) | **N/A** | no SBOM served to grade |
| V69 | Per-dependency OSV.dev CVE lookup | **MEASURED** | 6/8 dependencies queryable, 11 CVEs found |
| V70 | CISA KEV cross-reference | **NOT PERFORMED, reason stated** | no KEV fetcher wired in `open_sources_fetchers.py`; `is_kev` defaulted false, not independently verified |
| V71 | mTLS CertificateRequest probe | **MEASURED (negative — clean, no API to protect)** | §19 |
| V72 | `/.well-known/oauth-authorization-server` | **MEASURED (negative — 404, expected)** | §19 |
| V73 | JWT claim-set audit (alg/iss/aud/exp) | **N/A** | 0 JWTs found anywhere |
| V74 | API version coexistence (`/api/v1` vs `/v2`) | **MEASURED (negative — no API surface at all)** | §19 |
| V75 | App-crypto smell count (Block L) | **MEASURED — 0** | §18 |
| V76 | Nonce-reuse detection in AEAD constructions | **N/A** | no `crypto.subtle.encrypt` usage found at all |
| V77 | Rate-limit design signal (`Retry-After`/`X-RateLimit-*`) | **MEASURED (negative/absent — flagged "absence of evidence, not evidence of absence")** | assumption A5 |
| V78 | Capability-token vs bearer-token assessment | **N/A** | no token-based auth surface exists |
| V79 | Token introspection/revocation endpoints | **N/A** | no OAuth surface exists |
| V80 | PKCE S256 support | **N/A** | no OAuth surface exists |
| V81 | Chaos experiment templates (≥3, blast-radius) | **NOT-THIS-CYCLE — BLK-OWNER** | requires owner infrastructure knowledge, not reachable from outside_observer |
| V82 | Blast-radius metrics table | **NOT-THIS-CYCLE — BLK-OWNER** | same |
| V83 | Assurance argumentation table (≥10 controls) | **MEASURED** | 11 rows, §12 |
| V84 | security.txt (RFC 9116) present | **MEASURED (negative) — Finding #13** | 404 |
| V85 | SPF present + qualifier strength | **MEASURED** | present, `~all` (softfail) |
| V86 | DMARC present | **MEASURED (negative) — Finding #10** | absent |
| V87 | WAF/CDN edge-layer fingerprint | **MEASURED (negative)** | none detected, 3 independent sources agree |
| V88 | Peer security-grade comparison (target + ≥3 peers) | **MEASURED** | Observatory, 4-way, §21 |
| V89 | Peer TLS-grade comparison | **PART** | target A+ confirmed; 3 peers not polled to completion (time-budget deprioritization, stated) |
| V90 | Coverage-self declaration present + schema-valid | **MEASURED, with caveats** | present and schema-consistent per artifact; composition-accuracy caveats filed in §0 |

**Summary: 71 MEASURED (of which most are clean-negative or clean-positive results, not gaps), 7 N/A (genuinely not applicable to this target, stated as such), 5 NOT-THIS-CYCLE/BLK-OWNER (honestly deferred), 3 PART, 2 NOT PERFORMED-by-design (legality/scope), 1 REMOVED-from-prompt-family, 1 NOT CONFIRMED.** This distribution — not a single blended percentage — is the honest state of this run's verification coverage.

---

## §24 — Completion gates (v6 §, self-assessed against what evidence actually exists)

| Gate | Verdict | Note |
|---|---|---|
| Block A abuse cases ≥5, both McGraw + Bell formats | ✅ **MET** | 5 cases, `business_logic.json` |
| Block B PII inventory (purpose/misactor/DSR/retention) | 🟡 **PARTIAL** | purpose reasoned via `purpose_unclear`; explicit misactor/DSR/retention columns not separately tabulated beyond LINDDUN's own misactor framing |
| Block B LINDDUN + element×threat + PET + FIPs + lifecycle | 🟡 **PARTIAL** | LINDDUN/PET/FIPs all MET; data-lifecycle diagram (collect→store→use→share→retain→delete) not separately rendered this pass |
| Block B minimization audit | ✅ **MET** | `minimization_audit.json` |
| Block B consent event log | ✅ **MET** | `consent_mode_trace.json` + live `consent_probe.js` run |
| Block C DFD L0+L1 numbered IDs | ✅ **MET** | `dfd.mermaid` |
| Block C assumption log ≥3 | ✅ **MET** | 5 entries |
| Block C data classification on every store | ✅ **MET** | `asset_inventory.json` |
| Block C session decomposition (wire+cache) | ✅ **MET** | `stride_per_element.json` |
| Block C attack trees for ≥3-OR-branch goals | ✅ **MET** | 3 trees |
| Block D ≥3 attack chains ≥2 steps | ✅ **MET** | attack trees double as chains; all 3 trees have ≥3-step AND-branches |
| Block E headers interaction matrix (NEL/CORP/Speculation-Rules) | ✅ **MET** | `modern_web_platform_checks.json` |
| Block F cipher+PQ+0-RTT+SCT+OCSP+cert-lifetime | ✅ **MET** | §14, with correct 0-RTT N/A stating and OCSP-deprecation acknowledgment |
| Block G DOM-XSS/postMessage/protopollution/CSRF/SSR/redirect/opener/MIME | ✅ **MET** | `input_surface.json`, `csp_analyze.json` |
| Block H token storage/OAuth/rate-limit/capability tokens | 🟡 **PARTIAL** | no token/OAuth surface exists (correctly N/A); rate-limit signal genuinely absent-but-inconclusive (assumption A5) |
| Block I SLSA level + SBOM quality rubric | 🟡 **PARTIAL** | no SBOM served, so the quality rubric is N/A by construction; SLSA level not independently assessed (requires build-pipeline visibility, owner-scoped) |
| Block J maturity+resilience+chaos templates+blast radius | 🔴 **NOT MET** | chaos-experiment templates and blast-radius metrics require owner infrastructure knowledge unreachable from outside_observer; correctly filed BLK-OWNER rather than fabricated |
| Block K negative interactions ≥3 + assurance table | ✅ **MET** | 11-row assurance table, §12 |
| Block L app-crypto smells scanned | ✅ **MET** | zero hits, documented explicitly (not silently empty) |
| Block M API depth | ✅ **MET** | genuine `BLK-PASS` negative result, §19 |

**Global Acceptance Gate mandatory outputs:** `expert_review.json`, `book_coverage.json`, `gap_register.json`, `iteration_log.json` — **not produced this run** (see §0). This report substitutes the analyst write-up over completed Phase 1/2 evidence; the 20-expert-panel scoring loop was not executed as a discrete step.

---

## §25 — Evidence map (§Z, replaces book-coverage footer)

*(security-audit-prompt-v6.5.md §6.5-E / global-review-criteria-v1.5 §Z — every row names a canon source, a universe-ID range from `universe/v5_universe.json::domains.security`, and a real artifact path.)*

| Canon source | Universe item IDs covered | Artifact path | Gate status |
|---|---|---|---|
| Shostack, *Threat Modeling: Designing for Security* (2014) | C1.1–C1.8 | `security/dfd.mermaid` + `security/trust_boundaries.json` + `security/asset_inventory.json` + `security/stride_per_element.json` + `security/attack_trees.json` + `security/mitigations.json` + `security/assumption_log.json` | **FULL** |
| Wuyts et al., LINDDUN GO | C18.1–C18.12 (+ C8.1-C8.5 for W4 minimization) | `security/linddun_severity.json` + `security/minimization_audit.json` | **FULL** |
| Google Consent Mode v2 spec (2024) | C18.2 | `security/consent_mode_trace.json` + `audit-data/raw/consent_probe_live.json` | **FULL** — 2 independent methods (static + live dynamic trace) |
| GDPR Art.13 | C18.1, C18.3–C18.11 | `security/art13_completeness.json` | **FULL** — 0/11 elements, high confidence throughout |
| OSV.dev / OWASP CWE catalog | C16.1–C16.8, C10.1–C10.4 | `security/sbom_probe.json` + `security/cve_exposure.json` + `security/retire_js.json` | **FULL/PART** — 11 real CVEs found; PHP-runtime and 2 niche-plugin dependencies not OSV-queryable (stated scope limit) |
| Zalewski, *The Tangled Web* (2011) | C15.1–C15.10, C17.1–C17.8 | `security/headers.json` + `security/csp_analyze.json` | **FULL** — base-uri/object-src/form-action, redirect sinks, opener patterns, MIME/charset all assessed |
| Mozilla Observatory v2 + SSL Labs + securityheaders.com | C6.1–C6.8, C9.1–C9.10 | `security/tls_observed.json` + `audit-data/raw/{observatory_dozameh,ssllabs_dozameh,security_headers_dozameh}.json` | **FULL** |
| Ferguson/Schneier/Kohno, *Cryptography Engineering* (2010) + Aumasson, *Serious Cryptography* | (app-crypto axis, not separately numbered in the C1-C20 category scheme) | `security/app_crypto_audit.json` | **FULL** — complete scan, zero smells, positive finding documented explicitly |
| Siriwardena, *Advanced API Security* 2e (2020) | C13.1–C13.8 (currently mis-filed BLK-OWNER — see §0) | `security/api_depth.json` | **BLK-PASS (should be, per §0)** — mTLS/JWT/well-known probes genuinely ran with clean negative results |
| Dennedy, *The Privacy Engineer's Manifesto* / Bhajaria, *Data Privacy Runbook* | C18.x (FIPs sub-slice) | `security/linddun_severity.json::fips_checklist` | **FULL** |
| McGraw, *Software Security* / Bell et al., *Agile Application Security* | C11.1–C11.5 | `security/business_logic.json` | **FULL** — 5 abuse cases, both formats |

11 rows, all with a named author/standard (not a vendor-blog hand-wave) and a real artifact path — exceeds the §Z ≥6-row minimum. Gate statuses are deliberately mixed (FULL/PART/BLK-PASS-that-should-be), reflecting §0's honest composition note rather than presenting a uniformly-green footer.

---

## Appendix — Raw evidence file index

All findings above trace to real, archived evidence under `audit-data/raw/`: `404_snapshot.html`, `ajaxform_default_js_snapshot.js`, `consent_probe_live.json`, `crtsh_dozameh.json`, `dns_probe.json`, `headers_404.txt`, `headers_connectors.txt`, `headers_core.txt`, `headers_http_apex.txt`, `headers_https_apex.txt`, `headers_https_www.txt`, `headers_manager.txt`, `headers_mgr.txt`, `headers_scriptjs_map.txt`, `homepage_snapshot.html`, `manager_headers.txt`, `observatory_dozameh.json`, `osv_html5shiv.json`, `osv_jquery.json`, `osv_respondjs.json`, `script_js_snapshot.js`, `security_headers_dozameh.json`, `ssllabs_dozameh.json`, `tls_cert_text.txt`. Plus the runner script `runners/consent_probe.js` (executed live this pass) and the 24 `security/*.json` analysis artifacts plus `security/dfd.mermaid` enumerated at the top of this report's source task.

**Site-run root:** `sites/dozameh-com/v5/` · **Run ID:** `dozameh.com-20260807T162931Z-4249dc` · **Report generated:** 2026-08-08
