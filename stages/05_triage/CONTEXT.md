# 05_triage - turn failures into defects and a decision

One job: write one defect per distinct failure, then get the business owner's go or no-go.

## Inputs
- Working (this run): `runs/<run>/04_execution/results.csv` (its check must say pass)
- Working (this run): `runs/<run>/02_test-design/cases.yaml` (what each failed case expected)
- Reference (every run): `_shared/severity.yaml`
- Reference (every run): `_templates/defect.md`
- Reference (every run): `inputs/P2P-03/workflow.yaml` (to cite the rule a defect breaks)

Do NOT load: the application code (diagnosing the cause is the developers' job), other runs' decisions.

## Process
1. If `runs/<run>/04_execution/check.md` doesn't start with `pass`, stop.
2. Group the failed rows by cause. For each cause, copy `_templates/defect.md` to `runs/<run>/05_triage/defects/DEF-nnn.md` and fill it: severity from `_shared/severity.yaml`, the failed cases, the model rule it breaks, expected against actual.
3. When this run retests a defect from an earlier run, say under **Open defects** in this run's `decision.md` whether it is fixed, citing the cases. Never edit an earlier run: it is a record of what was true then.
4. Copy `_templates/run/05_triage/decision.md` and fill **Open defects** and a recommendation in **Reason**, applying the go/no-go rule. Leave `decision:` and `signed:` for the business owner.

## Outputs
- `runs/<run>/05_triage/defects/DEF-nnn.md`, one per defect (none when every case passed)
- `runs/<run>/05_triage/decision.md`

## Check
The business owner reads `decision.md`, sets `decision:` and `signed:`, and writes `runs/<run>/05_triage/check.md`: `pass`, then `by: Business owner, <date>`. Only a person signs this; the go/no-go rule is a recommendation until they do.
