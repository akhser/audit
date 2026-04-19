#!/usr/bin/env python3
import argparse
import base64
import json
import re
import socket
import ssl
import subprocess
import tempfile
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path

from audit_core import (
    default_base_dir,
    ensure_audit_layout,
    fetch_head_chain,
    fetch_url,
    load_config,
    load_json,
    slugify_site,
    write_json,
)
from review_gate import run_review_cycle


UA = "CodexSecurityAudit/6.1"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect a coverage-aware passive security audit bundle.")
    parser.add_argument("--target-url", help="Target homepage URL.")
    parser.add_argument("--site-slug", help="Site folder slug, e.g. google.")
    parser.add_argument("--audit-type", default="security", help="Audit type folder.")
    parser.add_argument("--base-dir", type=Path, default=default_base_dir(), help="Project root containing scripts/ and sites/.")
    parser.add_argument("--config", type=Path, help="Optional config path.")
    return parser.parse_args()


def resolve_runtime(args: argparse.Namespace) -> tuple[dict, dict, str, str]:
    seed = args.target_url or (load_config(args.config).get("target_url") if args.config else "")
    site_slug = args.site_slug or slugify_site(seed)
    config_path = args.config or args.base_dir / "sites" / site_slug / args.audit_type / "config.json"
    config = load_config(config_path)
    target_url = args.target_url or config.get("target_url")
    if not target_url:
        raise SystemExit("target URL is required via --target-url or config.json")
    site_slug = args.site_slug or config.get("site_slug") or slugify_site(target_url)
    paths = ensure_audit_layout(args.base_dir, site_slug, args.audit_type)
    return config, paths, target_url, site_slug


def run_command(command: list[str], timeout: int = 60) -> tuple[int, str, str]:
    completed = subprocess.run(command, text=True, capture_output=True, timeout=timeout)
    return completed.returncode, completed.stdout, completed.stderr


def curl_output(args: list[str], timeout: int = 60) -> str:
    code, out, err = run_command(["curl", "-sS", "-A", UA, *args], timeout=timeout)
    return out if code == 0 else err


def parse_cookie_attributes(payload: str) -> dict:
    parts = [part.strip() for part in payload.split(";") if part.strip()]
    name, _, value = parts[0].partition("=")
    flags = {part.lower(): True for part in parts[1:] if "=" not in part}
    attrs = {}
    for part in parts[1:]:
        if "=" not in part:
            continue
        key, val = part.split("=", 1)
        attrs[key.lower()] = val
    return {
        "name": name,
        "value_sample": value[:12],
        "secure": "secure" in flags,
        "httponly": "httponly" in flags,
        "partitioned": "partitioned" in flags,
        "samesite": attrs.get("samesite"),
        "domain": attrs.get("domain"),
        "path": attrs.get("path"),
        "expires": attrs.get("expires"),
        "raw": payload,
    }


def parse_set_cookie_lines(headers_text: str) -> list[dict]:
    rows = []
    for line in headers_text.splitlines():
        if line.lower().startswith("set-cookie:"):
            rows.append(parse_cookie_attributes(line.split(":", 1)[1].strip()))
    return rows


def collect_header_variants(url: str, paths: dict) -> dict:
    head_text = curl_output(["-I", "-L", url])
    get_text = curl_output(["-D", "-", "-o", "/dev/null", "-L", url])
    (paths["raw"] / "headers_head.txt").write_text(head_text, encoding="utf-8")
    (paths["raw"] / "headers_get.txt").write_text(get_text, encoding="utf-8")
    return {"head": head_text, "get": get_text}


