#!/usr/bin/env python3
"""Stage 04: run a run's test cases against the PayDesk release it names.

Usage: python _tools/execute.py runs/<run> [--verify]

Starts PayDesk in-process at the release in run.yaml. For each case in cases.yaml, in order: resets
the app, creates the case's invoice from data.yaml, runs each step and compares the HTTP code with
`expect`, then compares the invoice's final status. Writes 04_execution/results.csv, one row per case.

--verify runs everything again and compares with the committed results.csv instead of writing it.
CI uses it, so a result that can't be reproduced fails the build. Exit 1 on a difference.
A failed case is not an error here: it is a finding for triage. Refuses to run until 03_test-data's
check says pass, so real-looking data never reaches the application.
"""
from __future__ import annotations

import csv
import io
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import ROOT, load, passed, read_check, rel, run_dir  # noqa: E402

sys.path.insert(0, str(ROOT / "app"))
import paydesk  # noqa: E402

FIELDS = ["case", "title", "criticality", "covers", "result", "detail", "release"]
ACTIONS = {"approve": "approval", "pay": "payment", "return": "return", "cost-centre": "cost-centre", "note": "notes"}


def call(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, dict, str]:
    data = json.dumps(body or {}).encode() if method == "POST" else None
    req = urllib.request.Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read() or b"{}"), r.headers.get("X-App-Version", "")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}"), e.headers.get("X-App-Version", "")


def run_case(base: str, case: dict, data: dict) -> tuple[str, str, str]:
    """Returns (result, detail, release)."""
    key = case.get("invoice")
    if key not in data:
        return "fail", f"no invoice '{key}' in test data", ""
    call(base, "POST", "/api/reset")
    code, inv, release = call(base, "POST", "/api/invoices", data[key])
    if code != 201:
        return "fail", f"could not create invoice '{key}': HTTP {code}", release
    num = inv["number"]
    for n, step in enumerate(case.get("steps", []), 1):
        action = step["do"]
        if action not in ACTIONS:
            return "fail", f"step {n}: unknown action '{action}'", release
        body = {k: v for k, v in step.items() if k not in ("do", "expect")}
        code, resp, release = call(base, "POST", f"/api/invoices/{num}/{ACTIONS[action]}", body)
        if code != step.get("expect", 200):
            said = f" ({resp['error']})" if resp.get("error") else ""
            return "fail", f"step {n} {action}: expected HTTP {step.get('expect', 200)}, got {code}{said}", release
    if "final_status" in case:
        _, inv, release = call(base, "GET", f"/api/invoices/{num}")
        if inv.get("status") != case["final_status"]:
            return "fail", f"final status: expected {case['final_status']}, got {inv.get('status')}", release
    return "pass", "", release


def execute(run: Path) -> str:
    meta = load(run / "run.yaml")
    cases = load(run / "02_test-design" / "cases.yaml").get("cases", [])
    data = load(run / "03_test-data" / "data.yaml").get("invoices", {})
    srv, base = paydesk.start(str(meta["release"]))
    out = io.StringIO()
    w = csv.DictWriter(out, FIELDS, lineterminator="\n")
    w.writeheader()
    try:
        for case in cases:
            result, detail, release = run_case(base, case, data)
            w.writerow({"case": case["id"], "title": case.get("title", ""), "criticality": case.get("criticality", ""),
                        "covers": " ".join(map(str, case.get("covers", []))), "result": result,
                        "detail": detail, "release": release})
    finally:
        srv.shutdown()
    return out.getvalue()


def main() -> None:
    args = sys.argv[1:]
    verify = "--verify" in args
    args = [a for a in args if a != "--verify"]
    if len(args) != 1:
        sys.exit(__doc__)
    run = run_dir(args[0])
    if not passed(run / "03_test-data"):
        # The contract already says stop; the script refuses too, so skipping the contract can't skip the check.
        sys.exit(f"refused: 03_test-data has not passed its check ({read_check(run / '03_test-data') or 'no check yet'})")
    target = run / "04_execution" / "results.csv"
    fresh = execute(run)
    rows = list(csv.DictReader(io.StringIO(fresh)))
    summary = f"{sum(r['result'] == 'pass' for r in rows)} passed, {sum(r['result'] == 'fail' for r in rows)} failed"
    if verify:
        old = target.read_text(encoding="utf-8") if target.is_file() else ""
        if old != fresh:
            print(f"{rel(target)}: DIFFERS from a fresh run ({summary}). Re-run without --verify and review.")
            sys.exit(1)
        print(f"{rel(target)}: reproduced ({summary})")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(fresh, encoding="utf-8")
    print(f"{rel(target)}: {summary}")
    for r in rows:
        if r["result"] == "fail":
            print(f"  {r['case']} {r['title']}: {r['detail']}")


if __name__ == "__main__":
    main()
