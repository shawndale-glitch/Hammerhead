# Hammerhead

A QA pipeline built as folders: one agent, six numbered stages, a check after each. It tests releases of PayDesk, a fictional accounts-payable app, against the P2P-03 invoice-approval process, and what leaves it is a run report with a signed go/no-go.

## Where things live

| Folder | What it holds |
|---|---|
| `stages/` | the method: one contract (`CONTEXT.md`) per stage, in order |
| `runs/` | the product: one folder per QA run, holding each stage's output and its `check.md` |
| `inputs/` | what a run tests against: the process model and the release notes |
| `_shared/` | the factory: rules every run follows |
| `_templates/` | blank starters: a new run is a copy |
| `_tools/` | scripts the stages call, and the checks CI runs |
| `app/` | PayDesk, the application under test |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting a new run | run `python _tools/new_run.py <run-id> --release <x.y.z>`, then [01_scope](stages/01_scope/CONTEXT.md) | the stage's check |
| a stage's `check.md` says `pass` | the next numbered stage in [stages/](CONTEXT.md) | the stage's check |
| a `check.md` says `fail: … back to <stage>` | that stage, then 04_execution and 05_triage again | the stage's check |
| any other `check.md` says `fail` | the same stage again, to fix its output | the stage's check |
| asked for status | run `python _tools/status.py` | report what it prints |
| asked how the method works | [CONTEXT.md](CONTEXT.md), then [_shared/qa-rules.md](_shared/qa-rules.md) | |

## The one rule

Nothing moves to the next stage until the last one's `check.md` starts with `pass`. A check that names a person is written by that person, never by an agent.
