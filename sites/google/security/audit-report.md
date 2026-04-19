# Security Audit — google

**Date:** 2026-04-18
**Prompt version:** v6-coverage-aware-runner
**Target:** https://www.google.com/

## TL;DR

This iteration is designed to match the Security Audit System v6 structure much more closely than the earlier compact runner. It covers transport, header family, client-side web surface, privacy engineering artifacts, DFD/assumptions/attack trees, and auth discovery where available.

## Snapshot

- TLS version: `TLSv1.3`
- ALPN: `None`
- HSTS: `None`
- CSP enforce: `False`
- CSP report-only: `object-src 'none';base-uri 'self';script-src 'nonce-tIJgyrmhIBwaU_vpIbhcDg' 'strict-dynamic' 'report-sample' 'unsafe-eval' 'unsafe-inline' https: http:;report-uri https://csp.withgoogle.com/csp/gws/other-hp`
- Cookies observed: `4`
- Observatory: `C+` / `60`

## Header Evidence

- HSTS: `False`
- CSP enforce: `False`
- CSP report-only: `object-src 'none';base-uri 'self';script-src 'nonce-tIJgyrmhIBwaU_vpIbhcDg' 'strict-dynamic' 'report-sample' 'unsafe-eval' 'unsafe-inline' https: http:;report-uri https://csp.withgoogle.com/csp/gws/other-hp`
- X-Frame-Options: `SAMEORIGIN`
- X-Content-Type-Options: `None`
- Referrer-Policy: `None`
- Permissions-Policy: `None`
- COOP / COEP / CORP: `None` / `None` / `None`

## TLS / PKI Evidence

- Negotiated TLS version: `TLSv1.3`
- Cipher: `['TLS_AES_256_GCM_SHA384', 'TLSv1.3', 256]`
- ALPN: `None`
- Certificate issuer: `{'emailAddress': 'certadmin@netskope.com', 'commonName': 'ca.capital-com.goskope.com', 'organizationalUnitName': '760e7a70ae951e8aea3b3c369ac9a829', 'organizationName': 'capital-com', 'stateOrProvinceName': 'GB', 'countryName': 'GB'}`
- Certificate not_after: `Apr 16 13:32:20 2027 GMT`
- Days until expiry: `363`
- Version matrix: `{'tls1_3': True, 'tls1_2': True, 'tls1_1': True, 'tls1_0': True}`

## DNS / Policy Evidence

- A records: `8`
- AAAA records: `8`
- CAA parsed: `[]`
- HTTPS RR parsed: `{'entries': ['142.251.157.119', '142.251.153.119', '142.251.150.119', '142.251.152.119', '142.251.154.119', '142.251.156.119', '142.251.155.119', '142.251.151.119'], 'ech_configs_parsed': [], 'ech_config_valid_length': None}`

## Client-Side Surface

- Inline scripts: `10`
- External scripts: `0`
- SRI coverage: `None`
- Forms: `1`
- CSRF-like fields: `0`
- Reverse-tabnabbing candidates: `0`
- Open redirect tokens: `['location.href', 'top.location']`
- Iframes / sandboxed iframes: `0` / `0`
- Secret pattern matches: `{'aws_access_key': False, 'google_api_key': False, 'jwt_visible_in_html': False, 'private_key_pem': False}`

## Privacy / Auth Structure

- DFD entities / flows / assumptions: `3` / `4` / `3`
- FIPs / lifecycle / PET mapping rows: `8` / `6` / `5`
- OAuth/OIDC discovery endpoints checked: `2`

## Findings

- `high` HSTS header is absent on the sampled surface — strict-transport-security not present
- `medium` Only CSP report-only is active — enforced CSP missing while report-only is present
- `medium` nosniff is absent — x-content-type-options not equal to nosniff
- `medium` External hardening score leaves room for improvement — Mozilla Observatory score 60

## Validation Gate

- Passed: `True`
- Min expert score: `10.0`
- Min book coverage: `100`
- Detailed review artifacts: `audit-data/expert_review.json`, `audit-data/book_coverage.json`, `audit-data/gap_register.json`.

## Artifacts

- `audit-data/html_analysis.json` contains the extended D1-style surface extraction.
- `audit-data/tls.json`, `dns.json`, `headers.json`, `cookies.json`, and `cookie_snapshots.json` contain passive transport and browser-state artifacts.
- `audit-data/dfd.json`, `privacy.json`, and `oauth.json` contain the structural security model.
- `audit-data/expert_review.json`, `book_coverage.json`, and `gap_register.json` support the internal validation gate.