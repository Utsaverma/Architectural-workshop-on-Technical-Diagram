# Task status

Written only by the orchestrator, on `main` (CONTRIBUTING.md §5). Rows are matched by the TASK ID at the start of the Item cell. Keep the five columns. Stage is one of `not-started`, `in-progress`, `awaiting-human`, `done`. Owner is `agent` while a lane works, `human` while it waits for the human, and `orchestrator` once merged. Blockers is a short factual summary with UTC times. A row becomes `done` only when the Definition of Done (CONTRIBUTING.md §6) holds.

| Item | Stage | Owner | Blockers | Last update |
|---|---|---|---|---|
| TASK-01 Toolchain and foundation (T001–T009) | awaiting-human | human | Triage answered 2026-12-01T10:48:12Z (Apply recommended: fix FND-01-01..06, accept FND-01-07; log 20261201T104812Z-human-TASK-01-triage-2). Fix round (8dc4b65) and evidence (4ae02d7, 53e04d3) done on task/TASK-01-toolchain-foundation (21 commits, head 53e04d3, merge-base 8494c33, not rebased onto main 588e3dd). Final gate PASS exit 0 on 53e04d3 (11:08:25Z–11:08:27Z, 116 tests OK). 7 findings, 1 triage round, 2 fix rounds, 0 delegated decisions to confirm. Paused at TASK-01:signoff:3 (recorded 11:09:38Z): read the explain-back draft (~/.claude/workflows/state/arch-workshop/TASK-01/explain-back.md); can you explain every material change, and do you merge task/TASK-01-toolchain-foundation into main? Merge not done. TASK-02 readiness check (11:07:46Z): needs-human, 2 spec conflicts (G-7 vs R-07; R-01 protocol vs G-3) | 2026-12-01 |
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
