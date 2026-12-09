# 03_test-data - make synthetic test data

One job: create one synthetic invoice for every `invoice:` key the cases use, and nothing real.

## Inputs
- Working (this run): `runs/<run>/02_test-design/cases.yaml` (its check must say pass)
- Reference (every run): `_shared/sensitive-data.yaml`
- Reference (every run): `_shared/qa-rules.md` (rule 3)

Do NOT load: real supplier lists, exports from any live system, results from earlier runs.

## Process
1. If `runs/<run>/02_test-design/check.md` doesn't start with `pass`, stop.
2. Copy `_templates/run/03_test-data/data.yaml` if this run has none.
3. Add one entry per `invoice:` key: `supplier` (starting "Demo Supplier"), `amount` (two decimals), `po`. Amounts sit exactly where the cases' boundaries need them.
4. Run `python _tools/sensitive_scan.py runs/<run>/03_test-data --write-check`.

## Outputs
- `runs/<run>/03_test-data/data.yaml`

## Check
`_tools/sensitive_scan.py` writes `runs/<run>/03_test-data/check.md`: `pass`, or `fail:` with every match and its line. A fail stops the run: fix the data, never the scan rules, and run the scan again.
