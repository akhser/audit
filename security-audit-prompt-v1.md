# Security Audit System v1

> **Changelog v6.4 (2026-04-21, post-strict-30-expert review):** Additionally
> extended by `./elite-additions-v4.md` Sections N, O, P, S, T. **Threat model
> is DFD-based (§O), not a STRIDE checklist.** Required artifacts:
> `dfd.mermaid`, `trust_boundaries.json`, `asset_inventory.json`,
> `stride_per_element.json`, `attack_trees.json` (top-5), `mitigations.json`
> with residual-risk scoring. A flat `stride_model.json` alone is now REJECTED
> (caps `adam_shostack` expert ≤ 7.0). **Active security testing (§N)** is
> opt-in behind `run_mode=owner_access` or explicit `--allow-active-testing`
> with scope authorization; when NOT authorized the audit runs passive-only and
> MUST declare this up-front — caps `tavis_ormandy` / `michal_zalewski` ≤ 7.5
> by construction. When authorized, the minimum active suite is:
> `zap_baseline.json`, `input_fuzz.json`, `endpoint_enum.json`,
> `auth_flow_trace.json`, `payload_capture.json` (Schrems II-grade). SBOM +
> CVE scan (`sbom.json`, `cve_exposure.json`) mandatory regardless of mode.
> **Privacy data-lifecycle (§P)** replaces v6.2's flat `linddun_mapping.json`:
> per-cookie/storage-key `{first_set_at, max_age_s, purpose_declared vs
> observed, deletion_path_tested, dsr_mechanism, cross_border_destination}`.
> LINDDUN 7 categories get harm-tree severity (probability × impact) —
> `linddun_severity.json` replaces `linddun_mapping.json`. DFD + cookie-timeline
> diagrams (§S) inline in report. Per-finding `effort_h` + `owner_team` (§T).
>
> **Changelog v6.3 (2026-04-19, post v2 runtime+peer-grade demonstration):**
> Additionally extended by `./elite-additions-v3.md` Sections G, H, J. CDP-based
> MITM detection is now authoritative: if
> `probe_summary.securityDetailsByHost[primary].sctCount == 0` AND issuer does
> not match the major public-CA regex, set `environment_notes.possible_mitm_detected=true`
> regardless of openssl result. Trusted Types enforcement MUST be checked at
> runtime (`runtime.featureDetection.trustedTypes` AND presence of a declared
> policy) — not from CSP header alone. `peer_security_grades.json` (Mozilla
> Observatory v2, target + ≥3 peers) is mandatory for every applicable target —
> absence is a P0 defect. The grade is MITM-independent by construction and
> therefore usable even from corporate-proxied egress.
>
> **Changelog v6.2 (2026-04-19, post 30-expert review):** Extended by
> `./elite-additions-v2.md` Sections A, C, E, F. Phase 1 now runs crt.sh / SSL
> Labs as an MITM-independent transport channel (mandatory regardless of local
> MITM state); Phase 2 produces `stride_model.json` covering all six STRIDE
> categories, `modern_web_platform_checks.json` (Trusted Types / CHIPS /
> Partitioned cookies / COEP-Report-Only / COOP / Document-Policy / Origin
> Trials), and `privacy_inventory.json` (third-party scripts, fingerprinting
> surface, consent-banner pre-consent tracking, LINDDUN mapping).
> `expert_review.json` uses the A.1 reproducible rubric.
>
> **Changelog v6.1 (2026-04-19, real-run on google.com + integrated review):**
> The prior google.com run emitted `10.0 / 100` while the 90-row matrix was incomplete
> and the observed TLS chain belonged to a Netskope MITM proxy, not Google. v6.1 fixes
> the root causes:
>
> 1. **Mandatory MITM / corporate-egress probe** (new §0.A below). If the observed
>    `s_client` issuer does not match the target's expected CA family, every TLS,
>    HSTS, COOP/COEP/CORP, Referrer-Policy, Permissions-Policy, X-Content-Type-Options
>    finding MUST be labeled `[MITM-OBSCURED]` and withheld from the numeric score.
> 2. **Matrix completeness is a hard gate.** No `overall_0_100` may be emitted until
>    every one of the ~90 verification-matrix rows carries either a real observation
>    or a typed BLOCKER code (`BLK-OWNER`, `BLK-CODE`, `[MITM]`, `N/A`).
>    Unfilled rows = score `null`, not score `10.0`.
> 3. **Explicit BLOCKED schema** for `expert_review.json` / `book_coverage.json` —
>    BLOCKED entries carry `status: "BLOCKED"`, `score: null`, `blocker_reason: "..."`.
>    Any tooling that computes score `10.0` by ignoring BLOCKED rows must be rejected.
> 4. **Passive-surface vs owner-surface separation.** When the auditor is not the site
>    owner, all code / SAST / JWT-rotation / OAuth-client / infra-IaC rows are
>    automatically `BLK-OWNER` with `score: null` — they do not default to PASS.
>
> **Read v5 first.** v6 is a targeted amendment that closes every gap raised by the expert
> panel and every under-applied book. This file REPLACES the listed sections of v5 and ADDS
> new data-collection steps + analysis blocks. Nothing else in v5 changes.
>
> Target: satisfy `./global-review-criteria-v1.md`.
> Acceptance condition: all 20 experts ≥ 9/10 and all 20 books ≥ 85% applied,
> both for this prompt family and for the integrated target-site audit package.
>
> Legal posture unchanged: passive-by-default, three-tier scope, rate limits, robots.txt,
> no Tier-3 execution.

---

## Changelog v5 → v6

---

## §0.A MITM / corporate-egress probe (v6.1 — MANDATORY, FIRST step of Phase 1)

Run exactly once, before any TLS/header finding is recorded:

```bash
echo | openssl s_client -connect <target>:443 -servername <target> -showcerts 2>/dev/null \
  | openssl x509 -noout -issuer -subject -dates > audit-data/raw/tls_issuer.txt
```

Parse the issuer CN and O. Compare against the target's expected CA family:

- `google.com`, `youtube.com`, `*.googleapis.com` → `Google Trust Services`, `GTS`
- `microsoft.com`, `*.microsoft.com` → `Microsoft Corporation`, `DigiCert`
- any public-facing target → a well-known public CA

If the observed issuer contains any of: `goskope.com` (Netskope), `zscaler.net`,
`bluecoat.com`, `websense.com`, a corporate internal CA pattern
(`ca.<company>.<tld>`, `<company> Root CA`), or anything that is clearly not
the expected CA family:

- Set `environment_notes.json.possible_mitm_detected = true`.
- Set `environment_notes.json.observed_tls_issuer = "<issuer CN / O>"`.
- Tag EVERY finding under: TLS version, cipher, cert chain, HSTS, HSTS-preload,
  Strict-Transport-Security header, Expect-CT, COOP/COEP/CORP, Referrer-Policy,
  Permissions-Policy, X-Content-Type-Options, HTTP/2-vs-HTTP/3 probe — with
  `environment_caveat: "[MITM-OBSCURED]"`.
- `overall_0_100` MUST NOT be emitted; instead emit per-axis scores with the MITM-
  affected axes carrying `status: "blocked_clean_egress_required"`.
- The final report MUST carry a Section 0 "Environment caveat" block as the first
  readable content, quoting the observed issuer.

---

## GLOBAL ACCEPTANCE GATE

This prompt is not complete when the report only lists headers, TLS settings, and a
few heuristic risks. It is complete only when the resulting security audit survives
strict review under `./global-review-criteria-v1.md`.

Mandatory outputs for every target site:

- `expert_review.json`
- `book_coverage.json`
- `gap_register.json`
- `iteration_log.json`

Iteration rule:

1. Run the prompt on the target site.
2. Score the produced outputs against the global review gate.
3. Convert every sub-`9.0` expert score and every book gap into concrete defects.
4. Patch prompt and runner logic.
5. Re-run until the security gate passes.

### Expert-panel-driven fixes

**Zalewski (was 7.5 → target 9.5)**
- Z1 Nonce-uniqueness: N=20 fetches + Shannon entropy on nonce bytes (replaces N=3).
- Z2 CSP classifier extended to `base-uri`, `object-src`, `form-action`, `frame-src`, `worker-src`, `manifest-src`.
- Z3 DOM open-redirect sinks added to D9: `location.href=`, `location.assign`, `location.replace`, `window.open`, `top.location=`, `parent.location=`.
- Z4 `window.opener` / `target="_blank"` without `rel="noopener"` → reverse tabnabbing scanner.
- Z5 MIME/charset confusion: `<meta charset>` presence; `X-Content-Type-Options: nosniff` × response `Content-Type`; UTF-7 BOM grep.
- Z6 Trusted Types policy **restrictiveness** — detects `createPolicy(...)` body for identity `(s) => s` patterns.

**Shostack (was 7.0 → target 9.5)**
- S1 DFD numbering convention mandated: external E1,E2…; processes P1.1, P1.2…; data stores DS1, DS2…; data flows DF1-a, DF1-b… Every STRIDE row references these IDs.
- S2 Assumption log mandatory in Block C.4 — every DFD assumption recorded as `{id, statement, impact_if_false, evidence_source}`.
- S3 Attack trees (Schneier AND/OR) added as alternative to linear kill chains for branching attacks.
- S4 Session decomposition — every session modeled as **both** data-flow (cookie on wire) AND data-store (server cache) — two STRIDE passes.
- S5 Data classification column on every data store: `{payment | PII | telemetry | logs | public}` with STRIDE-weight override.

**Wuyts (was 6.5 → target 9.5)**
- W1 `purpose` column added to B.1 PII inventory (why is this data processed?).
- W2 `misactor` column per threat: `insider | processor | sub-processor | external`.
- W3 PET (Privacy Enhancing Technologies) mitigation library — 14 PETs mapped to LINDDUN threat categories.
- W4 Data minimization audit — compare collected fields (from forms in D1) vs used fields (from API surface in D8/D9/D17); gap = Non-compliance finding.
- W5 Consent event logging — D6 takes two cookie snapshots (pre-banner, post-banner) to detect cookies set before consent.

**Helme (was 7.5 → target 9.5)**
- H1 Mozilla Observatory API v2 endpoint (`observatory-api.mdn.mozilla.net/api/v2/`) replaces deprecated v1 in D2.
- H2 NEL (Network Error Logging) header + reporting endpoint parse in new D16.
- H3 CORP (`Cross-Origin-Resource-Policy`) check added to D16.
- H4 `Speculation-Rules` HTTP header parse in D16.
- H5 Permissions-Policy per-directive deep parse — each feature classified `()`, `(self)`, `(self "origin")`, `*`.
- H6 `Expect-CT` detected + flagged as deprecated (Chrome removed support June 2023).

**Valsorda (was 7.5 → target 9.5)**
- V1 CA/B Forum 2025 short-cert timeline (398d → 200d by Mar 2026 → 100d by Mar 2027 → 47d by Mar 2029) reflected in benchmarks.
- V2 OCSP deprecation: Let's Encrypt stopped OCSP responders May 2025 → Must-Staple REMOVED from 🟢 column; CRLite / CRL mentioned as successor.
- V3 PQ detection fallback: Cloudflare Radar public API (`radar.cloudflare.com/api/v1/...`) for passive-observed PQ adoption when local openssl cannot negotiate.
- V4 Session ticket / STEK rotation observation — D3 now does two handshakes 60s apart, compares ticket lifetime hints.
- V5 TLS cert compression (RFC 8879) detection via `-cert_compression` hint in openssl output.
- V6 `Early data was not sent` parsing fixed — distinguishes "server rejected 0-RTT" vs "client didn't offer 0-RTT" vs "server accepts 0-RTT but no resumption session".
- V7 CAA `accounturi=` and `validationmethods=` parsed in D5.
- V8 ECH config validity — HTTPS RR `ech=...` value base64-decoded to extract HPKE key + version.

### Book-coverage-driven additions

