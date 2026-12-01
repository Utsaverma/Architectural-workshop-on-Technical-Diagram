# TASK-08: Bonus, offline local fallback v2 views (US6)

- Depends on: TASK-07
- Branch: task/TASK-08-offline-fallback-v2
- Tasks: T037–T042 (specs/001-smart-home-architecture/tasks.md, Phase 9)
- Story: US6, priority P6 (spec.md)
- Requirements: AI-03
- Security-relevant: no (the reviewer checks that the LAN path is authenticated in the labels)
- Runs beside: nothing

## Goal

Evolve the design so devices stay controllable and automations keep running on the home LAN when the cloud is unreachable, then resync. v2 Container, Sequence and Deployment views sit next to the unchanged v1 views, with a before/after summary.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `assignment.md` §5.7 (evolution options table), §9 D-05
- `specs/001-smart-home-architecture/spec.md` → User Story 6
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §2, §4, §5, §6
- `specs/001-smart-home-architecture/data-model.md` §1.5
- `diagrams/c4/c2-container.mmd`, `diagrams/sequence/seq-switch-on-light.mmd`, `diagrams/deployment/deployment.mmd` (read only)
- `tests/helpers.py`, `tests/test_c2_container.py`, `tests/test_seq_switch_on_light.py`, `tests/test_deployment.py` (reuse their assertions)

## Write scope

`tests/test_v2_offline.py`, `diagrams/v2/*.mmd`, `rendered/v2/*.svg`, `docs/views/v2/*.md`, `docs/ai-mcp-notes.md` (section "Architecture evolution" only), and this plan's Evidence section.

## Steps (check-first)

1. T037: write `tests/test_v2_offline.py` from contracts §6, reusing the v1 assertions on the v2 files. Gate red. Record it.
2. T038–T040: write the three v2 sources. Use an AI assistant for the first draft if useful, and log the prompt.
3. T041: render, then write the three v2 previews.
4. T042: write the before/after summary (changed elements, affected views, prompts used).
5. Gate green. `git diff main -- diagrams/c4 diagrams/sequence diagrams/deployment` is empty (v1 untouched).

## Done when

The gate exits 0. The v1 sources are unchanged. The summary lists every changed element.

## Not in this task

Multi-home RBAC (a COULD item; only with the human's go-ahead, as a separate plan).

## Evidence

<!-- Implementer fills this before sign-off. -->
