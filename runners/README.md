# Audit Runners

## runtime_browser_probe_v1.js

Playwright + Chromium-based runtime probe, the one `scripts/run_audit.sh` and
`bin/analyze.py` invoke for every v1 run. Collects MITM-independent and rich
runtime evidence that static-only curl audits cannot produce:

- Real Core Web Vitals (FCP/LCP/CLS/INP/TTFB) with attribution via injected `web-vitals` v4.
- LoAF (Long Animation Frame) entries with script attribution.
- Long task entries.
- Full network waterfall (requests + responses with timing, protocol, IP, bytes).
- Per-host TLS details via CDP `securityDetails` (issuer, protocol, cipher, SCT count).
- Fingerprinting-probe instrumentation (canvas/WebGL/audio/fonts/RTC hook counts).
- Runtime meta tags + viewport + referrer policy + consent keyword heuristic.
- JS and CSS coverage summaries.
- Final redirect chain + console errors.
- Throttle parity (`--throttle=lh-mobile|lh-desktop|clean|both`), INP trigger safe-list, and JS-coverage/CLS/LCP fixes over v4 (see the file's own header).

### Usage

```bash
cd runners
npm ci          # installs Playwright
npx playwright install chromium

node runtime_browser_probe_v1.js \
     --url=https://example.com/ --out=sites/example/v1/audit-data/perf/ \
     --throttle=both --runs=3 --form-factor=mobile
```

Outputs to `<out>/`:
- `probe_summary.json` — human-scale summary.
- `network_requests.json` — raw CDP requests.
- `network_responses.json` — raw CDP responses (contains securityDetails).

## a11y_probe.js / consent_probe.js

Companion probes added for the v1 accessibility and consent-mode gates that
`runtime_browser_probe_v1.js` doesn't cover:

```bash
node a11y_probe.js <outDir> <template1>=<url1> [<template2>=<url2> ...]
node consent_probe.js <outFile> <template>=<url> [...]
```

### Why this closes the 7→9 gap

A static-only audit (curl + parse) cannot observe:
- what headers the BROWSER actually received (post-redirect, post-SW),
- what the runtime DOM looks like after hydration (viewport meta is often JS-injected),
- CSP violations, page errors, deprecated API warnings,
- real CWV (requires a full browser lifecycle + user-timing observer),
- the TLS cert that Chrome's verifier accepted (vs what `openssl s_client` sees with different root store),
- third-party subresource loading behavior (ads, analytics, fingerprinting),
- whether Trusted Types are actually enforced at runtime (not just declared in headers).

Adding this runner to each audit flow is the single highest-value change for moving the median expert score from 5 → 8+.
