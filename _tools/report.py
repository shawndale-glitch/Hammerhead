#!/usr/bin/env python3
"""Stage 06: generate the run report from the stage files. Never edit the report by hand.

Usage: python _tools/report.py runs/<run> [--verify]

Reads run.yaml, every stage's check.md, results.csv, failures.yaml, the defects and, once signed,
06_report/decision.md. Writes 06_report/report.md with:
  - a go/no-go PROPOSAL from the rule in _shared/criticality-matrix.yaml, and the signed decision if any
  - KPIs: cases passed, by criticality; model paths covered; failures by cause; open defects by
    criticality; and what changed since the run named in compare_with
  - every result, every defect, and links to the sources
--verify regenerates it and compares with the committed file. Exit 1 on a difference.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import ROOT, STAGES, load, read_check, rel, run_dir  # noqa: E402

import yaml  # noqa: E402  (qa_common already checked it is installed)

LEVELS = ["blocking", "high", "medium", "low"]


def field(text: str, name: str) -> str:
    m = re.search(rf"^{name}:\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def check_by(folder: Path) -> str:
    f = folder / "check.md"
    return field(f.read_text(encoding="utf-8"), "by") if f.is_file() else ""


def results(run: Path) -> list[dict]:
    with open(run / "04_execution" / "results.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def defects(run: Path) -> list[dict]:
    out = []
    for f in sorted((run / "05_triage" / "defects").glob("DEF-*.md")):
        front, _, body = f.read_text(encoding="utf-8")[3:].partition("\n---")
        meta = yaml.safe_load(front) or {}
        title = re.search(r"^# (.+)$", body, re.M)
        meta["title"] = title.group(1).split(" - ", 1)[-1] if title else f.stem
        meta["file"] = f.name
        out.append(meta)
    return out


def proposal(open_defs: list[dict]) -> tuple[str, str]:
    blocking = [d["id"] for d in open_defs if d.get("criticality") == "blocking"]
    high = [d["id"] for d in open_defs if d.get("criticality") == "high"]
    if blocking:
        return "no-go", f"{', '.join(blocking)} {'is' if len(blocking) == 1 else 'are'} blocking and open."
    if high:
        return "go only with acceptance", f"{', '.join(high)} {'is' if len(high) == 1 else 'are'} high: the business owner must accept {'it' if len(high) == 1 else 'them'} expressly."
    return "go", "No blocking or high defect is open."


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "0/0"


def render(run: Path) -> str:
    meta = load(run / "run.yaml")
    rows = results(run)
    defs = defects(run)
    open_defs = [d for d in defs if d.get("status") == "open"]
    failures = load(run / "05_triage" / "failures.yaml").get("failures") or [] \
        if (run / "05_triage" / "failures.yaml").is_file() else []
    prop, why = proposal(open_defs)

    dec_file = run / "06_report" / "decision.md"
    dec_text = dec_file.read_text(encoding="utf-8") if dec_file.is_file() else ""
    decision, signed = field(dec_text, "decision"), field(dec_text, "signed")
    if not decision or "{" in decision or not signed or "{" in signed:
        decision_line = "**Decision:** awaiting the business owner's signature in `decision.md`"
    else:
        decision_line = f"**Decision: {decision.upper()}**, signed by {signed}"

    passed = sum(r["result"] == "pass" for r in rows)
    feature = (ROOT / "inputs" / str(meta["process"]) / "scenarios.feature").read_text(encoding="utf-8")
    paths = sorted(set(re.findall(r"@(path-\d+)", feature)))
    covered = sorted({c for r in rows for c in r["covers"].split() if c in paths})
    causes = Counter(str(f.get("confirmed") or "unconfirmed") for f in failures)

    lines = [f"# Run report - {meta['id']}", "",
             f"{meta['app']} {meta['release']} against process {meta['process']} · run created {meta['created']}", "",
             f"**Proposal: {prop.upper()}.** {why} (Rule: `_shared/criticality-matrix.yaml`.)", "",
             decision_line, "",
             "## KPIs", "", "| Measure | Value |", "|---|---|",
             f"| Cases passed | {pct(passed, len(rows))} |"]
    for lvl in LEVELS:
        of = [r for r in rows if r["criticality"] == lvl]
        if of:
            lines.append(f"| Cases passed, {lvl} | {pct(sum(r['result'] == 'pass' for r in of), len(of))} |")
    missing = [p for p in paths if p not in covered]
    lines.append(f"| Model paths covered | {pct(len(covered), len(paths))}"
                 + (f"; not covered: {', '.join(missing)} (see scope)" if missing else "") + " |")
    lines.append("| Failures by confirmed cause | "
                 + (", ".join(f"{k}: {v}" for k, v in sorted(causes.items())) if causes else "none") + " |")
    by_level = Counter(str(d.get("criticality")) for d in open_defs)
    lines.append("| Open defects | " + (", ".join(f"{lvl}: {by_level[lvl]}" for lvl in LEVELS if by_level[lvl])
                                       or "none") + " |")

    prev_id = str(meta.get("compare_with") or "").strip()
    if prev_id:
        prev_run = ROOT / "runs" / prev_id
        prev_meta = load(prev_run / "run.yaml")
        before = {r["case"]: r["result"] for r in results(prev_run)}
        changed = [f"{r['case']} {before[r['case']]} → {r['result']}" for r in rows
                   if r["case"] in before and before[r["case"]] != r["result"]]
        new = [r["case"] for r in rows if r["case"] not in before]
        lines.append(f"| Since {prev_id} ({prev_meta['app']} {prev_meta['release']}) | "
                     + ("; ".join(changed) if changed else "no result changed")
                     + (f"; new cases: {', '.join(new)}" if new else "") + " |")

    lines += ["", "## Checks", "", "| Stage | Verdict | Checked by |", "|---|---|---|"]
    for s in STAGES[:-1]:
        lines.append(f"| {s} | {read_check(run / s) or 'not checked'} | {check_by(run / s)} |")
    lines += ["", "## Results", "", "| Case | Criticality | Covers | Result | Detail |", "|---|---|---|---|---|"]
    for r in rows:
        res = "pass" if r["result"] == "pass" else "**FAIL**"
        lines.append(f"| {r['case']} {r['title']} | {r['criticality']} | {r['covers']} | {res} | {r['detail']} |")
    lines += ["", "## Defects", ""]
    if defs:
        lines += ["| Defect | Criticality | Status | Cases |", "|---|---|---|---|"]
        for d in sorted(defs, key=lambda d: (LEVELS.index(d.get("criticality", "low")), d["id"])):
            lines.append(f"| [{d['id']}](../05_triage/defects/{d['file']}) {d['title']} | {d.get('criticality')} "
                         f"| {d.get('status')} | {', '.join(map(str, d.get('cases', [])))} |")
    else:
        lines.append("None.")
    lines += ["", "## Sources", "",
              "- Scope: [01_scope/scope.md](../01_scope/scope.md)",
              "- Cases: [02_test-design/cases.yaml](../02_test-design/cases.yaml)",
              "- Results: [04_execution/results.csv](../04_execution/results.csv)",
              "- Failure causes: [05_triage/failures.yaml](../05_triage/failures.yaml)",
              "- Decision: [decision.md](decision.md)", "",
              "*Generated by `_tools/report.py` from the stage files. To change it, change the source file and run the script again.*"]
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    verify = "--verify" in args
    args = [a for a in args if a != "--verify"]
    if len(args) != 1:
        sys.exit(__doc__)
    run = run_dir(args[0])
    target = run / "06_report" / "report.md"
    fresh = render(run)
    if verify:
        if not target.is_file() or target.read_text(encoding="utf-8") != fresh:
            print(f"{rel(target)}: out of date or edited by hand. Run _tools/report.py again.")
            sys.exit(1)
        print(f"{rel(target)}: matches its sources")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(fresh, encoding="utf-8")
    print(f"{rel(target)}: written")


if __name__ == "__main__":
    main()