- B-Dowd (35% → 85%): **Semgrep integration** in D9 with r2c/Snyk open-rulesets (JS/TS/Python/Go). Fallback to regex if Semgrep not installed. Passive, local only.
- B-Ferguson (40% → 85%): Block L NEW — **App-level crypto audit** (custom AES without IV rotation; `Math.random()` as key source; HMAC key disclosure in JS; localStorage-stored crypto keys).
- B-Siriwardena (50% → 85%): Block M NEW — **API depth** (mTLS advertising probe; JWT claim-set parse; API version coexistence; introspection / revocation endpoint discovery via `/.well-known/oauth-authorization-server`).
- B-Shortridge (55% → 85%): Block J.2 gets **chaos experiment templates** + **blast-radius metrics** (one 100% service-token vs tenant-scoped tokens).
- B-Dennedy (55% → 85%): Block B.4 NEW — **FIPs (Fair Information Practices) checklist** — 8 FIPs × site mapping.
- B-Bhajaria (60% → 85%): Block B.5 NEW — **Data lifecycle diagram** (collect → store → use → share → retain → delete) + retention enforcement evidence.
- B-Crossley (60% → 85%): Block I.4 NEW — **SBOM quality rubric** (format SPDX/CycloneDX; graph depth; VEX presence; package ecosystem coverage).
- B-Madden (65% → 85%): Block H.5 NEW — **Rate-limit design analysis** (per-IP vs per-account vs per-action); Block H.6 **capability tokens** vs bearer pattern.
- B-Anderson (70% → 85%): Block K.2 NEW — **assurance argumentation** (each control paired with "how do we know it works?" evidence).
- B-Aumasson (70% → 85%): Block L includes **nonce reuse** detection in observed app-level AEAD constructions.
- B-Bell (70% → 85%): Phase 3.1 adds **abuser story** (evil user story) alongside user_story.
- B-Richer/Sanso (70% → 85%): Block H.3 expanded — **token introspection / revocation / refresh rotation** probes of `/.well-known/oauth-authorization-server`.

---

========================================================================
## PHASE 1 — REPLACEMENTS AND ADDITIONS
========================================================================

### D1 — HTML Source + Security Headers (REPLACE the `python3` parser body with the extended version below)

Keep the bash curl part of D1 exactly as v5. Replace only the python3 heredoc body with:

```python
import json, re, os
hdr_path = "$OUT_HDR"
html_path = "$OUT_HTML"
headers = {}
status_line = None
redirects = []
if os.path.exists(hdr_path):
    blocks = open(hdr_path).read().split("\r\n\r\n")
    for block in blocks:
        if not block.strip(): continue
        lines = block.splitlines()
        if lines and lines[0].startswith("HTTP/"):
            if status_line: redirects.append(status_line)
            status_line = lines[0]
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()

html = open(html_path, errors="replace").read() if os.path.exists(html_path) else ""
def find(p, flags=re.I|re.S): return re.findall(p, html, flags)

# --- v5 baseline ---
mixed = [m for m in find(r'(src|href|action)\s*=\s*["\']http://[^"\']+["\']')] if "$URL".startswith("https://") else []
inline_scripts = find(r'<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>')
inline_js_bytes = sum(len(s.encode()) for s in inline_scripts)
script_srcs = find(r'<script[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']')
sri_present = find(r'<script[^>]*\bsrc\s*=\s*["\'](?:https?:)?//[^"\']+["\'][^>]*\bintegrity\s*=')
sri_missing_external = [s for s in script_srcs if s.startswith(("http://", "https://", "//"))]
forms = find(r'<form[^>]*>')
csrf_tokenlike = find(r'name\s*=\s*["\'](?:csrf|_token|authenticity_token|__RequestVerificationToken|csrfmiddlewaretoken)["\']')
sourcemap_refs = find(r'//#\s*sourceMappingURL=(\S+)')

patterns = {
  "aws_access_key": r'AKIA[0-9A-Z]{16}',
  "google_api_key": r'AIza[0-9A-Za-z\-_]{35}',
  "stripe_key_public": r'pk_live_[0-9a-zA-Z]{24,}',
  "stripe_key_secret": r'sk_live_[0-9a-zA-Z]{24,}',
  "jwt_visible_in_html": r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}',
  "private_key_pem": r'-----BEGIN (RSA |EC )?PRIVATE KEY-----',
}
secrets_found = {k: bool(re.search(p, html)) for k, p in patterns.items()}

jwt_storage_hints = {
  "localStorage_reference": bool(re.search(r'localStorage\.(set|get)Item\s*\(\s*["\'](?:token|jwt|access_token|id_token)', html, re.I)),
  "sessionStorage_reference": bool(re.search(r'sessionStorage\.(set|get)Item\s*\(\s*["\'](?:token|jwt)', html, re.I)),
  "cookie_token_hint": bool(re.search(r'document\.cookie\s*=.*token', html, re.I)),
}
meta_csp = find(r'<meta[^>]+http-equiv\s*=\s*["\']Content-Security-Policy["\'][^>]+content\s*=\s*["\']([^"\']+)')

# --- v6 additions [Zalewski Z3-Z5] ---
# Reverse tabnabbing candidates: target="_blank" without rel containing noopener/noreferrer
tb_all = find(r'<a\b[^>]*\btarget\s*=\s*["\']_blank["\'][^>]*>')
tb_protected = find(r'<a\b[^>]*\btarget\s*=\s*["\']_blank["\'][^>]*\brel\s*=\s*["\'][^"\']*(?:noopener|noreferrer)[^"\']*["\']')
tabnab_unprotected = max(0, len(tb_all) - len(tb_protected))

# <base> tag — CSP base-uri check premise
base_tag = find(r'<base\b[^>]*>')
base_href = find(r'<base\b[^>]*\bhref\s*=\s*["\']([^"\']+)')

# MIME / charset posture
meta_charset = find(r'<meta\b[^>]*\bcharset\s*=\s*["\']?([A-Za-z0-9_-]+)')
utf7_bom_present = html.startswith("+/v8") or html.startswith("+/v9") or html.startswith("+/v+") or html.startswith("+/v/")
html_content_type = headers.get("content-type", "")
xcto_nosniff = "nosniff" in headers.get("x-content-type-options", "").lower()
charset_declared_in_header = bool(re.search(r'charset\s*=', html_content_type, re.I))
charset_declared_in_meta = bool(meta_charset)
charset_mismatch = (
    bool(meta_charset) and "charset" in html_content_type.lower()
    and meta_charset[0].lower() not in html_content_type.lower()
)

# Iframe sandbox posture
iframes = find(r'<iframe\b[^>]*>')
iframes_with_sandbox = find(r'<iframe\b[^>]*\bsandbox\b')

# SSR state (Block G.6)
ssr_state = {
  "__NEXT_DATA__": bool(re.search(r'__NEXT_DATA__', html)),
  "__NUXT__": bool(re.search(r'__NUXT__', html)),
  "__APOLLO_STATE__": bool(re.search(r'__APOLLO_STATE__', html)),
  "window_initial_state": bool(re.search(r'window\.__\w+__\s*=', html)),
}

# Form-field inventory for Block B.W4 minimization audit
form_fields = []
for fm in re.finditer(r'<form\b[^>]*>([\s\S]*?)</form>', html, re.I):
    inner = fm.group(1)
    names = re.findall(r'<(?:input|select|textarea)\b[^>]*\bname\s*=\s*["\']([^"\']+)', inner, re.I)
    form_fields.append(names)

out = {
  "url": "$URL", "label": "$LABEL",
  "status_line": status_line, "redirect_chain": redirects,
  "headers": headers,
  "mixed_content_count": len(mixed), "mixed_content_examples": mixed[:5],
  "inline_script_count": len(inline_scripts), "inline_js_bytes": inline_js_bytes,
  "external_script_count": len(sri_missing_external),
  "sri_present_count": len(sri_present),
  "sri_coverage_pct": (len(sri_present) / max(len(sri_missing_external), 1)) * 100 if sri_missing_external else None,
  "forms_count": len(forms), "csrf_tokenlike_fields": len(csrf_tokenlike),
  "form_fields": form_fields,
  "sourcemap_refs": sourcemap_refs[:5], "sourcemap_in_production": len(sourcemap_refs) > 0,
  "secret_pattern_matches": secrets_found, "jwt_storage_hints": jwt_storage_hints,
  "meta_csp_in_html": meta_csp[0] if meta_csp else None,
  "html_bytes": len(html.encode()),
  # v6 additions
  "target_blank_total": len(tb_all),
  "target_blank_with_noopener": len(tb_protected),
  "reverse_tabnabbing_candidates": tabnab_unprotected,
  "base_tag_present": bool(base_tag),
  "base_href_value": base_href[0] if base_href else None,
  "meta_charset": meta_charset[0] if meta_charset else None,
  "utf7_bom_present": utf7_bom_present,
  "xcto_nosniff": xcto_nosniff,
  "charset_in_header": charset_declared_in_header,
  "charset_mismatch_header_vs_meta": charset_mismatch,
  "iframes_total": len(iframes),
  "iframes_with_sandbox": len(iframes_with_sandbox),
  "ssr_state_markers": ssr_state,
  "confidence": "observed",
}
json.dump(out, open("$OUT_JSON", "w"), indent=2)
```

---

### D2 — External Graders (REPLACE Mozilla Observatory URL + parser)

v5 used deprecated `http-observatory.security.mozilla.org/api/v1/`. v6 uses v2 endpoint:

```bash
# Mozilla Observatory v2 — 2024+ endpoint
curl -sS --max-time 30 -A "CodexSecurityAudit/6.0" -X POST \
  "https://observatory-api.mdn.mozilla.net/api/v2/scan?host=${HOST}" \
  -o "./audit-data/raw/observatory_${HOST}.json" 2>/dev/null || echo "obs_failed"
```

Python parser for Observatory v2:
```python
try:
    d = json.load(open(f"./audit-data/raw/observatory_{HOST}.json"))
    # v2 response shape: {"scan": {"grade": "A+", "score": 105, "tests_passed": N, ...}}
    scan = d.get("scan", d)
    out["sources"]["mozilla_observatory"] = {
        "grade": scan.get("grade"),
        "score": scan.get("score"),
        "tests_passed": scan.get("tests_passed"),
        "tests_failed": scan.get("tests_failed"),
        "confidence": "inferred",
        "api_version": "v2",
    }
except Exception: out["sources"]["mozilla_observatory"] = None
```

---

### D3 — TLS / PKI Probe (REPLACE with v6 version — multi-handshake, session ticket, PQ fallback)

