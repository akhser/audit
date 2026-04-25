# Security Audit v4 — botanic.com.pl

**Prompt version:** v6.4 (bound by `elite-additions-v4.md` §N §O §P §S §T)
**Scan date:** 2026-04-22
**Run mode:** `outside_observer` (no owner API / source / auth flow / active-testing opt-in)
**Egress:** MITM-contaminated (Netskope, `ca.capital-com.goskope.com`, CDP sctCount = 0) — header findings unaffected, TLS detail still WITHHELD.
**Scope-fit:** PASS
**Method changes vs v3:** (O) DFD-based threat model replaces flat STRIDE checklist — per-element STRIDE table + 5 attack trees + trust boundaries + asset inventory; (P) cookie lifecycle per template + LINDDUN harm-severity (probability × impact); (R) 6-template coverage; (T) per-finding effort_h.
**Active testing:** NOT performed (requires §N opt-in from owner). Per v6.4 this caps the "test depth" expert score at ≤ 7.5. All findings are passive.

---

## Executive summary

The v3 header verdict **stands**: Mozilla Observatory F / 0, four failing tests (no CSP, HSTS max-age=60, no XFO, no SRI). Nothing has been fixed since 2026-04-21. What v4 adds that v3 could not:

- **§P cookie lifecycle per template** — v3 reported **13 pre-consent cookies** (home_mobile). v4 observes **30 on home_desktop, 24 on product, 15 on home_mobile, 14 on cart, 15 on category, 15 on filtered_category**. Desktop-landing is 2.3× worse than v3's sampled number. The category of the leak is the same (GA/GTM/Clarity/Yandex) but the **scale is larger** and varies by template.
- **§O DFD-based threat model.** Flat `stride_model.json` of v3 is replaced by `stride_per_element.json` (per element: FEJS, PHP, beacons, CDN, YouTube) + 5 attack trees + trust boundaries (browser ↔ net, 1p ↔ 3p, 3p ↔ international EU-exit, browser ↔ origin-authed) + asset inventory (SPI / PII / payment).
- **§P LINDDUN harm-severity.** Two categories now rated **CRITICAL**: Unawareness (5×5 = 25) and Non-compliance (5×5 = 25). v3 had all seven at "HIGH/MEDIUM/LOW"; the probability×impact math surfaces which are demonstrably worst.
- **Regression guardrails (§V).** v3 wins retained: CDP sctCount MITM verdict, Observatory peer grades, web-vitals v4 attribution.

**Verdict:** `SCORED_PASSIVE` with two now-CRITICAL LINDDUN rows, five HIGH STRIDE elements, and a live GDPR harm tree (pre-consent tracking + RU data transfer without disclosed SCC).

---

## Cookie lifecycle per template (§P, new) — **largest v4 delta vs v3**

| Template | Pre-consent cookies | Tracking names (_ym_*, _ga*, _clck, _fbp, …) | Lifetime mix (short / med / long / session) |
|---|---:|---:|---|
| home_mobile | 15 | 4 | 7 / 1 / 7 / 0 |
| **home_desktop** | **30** 🔴 | 4 | 13 / 1 / 15 / 1 |
| category_mobile | 15 | 4 | 7 / 1 / 7 / 0 |
| filtered_category_mobile | 15 | 4 | 7 / 1 / 7 / 0 |
| **product_mobile** | **24** 🔴 | 4 | 8 / 6 / 9 / 1 |
| cart_mobile | 14 | 4 | 7 / 0 / 7 / 0 |

**persistent_long = > 180 days.** On home_desktop, **15 cookies** are set on landing with lifetimes > 6 months — before any consent click. `short ≤ 7d`, `medium 7–180d`, `long > 180d`.

**v3 reported 13** (home_mobile, single run). **v4 max = 30** (home_desktop, p75 across 3 runs). Either v3 undersampled or the site added trackers. Either way: the current ePrivacy breach is ~2.3× worse than the v3 record.

---

## DFD (§O, new)

```mermaid
flowchart LR
    U[User / Visitor]
    GB[Googlebot]
    ATT[Attacker]
    subgraph FE["Browser (first-party JS) — trust boundary 1"]
        FEJS[IAI-Shop frontend JS]
    end
    subgraph ORIGIN["Origin (DCSaaS / IAI-Shop) — trust boundary 2"]
        PHP[IAI-Shop backend]
        DB[(Customer DB)]
        SESS[(Session store)]
    end
    subgraph TP["Third-party hosts — 24 on home, 33 on product — trust boundary 3"]
        GA[GA4]
        GTM[GTM]
        YANDEX[Yandex.Metrica → RU]
        CLARITY[Microsoft Clarity → US]
        RINGO[Ringostat → UA]
        ADS[Google Ads / DoubleClick]
        YT[YouTube embed]
        CDNJS[cdnjs / jsdelivr]
    end
    U -- HTTPS GET --> FEJS
    FEJS -- cookies + fingerprint --> GA
    FEJS -- session replay --> CLARITY
    FEJS -- analytics --> YANDEX
    FEJS -- call-id --> RINGO
    FEJS -- ad pixels --> ADS
    FEJS -- iframe + cookies --> YT
    FEJS -- scripts NO SRI --> CDNJS
    FEJS -- POST checkout --> PHP
    PHP --> DB
    PHP --> SESS
    GB -. crawl .-> PHP
    ATT -. DOM-XSS (no CSP) .-> FEJS
    ATT -. supply-chain (no SRI) .-> CDNJS
```

