# Scope - example-002

## What changed
- Fix for DEF-001 (found in example-001): scheduling an unapproved payment over €5,000 is refused again.

## What we test

| Area | Why | Criticality | Covers (model) |
|---|---|---|---|
| The €5,000 approval limit, both sides of it | retest DEF-001 | blocking | rule 11:277, gateway 11:259 |
| Payment over €5,000 after approval | retest DEF-001 | blocking | path-4, node 11:280 |
| Payment up to €5,000, no approval needed | regression | blocking | path-3, node 11:262 |
| Return to supplier when the PO doesn't match | regression | high | path-2, node 11:267 |
| Approval can't be given twice | regression | high | node 11:280 |
| An approved invoice just over the limit can be paid | new case: the other side of DEF-001 | blocking | path-4, node 11:262 |

## Out of scope
- Path 1, notes, cost centres and the PO match itself, for the same reasons as in example-001: nothing in 1.1.1 touches them.
