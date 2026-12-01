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
