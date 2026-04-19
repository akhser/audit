# Findings

- `high` HSTS header is absent on the sampled surface — strict-transport-security not present
- `medium` Only CSP report-only is active — enforced CSP missing while report-only is present
- `medium` nosniff is absent — x-content-type-options not equal to nosniff
- `medium` External hardening score leaves room for improvement — Mozilla Observatory score 60
