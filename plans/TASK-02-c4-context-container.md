# TASK-02: C4 Context and Container views (US1, MVP)

- Depends on: TASK-01
- Branch: task/TASK-02-c4-context-container
- Tasks: T010–T016 (specs/001-smart-home-architecture/tasks.md, Phase 3)
- Story: US1, priority P1 (spec.md)
- Requirements: C1-01..C1-06, C2-01..C2-09, FC-01..FC-05, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no
- Runs beside: TASK-03, TASK-05

## Goal

The C4 Context view and the Container view, each with a stamped render and a preview page. These two views anchor every later view.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 1
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §1, §2
- `specs/001-smart-home-architecture/data-model.md` §1.1, §1.2, §3, §5
- `specs/001-smart-home-architecture/research.md` R-01, R-07
- `assignment.md` §2.1, §4, §5.1–§5.3
- `tests/helpers.py` (use it; do not change it, or stop with `blocker` if it cannot parse something valid)

## Write scope

`tests/test_c1_context.py`, `tests/test_c2_container.py`, `diagrams/c4/c1-context.mmd`, `diagrams/c4/c2-container.mmd`, `rendered/c4/c1-context.svg`, `rendered/c4/c2-container.svg`, `docs/views/c4/c1-context.md`, `docs/views/c4/c2-container.md`, and this plan's Evidence section.

## Steps (check-first)

1. T010, T011: write both test files from contracts §1 and §2. Run `python3 scripts/verify.py` and record the red result (sources missing).
2. T012: write `c1-context.mmd` until `python3 -m unittest tests.test_c1_context` passes.
3. T013: write `c2-container.mmd` with the R-01..R-14 relationships until `tests.test_c2_container` passes. If Mermaid's C4 layout becomes unreadable, stop with `design`. The human decides on the research R-01 fallback.
4. T014: render both, then open the SVGs and fix overlapping labels (`UpdateLayoutConfig`, `UpdateRelStyle`, element order).
5. T015, T016: write the previews (H1, `## Narrative` 3–6 bullets, image, a ` ```mermaid ` copy of the source).
6. `python3 scripts/verify.py` green.

## Done when

The gate exits 0. Both previews show every element and relationship from contracts §1–§2. The C2 narrative maps FC-01..FC-05 to containers.

## Not in this task

Components, sequence, deployment, `README.md`, `docs/architecture.md`, catalogue changes (stop with `spec-gap`).

## Evidence

<!-- Implementer fills this before sign-off: files changed; red result (command + summary + UTC time); green gate result; layout notes; open items. -->
