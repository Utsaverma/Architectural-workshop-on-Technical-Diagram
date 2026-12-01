# Contributing: the spec-driven workflow for this repository

This repository delivers the architecture package described in [`assignment.md`](assignment.md). The work follows **Spec-Driven Development**: [GitHub Spec Kit](https://github.com/github/spec-kit) produces the specification, and the build runs as **bounded task plans** that the `task-pipeline` workflow can drive. The rules here apply [the constitution](.specify/memory/constitution.md) and never override it.

## 1. Sources of truth (in precedence order)

1. `Assignment Architectural Workshop on Technical Diagrams (1).docx`: the origin. Never edited.
2. [`assignment.md`](assignment.md): the requirement IDs, scope, defaults and Definition of Done.
3. [`.specify/memory/constitution.md`](.specify/memory/constitution.md): the non-negotiable principles.
4. `specs/001-smart-home-architecture/`: [spec](specs/001-smart-home-architecture/spec.md), [plan](specs/001-smart-home-architecture/plan.md), [research](specs/001-smart-home-architecture/research.md), [data model / catalogue](specs/001-smart-home-architecture/data-model.md), [contracts](specs/001-smart-home-architecture/contracts/diagram-contracts.md), [quickstart](specs/001-smart-home-architecture/quickstart.md), [tasks](specs/001-smart-home-architecture/tasks.md).
5. `plans/TASK-nn-*.md`: one bounded plan per task (context, write scope, steps, done-when, evidence).

A conflict between levels is a `spec-gap`: stop and fix the higher-level document first, in a `SPEC:` commit.

## 2. Workflow

```text
Spec Kit:  /speckit-constitution → /speckit-specify → (/speckit-clarify) → /speckit-plan
           → /speckit-tasks → (/speckit-analyze)
Build:     plans/TASK-nn  →  lane (worktree + task branch)  →  check-first build  →  gate
           →  review (+ security when the plan says so)  →  triage  →  evidence
           →  human sign-off  →  merge --no-ff into main  →  after-merge: tasks.md [X], status, log
```

- Re-run the Spec Kit skills (`.claude/skills/speckit-*`) when the requirements change. `/speckit-analyze` is the cross-artifact consistency check to run after editing the spec, plan or tasks.
- `/speckit-implement` is **not** used for the build. Task plans run one by one, by hand or through the pipeline (§10), so every merge gets a human sign-off.

## 3. Branches and commits

- Base branch: `main`. Task branch: `task/TASK-nn-<slug>`, exactly as in the plan's `- Branch:` line.
- Commit messages:
  - in a task: `TASK-nn: <type>(<scope>): <imperative summary, ≤72 chars, no trailing period>`. Types: `feat` (diagram/view), `test`, `docs`, `fix`, `refactor`, `chore`.
  - outside a task: `SPEC: …` (spec artifacts, constitution, assignment.md, contracts), `DOCS: …`, `CHORE: …` (status/log, tooling).
- Commit a diagram source, its render and its preview together. Never `--no-verify`, `--force` or `git stash` in a lane.
- Merges into `main`: `TASK-nn: chore(build): merge task/TASK-nn-<slug>` (`--no-ff`), only after the human's sign-off.

## 4. Task plans (`plans/TASK-nn-<slug>.md`)

Line 1 is `# TASK-nn: <title>`, followed by these machine-read lines (the gate and the pipeline parse them):

```text
- Depends on: TASK-01, TASK-02 (notes in parentheses are ignored)   | or: none
- Branch: task/TASK-nn-<slug>
- Tasks: T010–T016 (tasks.md items this plan owns; every tasks.md item belongs to exactly one plan)
```

Then the sections **Goal**, **Read only this context** (controlled context), **Write scope** (the only paths the task may change), **Steps (check-first)**, **Done when**, **Not in this task**, and **Evidence** (filled by the implementer before sign-off). Adding a plan means adding its row to `plans/_status.md` and claiming its `tasks.md` items. The gate enforces both.

## 5. Status file (`plans/_status.md`)

Written **only by the orchestrator, on `main`**, never from a lane. There is one row per plan (five columns: Item, Stage, Owner, Blockers, Last update). Stages: `not-started`, `in-progress`, `awaiting-human`, `done`.

## 6. Definition of Done (per task)

1. Every step of the plan is done and its **Done when** holds.
2. The commits are on the task branch, in the §3 format, touching only the plan's write scope.
3. Check-first proof: the new tests were seen **failing** before the view existed, recorded in Evidence with the command and UTC time.
4. `python3 scripts/verify.py` passes on the final commit, recorded with its UTC time.
5. The reviewer ran (and the security reviewer, when the plan says `Security-relevant: yes`). Every finding is fixed or explicitly accepted by the human.
6. The human inspected the diff and the renders and gave the sign-off (explain-back + merge). The decision is logged with its UTC time.
7. After the merge, on `main`: the plan's `tasks.md` items are marked `[X]`, the status row is `done`, and the log lines are appended.

The phase level follows `assignment.md` §12. The Build phase closes with `python3 scripts/verify.py --complete` (core) and then `--complete --bonus`.

## 7. The gate

```bash
python3 scripts/verify.py                       # every task, before sign-off and after merge
python3 scripts/verify.py --complete [--bonus]  # TASK-06, TASK-09, phase close
```

It runs these groups: structure (plans, status, tasks coverage), diagrams (Satisfies header, render stamp, preview page), scope (no class diagrams or application code), tests (`unittest`), render (`node_modules/.bin/mmdc`).

Once TASK-01 has merged, every lane (and the `main` checkout, after each merge that adds `package-lock.json` changes) runs `npm ci` once before its first gate run, because `node_modules/` is not committed. The human gave the go-ahead for this network use at 2026-12-01T09:57:02Z (log `20261201T095702Z-human-npm-run-go-ahead`). See [quickstart.md](specs/001-smart-home-architecture/quickstart.md). Fix the cause of a red gate. Never weaken a check to get green (Constitution III).

## 8. AI interaction log (`logs/ai-interactions.jsonl`)

One JSON object per line, appended **only on `main`** by the orchestrator. Lanes *return* their lines. This log is the source for the bonus "Prompts used" section (DEL-03).

| Key | Value |
|---|---|
| `id` | `<YYYYMMDDTHHMMSSZ>-<agent>-<TASK-nn or topic>` |
| `timestamp` | UTC ISO-8601 from `date -u +%Y-%m-%dT%H:%M:%SZ`. Never invented. |
| `stage` | `spec`, `build`, `review`, `bonus` or `qa` |
| `agent` | `main-agent`, `implementer`, `test-writer`, `reviewer`, `security-reviewer`, `orchestrator`, `human` |
| `task` | `TASK-nn` or `null` |
| `request` | the prompt or instruction, verbatim or summarised (mark summaries) |
| `suggestion` | what the AI produced or proposed |
| `human_decision` | the human's answer, quoted, with its source and UTC time, or `null` |
| `verification` | commands run and their real results |
| `limitation` | what did not work or was not verified, or `null` |
| `status` | `proposed`, `applied`, `rejected`, `deferred` or `escalated` (a pipeline step handed the decision to the human; the answer is its own `human` line) |
| `artifacts` | repository-relative paths |
| `parent_task` | optional: the ids of the lines this one follows from, comma-separated |

## 9. Roles and write scopes

| Role | Who | May write |
|---|---|---|
| implementer | the main agent or a lane agent | the plan's write scope plus its Evidence section |
| test-writer | probe agent | test files under `tests/` only |
| reviewer | read-only agent | nothing (report findings `FND-nn-mm`) |
| security-reviewer | read-only agent, for `Security-relevant: yes` plans | nothing (report findings `SEC-nn-mm`) |
| orchestrator | the driving session on `main` | `plans/_status.md`, `logs/`, `tasks.md` checkboxes after a merge |
| human | the user | everything; owns every sign-off, triage decision and spec change |

The reviewer checks a task against its plan, the contracts, the constitution and the `assignment.md` acceptance criteria. Review-only items (C3-g, S-i, D-g) are checked by hand here.

## 10. Running the task pipeline

The pipeline is the user's saved workflow: `~/.claude/workflows/task-pipeline.js`, documented in `~/.claude/workflows/task-pipeline.README.md`. Its args for this repository are in [`pipeline/task-pipeline.args.json`](pipeline/task-pipeline.args.json).

1. Fill `baseHead` (`git rev-parse main`) and keep `"mode": "plan"`. Run it once. It is read-only and reports the ready set and the lane plan (TASK-01 first).
2. `"mode": "run"` starts real work and needs the human's go-ahead, logged with its UTC time.
3. For every pause, the driving session asks the human, logs the answer (§8), sets `decisions[pauseId]` and `checkpoints`, and relaunches (see the README's pause/resume protocol).
4. While a run is active, the driving session makes no commits on `main`. Between runs it commits status and log as `CHORE: record pipeline status and log`.

Without the pipeline, a task runs the same way by hand: create the branch from `main`, follow the plan, run the gate, ask for review and sign-off, merge `--no-ff`, then do the §6 item 7 steps.

## 11. Changing the specification

Edit `assignment.md` and the affected spec artifacts (and the catalogue, contracts or tests) in one `SPEC:` commit, reviewed by the human. Then run `/speckit-analyze` and `python3 scripts/verify.py`. A change to the constitution also bumps its version and Sync Impact Report.
