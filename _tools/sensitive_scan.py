#!/usr/bin/env python3
"""Stage 03 check: fail if test data holds anything that looks like real personal or account data.

Usage: python _tools/sensitive_scan.py runs/<run>/03_test-data [--write-check]

Reads the patterns in _shared/sensitive-data.yaml and scans every file in the folder except check.md.
Supplier names must start with an allowed prefix. Prints each match by file, line and kind; the
matched value itself is masked, so the check file never copies the data it found.
With --write-check it writes check.md in that folder. Exit 1 on any match.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import ROOT, load, rel, write_check  # noqa: E402


def mask(value: str) -> str:
    return value[:2] + "*" * max(len(value) - 2, 3)


def scan(folder: Path) -> tuple[list[str], int]:
    rules = load(ROOT / "_shared" / "sensitive-data.yaml")
    patterns = {k: re.compile(v) for k, v in rules["patterns"].items()}
    prefixes = tuple(rules.get("allowed_supplier_prefixes", []))
    findings, scanned = [], 0
    for f in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != "check.md"):
        scanned += 1
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            text = line.split("#", 1)[0] if f.suffix in (".yaml", ".yml") else line
            for kind, rx in patterns.items():
                for m in rx.finditer(text):
                    findings.append(f"- `{f.name}` line {n}: {kind} `{mask(m.group(0))}`")
            m = re.search(r"supplier:\s*\"?([^\",}]+)", text)
            if m and prefixes and not m.group(1).strip().startswith(prefixes):
                findings.append(f"- `{f.name}` line {n}: supplier name `{mask(m.group(1).strip())}` "
                                f"doesn't start with {', '.join(prefixes)}")
    return findings, scanned


def main() -> None:
    args = sys.argv[1:]
    write = "--write-check" in args
    args = [a for a in args if a != "--write-check"]
    if len(args) != 1:
        sys.exit(__doc__)
    folder = Path(args[0]).resolve()
    if not folder.is_dir():
        sys.exit(f"no folder at {args[0]}")
    findings, scanned = scan(folder)
    if findings:
        verdict = f"fail: {len(findings)} sensitive match{'es' if len(findings) > 1 else ''} in test data"
        details = ["Fix the data, not the rules, and run the scan again. Values are masked.", ""] + findings
    else:
        verdict = "pass"
        details = [f"Scanned {scanned} file(s) against `_shared/sensitive-data.yaml`. No matches."]
    if write:
        write_check(folder, verdict, "_tools/sensitive_scan.py", details)
    print(f"{rel(folder)}: {verdict}")
    for line in findings:
        print("  " + line[2:])
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
