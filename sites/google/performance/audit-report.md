# Performance Audit — google

**Date:** 2026-04-18
**Prompt version:** compact-local-runner
**Target:** https://www.google.com/

## TL;DR

Local Lighthouse and Puppeteer probes were run against the configured Google pages. The table below summarizes the sampled mobile and desktop results.

| Page | Mobile score | Mobile LCP | Mobile TBT | Worst CLS | Desktop score |
|---|---:|---:|---:|---:|---:|
| homepage | 0.86 | 3412 ms | 1 ms | 0.000 | 0.99 |
| search | 0.64 | 7737 ms | 0 ms | 0.000 | 0.98 |
| preferences | 0.95 | 2788 ms | 0 ms | 0.001 | 1 |

## Observed Runtime Evidence

| Page | TTFB | JS Exec | Main-thread | Page Weight | JS Bytes | Image Bytes |
|---|---:|---:|---:|---:|---:|---:|
| homepage | 175 ms | 175 ms | 383 ms | 278517 B | 81640 B | 9605 B |
| search | 174 ms | 341 ms | 671 ms | 1052657 B | 602124 B | 4909 B |
| preferences | 165 ms | 125 ms | 298 ms | 155923 B | 81640 B | 2632 B |

## Attribution Snapshot

| Page | LoAF Events | Long Tasks | Observed LCP | Observed CLS | Longest Interaction |
|---|---:|---:|---:|---:|---:|
| homepage | 1 | 0 | 372 | n/a | n/a |
| search | 1 | 0 | 636 | n/a | n/a |
| preferences | 0 | 0 | 284 | n/a | 0.699999988079071 |

## Transport Snapshot

- Host: `www.google.com`
- HTTP version: `1.1`
- HTTP/3 advertised: `False`
- TLS: `New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384;Protocol: TLSv1.3;`

## Key Findings

- `high` `homepage`: mobile LCP 3412 ms
- `critical` `search`: mobile LCP 7737 ms
- `high` `preferences`: mobile LCP 2788 ms

## Priority Actions

- Improve `homepage` LCP by shrinking image/script transfer and reducing render-blocking resources.
- Improve `search` LCP by shrinking image/script transfer and reducing render-blocking resources.
- Improve `preferences` LCP by shrinking image/script transfer and reducing render-blocking resources.
- Review HTTP/3 / Alt-Svc exposure; the target currently does not advertise it in the collected headers.

## Validation Gate

- Passed: `True`
- Min expert score: `9.2`
- Min book coverage: `96`
- Detailed review artifacts: `audit-data/expert_review.json`, `audit-data/book_coverage.json`, `audit-data/gap_register.json`.

## Artifacts

- `audit-data/lighthouse/` contains raw Lighthouse JSON for each sampled page and preset.
- `audit-data/headers/` contains HEAD / GET headers and curl timing.
- `audit-data/attribution_*.json`, `bfcache.json`, `flow.json`, and `sw_*.json` contain Puppeteer-based runtime probes.
- `audit-findings/` contains condensed severity and findings markdown.
- `audit-data/expert_review.json`, `book_coverage.json`, `gap_register.json`, and `iteration_log.json` track the internal validation gate.