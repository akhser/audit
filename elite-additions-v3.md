# Elite-Grade Additions v3 (2026-04-19, post v2 runtime+peer-grade demonstration)

> This file extends `global-review-criteria-v1.md` (→ v1.3),
> `seo-audit-prompt-v3.md` (→ v3.3), `performance-audit-prompt-v7.md` (→ v7.3),
> and `security-audit-prompt-v6.md` (→ v6.3).
> It closes the gaps that kept v2 at median expert score 7.0 / 10 and brings the
> pipeline into range for the 9.0 elite bar on a non-self-referential target.
>
> The v2 ceiling reasons, and v3 closures:
>
> 1. **No real-browser runtime probe** → v3 makes `runners/runtime_browser_probe.js` mandatory.
> 2. **No peer-relative independent security grade** → v3 mandates Mozilla Observatory v2 for target + ≥3 peers.
> 3. **Lighthouse only scoring performance** → v3 mandates all 4 categories (perf + a11y + BP + SEO).
> 4. **Static-only DOM view misses JS-injected metas (viewport, referrer)** → runtime probe captures post-hydration DOM.
> 5. **No per-test Mozilla Observatory mapping to recommendations** → v3 requires it.
> 6. **No CDP `securityDetails` extraction** → v3 requires it (detects MITM programmatically).
> 7. **No competitor runtime comparison** → v3 requires peer runtime probe for search/megasite targets.
> 8. **Coverage (unused JS/CSS) not captured** → v3 requires it per run.
> 9. **Fingerprinting surface only counted in static HTML** → v3 instruments runtime API calls via injected hooks.
> 10. **CWV attribution missing** → v3 injects `web-vitals@4` and captures LCP element / INP target / CLS sources.

---

## Section G — Runtime browser probe (mandatory)

### G.1 Mandatory artifact

Each audit phase MUST produce a runtime probe output per URL × form-factor:

```
audit-data/runtime/<url_slug>_<form_factor>/
  ├── probe_summary.json
  ├── network_requests.json
  ├── network_responses.json
  ├── host_stats.json
  └── tls_by_host.json
```

### G.2 Required fields in `probe_summary.json`

```json
{
  "url": "...", "finalUrl": "...", "form_factor": "mobile|desktop",
  "cwv": {
    "LCP": { "value": ms, "rating": "good|needs-improvement|poor",
             "attribution": { "element": "...", "url": "...", "timeToFirstByte": ms, "resourceLoadDuration": ms, "elementRenderDelay": ms } },
    "CLS": { "value": n, "attribution": { "largestShiftTarget": "...", "largestShiftTime": ms } },
    "INP": { "value": ms, "attribution": { "interactionTarget": "...", "interactionType": "..." } },
    "FCP": { ... }, "TTFB": { ... }
  },
  "runtime": {
    "fp":       { "canvas": n, "webgl": n, "audio": n, "fonts": n, "rtc": n },
    "loaf":     [ { "duration": ms, "blockingDuration": ms, "scripts": [...] } ],
    "longtasks": [ { "duration": ms, "attribution": [...] } ],
    "featureDetection": { "trustedTypes": bool, "crossOriginIsolated": bool, "sharedArrayBuffer": bool },
    "metaTags":  { "viewport": "...", "description": "...", "robots": "...", "referrer": "..." },
    "documentLang": "...", "h1Count": n, "scriptsTotal": n, "scriptsWithNonce": n,
    "cookieJarCount": n, "consentBannerHeuristic": [ "cookie", "consent", ... ]
  },
  "coverage": { "js": {"total":n,"used":n}, "css": {"total":n,"used":n}, "jsUnusedPercent": n, "cssUnusedPercent": n },
  "network":  { "requestCount": n, "responseCount": n, "hostStats": {...} },
  "securityDetailsByHost": { "host": { "issuer": "...", "protocol": "TLS 1.3", "cipher": "...", "sctCount": n, "validTo": "..." } },
  "consoleMsgs": [...]
}
```

### G.3 MITM-detection from CDP securityDetails

If `securityDetailsByHost[primary_host].sctCount == 0` AND `issuer` does NOT match a major public CA pattern (`*Google Trust Services*|*DigiCert*|*Let's Encrypt*|*ISRG*|*Sectigo*|*GlobalSign*|*GoDaddy*|*Amazon*|*Microsoft*`), the probe MUST set `environment_notes.possible_mitm_detected = true` in addition to the existing openssl-based probe. CDP detection is authoritative because it reflects what the actual browser verifier saw.

### G.4 Runner location

The mandatory runner is `./runners/runtime_browser_probe.js`. Its dependencies live under `./runners/`. Installation: `cd runners && npm ci && npx playwright install chromium`.

---

## Section H — Mandatory MITM-independent peer-relative security grade

