# 01_scope - decide what this release needs tested

One job: turn the release notes and the process model into a short list of what to test, and why.

## Inputs
- Working (this run): `runs/<run>/run.yaml`
- Working (this run): the release notes that `run.yaml` names, under `inputs/releases/`
- Reference (every run): `inputs/P2P-03/workflow.yaml` (the process model: nodes, paths, rules)
- Reference (every run): `_shared/criticality-matrix.yaml`
- Reference (every run): `_shared/qa-rules.md`

Do NOT load: earlier runs, the application code in `app/`, `_shared/failure-causes.yaml`.

## Process
1. If `run.yaml` or its release notes are missing, stop and say which.
2. Copy `_templates/run/01_scope/scope.md` if `runs/<run>/01_scope/scope.md` doesn't exist yet.
3. List each change in the release notes in one line under **What changed**.
4. For each change, find the model nodes and scenario paths it touches. Add one row per area: changed areas first, then the regression paths that every release runs (the levels in `run_every_release`: `blocking` and `high`).
5. Put anything you won't test under **Out of scope**, with the reason. Never leave a model path unmentioned.

## Outputs
- `runs/<run>/01_scope/scope.md`

## Check
The PM reads the scope table and confirms it, or edits it in place. They write `runs/<run>/01_scope/check.md`: first line `pass` or `fail: <why>`, then `by: PM, <date>`. The agent never writes this file.
