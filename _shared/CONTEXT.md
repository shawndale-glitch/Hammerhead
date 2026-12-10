# _shared - the factory: rules every run follows

What lives here is stable across runs. Stages read it; no stage writes to it. A change here is a change to the method, so it goes through a pull request like any other rule.

| File | What it decides | Read by |
|---|---|---|
| [qa-rules.md](qa-rules.md) | The six rules of the method, in plain words | every stage |
| [criticality-matrix.yaml](criticality-matrix.yaml) | One scale (blocking, high, medium, low) for cases and defects, and the go/no-go rule | 01_scope, 02_test-design, 05_triage, 06_report |
| [failure-causes.yaml](failure-causes.yaml) | The four causes of a failed case, and where each one sends the run | 05_triage |
| [sensitive-data.yaml](sensitive-data.yaml) | What may never appear in test data | 03_test-data (through `_tools/sensitive_scan.py`) |

Do NOT load this whole folder for a step: each stage contract names the files it needs.
