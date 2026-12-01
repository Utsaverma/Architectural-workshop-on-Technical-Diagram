# Implementation Plan: Smart Home Automation Architecture Package

**Branch**: `001-smart-home-architecture` (Spec Kit feature id; build work runs on `task/TASK-nn-<slug>` branches into `main`) | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-smart-home-architecture/spec.md`

## Summary

Deliver a Diagram-as-Code architecture package for the Smart Home Automation System described in [`assignment.md`](../../assignment.md). It contains five core views (C4 Context, Container, Component for the Device Control Service, the "switch ON a light" sequence, and Deployment). Each view has a Mermaid source, an SVG render stamped with its source hash, and a Markdown preview with a narrative. An architecture overview and a README index tie them together. The bonus adds AI- and MCP-assisted validation and review, an offline-local-fallback evolution (v2 views), and the AI & MCP notes.

Approach: **check-first**. The acceptance criteria of each view are encoded as Python standard-library checks in `tests/` from the [diagram contracts](contracts/diagram-contracts.md) before the view is written. One gate (`python3 scripts/verify.py`) runs the checks, the structure checks and a full render. Work is split into nine bounded task plans in `plans/` that the `task-pipeline` workflow can drive in git-worktree lanes.

## Technical Context

**Language/Version**: Mermaid diagram syntax (rendered by `@mermaid-js/mermaid-cli`, exact version pinned in TASK-01); Python 3.8+ (standard library only) for the gate and checks; Bash only for Spec Kit scripts

**Primary Dependencies**: Node.js ≥ 22.13.0 (the engines floor of the pinned mermaid-cli 12.2.0; v22.23.3 present) + `@mermaid-js/mermaid-cli` (`mmdc`, local devDependency, uses a headless Chromium); no Python packages

**Storage**: Files in the Git repository only

**Testing**: `python3 -m unittest` (run by `scripts/verify.py`): structure checks, per-view contract checks, cross-view consistency checks, render checks

**Target Platform**: GitHub-flavoured Markdown viewers (native Mermaid) and any SVG viewer; authoring on macOS

**Project Type**: Documentation / Diagram-as-Code repository (no application)

**Performance Goals**: The full gate finishes in under 2 minutes locally (5–8 diagrams)

**Constraints**: About 25 elements or fewer per view; renders must match current sources; no secrets; network only for the TASK-01 npm install and TASK-07 MCP use (each with the human's go-ahead); Python 3.8 compatible (no 3.9+ APIs)

**Scale/Scope**: 5 core views, 3 v2 views (bonus), about 24 catalogue elements, 9 task plans

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate question | Pre-research | Post-design |
|---|---|---|---|
| I. Diagram-as-Code Only | Is every view a text source with a CLI render and a stale-render check? | ✅ planned (Mermaid + `mmdc`) | ✅ `render.py` hash stamp + `verify.py` check ([quickstart](quickstart.md)) |
| II. Spec Traceability | Does every view declare `%% Satisfies:` IDs that exist in `assignment.md`? Is nothing out of scope planned? | ✅ | ✅ header rule in [contracts](contracts/diagram-contracts.md) §0; no app code, IaC or class diagrams in any task |
| III. Check-First | Are checks written and red before each view? | ✅ tests included in tasks | ✅ every story phase in `tasks.md` starts with its test task |
| IV. One Vocabulary | Is there a single catalogue with aliases, enforced by a check? | ✅ | ✅ [data-model.md](data-model.md) §1 + `tests/test_consistency.py` |
| V. Readable C4 Notation | Titles, labelled relationships, protocols from C2 down, ≤25 elements, previews? | ✅ | ✅ contracts §0 general rules |
| VI. Honest AI Record | Is AI work logged with real times; no secrets? | ✅ | ✅ `logs/ai-interactions.jsonl` format in `CONTRIBUTING.md` §8 |

No violations, so Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/001-smart-home-architecture/
├── spec.md              # /speckit-specify output
├── checklists/
│   └── requirements.md  # spec quality checklist
├── plan.md              # this file
├── research.md          # Phase 0: decisions (tooling, notation, layout)
├── data-model.md        # Phase 1: element catalogue (+aliases), views, relationships
├── quickstart.md        # Phase 1: how to render, verify and preview
├── contracts/
│   └── diagram-contracts.md  # Phase 1: what each view file must contain (drives tests/)
└── tasks.md             # /speckit-tasks output
```

### Repository layout (deliverables and tooling)

```text
assignment.md                    # requirements baseline (IDs)
README.md                        # index, render instructions, tool versions (TASK-01 skeleton, TASK-06/09 complete)
CONTRIBUTING.md                  # workflow, DoD, commits, log format, roles
CLAUDE.md                        # agent orientation
package.json, package-lock.json  # pinned @mermaid-js/mermaid-cli (TASK-01)
diagrams/                        # SOURCES (.mmd)
├── c4/c1-context.mmd
├── c4/c2-container.mmd
├── c4/c3-component-device-control.mmd
├── sequence/seq-switch-on-light.mmd
├── deployment/deployment.mmd
└── v2/{c2-container,seq-switch-on-light,deployment}.mmd   # bonus (TASK-08)
rendered/                        # SVGs mirroring diagrams/ paths, hash-stamped
docs/
├── views/                       # one preview page per source, mirroring diagrams/ paths
├── architecture.md              # overview C1 → C2 → C3 → SEQ → DEP (TASK-06)
├── ai-mcp-notes.md              # bonus notes (TASK-07..09)
└── evidence/                    # bonus screenshots / transcripts (TASK-07)
scripts/
├── verify.py                    # THE GATE (structure + tests + render)
└── render.py                    # renders sources → rendered/ with hash stamp (TASK-01)
tests/                           # check-first acceptance checks (unittest)
plans/
├── _status.md                   # task status (orchestrator only)
└── TASK-nn-*.md                 # bounded task plans
logs/ai-interactions.jsonl       # AI interaction log (orchestrator only on main)
pipeline/task-pipeline.args.json # args for the task-pipeline workflow
```

**Structure Decision**: A documentation repository. `rendered/` and `docs/views/` mirror the path of each source under `diagrams/`, so v2 files never collide with v1 files and parallel lanes always write disjoint paths. `docs/architecture.md` (TASK-06) and the README index are assembled only after all core views are merged. This refines `assignment.md` §8, which was updated to match.

## Phases → task plans

| Spec Kit phase (tasks.md) | Task plan | Depends on | Can run beside |
|---|---|---|---|
| Phase 1 Setup + Phase 2 Foundational | TASK-01 toolchain and foundation | — | — |
| Phase 3 US1 Context + Container (MVP) | TASK-02 | TASK-01 | TASK-03, TASK-05 |
| Phase 4 US2 Sequence | TASK-03 | TASK-01 | TASK-02, TASK-04, TASK-05 |
| Phase 5 US3 Component | TASK-04 | TASK-01, TASK-02 | TASK-03, TASK-05 |
| Phase 6 US4 Deployment | TASK-05 | TASK-01 | TASK-02, TASK-03, TASK-04 |
| Phase 7 Core integration | TASK-06 | TASK-02..05 | — |
| Phase 8 US5 AI and MCP review (bonus) | TASK-07 | TASK-06 | — |
| Phase 9 US6 Evolution v2 (bonus) | TASK-08 | TASK-07 | — |
| Phase 10 Polish and final QA | TASK-09 | TASK-08 | — |

## Complexity Tracking

> Not needed: the Constitution Check has no violations.