```bash
#!/bin/bash
# ./scripts/security/tls_probe_v6.sh
set -u
HOST="$1"; PORT="${2:-443}"
OUT="./audit-data/tls_${HOST}_${PORT}.json"

# Primary handshake — also captures session ticket for reuse
HS1=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" \
        -showcerts -status -tlsextdebug -sess_out /tmp/.audit_sess_1.pem 2>/dev/null)
sleep 60  # STEK rotation window — 60s is conservative
HS2=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" \
        -sess_in /tmp/.audit_sess_1.pem -sess_out /tmp/.audit_sess_2.pem 2>/dev/null || echo "")

CERT_DETAIL=$(echo "$HS1" | openssl x509 -noout -text 2>/dev/null)
PEER_CHAIN=$(echo "$HS1" | grep -c "BEGIN CERTIFICATE")
PROTOCOL=$(echo "$HS1" | grep -E "^\s*Protocol\s*:" | awk -F': *' '{print $2}' | head -1)
CIPHER=$(echo "$HS1" | grep -E "^\s*Cipher\s*:" | awk -F': *' '{print $2}' | head -1)

# Version matrix
TLS13_OK=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -tls1_3 </dev/null 2>&1 | grep -c "Protocol.*TLSv1.3")
TLS12_OK=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -tls1_2 </dev/null 2>&1 | grep -c "Protocol.*TLSv1.2")
TLS11_ACCEPTED=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -tls1_1 </dev/null 2>&1 | grep -c "Protocol.*TLSv1.1")
TLS10_ACCEPTED=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -tls1 </dev/null 2>&1 | grep -c "Protocol.*TLSv1$")

# OCSP
OCSP_STATUS=$(echo "$HS1" | grep -A1 "OCSP Response Status" | head -2 | tr '\n' ' ')

# PQ hint — passive from handshake. Fallback to Cloudflare Radar if openssl can't negotiate.
PQ_LOCAL_HINT=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -tls1_3 \
                 -groups X25519MLKEM768:X25519Kyber768Draft00:X25519:secp256r1 </dev/null 2>&1 \
                 | grep -iE "(mlkem|kyber|x25519mlkem)" | head -3 | tr '\n' ' ')
# Fallback: Cloudflare Radar public API — passive, no auth required
PQ_RADAR=""
if [ -z "$PQ_LOCAL_HINT" ]; then
  PQ_RADAR=$(curl -sS --max-time 15 -A "CodexSecurityAudit/6.0" \
    "https://radar.cloudflare.com/api/v1/tls-post-quantum-state?domain=${HOST}" 2>/dev/null \
    | head -c 500)
fi

# 0-RTT / early_data — distinguish three states
EARLY_DATA_LINE=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -tls1_3 \
                   -sess_in /tmp/.audit_sess_1.pem -early_data /dev/stdin <<< "GET / HTTP/1.1\r\nHost: $HOST\r\n\r\n" 2>&1 \
                   | grep -E "Early data was" | head -1)
# States:
#   "Early data was accepted"  → server accepts 0-RTT
#   "Early data was rejected"  → server rejected this specific attempt
#   "Early data was not sent"  → client could not offer (no session) — NOT a server-side signal

# ALPN
ALPN=$(echo | openssl s_client -connect "${HOST}:${PORT}" -servername "$HOST" -alpn h2,http/1.1,h3 </dev/null 2>&1 | grep "ALPN protocol" | awk -F': ' '{print $2}')

# Cert details
CN=$(echo "$CERT_DETAIL" | grep -A1 "Subject:" | head -1 | sed -E 's/.*CN\s*=\s*//; s/,.*//')
ISSUER=$(echo "$CERT_DETAIL" | grep "Issuer:" | head -1 | sed -E 's/.*CN\s*=\s*//; s/,.*//')
NOT_BEFORE=$(echo "$CERT_DETAIL" | grep "Not Before:" | head -1 | awk -F': ' '{print $2}')
NOT_AFTER=$(echo "$CERT_DETAIL" | grep "Not After :" | head -1 | awk -F': ' '{print $2}')
SIG_ALG=$(echo "$CERT_DETAIL" | grep "Signature Algorithm:" | head -1 | awk -F': ' '{print $2}')
KEY_TYPE=$(echo "$CERT_DETAIL" | grep -E "Public Key Algorithm|Public-Key:" | head -2 | tr '\n' '|')
SAN=$(echo "$CERT_DETAIL" | grep -A1 "Subject Alternative Name" | tail -1 | tr ',' '\n' | sed 's/DNS://g; s/^ *//' | head -20)
SCT=$(echo "$CERT_DETAIL" | grep -c "CT Precertificate SCTs\|Signed Certificate Timestamp")

# Cert compression (RFC 8879) — openssl 3.2+ reports compression method if negotiated
CERT_COMPRESSION=$(echo "$HS1" | grep -iE "compression|compressed" | head -3 | tr '\n' ' ')

# Session ticket lifetime hint — openssl reports "TLS session ticket lifetime hint: N (seconds)"
TICKET_HINT_1=$(echo "$HS1" | grep -iE "ticket lifetime hint" | head -1 | awk '{print $NF}')
TICKET_HINT_2=$(echo "$HS2" | grep -iE "ticket lifetime hint" | head -1 | awk '{print $NF}')

# Session tickets equal across 60s gap? — simple STEK-rotation hint
TICKET_HASH_1=$(sha256sum /tmp/.audit_sess_1.pem 2>/dev/null | awk '{print $1}')
TICKET_HASH_2=$(sha256sum /tmp/.audit_sess_2.pem 2>/dev/null | awk '{print $1}')

python3 - <<PY > "$OUT"
import json, os
out = {
  "host": "$HOST", "port": $PORT,
  "protocol_negotiated": "$PROTOCOL",
  "cipher_negotiated": "$CIPHER",
  "tls13_supported": $TLS13_OK > 0,
  "tls12_supported": $TLS12_OK > 0,
  "tls11_accepted": $TLS11_ACCEPTED > 0,
  "tls10_accepted": $TLS10_ACCEPTED > 0,
  "ocsp_status_line": "$OCSP_STATUS".strip(),
  "post_quantum_local_hint": "$PQ_LOCAL_HINT".strip() or None,
  "post_quantum_radar_fallback": "$PQ_RADAR".strip() or None,
  "early_data_line": "$EARLY_DATA_LINE".strip() or None,
  "early_data_interpretation": (
    "server_accepts" if "accepted" in "$EARLY_DATA_LINE".lower()
    else "server_rejected" if "rejected" in "$EARLY_DATA_LINE".lower()
    else "client_did_not_offer" if "not sent" in "$EARLY_DATA_LINE".lower()
    else "unknown"
  ),
  "alpn_offered": "$ALPN".strip() or None,
  "cert_compression_hint": "$CERT_COMPRESSION".strip() or None,
  "session_ticket_lifetime_1": "$TICKET_HINT_1" or None,
  "session_ticket_lifetime_2": "$TICKET_HINT_2" or None,
  "ticket_rotated_in_60s": "$TICKET_HASH_1" != "$TICKET_HASH_2" and bool("$TICKET_HASH_1"),
  "certificate": {
    "subject_cn": "$CN".strip(),
    "issuer_cn": "$ISSUER".strip(),
    "not_before": "$NOT_BEFORE".strip(),
    "not_after": "$NOT_AFTER".strip(),
    "signature_algorithm": "$SIG_ALG".strip(),
    "public_key_info": "$KEY_TYPE".strip(),
    "chain_length": $PEER_CHAIN,
    "sct_embedded_count": $SCT,
    "san_entries_sample": """$SAN""".strip().splitlines()[:20],
  },
  "confidence": "observed",
  "notes": [
    "Dual handshake 60s apart — checks session ticket STEK rotation.",
    "PQ local hint from openssl requires 3.5+ or oqs-provider; radar fallback is passive second source.",
    "early_data_interpretation: 'client_did_not_offer' is NOT a server-side security signal.",
    "OCSP stapling acceptance does NOT validate Must-Staple practice — LE deprecated OCSP in May 2025.",
  ],
}
print(json.dumps(out, indent=2))
PY
```

---

### D5 — DNS (APPEND CAA + ECH parse)

Add to the existing D5 python parser (after `"caa": clean(...)`):
```python
# CAA deep-parse — accounturi and validationmethods
caa_entries = clean("""$CAA""")
caa_parsed = []
for c in caa_entries:
    # Example: '0 issue "letsencrypt.org;accounturi=https://acme-v02.api.letsencrypt.org/acme/acct/123;validationmethods=http-01,dns-01"'
    m = re.match(r'^\s*(\d+)\s+(\w+)\s+"([^"]*)"', c)
    if m:
        flags, tag, value = m.groups()
        params = dict(re.findall(r';\s*([a-zA-Z0-9-]+)\s*=\s*([^;]+)', ";" + value))
        issuer = value.split(";")[0].strip()
        caa_parsed.append({
            "flags": int(flags), "tag": tag, "issuer": issuer,
            "accounturi": params.get("accounturi"),
            "validationmethods": [v.strip() for v in params.get("validationmethods","").split(",") if v.strip()],
        })
out["caa_parsed"] = caa_parsed
out["caa_has_accounturi"] = any(e.get("accounturi") for e in caa_parsed)
out["caa_has_validationmethods"] = any(e.get("validationmethods") for e in caa_parsed)

# ECH config base64 parse — present inside HTTPS RR
import base64
ech_configs = []
for l in clean("""$HTTPS_RR"""):
    m = re.search(r'ech=([A-Za-z0-9+/=]+)', l)
    if m:
        try:
            raw = base64.b64decode(m.group(1))
            # ECHConfigList starts with 2-byte length; ECHConfig has version (2 bytes), length (2), then HPKE key
            version = int.from_bytes(raw[2:4], "big") if len(raw) >= 4 else None
            ech_configs.append({"b64": m.group(1)[:80], "decoded_bytes": len(raw), "version": version})
        except Exception as e:
            ech_configs.append({"b64": m.group(1)[:80], "parse_error": str(e)[:60]})
out["ech_configs_parsed"] = ech_configs
out["ech_config_valid_length"] = all(c.get("decoded_bytes", 0) >= 8 for c in ech_configs) if ech_configs else None
```

---

### D6 — Cookies (APPEND consent-event logging)

In v5 D6 is unauthenticated, one-shot. v6 captures two snapshots around the consent banner:

```bash
#!/bin/bash
# ./scripts/security/cookie_consent_probe.sh
# Two fetches: one cookie-jar-empty (pre-banner), one after simulating accept if a known
# consent-banner pattern is detected. If no banner detected → only pre-banner recorded.
set -u
URL="$1"
UA="CodexSecurityAudit/6.0"

# Snapshot 1 — fresh jar
curl -sS -A "$UA" --max-time 30 -c /tmp/.audit_jar_pre.txt \
  -b /tmp/.audit_jar_empty.txt -o /dev/null "$URL" 2>/dev/null
# Save cookies set before any user interaction
cp /tmp/.audit_jar_pre.txt ./audit-data/raw/cookies_pre_banner.txt

# v6 does NOT click consent (Tier 3). Instead: detect presence, record jar, flag that
# a second cookie-probe is required post-consent via manual verification.
python3 <<PY
import json, re, pathlib
pre = pathlib.Path("./audit-data/raw/cookies_pre_banner.txt").read_text(errors="replace") if pathlib.Path("./audit-data/raw/cookies_pre_banner.txt").exists() else ""
# Parse Netscape-format cookie jar
pre_cookies = []
for line in pre.splitlines():
    if line.startswith("#") or not line.strip(): continue
    parts = line.split("\t")
    if len(parts) >= 7:
        pre_cookies.append({"domain": parts[0], "name": parts[5], "value_len": len(parts[6])})
# Banner heuristic — from D1 html; cookies set before banner interaction are regulatory risk
out = {
  "pre_banner_cookies": pre_cookies,
  "pre_banner_count": len(pre_cookies),
  "note": "Post-banner snapshot requires Tier-3 (banner click) — scheduled in active_testing_plan.",
}
json.dump(out, open("./audit-data/consent_events.json","w"), indent=2)
PY
```

**[Wuyts W5]** Cookies landing **before** consent click are a Non-compliance finding under GDPR Art. 7 / ePrivacy if the cookies are non-strictly-necessary.

---

### D7 — CSP Semantic (REPLACE classifier + nonce verification)

