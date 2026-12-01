# TASK-03: Sequence view, switch ON a smart light (US2)

- Depends on: TASK-01
- Branch: task/TASK-03-sequence-switch-on-light
- Tasks: T017–T020 (specs/001-smart-home-architecture/tasks.md, Phase 4)
- Story: US2, priority P2 (spec.md)
- Requirements: SEQ-01..SEQ-08, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no
- Runs beside: TASK-02, TASK-04, TASK-05

## Goal

The end-to-end "switch ON a light" sequence. It shows async acceptance (`202` + `commandId`, pending), device communication through the hub, real-time confirmation to **both** the Mobile App and the Web App, and an offline/timeout failure branch.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 2, Edge Cases
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §4
- `specs/001-smart-home-architecture/data-model.md` §1.1, §1.2, §4, §5
- `assignment.md` §4 (A-02..A-05), §5.5
- `tests/helpers.py`

## Write scope

`tests/test_seq_switch_on_light.py`, `diagrams/sequence/seq-switch-on-light.mmd`, `rendered/sequence/seq-switch-on-light.svg`, `docs/views/sequence/seq-switch-on-light.md`, and this plan's Evidence section.

## Steps (check-first)

1. T017: write the test from contracts §4 (S-a..S-h). Gate red (source missing). Record it.
2. T018: write the source. Happy path, then a `par` fan-out to `mobile` and `web` over WSS, then an `alt` block for the device offline / ack timeout (`TIMED_OUT`/`FAILED`, both clients told). Use the MQTT topics from data-model §5. Optionally add an `opt` notification (S-i).
3. T019: render and inspect.
4. T020: write the preview. The narrative covers acceptance vs confirmation and the failure branch.
5. Gate green.

## Done when

The gate exits 0. The preview shows both clients receiving the ON state and the failure branch.

## Not in this task

Any C4 or deployment file. Catalogue changes (`spec-gap`).

## Evidence

<!-- Implementer fills this before sign-off. -->

Implementer: lane agent (implementer role), lane branch `task/TASK-03-sequence-switch-on-light`. All times are UTC from `date -u`.

### Setup

- 2026-12-01T11:18:36Z: `npm ci` (committed lockfile, network go-ahead `20261201T095702Z-human-npm-run-go-ahead`). Result: "added 192 packages ... found 0 vulnerabilities", exit 0.
- 2026-12-01T11:18:43Z: baseline `python3 scripts/verify.py`: GATE PASS (116 tests OK, "no diagram sources yet").

### Check-first (T017)

- Test: `tests/test_seq_switch_on_light.py`, 13 tests. They cover contracts §4 S-a..S-h plus G-2 (title), G-3 (labels), G-4 (`check_aliases`), G-5 (`check_size`) and a "parser reads every line" check. S-i is review-only and is not automated.
- **Red**, 2026-12-01T11:21:55Z: `python3 -m unittest tests.test_seq_switch_on_light` gave `Ran 13 tests ... FAILED (failures=13)`, each failing with "diagrams/sequence/seq-switch-on-light.mmd cannot be read: [Errno 2] No such file or directory". `python3 scripts/verify.py` gave `FAIL tests` (`Ran 129 tests ... FAILED (failures=13)`) and `GATE FAIL`, exit 1.
- The red test was committed alone as `198aa9b`, before the source existed.
- **Green**, 2026-12-01T11:23:29Z: after T018, `python3 -m unittest -v tests.test_seq_switch_on_light` gave `Ran 13 tests ... OK`.

### Build (T018-T020)

- T018 source: `diagrams/sequence/seq-switch-on-light.mmd`, with `%% Satisfies: SEQ-01..SEQ-08, GEN-01..GEN-09` on line 1. It has 14 declared participants (limit 15), all catalogue aliases with their canonical names, and 30 autonumbered messages. It contains:
  - a happy path;
  - a `par` WSS fan-out to `mobile` and `web`;
  - an `alt`/`else` failure branch (`TIMED_OUT`, `FAILED` on a device error), with its own `par` to both clients;
  - an `opt` notification (`notification` → `push`, S-i).
  - The MQTT topics come from data-model §5.
- T019 render, 2026-12-01T11:24:48Z: `python3 scripts/render.py diagrams/sequence/seq-switch-on-light.mmd` gave "1 rendered, 0 failed", exit 0. The stamp `sha256:deb32de8…935eef` matches `shasum -a 256` of the source.
- Inspection: a PNG made with `mmdc` in the scratch folder, not committed. The first draft was 5071 px wide, so the long labels were wrapped with `<br/>`. The final SVG viewBox is 3581 × 2848. It shows all 30 steps, both `par` blocks, the `opt` block and the `else` branch. There is no syntax-error output.
- T020 preview: `docs/views/sequence/seq-switch-on-light.md` has an H1, a 6-bullet `## Narrative` and a render link. The narrative covers acceptance vs confirmation, the single-connected-client edge case, the failure branch and the `opt` notification. Its `mermaid` block is written from the source file, byte for byte.
- Commit `1f699a5` holds the source, render and preview together.

### Gate

- 2026-12-01T11:25:02Z: `python3 scripts/verify.py` on `1f699a5`: PASS structure, diagrams, scope, tests (`Ran 129 tests ... OK`) and render ("1 source(s) rendered"). GATE PASS, exit 0.

### Notes for review

1. **How Device Control learns about the acknowledgement.** The state report goes from the IoT MQTT Broker to the Device State Service, which is what the "then a message into `deviceState`" step of S-d needs. The Device Control Service then marks the command `ACKED` when it consumes `DeviceStateChanged` from the Event Bus. Data-model §4 says "On ACKED, DeviceStateChanged follows", so this order is a reading of §4, not a literal copy. The other option is that the broker sends the ack to the Device Control Service first. That choice belongs with the C2 and C3 views (TASK-02, TASK-04) and is not settled here.
2. **The S-g test is stricter than the contract.** The test asks that one *branch* of the `alt` names `TIMED_OUT`/`FAILED` and also sends messages to both clients, which is how SEQ-06 says "clients told". The contract text asks this of the whole block. The diagram meets both readings.
3. **The Satisfies line follows the plan.** It uses the plan's Requirements line (`SEQ-01..SEQ-08, GEN-01..GEN-09`). The text of GEN-01..GEN-09 (assignment.md §5.1) was outside this task's read-only context, so it was not checked one ID at a time. The gate confirms that every ID exists.
4. **Box labels.** The labels `Clients`, `Smart Home Platform` and `Home LAN` group participants only. They declare no aliases.

### Sign-off

- Review (reviewer role): pending, later pipeline step
- Triage of review findings: TODO: human
- Human sign-off (explain-back + merge decision): TODO: human