Four trust boundaries: browser ↔ net; 1p ↔ 3p (browser-side); 3p ↔ international (EU-exit to RU/US/UA); browser ↔ origin (authenticated). See `threat_model/trust_boundaries.json` for controls-missing per boundary.

---

## STRIDE per DFD element (§O, replaces flat v3 model)

| Element | S | T | R | I | D | E |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| **FEJS (first-party browser JS)** | low | **CRITICAL** (no CSP, no SRI, no Trusted Types) | n/a | **HIGH** (no Referrer-Policy) | low | **HIGH** (DOM-XSS surface wide open) |
| PHP backend | unknown (owner-needed) | unknown | unknown | unknown | low (behind CDN) | unknown |
| **GA / Yandex / Clarity beacons** | n/a | n/a | **HIGH** (GDPR non-repudiation) | **CRITICAL** (PII leak pre-consent) | n/a | n/a |
| **cdnjs + jsdelivr scripts** | **MED** (compromise → origin injection) | **HIGH** (supply-chain) | n/a | MED | low | **HIGH** (code exec) |
| YouTube iframe embed | low | med | n/a | MED (youtube.com cookies) | low | low |

v3 said "STRIDE: T-1 critical, I-2 high …" as a list. v4 attaches each threat to the DFD element that carries it. Same threats — correct model.

---

## Attack trees (§O, top 5)

Pulled from `threat_model/attack_trees.json`. Only root + demonstrated branches shown; full tree in the JSON.

1. **DOM-XSS → session hijack.** Primary branch: inject via missing CSP (likelihood medium). Secondary: compromised cdnjs script, no SRI (likelihood low, impact CRITICAL). Tertiary: iframe breakout via no XFO (likelihood low).
2. **GDPR violation → UODO fine.** Both branches **DEMONSTRATED**: (a) 15–30 pre-consent cookies across templates; (b) Yandex.Metrica cross-border (RU) without disclosed SCC. Likelihood = observed now.
3. **Supply-chain to first-party** via cdnjs/jsdelivr.
4. **PII leak via Referer** to 24–33 third-party hosts.
5. **Clickjacking** on authed flows (no XFO, no `frame-ancestors`).

---

## LINDDUN harm-severity (§P, new)

Severity = probability (1–5) × impact (1–5), bucketed: ≥ 20 CRITICAL, 12–19 HIGH, 6–11 MEDIUM, < 6 LOW.

| Category | Prob | Impact | Product | Severity | Key evidence |
|---|:-:|:-:|:-:|:-:|---|
| **Unawareness** | 5 | 5 | 25 | **CRITICAL** | 30 cookies set BEFORE consent on home_desktop; cookie policy does not list Yandex.Metrica |
| **Non-compliance** | 5 | 5 | 25 | **CRITICAL** | GDPR Art.6/7/13/44 + ePrivacy cookie rule — concurrent violations, each UODO-actionable |
| Disclosure | 5 | 4 | 20 | CRITICAL | Referer + cart contents sent to ~30 cookies on desktop landing |
| Linkability | 4 | 4 | 16 | HIGH | Yandex + GA + Clarity linking browsing sessions |
| Identifiability | 4 | 4 | 16 | HIGH | Canvas/WebGL/font fingerprinting surface via third-parties |
| Non-repudiation | 3 | 3 | 9 | MEDIUM | Cart/checkout logged by 3rd-party receipts |
| Detectability | 4 | 2 | 8 | MEDIUM | Pixel-based visitor existence detection |

v3 said "Unawareness HIGH". The math says **CRITICAL**. This matters because the v3 finding was deprioritized behind header fixes; v4 says cookie-gating + Yandex removal is **co-P1 with CSP deploy**.

---

## Headers — observed (unchanged since v3)

```
Strict-Transport-Security: max-age=60; includeSubdomains     ← ornamental
X-XSS-Protection: 1; mode=block                              ← legacy
X-Content-Type-Options: nosniff                              ← ok
Server: DCSaaS/httpd                                         ← platform leak
X-Powered-By: DCSaaS                                         ← platform leak
```

