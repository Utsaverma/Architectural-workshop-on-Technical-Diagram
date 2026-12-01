# Task status

Written only by the orchestrator, on `main` (CONTRIBUTING.md §5). Rows are matched by the TASK ID at the start of the Item cell. Keep the five columns. Stage is one of `not-started`, `in-progress`, `awaiting-human`, `done`. Owner is `agent` while a lane works, `human` while it waits for the human, and `orchestrator` once merged. Blockers is a short factual summary with UTC times. A row becomes `done` only when the Definition of Done (CONTRIBUTING.md §6) holds.

| Item | Stage | Owner | Blockers | Last update |
|---|---|---|---|---|
| TASK-01 Toolchain and foundation (T001–T009) | awaiting-human | human | Implement done on task/TASK-01-toolchain-foundation (head c67a7d9); implementer-reported gate PASS 2026-12-01T10:17:47Z (42 tests OK), not yet re-run by the pipeline. Paused 10:19:30Z at TASK-01:blocker:1 (conflict): may a flowchart's `%% Satisfies:` line come straight after its YAML front matter (within the first 10 lines, as G-1 allows) rather than on line 1? Affects TASK-05, TASK-08. Review, sign-off and merge not reached | 2026-12-01 |
| TASK-02 C4 Context and Container views, US1 MVP (T010–T016) | not-started | — | Waits for TASK-01 | 2026-12-01 |
| TASK-03 Sequence: switch ON a light, US2 (T017–T020) | not-started | — | Waits for TASK-01 | 2026-12-01 |
| TASK-04 C3 Component: Device Control Service, US3 (T021–T024) | not-started | — | Waits for TASK-01, TASK-02 | 2026-12-01 |
| TASK-05 Deployment view, US4 (T025–T028) | not-started | — | Waits for TASK-01 | 2026-12-01 |
| TASK-06 Core integration: coverage, overview, README (T029–T032) | not-started | — | Waits for TASK-02..05 | 2026-12-01 |
| TASK-07 Bonus: AI and MCP validation and review, US5 (T033–T036) | not-started | — | Waits for TASK-06; needs the human to enable an MCP server | 2026-12-01 |
| TASK-08 Bonus: offline local fallback v2, US6 (T037–T042) | not-started | — | Waits for TASK-07 | 2026-12-01 |
| TASK-09 Polish and final QA (T043–T045) | not-started | — | Waits for TASK-08 | 2026-12-01 |

## Phases

| Item | Stage | Owner | Blockers | Last update |
|---|---|---|---|---|
| Specification (constitution, spec, plan, tasks) | done | orchestrator | Human asked to commit the setup and start the workflow (chat, 2026-12-01); committed on main | 2026-12-01 |
| Build (TASK-01 to TASK-09) | in-progress | orchestrator | Plan run 2026-12-01: ready set TASK-01. Run mode and npm network go-ahead given (chat, 2026-12-01T09:57:02Z) | 2026-12-01 |
