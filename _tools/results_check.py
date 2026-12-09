#!/usr/bin/env python3
"""Stage 04 check: is the execution complete? (Not: did the cases pass.)

Usage: python _tools/results_check.py runs/<run> [--write-check]

Passes when every case in cases.yaml has exactly one row in results.csv, every row is pass or fail,
and every row was recorded against the release named in run.yaml.
With --write-check it writes 04_execution/check.md. Exit 1 on a fail.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import load, rel, run_dir, write_check  # noqa: E402


def main() -> None:
    args = sys.argv[1:]
    write = "--write-check" in args
    args = [a for a in args if a != "--write-check"]
    if len(args) != 1:
        sys.exit(__doc__)
    run = run_dir(args[0])
    folder = run / "04_execution"
    release = str(load(run / "run.yaml")["release"])
    cases = [c["id"] for c in load(run / "02_test-design" / "cases.yaml").get("cases", [])]
    problems, rows = [], []
    results = folder / "results.csv"
    if not results.is_file():
        problems.append("- no `results.csv`: run `_tools/execute.py` first")
    else:
        with open(results, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        seen = Counter(r["case"] for r in rows)
        problems += [f"- {c}: no result" for c in cases if seen[c] == 0]
        problems += [f"- {c}: {n} results" for c, n in seen.items() if n > 1]
        problems += [f"- {c}: not in cases.yaml" for c in seen if c not in cases]
        problems += [f"- {r['case']}: result is '{r['result']}'" for r in rows if r["result"] not in ("pass", "fail")]
        problems += [f"- {r['case']}: recorded against {r['release'] or 'no release'}, not {release}"
                     for r in rows if r["release"] != release]
    if problems:
        verdict = f"fail: execution incomplete ({len(problems)} problem{'s' if len(problems) > 1 else ''})"
        details = problems
    else:
        failed = [r["case"] for r in rows if r["result"] == "fail"]
        verdict = "pass"
        details = [f"{len(cases)} cases, one result each, all against PayDesk {release}.",
                   f"{len(cases) - len(failed)} passed, {len(failed)} failed{': ' + ', '.join(failed) if failed else ''}.",
                   "Failed cases go to triage. This check confirms the run is complete, not that the release is good."]
    if write:
        write_check(folder, verdict, "_tools/results_check.py", details)
    print(f"{rel(folder)}: {verdict}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
