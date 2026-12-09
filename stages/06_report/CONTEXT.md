# 06_report - publish the run report

One job: produce the one-page report that leaves the workspace.

## Inputs
- Working (this run): `runs/<run>/05_triage/decision.md` (its check must say pass)
- Working (this run): `runs/<run>/` (the report script reads every stage's files)
- Reference (every run): `_shared/severity.yaml`

Do NOT load: other runs.

## Process
1. If `runs/<run>/05_triage/check.md` doesn't start with `pass`, stop.
2. Run `python _tools/report.py runs/<run>`. The report is generated from the stage files and is never edited by hand; to change it, change the stage file it came from and run the script again.

## Outputs
- `runs/<run>/06_report/report.md`

## Check
The QA lead (you) reads the report against `decision.md` and writes `runs/<run>/06_report/check.md`: `pass`, then `by: QA lead, <date>`.
