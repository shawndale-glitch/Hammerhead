# Hammerhead 🦈

**A QA pipeline that is only folders and markdown. One agent runs six numbered stages, every stage ends at a check, and nothing moves on until the check passes. Every failure is classified before the business sees it, and the run ends in a report that proposes a go/no-go for the business owner to sign.**

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/shawndale-glitch/Hammerhead?quickstart=1)

This project explores one question:

> Can a team that isn't made up of QA specialists run release testing with an AI agent, and still see, check and sign every decision it makes?

Hammerhead tests releases of **PayDesk**, a small fictional accounts-payable app, against **P2P-03**, an invoice-approval process drawn in FigJam and published by [figjam-process-pipeline](https://github.com/shawndale-glitch/figjam-process-pipeline). There is no orchestration code and no agent framework. The repository's structure is the program: numbered folders set the order, each folder's `CONTEXT.md` tells the agent what to read and write, and each stage's `check.md` says whether the run may go on.

| If you have… | Read |
|---|---|
| 30 seconds | This page, down to [Why this matters](#why-this-matters) |
| 5 minutes | [The no-go report](runs/example-001/06_report/report.md), the [defect](runs/example-001/05_triage/defects/DEF-001.md) and the [triage contract](stages/05_triage/CONTEXT.md) that keeps broken tests out of it |
| 20 minutes | [AGENTS.md](AGENTS.md), then every `CONTEXT.md` in [stages/](CONTEXT.md) in order, and the [commit history](https://github.com/shawndale-glitch/Hammerhead/commits/main) of both runs |
| An interview slot | The [walkthrough](WALKTHROUGH.md): a 15-minute live demo of this repository |

## What this demonstrates

- **Folder structure as agent architecture** ([ICM](https://arxiv.org/abs/2603.16021)): one agent, routed by a 30-line [AGENTS.md](AGENTS.md), loading only the files a stage names
- **Stage contracts** that list exact inputs, what not to load, numbered steps, one output and one check
- **Checks that stop the run**: a script or a named person writes `check.md`, and the first line, `pass` or `fail: <why>`, decides whether the next stage starts
- **The agent drafts, people decide**: the PM agrees the scope, the process SME the cases, a person confirms each failure's cause, the business owner signs the go/no-go. No agent signs a person's check.
- **No failure reaches the business unclassified**: each one is a real defect, a broken script, a data problem or an environment problem. Only defects reach the report; the rest send the run back to the stage that can fix them.
- **One criticality matrix** (blocking, high, medium, low) for cases and defects, with the go/no-go rule: no-go while a blocking defect is open, a high one only with the business owner's express acceptance
- **Synthetic test data, enforced**: a scan fails on anything that looks like a real name, email, phone or account number, masks what it found, and the execution script refuses to run until it passes
- **The expected result comes from the requirement, never from the code**: every case cites a path or node ID in `workflow.yaml`
- **Evidence that reproduces**: CI runs every committed case again and fails if any result differs
- **A report with KPIs, generated, never assembled**: pass rate by criticality, model coverage, failures by cause, open defects, and what changed since the previous release
- **Status read from disk**: `python _tools/status.py` reports every run from what exists, and so can a person opening the folders
- **Factory and product kept apart**: the method in `stages/`, `_shared/` and `_templates/`; each run's output in `runs/<run>/`

## How it works

```mermaid
flowchart LR
  S1[01 scope] --> C1{{PM}}
  C1 --> S2[02 test design] --> C2{{process SME}}
  C2 --> S3[03 test data] --> C3{{sensitive_scan.py}}
  C3 --> S4[04 execution] --> C4{{results_check.py}}
  C4 --> S5[05 triage: classify failures] --> C5{{person confirms causes}}
  C5 --> S6[06 report: proposes go/no-go] --> C6{{business owner signs}}
  C3 -. fail: run stops .-> S3
  C5 -. broken script .-> S2
  C5 -. data .-> S3
  C5 -. environment .-> S4
```

```text
.
├── AGENTS.md          L0  where am I, where do I go (CLAUDE.md just points here)
├── CONTEXT.md         L1  the pipeline on one screen
├── stages/            L2  one contract per stage: inputs, process, output, check
├── _shared/           L3  the factory: QA rules, criticality matrix, failure causes, sensitive-data patterns
├── inputs/            L3  the process model (workflow.yaml, scenarios.feature) and release notes
├── _templates/            a new run, defect or decision is a copy, never a blank page
├── _tools/                the scripts stages call, and the checks CI runs
├── app/                   PayDesk, the application under test (releases 1.0.0, 1.1.0, 1.1.1)
└── runs/              L4  the product: one folder per run, one subfolder per stage
```

A stage reads its contract, the reference files it names and the previous stage's output: a few thousand tokens, never the whole repository. That is what makes each step cheap, auditable and easy to correct: every handoff is a file a person can open and edit before the next stage builds on it.

## Why this matters

Release testing for business software usually sits with a small QA team, or with nobody. When a programme hands it to business analysts, writers or consultants instead, three things go wrong: tests get written from what the application does rather than what the process says, real customer data ends up in test files, and the go/no-go becomes a feeling rather than a rule.

An AI agent can do much of the work, but an agent built on a framework hides its reasoning in code and logs that these teams can't read. Hammerhead keeps everything in files they can:

- **what to test** is a table the PM edits
- **what each test expects** is a sentence the SME checks against the process model
- **what data is allowed** is a rule file, enforced by a script
- **what happened** is a CSV anyone can open, reproduced by CI
- **whether to release** is a rule the business owner applies and signs

## Example

Two runs are committed, and the git history shows them stage by stage.

**[example-001](runs/example-001/06_report/report.md): PayDesk 1.1.0, no-go.** Release 1.1.0 adds payment scheduling. The test data first fails the scan, because a supplier's real-looking name, email and phone were pasted in, and the run stops there:

```text
example-001  (PayDesk 1.1.0)
  01_scope        pass
  02_test-design  pass
  03_test-data    FAIL: 3 sensitive matches in test data
  04_execution    not started
  next: stopped at 03_test-data: fix its output, then _tools/sensitive_scan.py checks it again
```

With synthetic data in place, the seven cases run. Two fail: unapproved invoices of €5,000.01 and €6,120 can both be scheduled for payment. A person confirms both as release defects, because the cases follow the model's rule that anything over €5,000 needs the Finance Manager's approval; the release had the limit at €50,000. [DEF-001](runs/example-001/05_triage/defects/DEF-001.md) is blocking, the report proposes a no-go, and the business owner signs it.

**[example-002](runs/example-002/06_report/report.md): PayDesk 1.1.1, go.** The fix release runs the same cases plus TC-08, a new one for the approved side of the limit. TC-08 fails, but triage shows the test was wrong, not the release: it expected an approved invoice to stay `approved`, where the model sends it on to payment. The failure is confirmed as a broken script, and the run goes back to test design instead of reaching the business:

```text
example-002  (PayDesk 1.1.1)
  05_triage       FAIL: not a release defect, back to 02_test-design
  next: go back to 02_test-design, then run 04_execution and 05_triage again
```

With the case fixed and rechecked, all eight pass. The report shows TC-03 and TC-04 moving from fail to pass since example-001, proposes a go, and the business owner signs it.

## Why folders, not a multi-agent framework

The method is the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) (Van Clief & McDermott), scaffolded with [icm-architect](https://github.com/RinDig/icm-architect). Its argument is that for sequential work with a human check at each step, one agent reading the right files at the right time does what a multi-agent framework does, and leaves a trail people can read.

What that buys here:

- **Transparency.** Status is what exists on disk. Nobody needs a dashboard to know where a run is.
- **Correction at the cheapest point.** Every handoff is a file, so the PM fixes the scope before 20 cases are written from it.
- **Small context per step.** A stage loads its contract and inputs, not a 40,000-token everything-prompt.
- **No lock-in.** Markdown and YAML; `AGENTS.md` works in Claude Code, Codex, Copilot, Gemini CLI and others.

Where it loses, and what this repository does about it:

- **ICM only suggests the order.** An agent could skip a contract. So the checks that matter are also code: `execute.py` refuses to run until the data scan passes, and CI re-runs every result and every report.
- **It isn't built for concurrency.** Many testers running many releases at once, or branching automatically mid-run, needs a real orchestrator or test-management tool. This is for sequential, checked, repeatable runs.
- **A person's check is only as good as the person.** The contract can name who signs; it can't make them read. The git history at least shows who signed what, and when.

## Try it

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python _tools/status.py                                # where every run stands, from disk
python _tools/execute.py runs/example-001 --verify     # re-run 1.1.0's cases: the same two fail
python _tools/links.py                                 # every link and contract input resolves
```

To run the pipeline yourself, open the repository in an agent (Claude Code, Codex, Copilot…) and say *"start a new run for PayDesk 1.1.0"*. It reads `AGENTS.md`, creates the run with `_tools/new_run.py`, and works stage by stage, stopping at each check for you to sign.

To see the workspace as a graph: `python _tools/links.py --graph graph.jsonl && python _tools/viz.py graph.jsonl`, then open `viz.html`.

CI runs the link check, the data scan, every execution again and every report again on each push. See [`.github/workflows/checks.yml`](.github/workflows/checks.yml).

## Part of a set

| Project | Turns | Into |
|---|---|---|
| [Megamouth](https://github.com/shawndale-glitch/megamouth) | SOP sheets, diagrams, recordings | one provenance-tracked spec |
| [figjam-process-pipeline](https://github.com/shawndale-glitch/figjam-process-pipeline) | a FigJam process board | a versioned `workflow.yaml` and test scenarios |
| **Hammerhead** | a process model and a release | test cases, results, defects and a signed go/no-go |
| [DEMOShark](https://github.com/shawndale-glitch/demoshark) | one spec | narrated video, decks and guides, tested against the app |

Together they treat documentation as a tested system: each output is checked against the source it claims to describe.

## Credits

ICM is by Van Clief & McDermott ([paper](https://arxiv.org/abs/2603.16021), MIT-licensed). `_tools/links.py` and `_tools/viz.py` are copied unchanged from [icm-architect](https://github.com/RinDig/icm-architect) under its [MIT licence](_tools/LICENSE-icm-architect). PayDesk and its suppliers are fictional, and every sign-off except the QA lead's is by a demo persona.

The rest is © 2026 Shawn Dale, published for reading and reference: see [LICENSE](LICENSE).
