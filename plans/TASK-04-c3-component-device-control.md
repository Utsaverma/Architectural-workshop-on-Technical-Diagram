# TASK-04: C3 Component view, Device Control Service (US3)

- Depends on: TASK-01, TASK-02 (contract C3-d cross-checks the merged C2 view)
- Branch: task/TASK-04-c3-component-device-control
- Tasks: T021–T024 (specs/001-smart-home-architecture/tasks.md, Phase 5)
- Story: US3, priority P3 (spec.md)
- Requirements: C3-01..C3-05, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no
- Runs beside: TASK-03, TASK-05

## Goal

The Component view of the Device Control Service: at least the seven required components inside its boundary, plus the external containers, brokers and DB, consistent with the merged C2 view. A reader can trace intake → dispatch → ack → event.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 3
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §3
- `specs/001-smart-home-architecture/data-model.md` §1.2, §1.3, §4, §5 (MQTT topics, event names)
- `specs/001-smart-home-architecture/research.md` R-05
- `assignment.md` §5.4 (C3-01..C3-05; C3-05 asks for a correlation ID)
- `diagrams/c4/c2-container.mmd` (read only)
- `diagrams/sequence/seq-switch-on-light.mmd` (read only: the command path order and the event names C3 must match)
- `tests/helpers.py`

## Write scope

`tests/test_c3_component.py`, `diagrams/c4/c3-component-device-control.mmd`, `rendered/c4/c3-component-device-control.svg`, `docs/views/c4/c3-component-device-control.md`, and this plan's Evidence section.

## Steps (check-first)

1. T021: write the test from contracts §3, including C3-d against `c2-container.mmd`. Gate red. Record it.
2. T022: write the source. The command path follows data-model §4: authorize → validate → store PENDING → dispatch → ack → publish. `eventPublisher→eventBus` carries only `DeviceCommandAcknowledged` / `DeviceCommandFailed`; `DeviceStateChanged` belongs to the Device State Service (C2). Use the §5 topic names. Put the `commandId` / idempotency, correlation ID and retry/timeout notes in the labels (C3-05, reviewed by hand).
3. T023: render and inspect.
4. T024: write the preview. The narrative traces the command path and the state machine (data-model §4).
5. Gate green.

## Done when

The gate exits 0. Every external element matches C2 by name. The command path is readable from the labels.

## Not in this task

Changing `c2-container.mmd`. If C2 lacks something C3 needs, stop with `spec-gap`.

## Evidence

<!-- Implementer fills this before sign-off. -->
