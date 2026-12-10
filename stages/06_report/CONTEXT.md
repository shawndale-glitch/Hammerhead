# 06_report - propose the go/no-go, and the business decides

One job: produce the report that leaves the workspace, with a go/no-go proposal the business owner signs or changes.

## Inputs
- Working (this run): `runs/<run>/05_triage/check.md` (must say pass)
- Working (this run): `runs/<run>/` (the report script reads every stage's files)
- Working (this run): the run named in `run.yaml`'s `compare_with`, if any (the script reads its results)
- Reference (every run): `_shared/criticality-matrix.yaml` (the go/no-go rule)

Do NOT load: other runs, beyond the one `compare_with` names.

## Process
1. If `runs/<run>/05_triage/check.md` doesn't start with `pass`, stop.
2. Run `python _tools/report.py runs/<run>`. It writes the KPIs, the results, the defects by criticality and a go/no-go **proposal** from the matrix's rule. The report is never edited by hand: to change it, change the file it came from and run the script again.
3. Copy `_templates/run/06_report/decision.md` for the business owner. Don't fill `decision:` or `signed:`.
4. When the business owner has signed `decision.md`, run `python _tools/report.py runs/<run>` again, so the report carries the signed decision.

## Outputs
- `runs/<run>/06_report/report.md`
- `runs/<run>/06_report/decision.md` (signed by the business owner)

## Check
The business owner reviews the proposal, may change it (an accepted high defect, for example, recorded in `decision.md`), signs `decision.md`, and writes `runs/<run>/06_report/check.md`: `pass`, then `by: Business owner (<name>), <date>`. Only a person signs this.