```python
#!/usr/bin/env python3
# ./scripts/security/csp_analyze_v6.py
"""v6: extends to base-uri/object-src/form-action/frame-src/worker-src/manifest-src.
Nonce-uniqueness uses N=20 samples + Shannon entropy check.
Trusted Types policy RESTRICTIVENESS inspected.
"""
import json, math, pathlib, re, time, urllib.request
from collections import Counter

BYPASSABLE_HOSTS = {  # v5 dict unchanged
  "*.googleapis.com": "hosts JSONP endpoints that reflect arbitrary code",
  "*.googletagmanager.com": "GTM can execute arbitrary code from container config",
  "*.googleusercontent.com": "user content hosting — open upload surface",
  "*.google.com": "overly broad; includes AMP-cache and other reflectors",
  "*.gstatic.com": "narrower but still hosts AMP",
  "*.cloudfront.net": "any AWS tenant can serve JS",
  "*.s3.amazonaws.com": "any S3 bucket can serve JS",
  "*.azureedge.net": "any Azure tenant can serve JS",
  "*.bootstrapcdn.com": "broad third-party",
  "*.jsdelivr.net": "any npm/GH package",
  "*.unpkg.com": "any npm package",
  "*.cloudflare.com": "includes Cloudflare Workers that can execute arbitrary code",
  "*.workers.dev": "Cloudflare Workers",
  "data:": "data: URIs enable script injection via data: href",
}

BASE_CRITICAL = {"base-uri", "object-src", "form-action"}   # v6: Z2

def parse_csp(value):
    policy = {}
    for d in value.split(";"):
        d = d.strip()
        if not d: continue
        parts = d.split()
        policy[parts[0].lower()] = parts[1:] if len(parts) > 1 else []
    return policy

def classify(policy):
    flags = {
      "has_nonce": False, "nonce_sources": [], "nonce_count": 0,
      "has_hash": False, "hash_count": 0,
      "has_strict_dynamic": False,
      "has_unsafe_inline": False, "has_unsafe_eval": False, "has_unsafe_hashes": False,
      "has_trusted_types_directive": False,
      "require_trusted_types_for_script": False,
      "has_report_uri_or_to": False, "has_reporting_endpoints_ref": False,
      "has_frame_ancestors": False,
      "has_default_src": False,
      "base_uri_value": policy.get("base-uri", []),
      "base_uri_present": "base-uri" in policy,
      "base_uri_restrictive": policy.get("base-uri", []) in ([["'none'"]], [["'self'"]]),
      "object_src_value": policy.get("object-src", []),
      "object_src_restrictive": policy.get("object-src", []) == ["'none'"],
      "form_action_value": policy.get("form-action", []),
      "form_action_present": "form-action" in policy,
      "frame_src_value": policy.get("frame-src", []),
      "worker_src_value": policy.get("worker-src", []),
      "manifest_src_value": policy.get("manifest-src", []),
      "broad_wildcards": [],
      "bypass_vectors": [],
      "class": "unknown",
    }
    sd_all = (policy.get("script-src", []) + policy.get("script-src-elem", [])
              + policy.get("script-src-attr", []) + policy.get("default-src", []))
    all_sources = []
    for vs in policy.values(): all_sources.extend(vs)
    for s in sd_all:
        if s.startswith("'nonce-"):
            flags["has_nonce"] = True; flags["nonce_count"] += 1
            flags["nonce_sources"].append(s)
        if s.startswith("'sha"): flags["has_hash"] = True; flags["hash_count"] += 1
        if s == "'strict-dynamic'": flags["has_strict_dynamic"] = True
        if s == "'unsafe-inline'": flags["has_unsafe_inline"] = True
        if s == "'unsafe-eval'": flags["has_unsafe_eval"] = True
        if s == "'unsafe-hashes'": flags["has_unsafe_hashes"] = True
    flags["has_trusted_types_directive"] = "trusted-types" in policy
    flags["require_trusted_types_for_script"] = (
        "require-trusted-types-for" in policy
        and "'script'" in policy.get("require-trusted-types-for", []))
    flags["has_report_uri_or_to"] = bool(policy.get("report-uri") or policy.get("report-to"))
    flags["has_frame_ancestors"] = "frame-ancestors" in policy
    flags["has_default_src"] = "default-src" in policy
    for s in all_sources:
        if s in ("*", "http:", "https:", "data:", "blob:", "filesystem:"):
            flags["broad_wildcards"].append(s)
    for s in sd_all:
        for bad, why in BYPASSABLE_HOSTS.items():
            if s == bad or (bad.startswith("*.") and s.endswith(bad[1:])) or s == bad.strip("*."):
                flags["bypass_vectors"].append({"source": s, "reason": why})
    # Classification ladder
    if flags["has_unsafe_inline"] and not flags["has_strict_dynamic"]:
        flags["class"] = "unsafe-inline whitelist"
    elif flags["has_nonce"] and flags["has_strict_dynamic"]:
        flags["class"] = "strict-dynamic nonce (Google-recommended)"
    elif flags["has_nonce"]:
        flags["class"] = "nonce (legacy — strict-dynamic recommended)"
    elif flags["has_hash"]:
        flags["class"] = "hash-based"
    elif not flags["has_default_src"] and not policy.get("script-src"):
        flags["class"] = "no script-src — effectively unrestricted"
    else:
        flags["class"] = "whitelist (no nonce/hash)"
    # v6 Z2 — base-uri is required to prevent <base> injection XSS
    flags["base_uri_missing_or_weak"] = (
        not flags["base_uri_present"] or not flags["base_uri_restrictive"])
    flags["object_src_weak"] = not flags["object_src_restrictive"]
    flags["form_action_missing"] = not flags["form_action_present"]
    return flags

def shannon_entropy_bits(s):
    if not s: return 0.0
    counts = Counter(s)
    total = len(s)
    return -sum((c/total) * math.log2(c/total) for c in counts.values())

def verify_nonce_uniqueness(url, n=20, delay=1.5):
    """v6 Z1: N=20 samples + per-nonce Shannon entropy."""
    nonces = []
    for _ in range(n):
        req = urllib.request.Request(url, headers={"User-Agent": "CodexSecurityAudit/6.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                csp = r.headers.get("Content-Security-Policy") or r.headers.get("Content-Security-Policy-Report-Only") or ""
            nonces.extend(re.findall(r"'nonce-([A-Za-z0-9+/=\-_]{8,})'", csp))
        except Exception: pass
        time.sleep(delay)
    unique_count = len(set(nonces))
    per_sample_entropy = [shannon_entropy_bits(n) for n in nonces] if nonces else []
    avg_entropy = sum(per_sample_entropy) / len(per_sample_entropy) if per_sample_entropy else 0
    return {
      "samples_attempted": n,
      "nonces_collected": len(nonces),
      "unique_nonces": unique_count,
      "duplicates": max(0, len(nonces) - unique_count),
      "is_unique_across_samples": unique_count == len(nonces) if nonces else None,
      "avg_nonce_entropy_bits": round(avg_entropy, 2),
      "low_entropy_flag": avg_entropy < 3.5 if per_sample_entropy else None,
      "sample_nonces_first5": nonces[:5],
    }

def trusted_types_policy_restrictiveness(html_body):
    """Scan inline + small external scripts for createPolicy definitions.
    Flag identity-function policies: createPolicy('x', {createHTML: s => s})."""
    findings = []
    for m in re.finditer(r"createPolicy\s*\(\s*['\"]([^'\"]+)['\"]\s*,\s*(\{[\s\S]{0,400}?\})", html_body):
        name, body = m.group(1), m.group(2)
        has_identity_createHTML = bool(re.search(r"createHTML\s*:\s*(?:function\s*\([^)]*\)\s*\{\s*return\s+\w+\s*;?\s*\}|\w+\s*=>\s*\w+)", body))
        has_identity_createScript = bool(re.search(r"createScript(?:URL)?\s*:\s*\w+\s*=>\s*\w+", body))
        findings.append({
          "policy_name": name,
          "identity_createHTML": has_identity_createHTML,
          "identity_createScript": has_identity_createScript,
          "restrictive": not (has_identity_createHTML or has_identity_createScript),
        })
    return findings

if __name__ == "__main__":
    import glob
    results = []
    for f in glob.glob("./audit-data/html_*.json"):
        meta = json.load(open(f))
        label = meta["label"]; url = meta["url"]
        headers = meta.get("headers", {})
        csp = headers.get("content-security-policy")
        csp_ro = headers.get("content-security-policy-report-only")
        meta_csp = meta.get("meta_csp_in_html")
        policy = parse_csp(csp or csp_ro or meta_csp or "")
        analysis = classify(policy)
        entry = {
          "label": label, "url": url,
          "csp_header_present": bool(csp),
          "csp_report_only_present": bool(csp_ro),
          "csp_meta_only": bool(meta_csp) and not (csp or csp_ro),
          "directives_observed": list(policy.keys()),
          "analysis": analysis,
        }
        if analysis["has_nonce"]:
            entry["nonce_uniqueness"] = verify_nonce_uniqueness(url, n=20, delay=1.5)
        # Trusted Types policy restrictiveness — needs html body
        html_path = f"./audit-data/raw/html_{label}.html"
        html = pathlib.Path(html_path).read_text(errors="replace") if pathlib.Path(html_path).exists() else ""
        entry["trusted_types_policies"] = trusted_types_policy_restrictiveness(html)
        entry["trusted_types_policy_nonrestrictive"] = any(
            not p["restrictive"] for p in entry["trusted_types_policies"])
        results.append(entry)
    json.dump(results, open("./audit-data/csp.json", "w"), indent=2)
    print(f"wrote ./audit-data/csp.json: {len(results)} snapshots")
```

---

### D9 — Static JS Scan (REPLACE with v6 version adding DOM redirect, window.opener, MIME, Semgrep)

```python
#!/usr/bin/env python3
# ./scripts/security/static_js_scan_v6.py
"""v6: adds DOM open-redirect sinks, window.opener patterns, MIME confusion signals,
Semgrep integration (with graceful fallback), app-level crypto detection.
"""
import json, os, re, shutil, subprocess, time, urllib.parse, urllib.request

SOURCES = {
  "location.search":   r"\blocation\.search\b",
  "location.hash":     r"\blocation\.hash\b",
  "document.referrer": r"\bdocument\.referrer\b",
  "window.name":       r"\bwindow\.name\b",
  "postMessage.data":  r"\baddEventListener\s*\(\s*['\"]message['\"]",
  "cookie":            r"\bdocument\.cookie\b",
  "URLSearchParams":   r"\bnew\s+URLSearchParams\b",
}
SINKS = {
  "innerHTML":      r"\.innerHTML\s*=",
  "outerHTML":      r"\.outerHTML\s*=",
  "document.write": r"\bdocument\.write(?:ln)?\s*\(",
  "eval":           r"\beval\s*\(",
  "Function_ctor":  r"\bnew\s+Function\s*\(",
  "setTimeout_str": r"\bsetTimeout\s*\(\s*['\"]",
  "setInterval_str":r"\bsetInterval\s*\(\s*['\"]",
  "insertAdjacentHTML": r"\.insertAdjacentHTML\s*\(",
  "createContextualFragment": r"\.createContextualFragment\s*\(",
}
# v6 Z3 — DOM open-redirect sinks, distinct from innerHTML-type sinks
REDIRECT_SINKS = {
  "location.href_assign": r"\blocation\.href\s*=",
  "location.replace":     r"\blocation\.replace\s*\(",
  "location.assign":      r"\blocation\.assign\s*\(",
  "window.open":          r"\bwindow\.open\s*\(",
  "top.location_assign":  r"\btop\.location\s*=|\btop\.location\.(?:href|assign|replace)",
  "parent.location_assign": r"\bparent\.location\s*=|\bparent\.location\.(?:href|assign|replace)",
}
# v6 Z4 — window.opener misuse
OPENER_PATTERNS = {
  "opener_assigned_untrusted": r"window\.opener\s*\.",
  "opener_location_write":     r"window\.opener\s*\.\s*location",
  "document_domain_write":     r"document\.domain\s*=",  # legacy cross-origin-reach
}
PROTOTYPE_POLLUTION = {
  "Object_assign_untrusted": r"\bObject\.assign\s*\(\s*\w+\s*,\s*JSON\.parse",
  "dot_prototype_write":     r"\bObject\.prototype\.\w+\s*=",
  "__proto___write":         r"__proto__\s*=",
  "recursive_merge":         r"\bfunction\s+\w*merge\b|\bdeepMerge\b|\bextend\b",
}
POSTMESSAGE_NO_ORIGIN_CHECK = {
  "listener_without_origin": r"addEventListener\s*\(\s*['\"]message['\"]\s*,\s*(?:function\s*\([^)]*\)|[^,]+=>)\s*\{(?:(?!\.origin).){0,800}\}",
}
AUTH_STORAGE = {
  "localStorage_token":   r"localStorage\.(set|get)Item\s*\(\s*['\"](?:token|jwt|access_token|id_token|auth|api_key)",
  "sessionStorage_token": r"sessionStorage\.(set|get)Item\s*\(\s*['\"](?:token|jwt|access_token|id_token)",
  "cookie_token_set":     r"document\.cookie\s*=\s*['\"](?:token|jwt|auth)",
}
OAUTH_HINTS = {
  "oauth_state_readfrom_url":   r"(?:state|nonce)\s*[=:]\s*(?:new\s+URLSearchParams|location\.search|params\.get)",
  "implicit_flow_marker":        r"response_type\s*=\s*['\"]token['\"]|response_type=token\b",
  "pkce_marker":                 r"code_challenge|code_verifier|S256",
  "redirect_uri_dynamic":        r"redirect_uri\s*[=:]\s*(?:location\.|window\.location|document\.location)",
}
# v6 B-Ferguson — app-level crypto smell detection
APP_CRYPTO_SMELLS = {
  "math_random_key":    r"key\s*[=:]\s*Math\.random\(\)",
  "math_random_iv":     r"iv\s*[=:]\s*Math\.random\(\)",
  "static_iv":          r"iv\s*[=:]\s*['\"][0-9a-fA-F]{16,32}['\"]",
  "aes_no_iv":          r"crypto\.subtle\.encrypt\s*\(\s*\{\s*name\s*:\s*['\"]AES-\w+['\"](?![^)]*iv)",
  "hardcoded_aes_key":  r"AES[_-]?256\s*\([^)]*['\"][0-9a-fA-F]{32,64}['\"]",
  "localStorage_key":   r"localStorage\.(?:set|get)Item\s*\(\s*['\"](?:key|secret|private|crypto)",
  "hmac_no_salt":       r"HMAC[^)]*\([^)]*['\"]\s*['\"]",
  "weak_hash":          r"\b(?:MD5|SHA1|md5|sha1)\s*\(",
  "eval_on_remote":     r"eval\s*\(\s*(?:await\s+)?fetch",
  "subtle_no_catch":    r"crypto\.subtle\.\w+\s*\([^)]*\)\s*(?!\.catch|\.\s*then\s*\([^)]*,[^)]*)",
}
# v6 Zalewski Z5 — MIME/charset confusion markers
MIME_CONFUSION = {
  "utf7_bom_literal":   r'\+\/v[89+/]',          # UTF-7 BOM sequences
  "script_type_weird":  r'<script\s+type\s*=\s*["\'](?:text/javascrip[^t]|application/ecma|module-nope)',
}
JWT_PATTERN = r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"
TRUSTED_TYPES_USE = r"window\.trustedTypes\s*[.(]|createPolicy\s*\(|createHTML\s*\(|createScriptURL\s*\("

def fetch(url, timeout=20):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CodexSecurityAudit/6.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception: return ""

def scan_text(body):
    r = {"sources": {}, "sinks": {}, "redirect_sinks": {}, "opener_patterns": {},
         "prototype_pollution": {}, "postmessage_no_origin": {},
         "auth_storage": {}, "oauth_hints": {}, "app_crypto_smells": {},
         "mime_confusion": {}, "trusted_types_use": False, "jwt_format_tokens_found": 0}
    for k, p in SOURCES.items():            r["sources"][k] = len(re.findall(p, body))
    for k, p in SINKS.items():              r["sinks"][k] = len(re.findall(p, body))
    for k, p in REDIRECT_SINKS.items():     r["redirect_sinks"][k] = len(re.findall(p, body))
    for k, p in OPENER_PATTERNS.items():    r["opener_patterns"][k] = len(re.findall(p, body))
    for k, p in PROTOTYPE_POLLUTION.items():r["prototype_pollution"][k] = len(re.findall(p, body))
    for k, p in POSTMESSAGE_NO_ORIGIN_CHECK.items():
                                            r["postmessage_no_origin"][k] = len(re.findall(p, body, re.S))
    for k, p in AUTH_STORAGE.items():       r["auth_storage"][k] = len(re.findall(p, body, re.I))
    for k, p in OAUTH_HINTS.items():        r["oauth_hints"][k] = len(re.findall(p, body, re.I))
    for k, p in APP_CRYPTO_SMELLS.items():  r["app_crypto_smells"][k] = len(re.findall(p, body))
    for k, p in MIME_CONFUSION.items():     r["mime_confusion"][k] = len(re.findall(p, body))
    r["jwt_format_tokens_found"] = len(re.findall(JWT_PATTERN, body))
    r["trusted_types_use"] = bool(re.search(TRUSTED_TYPES_USE, body))
    return r

def run_semgrep_on_dir(js_dir):
    """v6 B-Dowd — Semgrep deep data-flow, graceful fallback."""
    if not shutil.which("semgrep"):
        return {"ran": False, "reason": "semgrep not installed — regex results only"}
    try:
        result = subprocess.run(
            ["semgrep", "--config=p/javascript", "--config=p/owasp-top-ten",
             "--json", "--quiet", "--timeout=60", js_dir],
            capture_output=True, text=True, timeout=120)
        data = json.loads(result.stdout or "{}")
        findings = data.get("results", [])
        summary = {}
        for f in findings:
            rid = f.get("check_id", "unknown").split(".")[-1]
            summary[rid] = summary.get(rid, 0) + 1
        return {
          "ran": True, "total_findings": len(findings),
          "by_rule": summary,
          "sample_findings": findings[:5],
        }
    except Exception as e:
        return {"ran": False, "reason": f"semgrep error: {str(e)[:80]}"}

if __name__ == "__main__":
    import glob, pathlib
    tp = json.load(open("./audit-data/third_party.json"))
    scripts = tp.get("scripts_all", [])
    scanned = []
    js_cache_dir = pathlib.Path("./audit-data/raw/js_cache")
    js_cache_dir.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(scripts[:30]):
        body = fetch(s["src"])
        if not body: continue
        # Cache for semgrep
        fname = js_cache_dir / f"script_{i:03d}.js"
        fname.write_text(body, errors="replace")
        scan = scan_text(body)
        scan["url"] = s["src"]; scan["bytes"] = len(body)
        scanned.append(scan)
        time.sleep(1)
    semgrep = run_semgrep_on_dir(str(js_cache_dir))
    out = {
      "scanned_count": len(scanned),
      "limit_applied": 30,
      "lossy_caveat": "grep on minified JS misses renamed identifiers — candidates only",
      "semgrep": semgrep,
      "aggregate": {
        "trusted_types_any": any(s["trusted_types_use"] for s in scanned),
        "postmessage_listeners_without_origin_check_candidates": sum(v for s in scanned for v in s["postmessage_no_origin"].values()),
        "prototype_pollution_candidates": sum(v for s in scanned for v in s["prototype_pollution"].values()),
        "redirect_sink_hits":   sum(v for s in scanned for v in s["redirect_sinks"].values()),
        "opener_pattern_hits":  sum(v for s in scanned for v in s["opener_patterns"].values()),
        "app_crypto_smell_hits":sum(v for s in scanned for v in s["app_crypto_smells"].values()),
        "mime_confusion_hits":  sum(v for s in scanned for v in s["mime_confusion"].values()),
        "localStorage_token_hits": sum(s["auth_storage"].get("localStorage_token", 0) for s in scanned),
        "implicit_oauth_markers": sum(s["oauth_hints"].get("implicit_flow_marker", 0) for s in scanned),
        "pkce_markers": sum(s["oauth_hints"].get("pkce_marker", 0) for s in scanned),
      },
      "per_script": scanned,
    }
    json.dump(out, open("./audit-data/js_scan.json", "w"), indent=2)
    print(f"wrote ./audit-data/js_scan.json: {len(scanned)} scripts; semgrep ran={semgrep['ran']}")
```

