# TASK-07: Bonus, AI and MCP validation and review (US5)

- Depends on: TASK-06
- Branch: task/TASK-07-ai-mcp-review
- Tasks: T033–T036 (specs/001-smart-home-architecture/tasks.md, Phase 8)
- Story: US5, priority P5 (spec.md)
- Requirements: AI-01, AI-02, AI-04, AI-05
- Security-relevant: yes (the MCP configuration must not leak secrets; the reviewer checks `.mcp.json` and `docs/evidence/`)
- Network: yes (MCP server). Go-ahead given 2026-12-02 (log `20261202T045949Z-human-mcp-go-ahead`): a community Mermaid MCP server, downloaded and run on this machine via `npx` at a pinned version; diagram sources stay local. The human enables the server in the session that drives the lane.
- Runs beside: nothing

## Goal

An AI assistant connected through MCP to a diagram tool validates or renders at least one core diagram and reviews all five for missing components, bottlenecks and single points of failure. The human decides each finding, and the accepted changes are applied.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md` (§8 log format), `.specify/memory/constitution.md` (VI)
- `assignment.md` §5.7, §6.2 (MCP row)
- `specs/001-smart-home-architecture/research.md` R-09
- `specs/001-smart-home-architecture/spec.md` → User Story 5, Edge Cases (MCP unavailable)
- `specs/001-smart-home-architecture/data-model.md` §1, §2, §5 (names, views, finding severity)
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md`
- `tests/helpers.py`, `tests/test_coverage.py`, and the test module of each view an accepted fix touches
- every `diagrams/**/*.mmd` and `docs/views/**/*.md`; `docs/architecture.md` and `README.md` (to keep them true)

## Write scope

`.mcp.json` (no secrets), `docs/ai-mcp-notes.md` (sections "MCP setup/configuration", "Review findings", "Limitations encountered"), `docs/evidence/*`, and the accepted fixes to `diagrams/**/*.mmd` with their `rendered/**` and `docs/views/**`. `docs/architecture.md` and `README.md` only to keep their statements true after an accepted fix. Also this plan's Evidence section. New test files of this task under `tests/`: `tests/test_ai_mcp.py` and `tests/test_labels_probe.py` (added by the test-writer in this lane) and `tests/test_ai_review_fixes.py` (step 5a). A catalogue or contract change, or a change to a test file that exists on `main`, is never made in this lane: it is a `SPEC:` commit on `main` (step 4), and the lane rebases onto it.

## Steps

1. T033: the human chose a local community Mermaid MCP server (R-09). Configure `.mcp.json` for it at a pinned version, with environment-variable placeholders for any secret. Record the setup steps, server name and version.
1a. **Pause for the human**: the human enables the server in the session that drives the lane (and restarts it if the host needs that). T034 starts only once the MCP tools are loaded.
2. T034: validate or render at least one core diagram through an MCP tool call. Save a transcript excerpt or screenshot in `docs/evidence/`. Return the log line.
3. T035: AI review prompt over the five views. Record findings `AIR-01..` (category, severity per data-model §5, rationale) with Decision = `TODO: human`.
4. **Pause for the human**: a decision per finding (accept, reject, defer) with a reason. For an accepted finding that needs a catalogue, contract or test change, the human (or the orchestrator, with the human's review) makes the `SPEC:` commit on `main` between runs, and the lane rebases onto it before T036.
5. T036: apply the accepted findings test-first (the contract change first if needed), re-render, update the previews, gate green.
5a. Review of T036, triage 3 (human, log `20261202T090310Z-human-TASK-07-triage-3`):
   - Fix FND-07-01, 03, 05, 06, 07, 09, 10 and SEC-07-03 as the review suggests. For FND-07-01: the sentence calling the scratch checks acceptable came from the driving session's relaunch note for pause `TASK-07:blocker:2`, not from the human; say so. For FND-07-03: quote the logged option `'AI's recommendation (Recommended)'`, not a paraphrase.
   - FND-07-02: put the 26 T036 checks into `tests/test_ai_review_fixes.py` (using `tests/helpers.py`). Record red against the last lane commit before the T036 fixes (a scratch `git archive` of it) and green on the lane head.
   - FND-07-04: the human accepted the drawn AIR-14 retry and the C2 re-layout. Record that in the decision lines of AIR-14, AIR-04 and AIR-12.
   - FND-07-08 and SEC-07-02: keep `.mcp.json`. In "MCP setup/configuration", say that the server is project-scoped, that the host asks each user to approve it, and that the network go-ahead covered TASK-07 only, so a later start needs its own go-ahead.
   - SEC-07-01: the human accepts the remaining supply-chain risk (only the top-level package is pinned, its 237-package tree floats, and Puppeteer may download Chrome). Record the acceptance with the log id under "Limitations encountered".

## Done when

The gate exits 0. The notes contain the MCP setup, evidence of a real tool call, and a findings table in which every row has the human's decision.

## Not in this task

Faking a tool call. If MCP is unavailable, record it under "Limitations encountered" and do AI-01 without MCP. No v2 views (TASK-08).

## Evidence

<!-- Implementer fills this before sign-off. -->
