#!/usr/bin/env python3
"""Stage 05 check: is every failure classified and confirmed by a person, and where does the run go next?

Usage: python _tools/triage_check.py runs/<run> [--write-check]

Passes when every failed row in results.csv has exactly one entry in failures.yaml with a confirmed
cause from _shared/failure-causes.yaml, a person in confirmed_by, and, for a defect, a defect file.
Fails, naming the route, when any confirmed cause is script, data or environment: the release isn't
judged until those are fixed and the cases have run again.
With --write-check it writes 05_triage/check.md. Exit 1 on a fail.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import ROOT, load, rel, run_dir, write_check  # noqa: E402

BACK_TO = {"script": "02_test-design", "data": "03_test-data", "environment": "04_execution"}


def main() -> None:
    args = sys.argv[1:]
    write = "--write-check" in args
    args = [a for a in args if a != "--write-check"]
    if len(args) != 1:
        sys.exit(__doc__)
    run = run_dir(args[0])
    folder = run / "05_triage"
    causes = load(ROOT / "_shared" / "failure-causes.yaml")["causes"]
    with open(run / "04_execution" / "results.csv", encoding="utf-8") as f:
        failed = [r["case"] for r in csv.DictReader(f) if r["result"] == "fail"]
    entries = (load(folder / "failures.yaml").get("failures") or []) if (folder / "failures.yaml").is_file() else None

    problems, routes = [], []
    if entries is None:
        problems.append("- no `failures.yaml`: classify the failures first")
        entries = []
    by_case = {}
    for e in entries:
        by_case.setdefault(str(e.get("case")), []).append(e)
    for case in failed:
        found = by_case.get(case, [])
        if len(found) != 1:
            problems.append(f"- {case}: {'no entry' if not found else f'{len(found)} entries'} in failures.yaml")
            continue
        e = found[0]
        cause = str(e.get("confirmed") or "").strip()
        if cause not in causes:
            problems.append(f"- {case}: no confirmed cause (proposed: {e.get('proposed') or 'none'})")
        elif not str(e.get("confirmed_by") or "").strip():
            problems.append(f"- {case}: cause '{cause}' has no person in confirmed_by")
        elif cause == "defect":
            d = str(e.get("defect") or "").strip()
            if not d or not (folder / "defects" / f"{d}.md").is_file():
                problems.append(f"- {case}: confirmed defect but no file at `defects/{d or 'DEF-nnn'}.md`")
        else:
            routes.append((case, cause))
    problems += [f"- {c}: in failures.yaml but it didn't fail" for c in by_case if c not in failed]

    if problems:
        verdict = f"fail: triage incomplete ({len(problems)} problem{'s' if len(problems) > 1 else ''})"
        details = problems
    elif routes:
        stages = sorted({BACK_TO[c] for _, c in routes})
        verdict = f"fail: not a release defect, back to {' and '.join(stages)}"
        details = [f"- {case}: {cause}. Route: {causes[cause]['route']}" for case, cause in routes]
        details += ["", "The release is judged only once these cases have run again and every failure left is a defect."]
    else:
        defects = sorted({str(by_case[c][0]["defect"]) for c in failed})
        verdict = "pass"
        details = [f"{len(failed)} failed case(s), each confirmed by a person as a release defect: "
                   f"{', '.join(defects)}." if failed else "No failed cases: nothing to classify."]
    if write:
        write_check(folder, verdict, "_tools/triage_check.py", details)
    print(f"{rel(folder)}: {verdict}")
    for line in details:
        if line.startswith("- "):
            print("  " + line[2:])
    sys.exit(0 if verdict == "pass" else 1)


if __name__ == "__main__":
    main()
