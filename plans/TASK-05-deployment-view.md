# TASK-05: Deployment view (US4)

- Depends on: TASK-01
- Branch: task/TASK-05-deployment-view
- Tasks: T025–T028 (specs/001-smart-home-architecture/tasks.md, Phase 6)
- Story: US4, priority P4 (spec.md)
- Requirements: DEP-01..DEP-08, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no (it describes security boundaries but has no code; the reviewer checks DEP-03/DEP-04 by hand)
- Runs beside: TASK-02, TASK-03, TASK-04

## Goal

The deployment view. It shows the fixed trust zones (client devices, Home LAN, Internet, public cloud edge, private app subnet, private data subnet, external services), the placement of every C2 container, both brokers, the secrets manager, and the outbound-only mTLS hub link.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 4
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §5
- `specs/001-smart-home-architecture/data-model.md` §1.1, §1.2, §1.4
- `specs/001-smart-home-architecture/research.md` R-06
- `assignment.md` §4 (A-01..A-04), §5.6
- `tests/helpers.py`

## Write scope

`tests/test_deployment.py`, `diagrams/deployment/deployment.mmd`, `rendered/deployment/deployment.svg`, `docs/views/deployment/deployment.md`, and this plan's Evidence section.

## Steps (check-first)

1. T025: write the test from contracts §5 (D-a..D-f and the zone placement table). Gate red. Record it.
2. T026: write the source as a `flowchart TB` with YAML front matter `title:` on line 1 and the `%% Satisfies:` line straight after the front matter (Constitution II, 1.0.2), using the fixed zone ids. Label every edge. Optional: multi-AZ notes and `observability` (D-g).
3. T027: render and inspect.
4. T028: write the preview. The narrative covers the trust boundaries, the hub's outbound-only mTLS link, and where secrets live.
5. Gate green.

## Done when

The gate exits 0. Every C2 container is placed in its zone. The home/cloud boundary and the connection security are readable.

## Not in this task

IaC, cloud vendor specifics beyond illustrative labels (OOS-04, OOS-12), catalogue changes (`spec-gap`).

## Evidence

<!-- Implementer fills this before sign-off. -->
