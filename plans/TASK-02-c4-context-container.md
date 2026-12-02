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

Status: all steps done (T010–T016). Review findings FND-02-01..06 fixed (see "Review fix round" below). The gate passes. Waiting for the human's sign-off.

Human decision on the C2 layout stop (`TASK-02:blocker:1`): "Widen the render window" (chat, AskUserQuestion, answered 2026-12-01T12:05:07Z, log `20261201T120507Z-human-TASK-02-blocker-1`). Done on `main` in `1270f67` (`scripts/puppeteer-config.json`, research R-02, quickstart). The lane was rebased onto `1270f67` before the C2 work; contracts and tests stayed as they were.

Files changed (lane commits `2eb580e`, `d43a798`, `22a687a`, `a5a0b1c`, `5ebf233`, `57f4b09`, `c6fca11`, `db301f6`, `f391829`, `4f78a4f` and this Evidence update; `git diff --stat main...HEAD`: 9 files, 1779 insertions, all inside the write scope): `tests/test_c1_context.py`, `tests/test_c2_container.py`, `diagrams/c4/c1-context.mmd`, `rendered/c4/c1-context.svg`, `docs/views/c4/c1-context.md`, `diagrams/c4/c2-container.mmd`, `rendered/c4/c2-container.svg`, `docs/views/c4/c2-container.md`, and this Evidence section.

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

Probes (test-writer, commit `57f4b09`):

- 18 tests added (6 in C1, 12 in C2) for rules the first tests left to the gate or did not cover: G-1 IDs exist in `assignment.md`, G-2 title statement, G-6 render stamp, G-7 preview page, C2-e people as `Person`, the data-model §3 reference relationships R-01..R-14 with their protocols, assignment C2-03 (app HTTP calls only through the API Gateway) and C2-08 (C1 relationships refined). All 50 view tests passed on the sources of that time.
- 12 probes each broke one source, preview or render on purpose; the intended test failed in every probe, the file was restored and `git diff --quiet` succeeded. Gate at 2026-12-01T13:01:04Z (166 tests) and on `57f4b09` at 2026-12-01T13:01:23Z: GATE PASS.

Rebase: `git rebase main` at 2026-12-01T13:02:10Z moved nothing; the merge-base was already `main` at that time (`1270f67`). Gate after it: GATE PASS.

Review fix round (FND-02-01..06, triage decision "fix" for all six):

