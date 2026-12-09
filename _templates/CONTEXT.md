# _templates - blank starters

New work is a copy, never a blank page.

| Template | Becomes | Copied by |
|---|---|---|
| [run/run.yaml](run/run.yaml) | `runs/<run-id>/run.yaml` | `python _tools/new_run.py <run-id> --release <x.y.z>` |
| [run/](run/) `<stage>/` files | that stage's first draft in the run | each stage, when it starts |
| [defect.md](defect.md) | `runs/<run-id>/05_triage/defects/DEF-nnn.md` | the triage stage, one copy per defect |
