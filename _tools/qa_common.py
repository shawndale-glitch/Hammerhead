"""Helpers the Hammerhead scripts share: paths, YAML loading and check.md files."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:  # the one dependency
    sys.exit("PyYAML is missing: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
STAGES = ["01_scope", "02_test-design", "03_test-data", "04_execution", "05_triage", "06_report"]


def load(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def run_dir(arg: str) -> Path:
    """Accept runs/<id>, a path, or a bare run id."""
    p = Path(arg)
    for cand in (p, ROOT / p, ROOT / "runs" / arg):
        if (cand / "run.yaml").is_file():
            return cand.resolve()
    sys.exit(f"no run at {arg}: expected a folder holding run.yaml")


def read_check(folder: Path) -> str | None:
    """The first line of folder/check.md, or None when there is no check yet."""
    f = folder / "check.md"
    if not f.is_file():
        return None
    lines = f.read_text(encoding="utf-8").splitlines()
    return lines[0].strip() if lines else ""


def passed(folder: Path) -> bool:
    return (read_check(folder) or "").startswith("pass")


def write_check(folder: Path, verdict: str, by: str, details: list[str]) -> None:
    """Write folder/check.md: the verdict line, who checked, when, then details."""
    body = [verdict, f"by: {by}, {date.today().isoformat()}", ""] + details
    (folder / "check.md").write_text("\n".join(body).rstrip() + "\n", encoding="utf-8")


def rel(p: Path) -> str:
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()
