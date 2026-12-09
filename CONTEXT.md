# Hammerhead - the pipeline

The flow in one line: agree the scope, design the cases, make safe data, run them, decide, report.

| Stage | Job | Checked by |
|---|---|---|
| [01_scope](stages/01_scope/CONTEXT.md) | decide what this release needs tested | PM |
| [02_test-design](stages/02_test-design/CONTEXT.md) | write runnable test cases from the model | process SME |
| [03_test-data](stages/03_test-data/CONTEXT.md) | make synthetic data, nothing real | script: `_tools/sensitive_scan.py` |
| [04_execution](stages/04_execution/CONTEXT.md) | run the cases against the release | script: `_tools/results_check.py` |
| [05_triage](stages/05_triage/CONTEXT.md) | defects, then go/no-go | business owner |
| [06_report](stages/06_report/CONTEXT.md) | the one-page report | QA lead |

Factory (stable, every run): `_shared/`, `inputs/`, `_templates/`
Product (new each run): `runs/<run>/`, one subfolder per stage

Status is whatever exists: a stage is complete when its output exists and its `check.md` starts with `pass`. `python _tools/status.py` reads exactly that.

## Two invariants broken on purpose

- **Outputs live in `runs/<run>/`, not in each stage's `output/`.** The method (stages) and the product (runs) live apart, so many runs share one method and `runs/` could move to its own repository without touching a contract. Here it stays in the same repository so the example runs are readable.
- **People's checks write `check.md` too.** ICM only asks scripts and models to write one. Here a person's sign-off is a file as well, so `status.py` and the git history show who approved what, and when.