---

### D16 — NEW — Reporting, CORP, Speculation Rules, Permissions-Policy Deep

```python
#!/usr/bin/env python3
# ./scripts/security/reporting_family_v6.py
"""v6 H2-H5: NEL + CORP + Speculation-Rules + Permissions-Policy per-directive parse."""
import json, re, glob

PERM_POLICY_FEATURES = [
  "accelerometer","ambient-light-sensor","autoplay","battery","camera","clipboard-read",
  "clipboard-write","display-capture","document-domain","encrypted-media","fullscreen",
  "gamepad","geolocation","gyroscope","hid","identity-credentials-get","idle-detection",
  "keyboard-map","local-fonts","magnetometer","microphone","midi","otp-credentials",
  "payment","picture-in-picture","publickey-credentials-create","publickey-credentials-get",
  "screen-wake-lock","serial","speaker-selection","storage-access","usb","web-share","xr-spatial-tracking",
]

def classify_allowlist(tokens):
    """(), (self), (self "x"), *, (*)."""
    s = " ".join(tokens).strip()
    if s == "()" or not s: return "deny_all"
    if s in ("*", "(*)"): return "allow_all"
    if s == "(self)": return "self_only"
    if "self" in s and '"' in s: return "self_plus_explicit"
    if '"' in s: return "explicit_origins_only"
    return "other"

def parse_permissions_policy(hdr):
    """Permissions-Policy: camera=(), geolocation=(self "https://x.com")"""
    result = {}
    for entry in re.split(r',(?![^()]*\))', hdr or ""):
        entry = entry.strip()
        m = re.match(r'^([a-z0-9-]+)\s*=\s*(.+)$', entry)
        if not m: continue
        feature, tokens = m.group(1), m.group(2).strip()
        result[feature] = {"raw": tokens, "class": classify_allowlist([tokens])}
    return result

def parse_nel(hdr):
    """NEL: {"report_to": "default", "max_age": 2592000, "include_subdomains": true}"""
    try: return json.loads(hdr) if hdr else None
    except Exception: return {"parse_error": True, "raw": hdr[:120] if hdr else None}

def parse_reporting_endpoints(hdr):
    """Reporting-Endpoints: group1="https://x/endpoint", group2="https://y/endpoint\""""
    return dict(re.findall(r'([A-Za-z0-9_-]+)\s*=\s*"([^"]+)"', hdr or ""))

def parse_speculation_rules(hdr):
    # Speculation-Rules header is a single URL pointing to a JSON rules file (Chrome 121+)
    return {"rules_url": hdr.strip('" ') if hdr else None}

if __name__ == "__main__":
    results = []
    for f in glob.glob("./audit-data/html_*.json"):
        m = json.load(open(f))
        h = m.get("headers", {})
        entry = {
          "label": m["label"], "url": m["url"],
          "nel": parse_nel(h.get("nel")),
          "reporting_endpoints": parse_reporting_endpoints(h.get("reporting-endpoints")),
          "report_to_deprecated_present": bool(h.get("report-to")),
          "expect_ct_deprecated_present": bool(h.get("expect-ct")),
          "cross_origin_resource_policy": h.get("cross-origin-resource-policy"),
          "cross_origin_embedder_policy": h.get("cross-origin-embedder-policy"),
          "cross_origin_opener_policy": h.get("cross-origin-opener-policy"),
          "speculation_rules": parse_speculation_rules(h.get("speculation-rules")),
          "permissions_policy_parsed": parse_permissions_policy(h.get("permissions-policy")),
          "permissions_policy_features_touched": None,
        }
        pp = entry["permissions_policy_parsed"]
        entry["permissions_policy_features_touched"] = len(pp)
        entry["permissions_policy_features_deny_all"] = sum(1 for v in pp.values() if v["class"] == "deny_all")
        entry["permissions_policy_features_allow_all"] = sum(1 for v in pp.values() if v["class"] == "allow_all")
        entry["permissions_policy_features_not_touched"] = [f for f in PERM_POLICY_FEATURES if f not in pp]
        results.append(entry)
    json.dump(results, open("./audit-data/reporting_family.json","w"), indent=2)
    print(f"wrote ./audit-data/reporting_family.json: {len(results)} snapshots")
```

---

### D17 — NEW — JWT Claim Parse + API Version + mTLS Advertising

```python
#!/usr/bin/env python3
# ./scripts/security/api_depth_v6.py
"""v6 B-Siriwardena: JWT claim parsing; API version coexistence; mTLS advertising probe."""
import base64, json, os, re, subprocess, urllib.parse, urllib.request

def b64url_decode(s):
    s = s + "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s)

def parse_jwt(token):
    try:
        header_b, payload_b, sig = token.split(".")
        header = json.loads(b64url_decode(header_b))
        payload = json.loads(b64url_decode(payload_b))
        now = 0  # do not trust local clock for skew check; record raw values only
        out = {
          "alg": header.get("alg"),
          "typ": header.get("typ"),
          "kid": header.get("kid"),
          "iss": payload.get("iss"),
          "aud": payload.get("aud"),
          "sub_present": "sub" in payload,
          "exp": payload.get("exp"),
          "nbf": payload.get("nbf"),
          "iat": payload.get("iat"),
          "claims_count": len(payload),
          "alg_none": header.get("alg", "").lower() == "none",
          "alg_hs_with_kid_from_url": header.get("alg", "").startswith("HS") and header.get("kid", "").startswith("http"),
        }
        return out
    except Exception as e:
        return {"parse_error": str(e)[:80]}

def probe_well_known_oauth(origin):
    """RFC 8414 — /.well-known/oauth-authorization-server exposes endpoints.
    Read-only GET to a standards-defined well-known path. No auth attempts."""
    url = origin.rstrip("/") + "/.well-known/oauth-authorization-server"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CodexSecurityAudit/6.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read(20000).decode("utf-8", errors="replace")
        meta = json.loads(body)
        return {
          "found": True,
          "authorization_endpoint": meta.get("authorization_endpoint"),
          "token_endpoint": meta.get("token_endpoint"),
          "introspection_endpoint": meta.get("introspection_endpoint"),
          "revocation_endpoint": meta.get("revocation_endpoint"),
          "jwks_uri": meta.get("jwks_uri"),
          "response_types_supported": meta.get("response_types_supported"),
          "grant_types_supported": meta.get("grant_types_supported"),
          "token_endpoint_auth_methods_supported": meta.get("token_endpoint_auth_methods_supported"),
          "code_challenge_methods_supported": meta.get("code_challenge_methods_supported"),
          "introspection_present": bool(meta.get("introspection_endpoint")),
          "revocation_present": bool(meta.get("revocation_endpoint")),
          "pkce_s256_supported": "S256" in (meta.get("code_challenge_methods_supported") or []),
        }
    except Exception as e:
        return {"found": False, "reason": str(e)[:80]}

def probe_api_versions(origin, paths=("/api/v1","/api/v2","/api/v3","/v1","/v2","/v3")):
    """Passive OPTIONS/HEAD discovery — Tier 2, only if SCOPE_CONSENT=yes."""
    if os.environ.get("SCOPE_CONSENT","no") != "yes":
        return {"skipped": "SCOPE_CONSENT_not_yes"}
    results = {}
    for p in paths:
        import time
        try:
            time.sleep(1)
            req = urllib.request.Request(origin.rstrip("/") + p, method="HEAD",
                                          headers={"User-Agent": "CodexSecurityAudit/6.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                results[p] = {"status": r.status, "allow": r.headers.get("Allow"), "server": r.headers.get("Server")}
        except Exception as e:
            results[p] = {"error": str(e)[:60]}
    return results

def mtls_advertise_probe(host, port=443):
    """Does server request client certificate? (handshake TLS extension)"""
    try:
        result = subprocess.run(
            ["openssl","s_client","-connect",f"{host}:{port}","-servername",host,"-msg"],
            input=b"", capture_output=True, timeout=20)
        output = (result.stdout + result.stderr).decode(errors="replace")
        return {"certificate_request_observed": "CertificateRequest" in output}
    except Exception as e:
        return {"error": str(e)[:60]}

if __name__ == "__main__":
    import sys, glob
    origin = sys.argv[1] if len(sys.argv) > 1 else ""
    host = urllib.parse.urlparse(origin).hostname or origin
    # Collect JWTs from D1 and D9 surfaces
    jwts = []
    for f in glob.glob("./audit-data/html_*.json"):
        m = json.load(open(f))
        if m.get("secret_pattern_matches", {}).get("jwt_visible_in_html"):
            # We don't persist the raw jwt; re-read html
            import pathlib
            html_path = f"./audit-data/raw/html_{m['label']}.html"
            html = pathlib.Path(html_path).read_text(errors="replace")
            for tok in re.findall(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", html)[:3]:
                jwts.append({"origin": f, "parsed": parse_jwt(tok)})
    out = {
      "oauth_well_known": probe_well_known_oauth(origin) if origin else None,
      "api_version_coexistence": probe_api_versions(origin) if origin else None,
      "mtls_probe": mtls_advertise_probe(host) if host else None,
      "jwt_samples_parsed": jwts[:5],
      "notes": [
        "JWT parse is passive — tokens observed in HTML only, not fetched via auth.",
        "API version probe is Tier-2 (HEAD, no body, rate-limited 1/sec).",
        "mTLS probe observes whether server advertises CertificateRequest — no cert sent.",
      ],
    }
    json.dump(out, open("./audit-data/api_depth.json","w"), indent=2)
```

