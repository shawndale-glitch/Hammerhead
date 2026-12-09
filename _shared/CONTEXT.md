# _shared - the factory: rules every run follows

What lives here is stable across runs. Stages read it; no stage writes to it. A change here is a change to the method, so it goes through a pull request like any other rule.

| File | What it decides | Read by |
|---|---|---|
| [qa-rules.md](qa-rules.md) | The five rules of the method, in plain words | every stage |
| [criticality.yaml](criticality.yaml) | How important a test case is | 01_scope, 02_test-design |
| [severity.yaml](severity.yaml) | How bad a defect is, and the go/no-go rule | 05_triage, 06_report |
| [sensitive-data.yaml](sensitive-data.yaml) | What may never appear in test data | 03_test-data (through `_tools/sensitive_scan.py`) |

Do NOT load this whole folder for a step: each stage contract names the one or two files it needs.
