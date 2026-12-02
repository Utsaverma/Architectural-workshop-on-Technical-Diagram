# TASK-06: Core integration (coverage, overview, README)

- Depends on: TASK-02, TASK-03, TASK-04, TASK-05
- Branch: task/TASK-06-core-integration
- Tasks: T029–T032 (specs/001-smart-home-architecture/tasks.md, Phase 7)
- Story: none (cross-cutting; closes Section A of the assignment)
- Requirements: FC-01..FC-05 (coverage matrix §2.1), GEN-08, DEL-01, DEL-02, DEL-04, DEL-05
- Security-relevant: no
- Runs beside: nothing

## Goal

Prove the five views together cover every capability. Assemble `docs/architecture.md` and the README index. Pass the core completeness check.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `assignment.md` §2.1, §3.2, §5.1–§5.6, §5.8, §6.2, §7, §9, §12
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` (all; §7 is the coverage contract)
- `specs/001-smart-home-architecture/data-model.md` §1, §2
- `specs/001-smart-home-architecture/tasks.md` Phase 7
- `specs/001-smart-home-architecture/quickstart.md` Scenario 4
- every `docs/views/**/*.md` and `diagrams/**/*.mmd` (read only)
- `tests/helpers.py`, `tests/test_toolchain.py` (the README sections it requires), `README.md`
- `scripts/verify.py` (read only: what `--complete` checks in `README.md` and `docs/architecture.md`)

## Write scope

`tests/test_coverage.py`, `docs/architecture.md`, `README.md`, and this plan's Evidence section.

## Steps (check-first)

1. T029: write `tests/test_coverage.py` from contracts §7 (the §2.1 matrix as asserted elements, rules COV-a..COV-c). All five views are merged before this task starts, so the red run happens in a scratch copy outside the repository: `git archive HEAD` into a scratch folder, remove or trim one view there, and run `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage` so the check is seen failing. Record the commands, the real output and the UTC time in Evidence. Never trim a view in the lane checkout. Then confirm the test passes on the merged views.
2. T030: write `docs/architecture.md` in the order C1 → C2 → C3 → SEQ → DEP. Embed each render, link each preview, and add a "Key decisions" section (D-01..D-09). Put no ` ```mermaid ` copies here: per D-04 they live only in the preview pages, where G-7 checks them.
3. T031: complete the README index (sources, renders, previews, overview, `assignment.md`, spec artifacts). `docs/ai-mcp-notes.md` does not exist yet: add no link to it, and record the missing GEN-08 AI/MCP-notes link in Evidence as an open Quality item owned by TASK-09 (T044).
4. T032: run `python3 scripts/verify.py --complete`. Walk `assignment.md` §12 Core and Quality, and tick only what is true. Record the result.

## Done when

`python3 scripts/verify.py --complete` exits 0. Every §12 Core item is true, and each Quality item is true or recorded as an open item.

## Not in this task

Changing any view. If coverage fails, stop with `blocker` and name the owning task.

## Evidence

<!-- Implementer fills this before sign-off. -->
