# 05_triage - classify every failure before anyone sees it

One job: give every failed case a cause, confirmed by a person, so that only real defects reach the business.

## Inputs
- Working (this run): `runs/<run>/04_execution/results.csv` (its check must say pass)
- Working (this run): `runs/<run>/02_test-design/cases.yaml` (what each failed case expected)
- Working (this run): `runs/<run>/03_test-data/data.yaml` (to rule out a data cause)
- Reference (every run): `_shared/failure-causes.yaml`
- Reference (every run): `_shared/criticality-matrix.yaml`
- Reference (every run): `_templates/defect.md`
- Reference (every run): `inputs/P2P-03/workflow.yaml` (the rule a defect breaks)

Do NOT load: the application code (diagnosing a defect's cause in the code is the developers' job), other runs' triage.

## Process
1. If `runs/<run>/04_execution/check.md` doesn't start with `pass`, stop.
2. Copy `_templates/run/05_triage/failures.yaml`. Add one entry per failed row in `results.csv`, and nothing for passed rows. When every case passed, write `failures: []`.
3. For each entry, propose a cause from `_shared/failure-causes.yaml`, with a one-sentence reason. Compare the case with the model first: if the model agrees with the test, the cause is not `script`.
4. Leave `confirmed` and `confirmed_by` empty: a person fills them, and may change your proposal.
5. Once a person has confirmed the causes: for each failure confirmed as `defect`, copy `_templates/defect.md` to `runs/<run>/05_triage/defects/DEF-nnn.md`, give it a criticality from the matrix, and write its id in the entry's `defect`. Group failures with one cause into one defect.
6. Run `python _tools/triage_check.py runs/<run> --write-check`.

## Outputs
- `runs/<run>/05_triage/failures.yaml`
- `runs/<run>/05_triage/defects/DEF-nnn.md`, one per confirmed defect

## Check
`_tools/triage_check.py` writes `runs/<run>/05_triage/check.md`. It passes when every failed case has a confirmed cause, a person's name in `confirmed_by`, and, for a defect, an existing defect file. It fails, and names the route, when any confirmed cause is `script`, `data` or `environment`: the run goes back to that stage, then through 04_execution again.