- Commits: `c6fca11` (regression tests), `db301f6` (C1 source, render, preview), `f391829` (C2 source, render, preview) and this Evidence update. Diff from `57f4b09` to `f391829`: 8 files, 258 insertions, 24 deletions.
- Baseline gate at 2026-12-01T16:03:58Z: GATE PASS (166 tests).
- Red: 2026-12-01T16:12:04Z `python3 -m unittest tests.test_c1_context tests.test_c2_container` exit 1, 57 tests, failures=7, one per new check: FND-02-01 (no mqttBroker -> deviceControl arrow over MQTT/TLS), FND-02-02 ("behind" in the C1 platform description), FND-02-03 (C1 names token validation, no apiGateway <-> idp), FND-02-04 (hub -> devices label 92 px from its arrow), FND-02-05 (no reference-render sentence in either preview, 2 failures), FND-02-06 (Core DB names none of its four writers). `python3 scripts/verify.py` at 2026-12-01T16:12:21Z: exit 1, PASS structure, diagrams, scope, render; FAIL tests (173 tests, failures=7).
- FND-02-01: `BiRel(deviceControl, mqttBroker, "Publishes commands,<br/>receives acks", "MQTT/TLS")` and new `Rel(deviceControl, registry, "Looks up devices", "HTTPS (internal)")`. The FC-01 bullet names both.
- FND-02-02: the C1 platform description is "Mobile and web apps and their cloud backend: ..."; the C1 Purpose bullet says the same.
- FND-02-03: of the two fixes the finding offers, "validates tokens" was dropped from the C1 label (now "Signs users in"). An apiGateway -> idp arrow would run through the Realtime Gateway, because the Identity Provider sits above it in the current grid.
- FND-02-04: the hub -> devices technology is "Zigbee / Z-Wave /<br/>Thread / Wi-Fi", so the label (107 px wide) fits in the 136 px gap between the two boxes and sits directly above the arrow (5.5 px away). All four protocols stay in the label.
- FND-02-05: one sentence under `## Source` on both previews: the image is the reference render (pinned `mmdc`, `scripts/puppeteer-config.json`); a live Mermaid preview may lay labels out differently.
- FND-02-06: the Core DB description is "One schema per owning service: User & Home Service, Device Registry Service, Automation & Scheduling Engine, Device Control Service."; the key-decisions bullet says so too.
- Render: `python3 scripts/render.py diagrams/c4/c1-context.mmd diagrams/c4/c2-container.mmd` at 2026-12-01T16:18:40Z: "2 rendered, 0 failed". The stamps match `shasum -a 256` of the sources (C1 `7c53cb20…`, C2 `958279e6…`).
- Green: `python3 -m unittest tests.test_c1_context tests.test_c2_container` at 2026-12-01T16:19:02Z: 57 tests OK. `python3 scripts/verify.py` at 2026-12-01T16:19:36Z: exit 0, PASS structure, diagrams, scope, tests (173 tests OK), render (2 sources rendered), GATE PASS. Again at 2026-12-01T16:20:38Z after this Evidence update: exit 0, GATE PASS.
- Layout (C2): the longer Core DB description makes that box taller, so the canvas is now 2001 x 2202 px and the Home network zone sits 50 px lower. Offsets were retuned for hub -> devices, userHome -> coreDb, automation -> coreDb and the new deviceControl -> registry; its label sits below its curve, above the Core DB. A scratch headless-Chrome script measured the real text boxes (4 px clearance): no label overlaps a shape, another label, a boundary edge or title, and no line runs through a label or a shape. There are now 10 line crossings, up from 8: the registry look-up crosses apiGateway -> userHome and automation -> coreDb. Rasters at 0.6x, 1x and 3x were also checked by eye.
- Layout (C1): only the Identity Provider label changed, and it is now 8 px from its arrow (it was 1.6 px). There are no crossings. The scratch check flags the box around the three-line member -> smartHome label: the curve clips an empty corner of that box but no text line (the nearest is 15.6 px away). That was already so before this round.
- Mermaid draws a `[technology]` line 17 px below the label's anchor, so after a two-line label or before a two-line technology the lines are 11 px apart instead of 12. Both cases (deviceControl <-> mqttBroker, hub -> devices) were checked at 3x: tight, but no glyphs touch.

Final gate: `python3 scripts/verify.py` on `4f78a4f` at 2026-12-01T16:21:28Z and again at 2026-12-01T16:22:20Z: exit 0, PASS structure, diagrams, scope, tests (173 tests OK), render (2 sources rendered), GATE PASS. C2 now has 21 elements and 32 relationships (C1: 7 elements, 6 relationships); renderer `mmdc` 12.2.0.

Open items:

- The optional Email/SMS Gateway (`msgGateway`, C1-04 and R-11 COULD) is left out of C1 and C2; the C2 narrative says so.
- GitHub's live Mermaid preview of the source block may place labels differently from the pinned `mmdc` render. Both previews now say so under `## Source`, and the committed SVG is the reference.
- The C2 layout depends on 32 hand-tuned `UpdateRelStyle` offsets, the pinned `mmdc` 12.2.0 / Mermaid 12.3.0 and the 1800 px window in `scripts/puppeteer-config.json`. A renderer upgrade means re-checking the labels; `test_relationship_labels_sit_next_to_their_arrows` reads the committed SVG and catches a label that drifts more than 40 px from its arrow.
- 10 line crossings remain in C2 (none through a shape or label).
- FND-02-03 was closed by dropping "validates tokens" from the C1 label, not by adding an `apiGateway -> idp` arrow (both were offered in the finding).
- `main` has moved since the lane's base `1270f67` (now `c380446`: the TASK-03 merge, plus `SPEC:` commits that change `assignment.md` D-04 and add contracts §7, the FC coverage contract for TASK-06). None of them touch this write scope. The lane needs a rebase and a gate run before merge; contracts §7 is outside this plan's context and was not checked against C1/C2.
- Triage (filled on main from the log): 'Fix all six (Recommended)' (chat question, 2026-12-01T15:58:23Z, log `20261201T155823Z-human-TASK-02-triage-2`).
- Human sign-off (filled on main from the log): 'Merge, keep the claim (Recommended)' (chat question, 2026-12-01T16:41:40Z, log `20261201T164140Z-human-TASK-02-signoff-3`). The explain-back was confirmed, and the human accepted as design decisions the Core DB wording "One schema per owning service", the FND-02-03 fix by trimming the C1 Identity Provider label, the registry label "Looks up devices" and the three stricter-than-contract tests.
