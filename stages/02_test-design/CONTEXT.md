# 02_test-design - write the test cases

One job: turn each scope row into test cases that `_tools/execute.py` can run.

## Inputs
- Working (this run): `runs/<run>/01_scope/scope.md` (its check must say pass)
- Reference (every run): `inputs/P2P-03/scenarios.feature` (one scenario per model path)
- Reference (every run): `inputs/P2P-03/workflow.yaml` (node IDs and the rules on them)
- Reference (every run): `_shared/criticality-matrix.yaml`

Do NOT load: test data, results or defects from any run, the application code in `app/`.

## Process
1. If `runs/<run>/01_scope/check.md` doesn't start with `pass`, stop: the scope isn't agreed.
2. Copy `_templates/run/02_test-design/cases.yaml` if this run has none. When triage sends the run back here with a `script` cause, fix only the cases it names, and the SME checks them again. When a later run retests the same release line, copy the previous run's cases and say so in a comment at the top.
3. Write at least one case per scope row. Each case has: `id` (TC-nn), `title` (what must be true, as a sentence), `covers` (path or node ID from the model), `criticality`, `invoice` (a key the test-data stage will create), `steps` and `final_status`.
4. A step is `{do: <action>, expect: <HTTP code>}`. Actions: `approve`, `pay`, `return` (add `reason:`), `cost-centre` (add `code:`), `note` (add `type:` and `text:`).
5. For every rule with a number in it, add a case on each side of the boundary.

## Outputs
- `runs/<run>/02_test-design/cases.yaml`

## Check
The process SME reads each case title against the model and confirms the expected results are what the business means. They write `runs/<run>/02_test-design/check.md`: `pass` or `fail: <why>`, then `by: SME, <date>`.
