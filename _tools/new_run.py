#!/usr/bin/env python3
"""Start a run: copy _templates/run/run.yaml to runs/<run-id>/ with its id, release and date filled in.

Each stage folder starts empty: a stage copies its own template from _templates/run/ when it starts,
so status.py shows a stage as started only once someone has started it.

Usage: python _tools/new_run.py <run-id> --release <x.y.z>

Refuses to overwrite an existing run and an unknown release. Then go to stages/01_scope/CONTEXT.md.
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import ROOT, STAGES, rel  # noqa: E402

sys.path.insert(0, str(ROOT / "app"))
from paydesk import RELEASES  # noqa: E402


def main() -> None:
    args = sys.argv[1:]
    if len(args) != 3 or args[1] != "--release" or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args[0]):
        sys.exit(__doc__)
    run_id, release = args[0], args[2]
    if release not in RELEASES:
        sys.exit(f"unknown release {release}: one of {', '.join(RELEASES)}")
    target = ROOT / "runs" / run_id
    if target.exists():
        sys.exit(f"{rel(target)} already exists")
    target.mkdir(parents=True)
    text = (ROOT / "_templates" / "run" / "run.yaml").read_text(encoding="utf-8")
    text = text.replace("{run-id}", run_id).replace("{x.y.z}", release).replace("{date}", date.today().isoformat())
    (target / "run.yaml").write_text(text, encoding="utf-8")
    for s in STAGES:
        (target / s).mkdir()
    print(f"{rel(target)}: created for PayDesk {release}. Next: stages/01_scope/CONTEXT.md")


if __name__ == "__main__":
    main()
