# _tools - scripts the stages call

Each script is one mechanical step or one check. None of them decides what happens next: the stage contracts and the `check.md` files do. Run from the repository root. Python 3.10+ and PyYAML (`pip install -r requirements.txt`).

| Script | Called by | Does |
|---|---|---|
| [new_run.py](new_run.py) | you, to start a run | creates `runs/<run-id>/` with its `run.yaml` and an empty folder per stage |
| [sensitive_scan.py](sensitive_scan.py) | 03_test-data (its check) | fails on anything in test data that looks real; masks what it finds |
| [execute.py](execute.py) | 04_execution | runs the cases against the PayDesk release; `--verify` re-runs them for CI |
| [results_check.py](results_check.py) | 04_execution (its check) | one result per case, against the right release |
| [triage_check.py](triage_check.py) | 05_triage (its check) | every failure has a cause a person confirmed; sends script, data and environment causes back |
| [report.py](report.py) | 06_report | KPIs, results, defects and a go/no-go proposal, from the stage files; `--verify` for CI |
| [status.py](status.py) | anyone | each run's stages, read from disk |
| [links.py](links.py) | CI | every link and contract input resolves |
| [viz.py](viz.py) | you | draws the workspace as an interactive graph: `python _tools/links.py --graph graph.jsonl && python _tools/viz.py graph.jsonl` |

`qa_common.py` holds what the Hammerhead scripts share. `links.py` and `viz.py` come unchanged from [icm-architect](https://github.com/RinDig/icm-architect) by Jake Van Clief, under the MIT licence in [LICENSE-icm-architect](LICENSE-icm-architect).
