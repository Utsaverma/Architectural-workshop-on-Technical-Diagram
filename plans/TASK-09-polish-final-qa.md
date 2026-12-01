# TASK-09: Polish and final QA

- Depends on: TASK-08
- Branch: task/TASK-09-polish-final-qa
- Tasks: T043–T045 (specs/001-smart-home-architecture/tasks.md, Phase 10)
- Story: none (cross-cutting)
- Requirements: DEL-03, DEL-04, assignment.md §12 (all sections)
- Security-relevant: no
- Runs beside: nothing

## Goal

Complete the AI & MCP notes, finish the README index, and pass the full Definition of Done.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `assignment.md` §5.8, §12
- `logs/ai-interactions.jsonl` (source for "Prompts used")
- `docs/ai-mcp-notes.md`, `docs/evidence/`, `README.md`
- `specs/001-smart-home-architecture/quickstart.md` Scenario 4

## Write scope

`docs/ai-mcp-notes.md`, `README.md`, and this plan's Evidence section.

## Steps

1. T043: complete the five DEL-03 sections: **Prompts used** (quoted from the log, with dates), **AI-generated improvements** (link the AIR findings and v2), **MCP setup/configuration**, **Tools explored**, **Limitations encountered**. Use real content only. Gaps stay `TODO: human`.
2. T044: add the bonus deliverables to the README index.
3. T045: run `python3 scripts/verify.py --complete --bonus`, walk every section of §12, and record the results.

## Done when

`python3 scripts/verify.py --complete --bonus` exits 0. Every §12 box is true, or is listed as an open item with the human's decision.

## Not in this task

Changing any diagram (stop with `blocker` and name the owning task).

## Evidence

<!-- Implementer fills this before sign-off. -->
