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

Status: all steps done (T010–T016). The gate passes. Waiting for review and the human's sign-off.

Human decision on the C2 layout stop (`TASK-02:blocker:1`): "Widen the render window" (chat, AskUserQuestion, answered 2026-12-01T12:05:07Z, log `20261201T120507Z-human-TASK-02-blocker-1`). Done on `main` in `1270f67` (`scripts/puppeteer-config.json`, research R-02, quickstart). The lane was rebased onto `1270f67` before the C2 work; contracts and tests stayed as they were.

Files changed (lane commits `2eb580e`, `d43a798`, `22a687a`, `a5a0b1c` and this Evidence update): `tests/test_c1_context.py`, `tests/test_c2_container.py`, `diagrams/c4/c1-context.mmd`, `rendered/c4/c1-context.svg`, `docs/views/c4/c1-context.md`, `diagrams/c4/c2-container.mmd`, `rendered/c4/c2-container.svg`, `docs/views/c4/c2-container.md`, and this Evidence section.

Toolchain: `npm ci` at 2026-12-01T11:19:31Z added 192 packages (`mmdc` 12.2.0, bundled Mermaid 12.3.0). Baseline `python3 scripts/verify.py` at 2026-12-01T11:19:42Z: GATE PASS.

Red (check-first):

- 2026-12-01T11:22:55Z, before any view existed: `python3 scripts/verify.py` exit 1, `FAIL tests` (148 tests, failures=58), all other groups PASS. `python3 -m unittest tests.test_c1_context tests.test_c2_container`: exit 1, 32 tests, failures=58, errors=0. Every failure says a file does not exist yet: 15 for `diagrams/c4/c1-context.mmd`, 42 for `diagrams/c4/c2-container.mmd`, 1 for `docs/views/c4/c2-container.md`.
- 2026-12-01T12:50:44Z, after the rebase and before C2 was written: `python3 -m unittest tests.test_c2_container` exit 1, 17 tests, failures=43 (42 "diagrams/c4/c2-container.mmd does not exist yet (T013)", 1 "docs/views/c4/c2-container.md does not exist yet (T016)"). `python3 scripts/verify.py` at 2026-12-01T12:50:45Z: exit 1, PASS structure, diagrams, scope, render; FAIL tests (148 tests, failures=43).

Green:

- C1: `python3 -m unittest tests.test_c1_context` at 2026-12-01T11:23:32Z: 15 tests OK.
- C2 source only: `python3 -m unittest tests.test_c2_container` at 2026-12-01T12:51:04Z: 17 tests, 1 failure (the preview did not exist yet).
- `python3 scripts/render.py diagrams/c4/c2-container.mmd` at 2026-12-01T12:51:11Z: "1 rendered, 0 failed"; the stamp matches `shasum -a 256` of the source (`9065885d…`).
- Both views: `python3 -m unittest tests.test_c2_container tests.test_c1_context` at 2026-12-01T12:51:40Z: 32 tests OK.
- Gate at 2026-12-01T12:51:44Z, on the tree committed as `a5a0b1c`: `python3 scripts/verify.py` exit 0. PASS structure, diagrams, scope, tests (148 tests OK), render (2 sources rendered). GATE PASS. Again at 2026-12-01T12:52:45Z after this Evidence update: exit 0, GATE PASS.

Layout notes:

- C1: YAML front matter `config.c4.c4ShapeMargin: 70` (the Satisfies line follows it), `$c4ShapeInRow="2"`, `<br/>` line breaks in relationship labels and `UpdateRelStyle` offsets. No overlapping labels, no crossing lines. Rendering it again with the 1800x1400 window gives the same SVG (the committed file differs only by a final newline), so the C1 render was not redone.
- Why C2 needed the wider window: headless Chrome's `screen.availWidth` (800 px by default) is Mermaid's C4 row width limit, which fits too few shapes per row for 21 elements and 31 relationships. With `scripts/puppeteer-config.json` the limit is 1800 px.
- C2: front matter `c4ShapeMargin: 68`, `width: 190` and `$c4ShapeInRow="5"`. That is the widest setting that keeps 5 shapes in a row that holds a queue shape (queues draw about 36 px wider). Canvas 2001 x 2152 px.
- C2 arrangement: Homeowner, Identity Provider, Push Notification Services and Household Member above the boundary (Mermaid draws elements outside every boundary at the top). Inside, three rows of five: Mobile App, Realtime Gateway, Web App, Notification Service, Telemetry DB; Device Registry Service, API Gateway, Automation & Scheduling Engine, Event Bus, Device State Service; User & Home Service, Core DB, Device Control Service, IoT MQTT Broker, State Cache. The Smart Home Hub and Smart Devices sit in a `Boundary(homeNet, "Home network")` zone below (a non-catalogue zone, allowed by the data-model alias rules). The order came from a scratch layout search, then was checked on the real render.
- Checks on the committed render (scratch script that reads the SVG shapes, curves and label positions): no relationship line runs through a shape, no label overlaps a shape, another label, the boundary title or a boundary edge, and no line runs through a label (label boxes estimated from character counts, with 3 px clearance). 8 line crossings remain: 3 between the two people, the two apps and the Identity Provider (the least possible with all three above the two apps), and 5 are crossings in open space (both "Uses" lines of the Household Member with the push line, Calls API with State changes, and two X shapes between the API Gateway, the services and the Core DB). The PNG at 2400 px was also checked by eye.
- Mermaid 12.3 draws a relationship label with its left edge at the line's midpoint, so most `UpdateRelStyle` offsets move the label back to the centre or to the free side of a slanted line.

Open items:

- The optional Email/SMS Gateway (`msgGateway`, C1-04 and R-11 COULD) is left out of C1 and C2; the C2 narrative says so.
- GitHub's live Mermaid preview of the source block may place labels differently from the pinned `mmdc` render; the committed SVG is the reference.
- Reviewer and human sign-off. TODO: human.