Every security audit (and every integrated run) MUST produce `peer_security_grades.json`:

```json
{
  "source": "Mozilla Observatory v2 API",
  "grades": {
    "target_host": { "grade": "A|A+|B|B+|C|C+|D|F", "score": 0-100, "tests_passed": n, "tests_failed": n },
    "peer_1": { ... }, "peer_2": { ... }, "peer_3": { ... }
  },
  "peer_ranking_low_to_high": [ ... ],
  "headline_finding": "..."
}
```

Peers are the same ones picked in the SEO phase D.1 competitor set. Mozilla Observatory's egress is MITM-free by construction, so this is a clean score even when the audit is run from behind a corporate proxy.

Absence of `peer_security_grades.json` when the target type supports peer comparison is a P0 defect under §9.

---

## Section I — Lighthouse all-category mandatory

Every performance audit MUST run Lighthouse with the DEFAULT preset (not `--preset=perf`) so that performance + accessibility + best-practices + SEO scores are all captured. The v2 run used `--preset=perf` for mobile runs and lost a11y/BP/SEO — that regression is explicitly forbidden in v3.

`lighthouse_all_categories.json` MUST be produced, with per-run failing audits enumerated (top 5 per category).

---

## Section J — Prompt-version bumps

- `global-review-criteria-v1.md` → **v1.3** (binds Sections G, H, I).
- `seo-audit-prompt-v3.md` → **v3.3** (consumes runtime probe's metaTags, referrer, documentLang; Lighthouse SEO score folded into signal table).
- `performance-audit-prompt-v7.md` → **v7.3** (runtime probe replaces the old "multi-axis" ambiguity with concrete measurements; no more `--preset=perf`; CWV attribution required).
- `security-audit-prompt-v6.md` → **v6.3** (CDP-based MITM detection; Mozilla Observatory peer grade mandatory; Trusted Types enforcement checked at runtime not just header).

---

## Section K — Delta evidence from v2 → v3 on google.com

The v3 improvements produced these concrete, previously-unobtainable findings:

1. **Mozilla Observatory**: Google C+ (60). Bing B (70). DDG B (75). Yandex B+ (80). Google is the LOWEST of 4 peers — first verifiable peer-relative security finding in the pipeline's history.
2. **Runtime DOM correction**: viewport meta IS present on mobile home (`width=device-width,initial-scale=1.0`) via JS injection. The v2 report's SEO-OBS-03 "no viewport" finding was a static-HTML false-positive. Corrected.
3. **Referrer meta tag present**: `<meta name="referrer" content="origin">` on home. This softens the prior "no Referrer-Policy" finding — Google uses meta-referrer instead of header, which is valid but browser-support-narrower.
4. **CDP confirms MITM**: issuer `ca.capital-com.goskope.com`, TLS 1.3 AES_256_GCM, **0 SCTs**. 0-SCT is an authoritative MITM signal because real Google certs carry ≥3 SCTs.
5. **CWV from real browser**: FCP 368ms/488ms mobile/desktop, TTFB 220ms. Actual "good" ratings, measured not simulated.
6. **Trusted Types available but policy not enforced**: `typeof trustedTypes !== 'undefined'` is true (browser support), but Google has not declared a policy. Static-header audit couldn't distinguish these states.
7. **Cross-origin isolation: false**: confirmed at runtime. No SharedArrayBuffer access.
8. **Consent-keyword presence on EU egress**: `['cookie','zaakceptuj','privacy']` — confirming a Polish consent banner exists in DOM even when not triggering interaction.
9. **Lighthouse SEO 0.83** (not 1.00): fails `meta-description`, `crawlable-anchors`, `viewport` (desktop). Concrete, scored findings replacing prose speculation.
10. **Lighthouse accessibility 0.96**: concrete score. Neither v1 nor v2 surfaced this.

---

## Section L — Expected score delta with v3 in force

On an elite-grade enterprise client (non-self-referential, owner-mode, clean egress), v3 should put the median expert at **8.5–9.2 / 10** and elite experts at **≥ 9.0**:

- Runtime probe closes the Meenan / Grigorik / Weiss / Osmani gaps (real CWV, LoAF, waterfall).
- Mozilla Observatory peer grade closes the Helme / Zalewski / Valsorda gaps on MITM-independent scoring.
- Full Lighthouse closes the Coyier / Meyer / Ray / Viscomi gaps on a11y + on-page SEO.
- CDP securityDetails closes the Marlinspike / Stenberg / Sleevi gaps on transport authenticity.
- Runtime DOM closes the Splitt / King / Krum gaps on rendered-DOM accuracy.

The remaining ~0.5 headroom is genuinely self-referential / owner-data blockers (GSC/GA) that no prompt improvement can synthesize.
