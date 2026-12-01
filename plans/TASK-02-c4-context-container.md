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

Status: stopped at step 3 (T013) with `design`, as step 3 asks when Mermaid's C4 layout becomes unreadable. C1 is done (T010, T011, T012, T014 and T015 for C1). C2 (T013, T014 for C2, T016) waits for the human's decision.

Files changed (lane commits `bff3a82`, `f1447f9`): `tests/test_c1_context.py`, `tests/test_c2_container.py`, `diagrams/c4/c1-context.mmd`, `rendered/c4/c1-context.svg`, `docs/views/c4/c1-context.md`, and this Evidence section.

Toolchain: `npm ci` at 2026-12-01T11:19:31Z added 192 packages (`mmdc` 12.2.0, bundled Mermaid 12.3.0). Baseline `python3 scripts/verify.py` at 2026-12-01T11:19:42Z: GATE PASS.

Red (check-first), 2026-12-01T11:22:55Z:

- `python3 scripts/verify.py`: exit 1, `FAIL tests` (148 tests, failures=58), all other groups PASS.
- `python3 -m unittest tests.test_c1_context tests.test_c2_container`: exit 1, 32 tests, failures=58, errors=0. Every failure says a file does not exist yet: 15 for `diagrams/c4/c1-context.mmd`, 42 for `diagrams/c4/c2-container.mmd`, 1 for `docs/views/c4/c2-container.md`.

Green so far:

- C1: `python3 -m unittest tests.test_c1_context` at 2026-12-01T11:23:32Z: 15 tests OK. It stayed OK after the layout edits.
- C2 attempt (not committed): `python3 -m unittest tests.test_c2_container` at 2026-12-01T11:50:34Z: 17 tests, 1 failure (the preview did not exist yet). Every C2-a..C2-g check passed.
- Gate on `f1447f9`, 2026-12-01T11:58:47Z: `python3 scripts/verify.py` exit 1. PASS structure, diagrams, scope, render (1 source rendered). FAIL tests: 148 tests, failures=43, all in `tests.test_c2_container` ("diagrams/c4/c2-container.mmd does not exist yet (T013)"). The gate stays red until C2 exists.

Layout notes:

- C1: YAML front matter `config.c4.c4ShapeMargin: 70` (the Satisfies line follows it), `$c4ShapeInRow="2"`, `<br/>` line breaks in relationship labels and `UpdateRelStyle` offsets. The rendered PNG shows no overlapping labels and no crossing lines. `scripts/render.py` produced the same layout as a plain `mmdc` run.
- Renderer limit: the pinned `mmdc` renders in headless Chrome, whose `screen.availWidth` is 800 px. Mermaid's C4 renderer uses that as the row width limit (`screenBounds.data.widthLimit = screen.availWidth` in the bundled C4 chunk). That fits 2 default-width shapes per row, or 3–4 shrunk ones. Mermaid also draws every element outside a boundary above the boundary.
- C2 attempt: 21 elements and all 31 relationships of R-01..R-14, in 4 columns of 138 px shapes. Labels overlapped, and lines ran through Push Notification Services, Notification Service, State Cache and Device State Service. A scratch grid search (straight lines) found no 800 px order without lines through boxes. The best 4-column order still had 4 such lines and 7 crossings; a bottom "home network" zone still left 3.
- A wider Puppeteer window (`mmdc -p` with `--window-size=1800,1400`) gave a 1780 px canvas with 5 default shapes per row. The search's best 5-column order had 1 line through a box.

Open items:

- Design decision: how to make C2 readable (render-window change, C4-PlantUML fallback per research R-01, or a spec change to the C2 relationship set). TODO: human.
- The optional Email/SMS Gateway (`msgGateway`, C1-04 COULD) is left out of C1. A matching C2 choice is still open.
- Reviewer and human sign-off. TODO: human.