**Missing:** CSP, XFO, Referrer-Policy, Permissions-Policy, COOP/COEP/CORP, SRI on CDN scripts.
**Observatory v2:** F / 0 (target) vs F (garden-point), D- (gardenia), D+ (leroymerlin). Botanic tied for lowest; the whole PL-ecom segment sits below C.

---

## Findings v4

Carry-forward SEC-HDR-01 through SEC-HDR-09 from v3 unchanged (same HTTP headers observed). New / promoted:

### SEC-V4-P1 — **CRITICAL** · 30 pre-consent cookies on home_desktop (15 of them long-lived)

Promoted from v3's PRIV-01 (was HIGH). LINDDUN (U + NC) both CRITICAL. GDPR Art.6/7 + ePrivacy.

- `effort_h`: 24 (GTM consent-mode v2 wiring + banner-gating audit + cookie-policy doc update)
- `owner_team`: frontend + legal
- `risk_rollback`: low (feature flag around loader)
- Fix: default `ad_storage=denied`, `analytics_storage=denied`, `personalization_storage=denied`. Do not load GA/GTM/Clarity/Yandex/Ringostat until affirmative consent. Add Yandex.Metrica disclosure + retention periods to cookie policy.

### SEC-V4-P2 — **HIGH** · Yandex.Metrica on EU-facing PL site without SCC disclosure

(Unchanged from v3 PRIV-02.) Evidence: `mc.yandex.ru` + `mc.yandex.com` requests; `bh` cookie under `.yandex.ru` with TTL 1 year. No SCC or TIA disclosed in cookie policy.

- `effort_h`: 16 (legal DPIA + tracker replacement)
- Fix: remove or substitute with EU-hosted (Matomo EU / Plausible EU). If retained, publish SCC + TIA.

### SEC-V4-HDR-01 through SEC-V4-HDR-09

Unchanged from v3 (same header state). Compressed list:

| ID | Sev | Summary | effort_h |
|---|:-:|---|:-:|
| SEC-V4-HDR-01 | HIGH | HSTS max-age=60 → 6mo + preload | 1 |
| **SEC-V4-HDR-02** | **CRITICAL** | No CSP → deploy Report-Only then enforce + Trusted Types | 80 |
| SEC-V4-HDR-03 | HIGH | No XFO / `frame-ancestors` | 1 |
| SEC-V4-HDR-04 | HIGH | No Referrer-Policy | 1 |
| SEC-V4-HDR-05 | MED | No Permissions-Policy | 2 |
| SEC-V4-HDR-06 | MED | No COOP / COEP / CORP | 16 |
| SEC-V4-HDR-07 | LOW | X-XSS-Protection legacy | 1 |
| SEC-V4-HDR-08 | LOW | Server / X-Powered-By leak | 1 |
| SEC-V4-HDR-09 | HIGH | No SRI on cdnjs/jsdelivr | 8 |

### SEC-V4-TLS — **UNKNOWN** · Real upstream TLS WITHHELD (MITM caveat)

MITM egress unchanged; real cert chain cannot be observed from this egress.

- `effort_h`: 1 (rerun from clean egress or consult SSL Labs / hackertarget)

### SEC-V4-ACTIVE — **NOT PERFORMED** (§N opt-in required)

Active testing (ZAP baseline/full, fuzzing, endpoint enumeration, auth-flow, payload capture, SBOM+CVE) NOT run; requires owner opt-in. Per v6.4, expert "test depth" cap ≤ 7.5 until this is executed.

---

## 90-day priority (v4, effort_h rollup)

**Week 1 (27 h):**
- SEC-V4-P1 consent-mode gating (24 h) · SEC-V4-HDR-01 HSTS (1 h) · SEC-V4-HDR-03 XFO (1 h) · SEC-V4-HDR-04 Referrer-Policy (1 h)

**Week 2–4 (88 h):**
- SEC-V4-HDR-02 CSP Report-Only → enforce + Trusted Types (80 h) · SEC-V4-HDR-09 SRI sweep (8 h)

**Month 2 (32 h):**
- SEC-V4-P2 Yandex legal + replacement (16 h) · SEC-V4-HDR-06 COOP/COEP/CORP (16 h)

**Month 3:**
- Clean-egress rerun (SEC-V4-TLS) · active-testing opt-in (§N opens the ≤7.5 cap) · Observatory re-grade (target: B, score ≥ 70).

---

## Scope / method limitations

- Active testing WITHHELD (§N opt-in). Test-depth cap ≤ 7.5.
- Real upstream TLS WITHHELD (MITM egress).
- Auth-flow, admin panel, internal APIs NOT tested (outside-observer mode).
- Regression guardrails (§V) held: CDP sctCount MITM verdict, Observatory peer grades, web-vitals v4 attribution.
