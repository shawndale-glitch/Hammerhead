# Scope - example-001

## What changed
- New: an AP clerk can schedule an invoice for payment; over €5,000 needs Finance Manager approval first.
- New: an AP clerk can return an invoice that doesn't match its PO, with a reason.

## What we test

| Area | Why | Criticality | Covers (model) |
|---|---|---|---|
| Payment up to €5,000, no approval needed | changed | critical | path-3, node 11:262 |
| The €5,000 approval limit, both sides of it | changed | critical | rule 11:277, gateway 11:259 |
| Payment over €5,000 after approval | changed | critical | path-4, node 11:280 |
| Return to supplier when the PO doesn't match | changed | high | path-2, node 11:267 |
| Approval can't be given twice | regression | high | node 11:280 |

## Out of scope
- Path 1 (the supplier sends the invoice): it happens outside PayDesk.
- Notes and cost centres: unchanged in 1.1.0, and medium criticality.
- The purchase-order match itself (gateway 11:256): PayDesk records the PO but doesn't match it yet; the clerk decides. Path 2 is tested from the clerk's decision onwards.
