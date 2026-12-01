# TASK-07: Bonus, AI and MCP validation and review (US5)

- Depends on: TASK-06
- Branch: task/TASK-07-ai-mcp-review
- Tasks: T033–T036 (specs/001-smart-home-architecture/tasks.md, Phase 8)
- Story: US5, priority P5 (spec.md)
- Requirements: AI-01, AI-02, AI-04, AI-05
- Security-relevant: yes (the MCP configuration must not leak secrets; the reviewer checks `.mcp.json` and `docs/evidence/`)
- Network: yes (MCP server). The human's go-ahead is required, and the human enables the server.
- Runs beside: nothing

## Goal

An AI assistant connected through MCP to a diagram tool validates or renders at least one core diagram and reviews all five for missing components, bottlenecks and single points of failure. The human decides each finding, and the accepted changes are applied.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md` (§8 log format), `.specify/memory/constitution.md` (VI)
- `assignment.md` §5.7, §6.2 (MCP row)
- `specs/001-smart-home-architecture/research.md` R-09
- `specs/001-smart-home-architecture/spec.md` → User Story 5, Edge Cases (MCP unavailable)
- every `diagrams/**/*.mmd` and `docs/views/**/*.md`

## Write scope

`.mcp.json` (no secrets), `docs/ai-mcp-notes.md` (sections "MCP setup/configuration", "Review findings"), `docs/evidence/*`, and the accepted fixes to `diagrams/**/*.mmd` with their `rendered/**` and `docs/views/**`. Also this plan's Evidence section. Contract or test changes need a `SPEC:` commit first.

## Steps

1. T033: the human chooses the MCP server (R-09). Configure `.mcp.json` with environment-variable placeholders. Record the setup steps, server name and version.
2. T034: validate or render at least one core diagram through an MCP tool call. Save a transcript excerpt or screenshot in `docs/evidence/`. Return the log line.
3. T035: AI review prompt over the five views. Record findings `AIR-01..` (category, severity, rationale) with Decision = `TODO: human`.
4. **Pause for the human**: a decision per finding (accept, reject, defer) with a reason.
5. T036: apply the accepted findings test-first (the contract change first if needed), re-render, update the previews, gate green.

## Done when

The gate exits 0. The notes contain the MCP setup, evidence of a real tool call, and a findings table in which every row has the human's decision.

## Not in this task

Faking a tool call. If MCP is unavailable, record it under "Limitations" and do AI-01 without MCP. No v2 views (TASK-08).

## Evidence

<!-- Implementer fills this before sign-off. -->
