#!/usr/bin/env python3
"""Where is each run? Read purely from what exists on disk.

Usage: python _tools/status.py [runs/<run> ...]

For each run (all runs when none is named), prints each stage as one of:
  pass            output exists and check.md starts with pass
  FAIL: <why>     check.md starts with fail: the run is stopped here
  in progress     a copied template, still holding {placeholders}
  waiting         output exists, no check yet: someone has to check it
  not started     no output yet
and the next action. Standard library plus PyYAML.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import ROOT, STAGES, load, read_check, rel, run_dir  # noqa: E402

CHECKER = {"01_scope": "the PM", "02_test-design": "the process SME", "03_test-data": "_tools/sensitive_scan.py",
           "04_execution": "_tools/results_check.py",
           "05_triage": "a person confirming each cause, then _tools/triage_check.py", "06_report": "the business owner"}


PLACEHOLDER = re.compile(r"\{[A-Za-z][A-Za-z0-9 .|/,-]*\}")  # a template's {blank}, never filled-in YAML


def outputs(folder: Path) -> list[Path]:
    return [p for p in folder.rglob("*") if p.is_file() and p.name not in ("check.md", ".gitkeep")] if folder.is_dir() else []


def unfilled(files: list[Path]) -> bool:
    return any(PLACEHOLDER.search(f.read_text(encoding="utf-8", errors="replace")) for f in files)


def status(run: Path) -> list[str]:
    meta = load(run / "run.yaml")
    out = [f"{meta.get('id')}  ({meta.get('app')} {meta.get('release')})"]
    nxt = None
    for s in STAGES:
        folder, verdict = run / s, read_check(run / s)
        if verdict and verdict.startswith("pass"):
            state = "pass"
        elif verdict and verdict.startswith("fail"):
            state = verdict.upper()[:4] + verdict[4:]
            if "back to " in verdict:
                target = verdict.split("back to ", 1)[1]
                nxt = nxt or f"go back to {target}, then run 04_execution and 05_triage again"
            else:
                nxt = nxt or f"stopped at {s}: fix its output, then {CHECKER[s]} checks it again"
        elif outputs(folder) and unfilled(outputs(folder)):
            state = "in progress"
            nxt = nxt or f"{s} has blanks still to fill (stages/{s}/CONTEXT.md)"
        elif outputs(folder):
            state = "waiting"
            nxt = nxt or f"{s} waits for its check by {CHECKER[s]}"
        else:
            state = "not started"
            nxt = nxt or f"start {s} (stages/{s}/CONTEXT.md)"
        out.append(f"  {s:<15} {state}")
    out.append(f"  next: {nxt or 'done: the report has passed its check'}")
    return out


def main() -> None:
    runs = [run_dir(a) for a in sys.argv[1:]] or sorted(
        p for p in (ROOT / "runs").iterdir() if (p / "run.yaml").is_file())
    if not runs:
        print(f"no runs in {rel(ROOT / 'runs')}: start one with _tools/new_run.py")
    for r in runs:
        print("\n".join(status(r)))


if __name__ == "__main__":
    main()