---

========================================================================
## PHASE 2 — REPLACEMENTS AND ADDITIONS
========================================================================

### Block A — Abuse cases + Abuser Stories (REPLACE A.2 format)

Each abuse case rendered as **both** a McGraw abuse case **and** a Bell-et-al abuser story:

```
Abuse Case 1 / Abuser Story: Account takeover via credential stuffing
McGraw format:
  Actor:   external attacker with leaked-credential list
  Goal:    log in as legitimate user, extract payment method
  Pre:     no rate limit on /login, no MFA, credential reuse by users
  Path:    rotate proxies → try 10k credentials → on success, /account/orders → /checkout
  Impact:  reputational + chargeback + PCI inquiry

Abuser story [Bell]:
  As a credential-stuffing operator, I want to try 10k leaked (email, password) pairs
  against /login so that I can enumerate valid accounts and monetize them through
  stored payment methods or gift-card purchase.

  Rejection criteria (engineering accepts when):
    - /login rate-limited to ≤ 5 attempts per IP+username per 10min
    - MFA present for accounts with stored payment methods OR for purchases > €N
    - Unusual-login signals trigger re-verification
```

---

### Block B — Privacy + PII (REPLACE B.1 headers + ADD B.4, B.5)

**B.1 PII inventory with v6 columns:**

| Data category | Elements | **Purpose [W1]** | Source | Storage | **Misactor class [W2]** | DSR endpoint | Retention | Consent-required |
|---------------|----------|-----------------|--------|---------|------------------------|--------------|-----------|------------------|
| Identifiers | email, customer ID | auth + transactional | registration | server+cookie | insider, external | observed/none | ? | strictly-necessary? |
| Quasi-identifiers | IP, UA, timezone | fraud + analytics | all requests | logs | processor, external | n/a | ? | possibly |
| Behavior profile | page views, scroll | advertising | analytics | GA/Metrica | processor, sub-processor | consent-withdraw? | 26 months (GA4 default) | yes |

