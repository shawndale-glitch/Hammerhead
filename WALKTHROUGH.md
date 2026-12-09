# Interview walkthrough

A 15-minute live demonstration that runs entirely from this repository. The production version of this pipeline is for a client, so I don't screen-share it; everything below shows the same method working on a fictional application and process.

## 1. The problem (2 min)

Open the [README](README.md#why-this-matters).

- Release testing gets handed to people who aren't QA specialists: analysts, writers, consultants. Tests drift toward what the app does, real data leaks into test files, and the go/no-go becomes a feeling.
- An agent can do most of the work. The question is whether the people accountable for the release can still see and sign every decision.
- Hammerhead's answer: no orchestration code. The folders are the program.

## 2. Orient like the agent does (3 min)

Open [AGENTS.md](AGENTS.md), then [CONTEXT.md](CONTEXT.md), then one contract, [stages/03_test-data/CONTEXT.md](stages/03_test-data/CONTEXT.md).

- `AGENTS.md` routes and holds nothing else: 29 lines. `CLAUDE.md` is one line pointing at it, so every agent reads the same file.
- A contract lists exact inputs, split into this run's and every run's, and what **not** to load. That list is the control surface: context selection is written down and reviewable, not left to the agent's judgment.
- Each contract ends in exactly one check, and says who or what performs it.

Then run:

```bash
python _tools/status.py
```

Status comes only from what exists on disk. A person opening the folders sees the same thing.

## 3. A run that stops (4 min)

Show the history of the data stage:

```bash
git log --oneline -- runs/example-001/03_test-data
git log -p --reverse --format="%n== %s" -- runs/example-001/03_test-data/check.md
```

- A supplier's real-looking name, email and phone were pasted into the test data. The scan failed and **masked** what it found, so the check file doesn't copy the data it caught.
- The next stage didn't start. Even if an agent ignored the contract, `execute.py` refuses to run.

Reproduce it live: add `contact: "ana@example.org"` to an invoice in `runs/example-002/03_test-data/data.yaml`, then

```bash
python _tools/sensitive_scan.py runs/example-002/03_test-data --write-check
python _tools/execute.py runs/example-002
python _tools/status.py runs/example-002
git checkout runs/example-002     # put it back
```

## 4. Finding a real defect (3 min)

Open [the 1.1.0 release notes](inputs/releases/paydesk-1.1.0.md), then [cases.yaml](runs/example-001/02_test-design/cases.yaml).

- Every case cites a path or node in the [process model](inputs/P2P-03/workflow.yaml), so the tests come from the process, not from the app.
- The €5,000 rule gets a case on each side of the boundary: €5,000.00 and €5,000.01.

```bash
python _tools/execute.py runs/example-001 --verify
```

TC-03 and TC-04 fail: the release has the limit at €50,000. Open [DEF-001](runs/example-001/05_triage/defects/DEF-001.md): it cites the rule it breaks, expected against actual, and the evidence rows. `--verify` is what CI runs: a committed result that can't be reproduced fails the build.

## 5. People decide (2 min)

Open [decision.md](runs/example-001/05_triage/decision.md) and the [report](runs/example-001/06_report/report.md).

- The agent drafts the defects and a recommendation against the go/no-go rule in [_shared/severity.yaml](_shared/severity.yaml). The business owner signs `decision:`; the agent never does.
- The report is generated from the stage files and checked in CI, so nobody can edit a no-go into a go by hand.
- [example-002](runs/example-002/06_report/report.md) closes the loop: the fix release, the same cases, a signed go.

## 6. Why not a framework (1 min)

[README: Why folders](README.md#why-folders-not-a-multi-agent-framework). Say where it loses: concurrency, automatic branching, and order that is only suggested. Then show how this repository covers the last one with scripted checks and CI.

## Questions I expect

**How would this run in a real programme?** The method (`stages/`, `_shared/`, `_templates/`) lives in the documentation repository and goes through merge requests like any other rule. The runs live in a separate repository with tighter access, because test evidence and its access rules are different. The contracts don't change: only the path to `runs/` does.

**What about a real application?** `execute.py` talks to PayDesk over HTTP. A real system needs its own step actions and a test environment; the contracts, checks and report stay the same.

**Isn't the agent just following a checklist?** Yes, and that is the point. The judgment calls, what to test, what the business means, whether to release, are made by named people, in files, before the next stage builds on them.

**Why not a test-management tool?** For a large QA team, use one. This is for teams that work in a docs-as-code repository already, and need every decision reviewable in a merge request.
