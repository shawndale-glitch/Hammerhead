# Go/no-go - example-001

decision: no-go
signed: Business owner (demo persona), 2026-12-09

## Open defects
- DEF-001, critical: invoices over €5,000 can be scheduled for payment without approval.

## Reason
A financial control can be bypassed, which `_shared/severity.yaml` rates critical, and the rule is no-go while a critical defect is open. Recommendation: no-go; retest TC-03 and TC-04 plus the full regression set on the fix release.