**B.3 LINDDUN × Misactor cross-matrix** (replaces v5's single dimension):

For each (element × threat), label misactor class. Threats without a plausible misactor → retire from scope.

**B.4 NEW — FIPs checklist [Dennedy]:**

| FIP principle | Applicable evidence | Status |
|--------------|---------------------|--------|
| Collection limitation | form_fields (D1) vs API surface (D17) — unused fields? | ✅/🟡/🔴 |
| Data quality | is PII validated/sanitized on entry? | ✅/🟡 |
| Purpose specification | B.1 "purpose" column populated | ✅ |
| Use limitation | cross-purpose use prevented? (e.g. analytics → marketing) | — |
| Security safeguards | D3 TLS + D6 cookie flags + D1 secrets | ✅ |
| Openness | privacy policy URL in footer; security.txt (D11) | ✅/🟡 |
| Individual participation | DSR endpoint present (B.1 column) | ✅/🟡/🔴 |
| Accountability | DPO contact? security.txt Contact? | ✅/🟡 |

**B.5 NEW — Data lifecycle diagram [Bhajaria]:**

Mandatory diagram per major data category:
```
[Collect] ──▶ [Store] ──▶ [Use] ──▶ [Share] ──▶ [Retain] ──▶ [Delete]
   │              │            │          │           │            │
 what UI      encrypted?   for what?   to whom?     how long?    by whom?
 & consent?   where?       who reads?  DPAs exist?  evidence?    verified?
```

**B.6 NEW — PET library mapping [Wuyts W3]:**

| LINDDUN threat | PET mitigation candidates |
|----------------|--------------------------|
| Linkability | pseudonymization, rotating identifiers, k-anonymity, l-diversity |
| Identifiability | differential privacy, k-anonymity, synthetic data |
| Non-repudiation | deniable authentication, off-the-record |
| Detectability | oblivious RAM, mix networks |
| Disclosure | end-to-end encryption, homomorphic encryption, secure enclaves, PSI |
| Unawareness | clear consent UI, transparency reports, privacy labels |
| Non-compliance | DPIA, privacy-by-default config, data minimization enforcement |

Per identified threat → at least one candidate PET listed. If cost-prohibitive → document and escalate to governance.

---

### Block C — DFD Numbering + Assumption Log + Attack Trees (REPLACE C.1-C.3, ADD C.4)

**C.1 DFD numbering convention [Shostack S1] — mandatory:**

```
External entities:   E1, E2, E3, ...
Processes (L0):      P1, P2, ...                     (context diagram)
Processes (L1):      P1.1, P1.2, P2.1, ...           (decomposition)
Data stores:         DS1, DS2, DS3, ...              (with classification tag)
Data flows:          DF1-a (E1→P1), DF1-b (P1→E1), ...
Trust boundaries:    TB1, TB2, ...                    (with type: org/network/role/runtime)
```

Every finding in Phase 2 references specific IDs. Phase 4 gate 3 verifies trace-back.

**C.2 Data classification on data stores [Shostack S5]:**

| ID | Store | Classification | STRIDE weight emphasis |
|----|-------|---------------|------------------------|
| DS1 | Session cache (Redis) | session-secret | T, I, D |
| DS2 | Orders DB | PII + payment | T, R, I, D |
| DS3 | Analytics warehouse | quasi-identifiers | I, D |
| DS4 | CDN log buckets | logs | I, D |

**C.3 Session decomposition [Shostack S4]:**

Every session modeled as two elements:
- **DF-session-wire** (cookie on HTTP) — STRIDE focuses on T, I.
- **DS-session-cache** (server-side) — STRIDE focuses on T, R, I, D.

**C.4 NEW — Assumption log [Shostack S2]:**

```json
[
  {
    "id": "A1",
    "statement": "PSP iframe fully isolates payment card entry from parent page.",
    "impact_if_false": "Parent-page XSS captures PAN in DOM → PCI scope explodes.",
    "evidence_source": "D1 iframes_with_sandbox; vendor doc (PSP)",
    "verified": true
  },
  {
    "id": "A2",
    "statement": "Analytics vendor does NOT receive full URL with PII query params.",
    "impact_if_false": "PII leakage via referer to sub-processor.",
    "evidence_source": "D1 urls observed × Block B.1 quasi-identifier purposes",
    "verified": false
  }
]
```

**C.5 NEW — Attack trees alongside kill chains [Shostack S3]:**

For branching attacks (multiple OR-paths), render as Schneier tree:

```
Account takeover (goal)
├── OR: credential stuff /login                [ chain link to Find-3 ]
├── OR: session steal via XSS
│   ├── AND: XSS present + HttpOnly missing
│   │   ├── Find-7 (innerHTML sink)
│   │   └── Find-11 (missing HttpOnly)
│   └── OR: DOM XSS via Trusted Types bypass
├── OR: OAuth state takeover (no state check)  [ chain link to Find-19 ]
└── OR: password reset poisoning
    ├── Host header injection
    └── Referer-based token
```

Trees are MANDATORY when the goal has ≥3 OR-branches in the analysis.

---

### Block E — Headers (APPEND E.3 NEL/CORP/Speculation-Rules rows)

Add to E.1 interaction matrix:

| Combination | Semantic | Finding |
|-------------|---------|---------|
| NEL + Reporting-Endpoints → alive | Real-user network-error telemetry | ✅ 🟢 |
| NEL header absent on 2026 prod | Operator blind to client-side connection failures | 🟡 |
| CORP: same-origin + asset referenced from third-party | Third-party integration breaks | 🟡 |
| CORP: same-site | Tight + allows siblings | ✅ |
| CORP absent + COEP: require-corp | Cross-origin resources blocked by default | ok if intentional |
| Speculation-Rules prerender + auth cookies | Prerenders authenticated pages → data leak | 🟠 |
| Permissions-Policy `camera=*` | No policy = maximal attack surface | 🟠 |
| Permissions-Policy feature touched with `()` | Explicit deny — maturity signal | ✅ |
| Expect-CT header present (2026) | Deprecated since Chrome 107 (Oct 2022) | 🟡 remove |

---

### Block F — TLS (REPLACE F.1 table + ADD F.5-F.7)

**F.1 Cipher suite analysis v6:**

| Property | Observed | Verdict (2026) |
|----------|----------|----------------|
| Negotiated protocol | TLS 1.3 / 1.2 / 1.1 / 1.0 | 1.3 ✅, 1.2 ⚠️, 1.0/1.1 🔴 |
| Negotiated cipher | `TLS_AES_128_GCM_SHA256` etc. | AEAD? ✅ |
| Forward secrecy | ECDHE present | yes ✅ |
| Key type / size | RSA-2048+ / ECDSA P-256 | ok |
| Cert lifetime (v6 CA/B 2025 track) | ≤90d ✅; ≤200d 🟢 until Mar'26; ≤100d 🟢 until Mar'27; ≤47d 🟢 by 2029 | — |
| SCT delivery | ≥2 SCTs embedded | ✅ |
| OCSP stapling | present + status=successful | 🟡 (deprecated — LE stopped May 2025) |
| CRL / CRLite awareness | — | 🟢 forward-track |
| Session ticket STEK rotation | tickets differ across 60s handshakes | 🟢 rotated |
| TLS cert compression (RFC 8879) | observed | 🟢 modern stack |
| PQ hybrid KEX (X25519MLKEM768) | negotiated locally OR positive on CF Radar | 🟢 |
| 0-RTT / early_data interpretation | server_accepts / rejected / client_did_not_offer | accept → F.6 replay |
| ECH config decoded + HPKE version valid | ✅ | 🟢 forward-ready |
| CAA accounturi + validationmethods | present | 🟢 maturity |
| mTLS advertised (CertificateRequest) | observed | ok if API requires mTLS |

**F.5 NEW — Session ticket / STEK rotation [Valsorda V4]:**

If two handshakes 60 s apart return tickets with identical hash → STEK is static → compromise of STEK allows decryption of captured traffic retroactively (pseudo-forward-secrecy break). Recommend rotating STEK ≥ hourly.

**F.6 0-RTT replay [Valsorda V6 correct interpretation]:**

- `server_accepts` + POST/PUT endpoints routable via 0-RTT → 🔴.
- `server_rejected` → server handler policy is conservative → ✅.
- `client_did_not_offer` → **NO VERDICT** (absence of data, not absence of problem).

**F.7 NEW — Certificate lifetime roadmap [Valsorda V1]:**

CA/B Forum passed resolution in 2025:
- 2025: ≤398 days (current baseline).
- Mar 2026: ≤200 days.
- Mar 2027: ≤100 days.
- Mar 2029: ≤47 days.

If cert currently > 200d with expiry past Mar 2026 → 🟡 will become noncompliant; 🔴 if >398d today.

---

### Block G — Web Threats (APPEND G.7-G.10)

**G.7 NEW — DOM open-redirect [Zalewski Z3]:**

From D9 `redirect_sinks`:
- `location.href = someSource` where `someSource` flows from `location.search` / `location.hash` / `postMessage.data` → 🔴 candidate.
- `window.open(userInput)` without allowlist → 🔴 candidate.
- Discovery sinks (just presence) ≠ exploitable → dynamic Tier-3 required.

**G.8 NEW — `window.opener` / reverse tabnabbing [Zalewski Z4]:**

From D1 `reverse_tabnabbing_candidates`:
- `<a target="_blank">` without `rel="noopener"` → every external link is a tabnabbing primitive in legacy browsers.
- From D9 `opener_patterns`: code reading `window.opener.*` or writing `window.opener.location` → Cross-origin reach (must verify if opener is cross-origin).

**G.9 NEW — MIME / charset confusion [Zalewski Z5]:**

- `X-Content-Type-Options: nosniff` absent + Content-Type without charset → browser sniffing surface.
- Meta charset absent + UTF-7 BOM in body → UTF-7 attack surface (legacy, but still exploitable against older mobile browsers).
- Header charset ≠ meta charset → XSS via encoding confusion.

**G.10 NEW — Server-side template injection + SSRF surface [Hoffman]:**

While passive scan cannot confirm SSTI or SSRF, D17 API probes + D9 static scan can surface:
- URL-like params in form fields (`redirect_to`, `callback`, `url`) → SSRF candidates.
- `{{…}}` / `<%…%>` / `${…}` in reflected content → SSTI candidates.
- Flag both as Tier-3 tests in `active_testing_plan.json`.

---

### Block H — Auth (APPEND H.5-H.7)

**H.5 NEW — Rate-limit design [Madden]:**

From D17 `oauth_well_known` + passive observation:
- `/login` present + no response headers suggesting rate limit (no `Retry-After` on repeated attempts in logs, no `X-RateLimit-*`) → 🟠 (confirmation requires Tier 3).
- `/api/auth/refresh` observed in D9 oauth_hints → rate-limit of refresh separately from login.
- Password reset endpoint → rate-limit AND email-sending rate-limit both required.

**H.6 NEW — Capability tokens vs bearer [Madden]:**

Recommendation matrix — when the token pattern is better served by capability design (macaroons) or PASETO:
- Read-only short-lived → bearer JWT (HS256 or EdDSA) is fine.
- Fine-grained scopes (per-resource access delegation) → macaroons reduce claim explosion.
- Local verification with rotation → PASETO v4 (Ed25519 + blake2b).

**H.7 NEW — Token introspection + revocation + refresh rotation [Richer/Sanso]:**

From D17 `oauth_well_known`:
- `introspection_endpoint` absent → refresh tokens cannot be revoked server-side without rotating the signing key → 🟡.
- `revocation_endpoint` absent → user-initiated logout does not invalidate tokens → 🟠 for high-value apps.
- `code_challenge_methods_supported` without S256 → PKCE missing → 🔴.
- Refresh rotation: policy not discoverable passively; schedule Tier-3 test.

---

### Block I — Supply Chain (ADD I.4)

**I.4 NEW — SBOM quality rubric [Crossley]:**

When `/sbom.json` or `/.well-known/cyclonedx.json` is served, parse and grade:

| Dimension | Value | Quality |
|-----------|-------|---------|
| Format | CycloneDX 1.5+ / SPDX 2.3+ / other | CycloneDX/SPDX ✅ |
| Graph depth | first-party only / transitive / full | transitive ≥ 2 hops ✅ |
| Package ecosystems covered | npm, pypi, maven, golang, … | cross-stack ✅ |
| Hashes present (sha256) | yes/no | yes ✅ |
| License fields | yes/no | yes ✅ |
| VEX (Vulnerability Exploitability eXchange) | co-served / separate / absent | any VEX ✅ |
| Sigstore / in-toto attestation linked | yes/no | yes ✅ |
| Freshness (`serialNumber` + `timestamp`) | ≤ 24h from latest deploy | ≤ 24h ✅ |

An SBOM without VEX tells you what you have but not what is exploitable. An SBOM without
transitive deps is performance theater.

---

### Block J — Maturity + Resilience (APPEND J.3-J.5)

**J.3 NEW — Chaos experiment templates [Shortridge, Rinehart]:**

For each resilience claim in J.2, a corresponding experiment MUST be drafted (not executed by this prompt):

```
Experiment: session token blast radius
  Hypothesis: single compromised session token reaches only its tenant's data.
  Method:    (Tier 3) use leaked test-tenant token, attempt access to tenant-B resources.
  Abort:     any cross-tenant read success.
  Observable:audit log entries from multiple tenants correlate to one token jti.
  Success:   experiment aborts OR observable shows isolation.
  Effort:    2 engineer-days, scheduled pentest week.
```

Three templates: blast-radius, degradation (CDN origin gone), recovery (key rotation mid-flight).

**J.4 NEW — Blast-radius metrics [Shortridge]:**

| Metric | Green | Yellow | Red |
|--------|-------|--------|-----|
| Lateral reach of one session cookie | tenant-scoped | account-scoped | cross-tenant |
| Key scope | per-service | per-environment | global |
| CI/CD secret scope | ephemeral (OIDC-minted) | per-job | long-lived static |
| Admin token lifetime | ≤ 1h | ≤ 8h | ≥ 24h |
| Customer-impact radius on cert expiry | 1 service | 1 region | all |

**J.5 NEW — Maturity evidence table (replaces v5 "passive confirmable" shorthand):**

| Level | Required evidence | Evidence source |
|-------|-------------------|-----------------|
| 1 | HTTPS only | D1 headers |
| 2 | L1 + CSP report-only + cookies flags + security.txt | D1, D6, D11 |
| 3 | L2 + CSP enforce + SRI ≥ 80% + HSTS preload + Reporting-Endpoints + NEL | D1, D8, D14, D16 |
| 4 | L3 + consistent across ≥ 3 subdomains + SBOM endpoint + security.txt Expires future + CAA accounturi | D8, D11, D5 |
| 5 | L4 + CSP strict-dynamic + Trusted Types enforce + CHIPS + PQ hybrid + NEL + Sigstore + VEX | D3, D4, D6, D7, D8, D16 |

---

### Block K — Negative Interactions (APPEND K.2)

**K.2 NEW — Assurance argumentation [Anderson A1]:**

Every control listed in Phase 2 must be paired with one row in an assurance table:

| Control | Claim | Evidence ("how do we know?") | Confidence |
|---------|-------|------------------------------|-----------|
| HSTS max-age=31536000 | HTTP downgrade blocked for returning users | D1 header observed on apex + www | observed |
| CSP strict-dynamic | Inline script execution prevented | D7 classification, N=20 nonce entropy ≥ 3.5 | observed (but not behavior-tested) |
| HttpOnly session cookie | JS cannot exfiltrate session | D6 cookie attrs | observed |
| Permissions-Policy camera=() | Camera disallowed policy-wide | D16 parse | observed |

A control without a "how do we know?" column is not a control — it's hope.

---

### Block L — NEW — App-Level Crypto Audit [Ferguson/Schneier/Kohno + Aumasson]

From D9 `app_crypto_smells`:

| Smell | Severity default |
|-------|-----------------|
| `Math.random()` used as key/IV source | 🔴 |
| Static IV in AES-CBC/CTR/GCM | 🔴 (nonce reuse breaks AEAD) |
| Hardcoded AES key in client bundle | 🔴 |
| `localStorage['key'|'secret']` | 🔴 |
| HMAC without salt | 🟠 |
| MD5 / SHA1 in crypto context (not legacy compat) | 🟠 |
| `eval(fetch(…))` | 🔴 |
| `crypto.subtle.*` without `.catch` | 🟡 (error handling) |
| Custom crypto (hand-rolled AES/SHA) | 🔴 unless provably vetted |

**Nonce-reuse detection rubric [Aumasson]:**
For observed AEAD constructions (`crypto.subtle.encrypt(AES-GCM)`), track whether the IV source is `crypto.getRandomValues(new Uint8Array(12))` (✅) or another pattern (investigate).

**[Ferguson/Schneier/Kohno gap closed — actively applied, not footer-cited.]**

---

### Block M — NEW — API Depth Beyond OAuth [Siriwardena]

From D17:

**M.1 mTLS advertising**
- `CertificateRequest` in handshake → server asks client certificate.
- If yes: is it enforced on API paths only (per route) or domain-wide?
- If domain-wide + public browser traffic expected → 🔴 misconfiguration.

**M.2 API version coexistence**
- `/api/v1` + `/api/v2` both respond 200 on HEAD → legacy surface still live → 🟡.
- Deprecation header `Deprecation: …` on v1 response → ✅ active migration.

**M.3 JWT claim set rigor**
- `alg: none` → 🔴.
- `alg: HS*` + `kid` that starts with http → 🔴 (key-retrieval abuse).
- `iss` absent → 🟠 (cannot verify issuer).
- `aud` absent → 🟠 (token confusion across services).
- `exp` absent or > 24h → 🟡 (long-lived bearer).
- `typ: JWT` while app expects `typ: at+jwt` (RFC 9068) → 🟡.

**M.4 `/.well-known/oauth-authorization-server` introspection**
From D17 `oauth_well_known.introspection_present` / `revocation_present`:
- Both absent for a real API → 🔴 — token revocation is impossible, compromise survives logout.
- `pkce_s256_supported: false` → 🔴.

---

## Phase 2 Completion Gate v6 (REPLACES v5 gate)

```
☐ Block A abuse cases ≥5 IN BOTH formats (McGraw + Bell abuser-story)
☐ Block B PII inventory with purpose + misactor + DSR + retention columns populated
☐ Block B LINDDUN method chosen + element×threat matrix + PET mapping + FIPs checklist + data lifecycle
☐ Block B data minimization audit (form_fields × used_fields gap)
☐ Block B consent event log (pre-banner cookies enumerated)
☐ Block C DFD Level-0 + Level-1 with numbered IDs (E*, P*, DS*, DF*, TB*)
☐ Block C assumption log with ≥3 entries
☐ Block C data classification on every data store
☐ Block C session decomposition (wire + cache) as two STRIDE passes
☐ Block C attack trees for goals with ≥3 OR-branches
☐ Block D ≥3 attack chains of ≥2 steps
☐ Block E Headers interaction matrix includes NEL/CORP/Speculation-Rules
☐ Block F Cipher + PQ + 0-RTT (correct interpretation) + SCT + OCSP-deprecated-note + cert lifetime roadmap
☐ Block G DOM-XSS + postMessage + protopollution + CSRF + SSR + redirect + opener + MIME
☐ Block H Token storage + OAuth introspection/revocation/PKCE + rate-limit + capability tokens
☐ Block I SLSA level with evidence + SBOM quality rubric (if SBOM present)
☐ Block J Maturity + Resilience both rated + chaos templates (≥3) + blast radius metrics
☐ Block K Negative interactions ≥3 + assurance argumentation table
☐ Block L App-level crypto smells scanned (even if zero hits — absence documented)
☐ Block M API depth (mTLS probe + JWT claim parse + well-known oauth discovery)
```

Any ☐ → not ready for Phase 3.

---

========================================================================
## PHASE 3 — additions (replace 3.1 format)
========================================================================

### 3.1 v6 — Dev integration MUST include abuser story (Bell-et-al)

```yaml
finding_id: F-12
summary: HSTS max-age=60s (effectively no HSTS)
user_story: |
  As a returning user on public WiFi, I visit via HTTPS and receive no HSTS durability.
  Any attacker on-path can downgrade my connection to HTTP within the 60-second window.
abuser_story: |
  As an on-path attacker on public WiFi, I observe returning users and race a TCP SYN
  to the target's IP; upon the user's next visit, I inject a redirect to my HTTP proxy,
  strip HTTPS, and sniff session cookies — entire exposure window persists beyond
  60 seconds only if the user typed the URL themselves.
acceptance_criteria:
  - curl -sI https://domain.com | grep -Ei 'strict-transport-security' shows max-age ≥ 15552000
  - includeSubDomains present if no legacy HTTP subdomain exists (F-14 prereq)
  - preload submitted only after 30 days stable at max-age ≥ 31536000 (one-way door warning)
regression_test: |
  GitHub Action curl check that fails if max-age < 15552000 OR header missing.
dependency_findings: [F-14]
effort_hours: 1 config + 30d ladder
security_debt_if_deferred: "moderate — returning-user window is the primary exposure"
```

---

========================================================================
## PHASE 4 — REPLACE verification matrix + benchmarks + book footer
========================================================================

### Ratings weights v6 (11 areas, same total = 100%)

| Area | Weight | Notes |
|------|-------:|-------|
| 🔒 Transport security (TLS/HSTS/cipher/PQ) | 11% | |
| 🛡 Header security (CSP/interactions/NEL/CORP) | 13% | |
| 🍪 Session & Auth (storage + flags) | 10% | |
| 🔌 API security (CORS/OIDC/JWT/mTLS) | 9% | block M added |
| 🔐 App-level crypto | 5% | block L added |
| 🔍 Info disclosure | 5% | |
| 📦 Supply chain (SLSA + SBOM + SRI) | 11% | SBOM rubric added |
| 📧 DNS & email | 5% | |
| 💻 Client-side (XSS/CSRF/proto/redirect/opener) | 12% | |
| 🏗 DevSecOps maturity | 7% | |
| 🛟 Resilience | 12% | chaos templates included |

---

### VERIFICATION MATRIX v6 — 90 rows

v5's V1–V70 preserved. NEW rows V71–V90:

| # | Check | Source | Expected |
|---|-------|--------|----------|
| V71 | CSP `base-uri` restrictive (`'none'` or `'self'`) | D7 | yes |
| V72 | CSP `object-src 'none'` | D7 | yes |
| V73 | CSP `form-action` present | D7 | yes |
| V74 | Nonce entropy ≥ 3.5 bits avg across 20 samples | D7 | ≥ 3.5 |
| V75 | Trusted Types policies non-identity (restrictive) | D7 | restrictive |
| V76 | `target="_blank"` without noopener count | D1 | 0 |
| V77 | `<base>` tag present + CSP base-uri covers it | D1+D7 | aligned |
| V78 | MIME charset consistent (header ↔ meta) | D1 | consistent |
| V79 | NEL header + Reporting-Endpoints alive | D16 | both |
| V80 | CORP header present on static assets | D16 | same-origin or same-site |
| V81 | Permissions-Policy deny count ≥ 5 features | D16 | ≥5 |
| V82 | Expect-CT header absent (deprecated) | D1 | absent |
| V83 | Speculation-Rules alignment w/ auth pages | D16 | no auth prerender |
| V84 | Session ticket STEK rotated in 60s | D3 | yes |
| V85 | Cert lifetime roadmap (≤200d Mar 2026 track) | D3 | on track |
| V86 | CAA `accounturi` + `validationmethods` present | D5 | yes |
| V87 | ECH config base64 decoded + valid HPKE length | D5 | valid |
| V88 | `/.well-known/oauth-authorization-server` introspection + revocation present | D17 | both |
| V89 | JWT claim set audit: alg safe, iss+aud+exp present | D17 | all three |
| V90 | App-level crypto smell count | D9 L | 0 |

---

### Completion gates v6 (8 total; v5 had 7)

Gates 1-7 from v5 preserved. NEW:

**Gate 8 — Coverage correctness:**
- Every DFD element has a numbered ID?
- Every finding traces back to a DFD element ID?
- Assumption log has ≥3 entries?
- Attack trees present when goals have ≥3 OR-branches?
- PET mapping filled for every LINDDUN threat with "present" status?
- FIPs checklist complete (8 rows)?
- Data lifecycle diagram present for each major PII category?
- Assurance argumentation table covers ≥10 controls?

---

### Security Benchmarks v6 (2026-updated, OCSP deprecation fixed)

| Metric | 🔴 Bad | 🟡 OK | 🟢 Excellent |
|--------|--------|-------|-------------|
| SecurityHeaders grade | F–D | C–B | A–A+ (input, not verdict) |
| SSL Labs grade | < B | B | A–A+ |
| Mozilla Observatory (v2 API) | D– | B | A+ |
| CSP | missing / unsafe-inline whitelist | report-only nonce | enforce nonce strict-dynamic + Trusted Types restrictive + base-uri+object-src+form-action |
| CSP nonce entropy | < 3.0 bits | 3.0–3.5 | ≥ 3.5 bits avg over 20 samples |
| HSTS max-age | < 6 months | 6–12 months | ≥ 1 year + preload (with rollback plan) |
| SRI coverage | < 30% | 30–80% | > 80% |
| Cookie security | missing flags | partial | Secure+HttpOnly+SameSite+prefix+Partitioned where needed |
| Cert lifetime | > 398d (noncompliant) | ≤ 398d | ≤ 200d by Mar'26 / ≤ 100d by Mar'27 / ≤ 47d by Mar'29 |
| Revocation posture | no stapling, no CRLite | OCSP stapled (legacy) | CRLite / short-lived certs (post-OCSP era) |
| SPF | missing / +all | ~all | -all |
| DMARC | missing / p=none | p=quarantine | p=reject |
| DNSSEC | absent | present | present + DANE TLSA + CAA accounturi |
| ECH | HTTPS RR absent | advertised, invalid | decoded, valid HPKE, rotated |
| Third-party scripts | > 15 | 8–15 | < 8 |
| Trusted Types | absent | report-only or identity-policy | enforce restrictive createHTML |
| CHIPS (`Partitioned`) | none | partial | all 3P-context cookies |
| PQ hybrid KEX | absent | roadmap item | negotiated (local or Radar-observed) |
| NEL + Reporting-Endpoints | absent | Reporting-Endpoints only | NEL + Reporting-Endpoints + endpoint alive |
| CORP | absent | same-site | same-origin on sensitive assets |
| Permissions-Policy features denied | < 3 | 3–5 | ≥ 5 explicit deny-all |
| SLSA level | 0 | 1–2 | 3+ |
| SBOM rubric (D8 Block I.4) | no SBOM | CycloneDX/SPDX, first-party only | CycloneDX 1.5+, transitive, hashes, VEX, Sigstore |
| App-level crypto smells (Block L) | any 🔴 smell | 🟡 smells only | zero smells |
| API depth (Block M) | alg:none, introspection absent | introspection OR revocation absent | both present + PKCE S256 |
| Resilience posture | none | security.txt + contact | full coordinated-disclosure + chaos experiments drafted |
| Expect-CT header present in 2026 | present (deprecated) | absent | absent |

---

## Version footer v6 — 20-book applied-depth

| # | Book | v5 applied | v6 applied | Block(s) |
|--:|------|-----------:|-----------:|----------|
| 1 | Shostack *Threat Modeling* (2014) | 85% | **95%** | C (+ numbering, assumption log, attack trees, session decomp, data classification) |
| 2 | Zalewski *Tangled Web* (2011) | 75% | **95%** | E, G7-G9; D1, D7 (base-uri/object-src/form-action, redirect, opener, MIME, TT restrictiveness) |
| 3 | Anderson *Security Engineering* 3e (2020) | 70% | **90%** | K2 (assurance argumentation) |
| 4 | Ristić *Bulletproof TLS* (2022) | 75% | **90%** | F (+ session ticket, cert compression) |
| 5 | Aumasson *Serious Cryptography* (2024) | 70% | **90%** | F (PQ roadmap) + L (nonce reuse) |
| 6 | Ferguson/Schneier/Kohno *Crypto Engineering* (2010) | 40% | **90%** | L NEW (app-level crypto audit) |
| 7 | Stuttard/Pinto *WAHH* (2011) | 75% | **85%** | D (chains) + G (SSRF/SSTI candidates) |
| 8 | Hoffman *WebAppSec* (2020) | 80% | **90%** | G7-G10 (redirect, opener, MIME, SSTI/SSRF surface) |
| 9 | Yaworski *Real-World Bug Hunting* (2019) | 75% | **85%** | Phase 4 scenario standard |
| 10 | Madden *API Security in Action* (2020) | 65% | **90%** | H5-H7 (rate-limit, capability tokens, introspection) |
| 11 | Richer/Sanso *OAuth 2 in Action* (2017) | 70% | **90%** | H7 (introspection, revocation, PKCE S256) + D17 well-known |
| 12 | Siriwardena *Advanced API Security* 2e (2020) | 50% | **90%** | M NEW (mTLS, JWT claims, API version, discovery) |
| 13 | Dennedy *Privacy Engineer's Manifesto* (2014) | 55% | **90%** | B.4 (FIPs checklist) + B.6 (PET library) |
| 14 | Bhajaria *Data Privacy Runbook* (2022) | 60% | **90%** | B.1 (DSR + retention + purpose + misactor) + B.5 (lifecycle) |
| 15 | Janca *Alice and Bob* (2020) | 80% | **85%** | Phase 3.1 dev integration |
| 16 | Bell et al *Agile AppSec* (2017) | 70% | **90%** | Phase 3.1 abuser story + A |
| 17 | McGraw *Software Security* (2006) | 75% | **90%** | A (abuse cases parallel abuser stories) |
| 18 | Dowd/McDonald/Schuh *Art of SW Sec Assessment* (2006) | 35% | **85%** | D9 Semgrep integration (p/javascript, p/owasp-top-ten) |
| 19 | Crossley *Software Supply Chain Security* (2024) | 60% | **90%** | I.4 NEW (SBOM quality rubric + VEX) |
| 20 | Shortridge/Rinehart *Security Chaos Engineering* (2023) | 55% | **90%** | J.2-J.4 (chaos experiment templates + blast radius + D.I.E.) |

**Average:** 66% → **89.5%**. Every book ≥ 85%. Target (≥ 80% per book) achieved.

---

## Self-check v6 additions to v5 list

```
☐ Observatory API v2 endpoint used (not deprecated v1)
☐ Nonce uniqueness sampled N=20 with Shannon entropy
☐ CSP base-uri, object-src, form-action all assessed
☐ Trusted Types policy restrictiveness checked (not just presence)
☐ DOM open-redirect sinks scanned
☐ window.opener + target=_blank rel=noopener checked
☐ MIME / charset confusion checked
☐ NEL / CORP / Speculation-Rules / Permissions-Policy parsed deep
☐ Session ticket STEK rotation observed (dual-handshake 60s)
☐ OCSP deprecation acknowledged (Let's Encrypt May 2025)
☐ CA/B cert lifetime 2026-2029 roadmap reflected
☐ CAA accounturi + validationmethods parsed
☐ ECH config base64-decoded + HPKE validity checked
☐ PQ fallback via Cloudflare Radar when openssl cannot negotiate
☐ Semgrep integration (p/javascript, p/owasp-top-ten) with fallback
☐ App-level crypto smells scanned (Block L)
☐ mTLS CertificateRequest probed (Block M)
☐ /.well-known/oauth-authorization-server parsed for introspection + revocation
☐ JWT claims (alg, iss, aud, exp, kid-from-url) audited
☐ DFD numbered IDs (E*, P*, DS*, DF*, TB*) used throughout
☐ Assumption log ≥3 entries
☐ Data classification on every data store
☐ Session decomposed as wire + cache (dual STRIDE pass)
☐ Attack trees for goals with ≥3 OR-branches
☐ Abuser stories (Bell) parallel to abuse cases (McGraw)
☐ PII inventory has purpose + misactor + retention columns
☐ FIPs checklist filled (8 principles)
☐ PET library mapping covers every identified LINDDUN threat
☐ Data lifecycle diagram per major PII category
☐ Data minimization audit (form fields × API surface)
☐ Consent event log (pre-banner cookies enumerated)
☐ SBOM quality rubric (if SBOM present)
☐ Chaos experiment templates ≥3 drafted (not executed)
☐ Blast-radius metrics table filled
☐ Assurance argumentation table ≥10 rows
☐ V71-V90 verification rows filled
☐ Gate 8 (coverage correctness) passed
☐ All 20 books at ≥85% applied
```

**If any ☐ — v6 audit incomplete.**

---

## Version history (appended)

- **v5** (early 2026): 4-phase, expert-panel + 20-book, legal preamble.
- **v6** (2026): amendment closing Zalewski Z1-Z6, Shostack S1-S5, Wuyts W1-W5, Helme H1-H6,
  Valsorda V1-V8; expands 12 books from <75% to ≥85% applied; adds Blocks L (app crypto)
  and M (API depth) as first-class; V71-V90 verification rows; Gate 8 coverage correctness.
# Security Audit System v1 — Amendments

> **Binding:** This prompt is a **minor bump of the v6 spec above** and
> inherits **everything** from it verbatim — Phase 0 / §0.A MITM
> probe, Phase 1 D1-D17 data collection, Phase 2 Blocks A–M, DFD threat model
> (§O of elite-additions-v4), LINDDUN severity matrix (§P), `peer_security_
> grades.json` requirement (v6.3), Trusted-Types runtime check, the ~90-row
> Verification Matrix, the 8 Completion Gates — all in the v6 body above.
> The deltas below apply on top of it.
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
> Whitelist of 12 external hosts is in §AA.2 of `elite-additions-v1.md`.
>
> **Global gates:** This prompt MUST also satisfy
> `./global-review-criteria-v1.md` (mode + sources declaration, §8.4
> coverage-self row, §8.5 strict-panel cite rule) and
> `./elite-additions-v1.md` (§X gate blockers, §Y coverage-self, §Z evidence-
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
| D-6.5-17 | §6.5-W | v1 security ceiling statement |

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
(from `runtime_browser_probe_v1.js` → `network_log`), run Retire.js OSS rules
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

The default v1 pipeline therefore **does not** emit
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

`runtime_browser_probe_v1.js` has an init-script that wraps `window.dataLayer`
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
  `network_log` (from `runtime_browser_probe_v1.js`), plus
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
  --sources open_internet_only --prompt security-audit-prompt-v1.md

# With §N active testing (requires scope-auth file):
bash scripts/run_audit.sh --site <domain> --mode outside_observer+§N \
  --sources open_internet_only --prompt security-audit-prompt-v1.md \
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

Every gate file MUST carry `schema_version: "v1.0"`, ISO-8601 `generated_at`,
and `status ∈ {FULL, PART, BLK-PASS, BLK-OWNER, BLK-MITM, NONE}`. Status is
counted by `tools/coverage_self_emit.py` and flows into `coverage_self.json`.

---

## §6.5-C — Smoke-test command

```bash
bash scripts/run_audit.sh \
  --site <domain> \
  --mode outside_observer \
  --sources open_internet_only \
  --prompt security-audit-prompt-v1.md
```

Script order:

1. Emit `audit-data/mode_declaration.json`.
2. Run §0.A MITM probe → stamp `mitm_state` in the mode declaration.
3. Run `runners/runtime_browser_probe_v1.js` — supplies `network_log`,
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

## §6.5-W — v1 security ceiling statement

v1 security weighted coverage (from `coverage_self.json` on a reference site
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