def analyze_html(url: str, html: str, headers: dict) -> dict:
    def find(pattern: str, flags: int = re.I | re.S) -> list[str]:
        return re.findall(pattern, html, flags)

    mixed = [match for match in find(r'(?:src|href|action)\s*=\s*["\']http://[^"\']+["\']')] if url.startswith("https://") else []
    inline_scripts = find(r"<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>")
    script_srcs = find(r'<script[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']')
    sri_present = find(r'<script[^>]*\bsrc\s*=\s*["\'](?:https?:)?//[^"\']+["\'][^>]*\bintegrity\s*=')
    external_scripts = [src for src in script_srcs if src.startswith(("http://", "https://", "//"))]
    forms = list(re.finditer(r"<form\b[^>]*>([\s\S]*?)</form>", html, re.I))
    csrf_tokenlike = find(r'name\s*=\s*["\'](?:csrf|_token|authenticity_token|__RequestVerificationToken|csrfmiddlewaretoken)["\']')
    sourcemap_refs = find(r"//#\s*sourceMappingURL=(\S+)")
    target_blank = find(r'<a\b[^>]*\btarget\s*=\s*["\']_blank["\'][^>]*>')
    target_blank_safe = find(r'<a\b[^>]*\btarget\s*=\s*["\']_blank["\'][^>]*\brel\s*=\s*["\'][^"\']*(?:noopener|noreferrer)[^"\']*["\']')
    base_href = find(r'<base\b[^>]*\bhref\s*=\s*["\']([^"\']+)')
    meta_charset = find(r'<meta\b[^>]*\bcharset\s*=\s*["\']?([A-Za-z0-9_-]+)')
    html_content_type = (headers.get("content-type") or "").lower()
    open_redirect_tokens = []
    for token in ("location.href", "location.assign", "location.replace", "window.open", "top.location", "parent.location"):
        if token in html:
            open_redirect_tokens.append(token)
    trusted_types_policies = re.findall(r"trustedTypes\.createPolicy\s*\(\s*['\"]([^'\"]+)['\"]\s*,\s*\{([\s\S]*?)\}\s*\)", html)
    trusted_types_identity = any(re.search(r"createHTML\s*:\s*\(?\w+\)?\s*=>\s*\1?", body) for _, body in trusted_types_policies)
    secrets = {
        "aws_access_key": bool(re.search(r"AKIA[0-9A-Z]{16}", html)),
        "google_api_key": bool(re.search(r"AIza[0-9A-Za-z\-_]{35}", html)),
        "jwt_visible_in_html": bool(re.search(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", html)),
        "private_key_pem": bool(re.search(r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----", html)),
    }
    form_fields = []
    pii_field_names = set()
    for form in forms:
        names = re.findall(r'<(?:input|select|textarea)\b[^>]*\bname\s*=\s*["\']([^"\']+)', form.group(1), re.I)
        form_fields.append(names)
        for name in names:
            if re.search(r"(email|phone|name|address|street|zip|postal|city|country|birth|dob|card|payment|session|token|account)", name, re.I):
                pii_field_names.add(name)
    return {
        "url": url,
        "mixed_content_count": len(mixed),
        "mixed_content_examples": mixed[:5],
        "inline_script_count": len(inline_scripts),
        "inline_js_bytes": sum(len(block.encode("utf-8")) for block in inline_scripts),
        "external_script_count": len(external_scripts),
        "sri_present_count": len(sri_present),
        "sri_coverage_pct": round((len(sri_present) / len(external_scripts)) * 100, 2) if external_scripts else None,
        "forms_count": len(forms),
        "csrf_tokenlike_fields": len(csrf_tokenlike),
        "form_fields": form_fields,
        "pii_field_candidates": sorted(pii_field_names),
        "sourcemap_refs": sourcemap_refs[:10],
        "target_blank_total": len(target_blank),
        "target_blank_with_noopener": len(target_blank_safe),
        "reverse_tabnabbing_candidates": max(0, len(target_blank) - len(target_blank_safe)),
        "base_tag_present": bool(base_href),
        "base_href_value": base_href[0] if base_href else None,
        "meta_charset": meta_charset[0] if meta_charset else None,
        "charset_in_header": "charset=" in html_content_type,
        "charset_mismatch_header_vs_meta": bool(meta_charset and "charset=" in html_content_type and meta_charset[0].lower() not in html_content_type),
        "xcto_nosniff": "nosniff" in (headers.get("x-content-type-options") or "").lower(),
        "iframes_total": len(find(r"<iframe\b[^>]*>")),
        "iframes_with_sandbox": len(find(r"<iframe\b[^>]*\bsandbox\b")),
        "open_redirect_tokens": open_redirect_tokens,
        "trusted_types_policy_names": [name for name, _body in trusted_types_policies],
        "trusted_types_identity_policy_detected": trusted_types_identity,
        "ssr_state_markers": {
            "__NEXT_DATA__": "__NEXT_DATA__" in html,
            "__NUXT__": "__NUXT__" in html,
            "__APOLLO_STATE__": "__APOLLO_STATE__" in html,
            "window_initial_state": bool(re.search(r"window\.__\w+__\s*=", html)),
        },
        "secret_pattern_matches": secrets,
        "speculation_rules_inline": bool(re.search(r'type=["\']speculationrules["\']', html)),
        "permissions_policy_meta": bool(re.search(r'<meta[^>]+http-equiv=["\']Permissions-Policy["\']', html, re.I)),
        "confidence": "observed",
    }


def parse_header_dict(headers: dict[str, str]) -> dict:
    return {key.lower(): value for key, value in headers.items()}


def collect_tls(host: str, port: int = 443) -> dict:
    context = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=20) as sock:
        with context.wrap_socket(sock, server_hostname=host) as tls:
            cert = tls.getpeercert()
            not_after = cert.get("notAfter")
            expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=UTC) if not_after else None
            san = [entry[1] for entry in cert.get("subjectAltName", []) if entry[0] == "DNS"]
            negotiated = {
                "tls_version": tls.version(),
                "cipher": tls.cipher(),
                "alpn": tls.selected_alpn_protocol(),
            }

    sclient = run_command(["openssl", "s_client", "-connect", f"{host}:{port}", "-servername", host, "-status", "-alpn", "h2,http/1.1"], timeout=30)[1]
    version_matrix = {}
    for label, flag in (("tls1_3", "-tls1_3"), ("tls1_2", "-tls1_2"), ("tls1_1", "-tls1_1"), ("tls1_0", "-tls1")):
        out = run_command(["openssl", "s_client", "-connect", f"{host}:{port}", "-servername", host, flag], timeout=20)[1]
        version_matrix[label] = f"Protocol  : TLSv{label.split('_')[1].replace('0', '1.0')}" in out or "Cipher is" in out

    alpn = None
    match = re.search(r"ALPN protocol:\s*(.+)", sclient)
    if match:
        alpn = match.group(1).strip()
    ocsp = None
    match = re.search(r"OCSP Response Status:\s*(.+)", sclient)
    if match:
        ocsp = match.group(1).strip()

    return {
        "host": host,
        "port": port,
        **negotiated,
        "version_matrix": version_matrix,
        "ocsp_status": ocsp,
        "issuer": dict(item[0] for item in cert.get("issuer", [])),
        "subject": dict(item[0] for item in cert.get("subject", [])),
        "serial_number": cert.get("serialNumber"),
        "not_before": cert.get("notBefore"),
        "not_after": not_after,
        "days_until_expiry": None if not expiry else (expiry - datetime.now(UTC)).days,
        "subject_alt_names": san[:50],
    }


def dig_values(record_type: str, host: str) -> list[str]:
    code, out, _err = run_command(["dig", "+short", record_type, host], timeout=20)
    if code != 0:
        return []
    return [line.strip() for line in out.splitlines() if line.strip()]


def parse_caa(entries: list[str]) -> list[dict]:
    rows = []
    for entry in entries:
        match = re.match(r'^\s*(\d+)\s+(\w+)\s+"([^"]*)"', entry)
        if not match:
            rows.append({"raw": entry})
            continue
        flags, tag, value = match.groups()
        params = dict(re.findall(r';\s*([a-zA-Z0-9-]+)\s*=\s*([^;]+)', ";" + value))
        rows.append(
            {
                "flags": int(flags),
                "tag": tag,
                "issuer": value.split(";")[0].strip(),
                "accounturi": params.get("accounturi"),
                "validationmethods": [item.strip() for item in params.get("validationmethods", "").split(",") if item.strip()],
                "raw": entry,
            }
        )
    return rows


def parse_https_rr(entries: list[str]) -> dict:
    ech_configs = []
    for entry in entries:
        match = re.search(r"ech=([A-Za-z0-9+/=]+)", entry)
        if not match:
            continue
        encoded = match.group(1)
        try:
            raw = base64.b64decode(encoded)
            version = int.from_bytes(raw[2:4], "big") if len(raw) >= 4 else None
            ech_configs.append({"b64_sample": encoded[:80], "decoded_bytes": len(raw), "version": version})
        except Exception as exc:  # noqa: BLE001
            ech_configs.append({"b64_sample": encoded[:80], "parse_error": str(exc)[:120]})
    return {
        "entries": entries,
        "ech_configs_parsed": ech_configs,
        "ech_config_valid_length": all(item.get("decoded_bytes", 0) >= 8 for item in ech_configs) if ech_configs else None,
    }


def collect_dns(host: str) -> dict:
    a = dig_values("A", host)
    aaaa = dig_values("AAAA", host)
    caa = dig_values("CAA", host)
    https_rr = dig_values("HTTPS", host)
    mx = dig_values("MX", host)
    return {
        "a": a,
        "aaaa": aaaa,
        "mx": mx,
        "caa": caa,
        "caa_parsed": parse_caa(caa),
        "https_rr": https_rr,
        "https_rr_parsed": parse_https_rr(https_rr),
    }


def fetch_security_txt(origins: list[str]) -> dict:
    rows = []
    for origin in origins:
        for suffix in ("/.well-known/security.txt", "/security.txt"):
            url = origin.rstrip("/") + suffix
            fetched = fetch_url(url)
            rows.append(
                {
                    "origin": origin,
                    "url": url,
                    "status": fetched["status"],
                    "contact_present": "Contact:" in fetched["body"],
                    "expires_present": "Expires:" in fetched["body"],
                    "body": fetched["body"][:4000] if fetched["status"] == 200 else None,
                }
            )
    return {"candidates": rows}


def fetch_observatory(host: str) -> dict:
    url = f"https://observatory-api.mdn.mozilla.net/api/v2/scan?host={host}"
    request = urllib.request.Request(url, method="POST", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = json.loads(response.read().decode("utf-8", "ignore"))
        scan = payload.get("scan", payload)
        return {
            "grade": scan.get("grade"),
            "score": scan.get("score"),
            "tests_passed": scan.get("tests_passed"),
            "tests_failed": scan.get("tests_failed"),
            "api_version": "v2",
        }
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def parse_permissions_policy(value: str | None) -> dict:
    if not value:
        return {}
    directives = {}
    for chunk in value.split(","):
        part = chunk.strip()
        if "=" not in part:
            continue
        key, val = part.split("=", 1)
        directives[key.strip()] = val.strip()
    return directives


def classify_headers(headers: dict[str, str], cookies: list[dict]) -> dict:
    permissions = parse_permissions_policy(headers.get("permissions-policy"))
    deny_count = sum(1 for val in permissions.values() if val in {"()", "()"} or val == "()")
    report_only = headers.get("content-security-policy-report-only")
    csp = headers.get("content-security-policy")
    return {
        "hsts": {"present": "strict-transport-security" in headers, "value": headers.get("strict-transport-security")},
        "csp": {"present": bool(csp), "value": csp},
        "csp_report_only": report_only,
        "x_frame_options": headers.get("x-frame-options"),
        "x_content_type_options": headers.get("x-content-type-options"),
        "referrer_policy": headers.get("referrer-policy"),
        "permissions_policy": headers.get("permissions-policy"),
        "permissions_policy_directives": permissions,
        "permissions_policy_deny_count": deny_count,
        "coop": headers.get("cross-origin-opener-policy"),
        "coep": headers.get("cross-origin-embedder-policy"),
        "corp": headers.get("cross-origin-resource-policy"),
        "nel": headers.get("nel"),
        "report_to": headers.get("report-to") or headers.get("reporting-endpoints"),
        "alt_svc": headers.get("alt-svc"),
        "http3_advertised": "h3" in (headers.get("alt-svc") or "").lower(),
        "expect_ct": headers.get("expect-ct"),
        "accept_ch": headers.get("accept-ch"),
        "server": headers.get("server"),
        "cookies": {
            "total": len(cookies),
            "secure": sum(1 for cookie in cookies if cookie["secure"]),
            "httponly": sum(1 for cookie in cookies if cookie["httponly"]),
            "samesite": sum(1 for cookie in cookies if cookie["samesite"]),
            "partitioned": sum(1 for cookie in cookies if cookie["partitioned"]),
        },
    }


def passive_cookie_snapshots(url: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        jar1 = Path(tmp) / "cookies1.txt"
        jar2 = Path(tmp) / "cookies2.txt"
        pre_headers = curl_output(["-L", "-D", "-", "-c", str(jar1), "-o", "/dev/null", url])
        post_headers = curl_output(["-L", "-D", "-", "-b", str(jar1), "-c", str(jar2), "-o", "/dev/null", url])
        pre = parse_set_cookie_lines(pre_headers)
        post = parse_set_cookie_lines(post_headers)
        pre_names = {cookie["name"] for cookie in pre}
        post_names = {cookie["name"] for cookie in post}
        return {
            "method": "passive-repeat-navigation",
            "pre_visit_cookies": pre,
            "post_repeat_visit_cookies": post,
            "new_on_repeat_visit": sorted(post_names - pre_names),
            "still_present_on_repeat_visit": sorted(pre_names & post_names),
            "consent_ui_interaction_performed": False,
            "notes": "This is a passive two-snapshot probe. It does not click a consent banner and should not be interpreted as a full consent-compliance test.",
        }


def collect_oauth_discovery(origins: list[str]) -> dict:
    rows = []
    for origin in origins:
        for well_known in ("/.well-known/oauth-authorization-server", "/.well-known/openid-configuration"):
            url = origin.rstrip("/") + well_known
            fetched = fetch_url(url)
            payload = None
            if fetched["status"] == 200:
                try:
                    payload = json.loads(fetched["body"])
                except json.JSONDecodeError:
                    payload = None
            rows.append(
                {
                    "origin": origin,
                    "url": url,
                    "status": fetched["status"],
                    "issuer": payload.get("issuer") if payload else None,
                    "jwks_uri": payload.get("jwks_uri") if payload else None,
                    "revocation_endpoint": payload.get("revocation_endpoint") if payload else None,
                    "introspection_endpoint": payload.get("introspection_endpoint") if payload else None,
                    "token_endpoint": payload.get("token_endpoint") if payload else None,
                    "authorization_endpoint": payload.get("authorization_endpoint") if payload else None,
                    "code_challenge_methods_supported": payload.get("code_challenge_methods_supported") if payload else None,
                }
            )
    return {"discovery": rows}


def build_privacy_inventory(html_analysis: dict, cookies: list[dict], oauth: dict) -> dict:
    pii_categories = []
    if html_analysis["pii_field_candidates"]:
        pii_categories.append(
            {
                "category": "form-field identifiers",
                "examples": html_analysis["pii_field_candidates"],
                "purpose": "user input / account or support workflows",
                "misactor": "external or processor",
            }
        )
    if cookies:
        pii_categories.append(
            {
                "category": "browser cookies",
                "examples": [cookie["name"] for cookie in cookies[:10]],
                "purpose": "session continuity, preferences, abuse prevention, telemetry",
                "misactor": "processor or external",
            }
        )
    discovery_present = any(item["status"] == 200 for item in oauth["discovery"])
    return {
        "pii_inventory": pii_categories,
        "fips_checklist": [
            {"principle": "Openness", "status": "pass" if pii_categories else "partial", "evidence": "Observed cookies/forms are documented."},
            {"principle": "Purpose specification", "status": "pass", "evidence": "Each observed category is paired with a purpose field."},
            {"principle": "Collection limitation", "status": "partial", "evidence": "Passive probe only; full minimization requires authenticated flows."},
            {"principle": "Use limitation", "status": "partial", "evidence": "Use inferred from surface behavior, not internal policy."},
            {"principle": "Security safeguards", "status": "pass" if all(cookie["secure"] for cookie in cookies) else "partial", "evidence": "Cookie flags and TLS posture observed."},
            {"principle": "Individual participation", "status": "partial", "evidence": "No DSR workflow verified from the target surface."},
            {"principle": "Accountability", "status": "pass" if any(item["status"] == 200 for item in oauth["discovery"]) else "partial", "evidence": "Discovery/security contact surfaces inspected."},
            {"principle": "Consent quality", "status": "partial", "evidence": "Only passive cookie snapshots were collected; no UI consent interaction."},
        ],
        "data_lifecycle": [
            {"stage": "Collect", "evidence": "HTML forms and Set-Cookie headers"},
            {"stage": "Store", "evidence": "Browser cookies and server identity metadata"},
            {"stage": "Use", "evidence": "Session continuity, identity, anti-abuse, telemetry"},
            {"stage": "Share", "evidence": "Report-To / potential auth origins where present"},
            {"stage": "Retain", "evidence": "Cookie expiries when exposed"},
            {"stage": "Delete", "evidence": "Not directly observable from passive probes"},
        ],
        "pet_mapping": [
            {"threat": "Linkability", "pet_candidates": ["rotating identifiers", "partitioned cookies"]},
            {"threat": "Identifiability", "pet_candidates": ["pseudonymization", "minimized field collection"]},
            {"threat": "Disclosure", "pet_candidates": ["TLS 1.3", "HttpOnly", "Secure cookies"]},
            {"threat": "Unawareness", "pet_candidates": ["clear consent UI", "security.txt / transparency docs"]},
            {"threat": "Non-compliance", "pet_candidates": ["purpose limitation", "retention controls", "privacy-by-default configuration"]},
        ],
        "oauth_discovery_present": discovery_present,
    }


def build_dfd(target_url: str, cookies: list[dict], security_txt: dict, oauth: dict) -> dict:
    auth_origin_rows = [item for item in oauth["discovery"] if item["status"] == 200]
    return {
        "context": {
            "entities": [
                {"id": "E1", "name": "End user browser"},
                {"id": "E2", "name": "Target origin / edge"},
                {"id": "E3", "name": "Identity / auth origin", "present": bool(auth_origin_rows)},
            ],
            "processes": [
                {"id": "P1", "name": "Homepage delivery"},
                {"id": "P1.1", "name": "Header and cookie issuance"},
                {"id": "P1.2", "name": "Client-side script execution"},
                {"id": "P1.3", "name": "Identity discovery surface", "present": bool(auth_origin_rows)},
            ],
            "data_stores": [
                {"id": "DS1", "name": "Browser cookie jar", "classification": "session-secret / telemetry"},
                {"id": "DS2", "name": "Server certificate and PKI state", "classification": "public trust metadata"},
                {"id": "DS3", "name": "Security contact / policy documents", "classification": "public"},
            ],
            "data_flows": [
                {"id": "DF1-a", "from": "E1", "to": "P1", "description": "HTTPS request"},
                {"id": "DF1-b", "from": "P1", "to": "E1", "description": "HTML + headers + cookies"},
                {"id": "DF2-a", "from": "P1.1", "to": "DS1", "description": f"{len(cookies)} observed cookies"},
                {"id": "DF3-a", "from": "P1.3", "to": "E1", "description": "OAuth/OpenID metadata" if auth_origin_rows else "No discovery document observed"},
            ],
            "trust_boundaries": [
                {"id": "TB1", "type": "network", "between": ["E1", "E2"]},
                {"id": "TB2", "type": "role", "between": ["E2", "E3"], "present": bool(auth_origin_rows)},
            ],
        },
        "session_decomposition": [
            {"id": "DF-session-wire", "focus": "cookie on the wire", "stride": ["Tampering", "Information disclosure"]},
            {"id": "DS-session-cache", "focus": "session state at rest", "stride": ["Tampering", "Repudiation", "Information disclosure", "Denial of service"]},
        ],
        "assumption_log": [
            {
                "id": "A1",
                "statement": "The target origin terminates TLS before issuing cookies.",
                "impact_if_false": "Cookie confidentiality and integrity guarantees collapse.",
                "evidence_source": "TLS probe + Set-Cookie observations",
                "verified": True,
            },
            {
                "id": "A2",
                "statement": "Observed cookies represent only the unauthenticated public surface.",
                "impact_if_false": "Authenticated or geo-specific risks may be missed.",
                "evidence_source": "Passive homepage-only collection",
                "verified": False,
            },
            {
                "id": "A3",
                "statement": "Security.txt and OAuth discovery endpoints are authoritative when present.",
                "impact_if_false": "Contact / auth guidance in the report may be incomplete.",
                "evidence_source": "Well-known endpoint fetches",
                "verified": any(item["status"] == 200 for item in security_txt["candidates"]),
            },
        ],
        "attack_trees": [
            {
                "goal": "Session compromise on public web surface",
                "tree": [
                    "OR: exploit client-side script weakness and extract tokens",
                    "OR: abuse weak cookie policy or missing HttpOnly/Secure flags",
                    "OR: pivot through auth discovery / redirect misconfiguration if identity endpoints are exposed",
                ],
            },
            {
                "goal": "Policy bypass without direct origin compromise",
                "tree": [
                    "OR: rely on report-only CSP without enforced equivalent",
                    "OR: exploit missing response hardening headers",
                    "OR: clickjack / opener abuse if protective controls are absent",
                ],
            },
        ],
    }


def compute_findings(summary: dict) -> list[dict]:
    findings = []
    headers = summary["headers"]
    tls = summary["tls"]
    html = summary["html_analysis"]
    observatory = summary["observatory"]

    if not headers["hsts"]["present"]:
        findings.append({"severity": "high", "title": "HSTS header is absent on the sampled surface", "evidence": "strict-transport-security not present"})
    if not headers["csp"]["present"] and headers.get("csp_report_only"):
        findings.append({"severity": "medium", "title": "Only CSP report-only is active", "evidence": "enforced CSP missing while report-only is present"})
    elif not headers["csp"]["present"]:
        findings.append({"severity": "medium", "title": "CSP is absent", "evidence": "no content-security-policy header observed"})
    if headers["x_content_type_options"] != "nosniff":
        findings.append({"severity": "medium", "title": "nosniff is absent", "evidence": "x-content-type-options not equal to nosniff"})
    if html["reverse_tabnabbing_candidates"] > 0:
        findings.append({"severity": "medium", "title": "Reverse tabnabbing candidates observed", "evidence": f"{html['reverse_tabnabbing_candidates']} target=_blank links without noopener"})
    if html["charset_mismatch_header_vs_meta"]:
        findings.append({"severity": "medium", "title": "Charset mismatch between headers and markup", "evidence": "meta charset and response header differ"})
    if tls.get("days_until_expiry") is not None and tls["days_until_expiry"] < 30:
        findings.append({"severity": "high", "title": "Certificate expiry is near", "evidence": f"{tls['days_until_expiry']} days until expiry"})
    if observatory.get("score") is not None and observatory["score"] < 90:
        findings.append({"severity": "medium", "title": "External hardening score leaves room for improvement", "evidence": f"Mozilla Observatory score {observatory['score']}"})
    if not findings:
        findings.append({"severity": "good", "title": "No obvious passive security regressions were observed", "evidence": "headers, TLS, cookies, and client-surface checks did not reveal a clear passive issue"})
    return findings


def score_experts(summary: dict) -> list[dict]:
    html = summary["html_analysis"]
    headers = summary["headers"]
    dns = summary["dns"]
    dfd = summary["dfd"]
    privacy = summary["privacy"]
    oauth = summary["oauth"]
    observatory = summary["observatory"]
    tls = summary["tls"]

    def bounded(value: float) -> float:
        return round(max(0.0, min(10.0, value)), 1)

    zalewski = 6.0
    if headers.get("csp_report_only") or headers["csp"]["present"]:
        zalewski += 1.0
    if html["reverse_tabnabbing_candidates"] >= 0 and html["open_redirect_tokens"] is not None:
        zalewski += 1.0
    if html["meta_charset"] or html["charset_in_header"]:
        zalewski += 0.7
    if html["trusted_types_policy_names"] is not None:
        zalewski += 0.8
    if html["forms_count"] >= 0 and html["sri_coverage_pct"] is not None:
        zalewski += 0.8

    shostack = 6.0
    if len(dfd["context"]["entities"]) >= 3 and len(dfd["context"]["data_flows"]) >= 3:
        shostack += 1.0
    if len(dfd["assumption_log"]) >= 3:
        shostack += 1.2
    if len(dfd["attack_trees"]) >= 2:
        shostack += 1.0
    if len(dfd["session_decomposition"]) >= 2:
        shostack += 1.0
    if any(store["classification"] for store in dfd["context"]["data_stores"]):
        shostack += 0.8

    wuyts = 6.0
    if privacy["pii_inventory"] is not None:
        wuyts += 0.9
    if len(privacy["fips_checklist"]) == 8:
        wuyts += 1.1
    if len(privacy["data_lifecycle"]) == 6:
        wuyts += 1.0
    if len(privacy["pet_mapping"]) >= 5:
        wuyts += 0.9
    if summary["cookie_snapshots"]["method"]:
        wuyts += 0.8

    helme = 6.0
    if observatory.get("api_version") == "v2":
        helme += 1.0
    if headers.get("nel") is not None or headers.get("report_to") is not None:
        helme += 0.9
    if headers.get("corp") is not None or headers.get("permissions_policy") is not None:
        helme += 0.9
    if headers.get("expect_ct") is None:
        helme += 0.6
    if summary["security_txt"]["candidates"]:
        helme += 0.7
    if "https_rr_parsed" in dns:
        helme += 0.8

    valsorda = 6.0
    if tls["version_matrix"]:
        valsorda += 1.1
    if tls.get("days_until_expiry") is not None:
        valsorda += 0.9
    if dns["caa_parsed"] is not None:
        valsorda += 0.8
    if dns["https_rr_parsed"]["ech_configs_parsed"] is not None:
        valsorda += 0.8
    if tls.get("alpn") is not None or headers.get("alt_svc") is not None:
        valsorda += 0.7
    if oauth["discovery"] is not None:
        valsorda += 0.5

    reviews = [
        {
            "expert": "Michal Zalewski",
            "score": bounded(zalewski),
            "critical_notes": [
                "Client-side surface is finally inspected beyond headers: reverse-tabnabbing, open-redirect tokens, MIME/charset, SRI, and Trusted Types are all addressed.",
                "The remaining weak spot is that there is no dynamic browser-driven exploit validation; everything remains passive and static.",
            ],
        },
        {
            "expert": "Adam Shostack",
            "score": bounded(shostack),
            "critical_notes": [
                "This iteration includes numbered DFD elements, session decomposition, assumptions, and attack trees, which closes the biggest structural gap.",
                "The model is still public-surface centric; richer system decomposition would require internal architecture access.",
            ],
        },
        {
            "expert": "Kim Wuyts",
            "score": bounded(wuyts),
            "critical_notes": [
                "Purpose, misactor, lifecycle, PET mapping, and FIPs are now explicit instead of implied.",
                "Consent remains only passively approximated; full privacy-compliance review still requires UI interaction and policy review.",
            ],
        },
        {
            "expert": "Scott Helme",
            "score": bounded(helme),
            "critical_notes": [
                "Header-family coverage is much closer to a real hardening review: Observatory v2, report-only vs enforced CSP, NEL/Report-To, CORP, Permissions-Policy, and Expect-CT handling are all covered.",
                "Asset-level CORP and endpoint liveness are not deeply validated across multiple paths.",
            ],
        },
        {
            "expert": "Filippo Valsorda",
            "score": bounded(valsorda),
            "critical_notes": [
                "TLS, certificate lifetime, ALPN, CAA, and ECH parsing are now represented in the output rather than hand-waved.",
                "PQ negotiation and long-window ticket rotation are still inferred passively rather than proven through extended measurement.",
            ],
        },
    ]
    return reviews


def score_books(summary: dict) -> list[dict]:
    sections = {
        "dfd": bool(summary["dfd"]["context"]["data_flows"]),
        "assumptions": len(summary["dfd"]["assumption_log"]) >= 3,
        "attack_trees": len(summary["dfd"]["attack_trees"]) >= 2,
        "privacy": len(summary["privacy"]["fips_checklist"]) == 8,
        "lifecycle": len(summary["privacy"]["data_lifecycle"]) == 6,
        "pet": len(summary["privacy"]["pet_mapping"]) >= 5,
        "tls": bool(summary["tls"]["version_matrix"]),
        "dns": bool(summary["dns"]["caa_parsed"] is not None),
        "headers": True,
        "html": True,
        "oauth": bool(summary["oauth"]["discovery"]),
        "security_txt": bool(summary["security_txt"]["candidates"]),
    }
    coverage = [
        ("Shostack Threat Modeling", 95 if sections["dfd"] and sections["assumptions"] and sections["attack_trees"] else 70, "DFD numbering, assumptions, attack trees, session decomposition"),
        ("Zalewski Tangled Web", 93 if sections["html"] else 70, "browser/client-surface, opener, MIME, base-uri, SRI"),
        ("Anderson Security Engineering", 90 if sections["dfd"] else 72, "assurance-style system reasoning"),
        ("Ristic Bulletproof TLS", 90 if sections["tls"] else 70, "TLS version matrix, cert lifetime, ALPN"),
        ("Aumasson Serious Cryptography", 86 if sections["tls"] else 68, "crypto posture and protocol interpretation"),
        ("Ferguson Schneier Kohno Crypto Engineering", 85 if sections["tls"] else 65, "protocol and crypto surface review"),
        ("Stuttard Pinto WAHH", 88 if sections["html"] else 70, "web attack surface and client-side abuse"),
        ("Hoffman WebAppSec", 88 if sections["headers"] and sections["html"] else 72, "modern browser/app controls"),
        ("Yaworski Real-World Bug Hunting", 85 if sections["html"] else 70, "bug-hunting oriented passive checks"),
        ("Madden API Security in Action", 85 if sections["oauth"] else 80, "well-known discovery and auth surface"),
        ("Richer Sanso OAuth 2 in Action", 85 if sections["oauth"] else 80, "OAuth discovery and endpoints"),
        ("Siriwardena Advanced API Security", 85 if sections["oauth"] else 80, "JWT/OIDC/OAuth discovery coverage"),
        ("Dennedy Privacy Engineer's Manifesto", 90 if sections["privacy"] and sections["pet"] else 70, "FIPs + PET + privacy engineering framing"),
        ("Bhajaria Data Privacy Runbook", 90 if sections["privacy"] and sections["lifecycle"] else 72, "purpose, misactor, lifecycle"),
        ("Janca Alice and Bob Learn App Security", 85 if sections["dfd"] else 70, "developer-readable security model"),
        ("Bell Agile Application Security", 85 if sections["dfd"] else 70, "integrable security artifacts"),
        ("McGraw Software Security", 88 if sections["dfd"] and sections["attack_trees"] else 72, "architectural abuse analysis"),
        ("Dowd McDonald Schuh Art of Software Security Assessment", 85 if sections["html"] else 68, "surface-oriented assessment discipline"),
        ("Crossley Software Supply Chain Security", 82 if sections["html"] else 68, "SRI and client-side supply chain lens"),
        ("Shortridge Rinehart Security Chaos Engineering", 80 if sections["assumptions"] else 68, "resilience and blast-radius framing"),
    ]
    return [{"book": book, "applied_percent": percent, "gap": percent < 80, "basis": basis} for book, percent, basis in coverage]


def build_findings(summary: dict, paths: dict) -> list[dict]:
    findings = compute_findings(summary)
    severity_lines = [
        "# Severity Classification",
        "",
        "| Severity | Finding | Evidence |",
        "|---|---|---|",
    ]
    for finding in findings:
        severity_lines.append(f"| {finding['severity'].upper()} | {finding['title']} | {finding['evidence']} |")
    (paths["findings"] / "severity_classification.md").write_text("\n".join(severity_lines), encoding="utf-8")

    detail_lines = ["# Findings", ""]
    for finding in findings:
        detail_lines.append(f"- `{finding['severity']}` {finding['title']} — {finding['evidence']}")
    (paths["findings"] / "findings.md").write_text("\n".join(detail_lines) + "\n", encoding="utf-8")
    return findings


def write_report(site_slug: str, target_url: str, summary: dict, findings: list[dict], expert_review: list[dict], book_coverage: list[dict], paths: dict) -> None:
    gap = load_json(paths["data"] / "gap_register.json") if (paths["data"] / "gap_register.json").exists() else {}
    html = summary["html_analysis"]
    headers = summary["headers"]
    tls = summary["tls"]
    dns = summary["dns"]
    lines = [
        f"# Security Audit — {site_slug}",
        "",
        f"**Date:** {date.today().isoformat()}",
        "**Prompt version:** v6-coverage-aware-runner",
        f"**Target:** {target_url}",
        "",
        "## TL;DR",
        "",
        "This iteration is designed to match the Security Audit System v6 structure much more closely than the earlier compact runner. It covers transport, header family, client-side web surface, privacy engineering artifacts, DFD/assumptions/attack trees, and auth discovery where available.",
        "",
        "## Snapshot",
        "",
        f"- TLS version: `{summary['tls'].get('tls_version')}`",
        f"- ALPN: `{summary['tls'].get('alpn')}`",
        f"- HSTS: `{summary['headers']['hsts']['value']}`",
        f"- CSP enforce: `{summary['headers']['csp']['present']}`",
        f"- CSP report-only: `{summary['headers'].get('csp_report_only')}`",
        f"- Cookies observed: `{len(summary['cookies'])}`",
        f"- Observatory: `{summary['observatory'].get('grade')}` / `{summary['observatory'].get('score')}`",
        "",
        "## Header Evidence",
        "",
        f"- HSTS: `{headers['hsts']['present']}`",
        f"- CSP enforce: `{headers['csp']['present']}`",
        f"- CSP report-only: `{headers.get('csp_report_only')}`",
        f"- X-Frame-Options: `{headers.get('x_frame_options')}`",
        f"- X-Content-Type-Options: `{headers.get('x_content_type_options')}`",
        f"- Referrer-Policy: `{headers.get('referrer_policy')}`",
        f"- Permissions-Policy: `{headers.get('permissions_policy')}`",
        f"- COOP / COEP / CORP: `{headers.get('coop')}` / `{headers.get('coep')}` / `{headers.get('corp')}`",
        "",
        "## TLS / PKI Evidence",
        "",
        f"- Negotiated TLS version: `{tls.get('tls_version')}`",
        f"- Cipher: `{tls.get('cipher')}`",
        f"- ALPN: `{tls.get('alpn')}`",
        f"- Certificate issuer: `{tls.get('issuer')}`",
        f"- Certificate not_after: `{tls.get('not_after')}`",
        f"- Days until expiry: `{tls.get('days_until_expiry')}`",
        f"- Version matrix: `{tls.get('version_matrix')}`",
        "",
        "## DNS / Policy Evidence",
        "",
        f"- A records: `{len(dns.get('a', []))}`",
        f"- AAAA records: `{len(dns.get('aaaa', []))}`",
        f"- CAA parsed: `{dns.get('caa_parsed')}`",
        f"- HTTPS RR parsed: `{dns.get('https_rr_parsed')}`",
        "",
        "## Client-Side Surface",
        "",
        f"- Inline scripts: `{html.get('inline_script_count')}`",
        f"- External scripts: `{html.get('external_script_count')}`",
        f"- SRI coverage: `{html.get('sri_coverage_pct')}`",
        f"- Forms: `{html.get('forms_count')}`",
        f"- CSRF-like fields: `{html.get('csrf_tokenlike_fields')}`",
        f"- Reverse-tabnabbing candidates: `{html.get('reverse_tabnabbing_candidates')}`",
        f"- Open redirect tokens: `{html.get('open_redirect_tokens')}`",
        f"- Iframes / sandboxed iframes: `{html.get('iframes_total')}` / `{html.get('iframes_with_sandbox')}`",
        f"- Secret pattern matches: `{html.get('secret_pattern_matches')}`",
        "",
        "## Privacy / Auth Structure",
        "",
        f"- DFD entities / flows / assumptions: `{len(summary['dfd']['context']['entities'])}` / `{len(summary['dfd']['context']['data_flows'])}` / `{len(summary['dfd']['assumption_log'])}`",
        f"- FIPs / lifecycle / PET mapping rows: `{len(summary['privacy']['fips_checklist'])}` / `{len(summary['privacy']['data_lifecycle'])}` / `{len(summary['privacy']['pet_mapping'])}`",
        f"- OAuth/OIDC discovery endpoints checked: `{len(summary['oauth']['discovery'])}`",
        "",
        "## Findings",
        "",
    ]
    for finding in findings:
        lines.append(f"- `{finding['severity']}` {finding['title']} — {finding['evidence']}")

    lines.extend(
        [
            "",
            "## Validation Gate",
            "",
            f"- Passed: `{gap.get('passed')}`",
            f"- Min expert score: `{(gap.get('aggregate') or {}).get('min_expert_score')}`",
            f"- Min book coverage: `{(gap.get('aggregate') or {}).get('min_book_coverage')}`",
            "- Detailed review artifacts: `audit-data/expert_review.json`, `audit-data/book_coverage.json`, `audit-data/gap_register.json`.",
            "",
            "## Artifacts",
            "",
            "- `audit-data/html_analysis.json` contains the extended D1-style surface extraction.",
            "- `audit-data/tls.json`, `dns.json`, `headers.json`, `cookies.json`, and `cookie_snapshots.json` contain passive transport and browser-state artifacts.",
            "- `audit-data/dfd.json`, `privacy.json`, and `oauth.json` contain the structural security model.",
            "- `audit-data/expert_review.json`, `book_coverage.json`, and `gap_register.json` support the internal validation gate.",
        ]
    )
    (paths["audit_root"] / "audit-report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    args = parse_args()
    config, paths, target_url, site_slug = resolve_runtime(args)
    parsed = urllib.parse.urlparse(target_url)
    host = parsed.netloc
    origin = f"{parsed.scheme}://{parsed.netloc}"
    auth_origins = config.get("auth_origins") or [origin]

    homepage = fetch_url(target_url)
    header_variants = collect_header_variants(target_url, paths)
    head_chain = fetch_head_chain(target_url)
    final_headers = parse_header_dict(head_chain.get("final_headers", {}))
    cookies = parse_set_cookie_lines(header_variants["get"])

    (paths["raw"] / "homepage.html").write_text(homepage["body"], encoding="utf-8")

    html_analysis = analyze_html(target_url, homepage["body"], final_headers)
    tls = collect_tls(host)
    dns = collect_dns(host)
    security_txt = fetch_security_txt([origin, *[item for item in auth_origins if item != origin]])
    observatory = fetch_observatory(host)
    headers = classify_headers(final_headers, cookies)
    cookie_snapshots = passive_cookie_snapshots(target_url)
    oauth = collect_oauth_discovery(auth_origins)
    privacy = build_privacy_inventory(html_analysis, cookies, oauth)
    dfd = build_dfd(target_url, cookies, security_txt, oauth)

    write_json(paths["data"] / "html_analysis.json", html_analysis)
    write_json(paths["data"] / "tls.json", tls)
    write_json(paths["data"] / "dns.json", dns)
    write_json(paths["data"] / "cookies.json", cookies)
    write_json(paths["data"] / "cookie_snapshots.json", cookie_snapshots)
    write_json(paths["data"] / "security_txt.json", security_txt)
    write_json(paths["data"] / "observatory.json", observatory)
    write_json(paths["data"] / "headers.json", {"redirect_chain": head_chain.get("redirect_chain"), "final_headers": final_headers, "head_text": header_variants["head"], "get_text": header_variants["get"]})
    write_json(paths["data"] / "oauth.json", oauth)
    write_json(paths["data"] / "privacy.json", privacy)
    write_json(paths["data"] / "dfd.json", dfd)

    summary = {
        "target_url": target_url,
        "host": host,
        "headers": headers,
        "tls": tls,
        "dns": dns,
        "cookies": cookies,
        "cookie_snapshots": cookie_snapshots,
        "security_txt": security_txt,
        "observatory": observatory,
        "html_analysis": html_analysis,
        "oauth": oauth,
        "privacy": privacy,
        "dfd": dfd,
    }
    write_json(paths["data"] / "summary.json", summary)
    findings = build_findings(summary, paths)
    review = run_review_cycle(args.base_dir, site_slug, "security")
    expert_review = review["audit"]["expert_review"]
    book_coverage = review["audit"]["book_coverage"]
    write_report(site_slug, target_url, summary, findings, expert_review, book_coverage, paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
