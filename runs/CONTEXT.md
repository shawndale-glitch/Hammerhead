# runs - one folder per QA run

The product. Each run starts as a `run.yaml` from `_tools/new_run.py`; each stage copies its own template from `_templates/run/` and fills it. Status is on disk: `python _tools/status.py`.

| Run | Release | Outcome |
|---|---|---|
| [example-001](example-001/06_report/report.md) | PayDesk 1.1.0 | No-go: DEF-001, blocking |
| [example-002](example-002/06_report/report.md) | PayDesk 1.1.1 | Go: DEF-001 fixed; a broken test (TC-08) caught in triage and sent back to test design |

In production, runs live in their own repository so that test evidence and its access rules stay apart from the method. Here they stay beside it so the examples can be read in one place.
