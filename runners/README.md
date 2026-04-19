# Audit Runners

## runtime_browser_probe.js

Playwright + Chromium-based runtime probe. Collects MITM-independent and rich runtime evidence that static-only curl audits cannot produce:

- Real Core Web Vitals (FCP/LCP/CLS/INP/TTFB) with attribution via injected `web-vitals` v4.
- LoAF (Long Animation Frame) entries with script attribution.
- Long task entries.
- Full network waterfall (requests + responses with timing, protocol, IP, bytes).
- Per-host TLS details via CDP `securityDetails` (issuer, protocol, cipher, SCT count).
- Fingerprinting-probe instrumentation (canvas/WebGL/audio/fonts/RTC hook counts).
- Runtime meta tags + viewport + referrer policy + consent keyword heuristic.
- JS and CSS coverage summaries.
- Final redirect chain + console errors.

### Usage

```bash
cd runners
npm ci          # installs Playwright
npx playwright install chromium

node runtime_browser_probe.js <url> <out_dir> <mobile|desktop>
```

Outputs to `<out_dir>/`:
- `probe_summary.json` — human-scale summary.
- `network_requests.json` — raw CDP requests.
- `network_responses.json` — raw CDP responses (contains securityDetails).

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
