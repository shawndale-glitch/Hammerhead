# 04_execution - run the cases against the release

One job: run every case against the release in `run.yaml` and record what happened.

## Inputs
- Working (this run): `runs/<run>/run.yaml`
- Working (this run): `runs/<run>/02_test-design/cases.yaml`
- Working (this run): `runs/<run>/03_test-data/data.yaml` (its check must say pass)
- Reference (every run): `app/paydesk.py` (started by the script; read it only to explain a failure)

Do NOT load: defects or reports from any run. Don't judge results here: a failed case is a finding for triage, not a reason to stop.

## Process
1. If `runs/<run>/03_test-data/check.md` doesn't start with `pass`, stop. When triage sent the run back here, run every case again, not only the ones that failed.
2. Run `python _tools/execute.py runs/<run>`. It starts PayDesk at the release in `run.yaml`, creates each case's invoice, runs its steps and writes one row per case.
3. Run `python _tools/results_check.py runs/<run> --write-check`.

## Outputs
- `runs/<run>/04_execution/results.csv` (case, title, criticality, covers, result, detail, release)

## Check
`_tools/results_check.py` writes `runs/<run>/04_execution/check.md`: `pass` when every case has exactly one result recorded against the release under test. It checks that the run is complete, not that the cases passed. CI runs the cases again and fails if any result differs from the committed one.
