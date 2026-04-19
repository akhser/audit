# Severity Classification

| Severity | Finding | Evidence |
|---|---|---|
| HIGH | HSTS header is absent on the sampled surface | strict-transport-security not present |
| MEDIUM | Only CSP report-only is active | enforced CSP missing while report-only is present |
| MEDIUM | nosniff is absent | x-content-type-options not equal to nosniff |
| MEDIUM | External hardening score leaves room for improvement | Mozilla Observatory score 60 |