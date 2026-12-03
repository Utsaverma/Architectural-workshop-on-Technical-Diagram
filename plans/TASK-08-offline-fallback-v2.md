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

Implementer: AI (Claude Code, model `claude-opus-5-5`), pipeline steps "TASK-08 #1 implement" (T037–T042) and "TASK-08 #2 implement" (the human's decisions recorded, commit ids after the rebase), lane branch `task/TASK-08-offline-fallback-v2`, base `main` `d3d5205`. All times UTC from `date -u`.

- **Setup**: `npm ci` at 2026-12-03T09:03:29Z (lockfile install, human go-ahead `20261201T095702Z-human-npm-run-go-ahead`). Baseline gate on the untouched lane at 2026-12-03T09:06:44Z: `GATE PASS`, `Ran 435 tests ... OK (skipped=1)`.
- **Rebase** (driving session's report): the driving session rebased the lane onto `main` `d3d5205` at 2026-12-03T10:28Z without conflicts; its lane gate passed 2026-12-03T10:28:54Z–10:29:03Z (573 tests OK, skipped=1, 8 sources rendered). The six commits of step #1 are the same patches under new ids (map below); step #2 checked this with `git patch-id --stable` on both ids of each row between 2026-12-03T10:31:09Z and 10:32:31Z: all six equal. Results timed before 10:28Z were taken on the earlier ids; this Evidence cites the current ids. `main` also gained, outside this lane's write scope, `a756a9c` (one phrase reworded in the "Review findings" section of `docs/ai-mcp-notes.md`) and `a201795` (TASK-09 step T046).

| Current id | Earlier id (before the rebase) | Commit |
|---|---|---|
| `67aedad` | `a476d22` | test(v2): check-first contract test |
| `ca3edba` | `7edc3ce` | feat(v2): v2 container view |
| `0c8e290` | `b96f990` | feat(v2): v2 sequence |
| `be86bbd` | `7d0a71b` | feat(v2): v2 deployment view |
| `3a4fbab` | `e6b2ed2` | docs(ai-notes): architecture evolution summary |
| `dda744f` | `72c00e8` | docs(plan): evidence of step #1 |

- **Step 1, T037 (check-first)**: `tests/test_v2_offline.py` encodes contract §6 V-a..V-d, US6 scenarios 1 and 2, and T042. The v1 test classes run on the v2 files: 112 of the 114 v1 checks with their code unchanged (only the module path constants are replaced). Rewritten: C2-e (`hub` is the boundary V-a names) and the catalogue check (§1.5 elements allowed). The sequence uses one replaced helper: with the v1 path nested in the new `alt`, a failure branch is the branch whose own label or own messages name `TIMED_OUT`/`FAILED`.
  - Red, gate, 2026-12-03T09:11:06Z: `python3 scripts/verify.py` → `FAIL tests`, `Ran 573 tests ... FAILED (failures=186, skipped=1)`, `GATE FAIL`. `python3 -m unittest -v tests.test_v2_offline` at 2026-12-03T09:11:18Z: 136 of 138 tests fail (186 failures with sub-tests); only the two V-d tests pass (the v1 sources hold no §1.5 alias).
  - A first red run at 2026-12-03T09:10:34Z counted only 74 failures: when a v2 file was missing, the v2 classes fell back to the v1 class's loaded view. Fixed in the test before any view existed (the v2 classes shadow `diagram`); the red run above is after the fix. Committed red: `67aedad`.
  - Red again after the rebase (step #2), on the tree of `67aedad` extracted with `git archive` into the session scratchpad, with the lane's `node_modules` linked: `python3 -m unittest tests.test_v2_offline` at 2026-12-03T10:32:31Z → `Ran 138 tests ... FAILED (failures=186)`, and `-v` shows two tests passing, the same two as in the red run above. `python3 scripts/verify.py` 2026-12-03T10:32:52Z–10:32:57Z → exit 1: `PASS structure`, `PASS diagrams`, `PASS scope`, `FAIL tests` (`Ran 573 tests ... FAILED (failures=186, skipped=4)`), `PASS render` (`5 source(s) rendered`), `GATE FAIL`. skipped=4, not 1: three checks skip with "no complete git history here (an archive copy or a shallow clone)".
- **Steps 2–3, T038–T041**: the three sources were drafted by the AI (prompt below), rendered with `python3 scripts/render.py`, and previews written with the mermaid block generated from each source. Commits `ca3edba` (C2), `0c8e290` (sequence), `be86bbd` (deployment), each with source, render and preview.
  - Layout checks (scratch scripts in the session scratchpad, not committed; they read the committed SVGs): C2 has one arrow through a box, the straight LAN arrow over the top-right corner of the Realtime Gateway (39 px); a search over element orders of the renderer's grid found no order without it, so the v1 order and offsets were kept, and the C2 preview says so. The estimated label overlaps in C2 equal the v1 render's (two, both in v1). Deployment: the longest edge is API Gateway → Identity Provider at 2,746 units (limit 2,800, FND-05-03), and the hub-border edges leave under the Cloud Sync Agent. Each view was also inspected as a headless-Chrome PNG. The `diagram-render-check` skill was not run in the lane: its files are outside this checkout. The driving session can run it before sign-off.
- **Step 4, T042**: section "Architecture evolution" in `docs/ai-mcp-notes.md` (commit `3a4fbab`): affected views, every changed element (the test computes the list from the sources), changed relationships and steps, design choices for review, the prompt, open points. Step #2 added the human's decisions to that section (commit `7ac5d3b`, no view changed).
- **Step 5**: `git diff main -- diagrams/c4 diagrams/sequence diagrams/deployment | wc -l` → `0` at 2026-12-03T09:52:33Z (v1 untouched). Green gate on `3a4fbab` (before the rebase, see the map) at 2026-12-03T09:53:01Z: `PASS structure`, `PASS diagrams`, `PASS scope`, `PASS tests` (`Ran 573 tests ... OK (skipped=1)`), `PASS render` (`8 source(s) rendered`), `GATE PASS`.
  - After the rebase (step #2): the same `git diff` against `main` `d3d5205` → `0` at 2026-12-03T10:33:47Z. Green gate on `7ac5d3b`, clean tree, 2026-12-03T10:34:48Z–10:34:57Z: exit 0, `PASS structure`, `PASS diagrams`, `PASS scope`, `PASS tests` (`Ran 573 tests ... OK (skipped=1)`), `PASS render` (`8 source(s) rendered`), `GATE PASS`.
- **Not in this task's gate**: `python3 scripts/verify.py --complete --bonus` (TASK-09) fails on sections and links owned by later tasks: no DEL-03 headings "prompts used", "ai-generated improvements", "tools explored" in `docs/ai-mcp-notes.md`, and README.md does not link the notes.
- **Prompt (AI draft, T038–T040, T042)**: the pipeline step's instruction, summarised: implement plan TASK-08 test-first on the lane branch from contract §6 and `data-model.md` §1.5, reusing the v1 assertions, with only the plan's context. Log line `20261203T095056Z-implementer-TASK-08` (returned to the orchestrator). No MCP tool was used.
- **Prompt (step #2)**: that step's instruction, summarised: continue plan TASK-08 from the lane's commits, record the human's answers to the blocker pause where the notes and this Evidence ask for the decision on the design choices, and replace the pre-rebase commit ids. Log line `20261203T103317Z-implementer-TASK-08` (returned to the orchestrator).
- **Human decision on the design choices** (chat, AskUserQuestion, answered 2026-12-03T10:27:42Z, log `20261203T102742Z-human-TASK-08-blocker-1`; also in the summary under "Design choices for review"). The human picked, quoted as the options' labels and texts:
  - For the design choices as drafted: 'Accept all as drafted (Recommended)', whose text read: 'Accept all as drafted; keep token expiry and hub certificate trust as open points. Then review, triage and sign-off run.'
  - For the v2 sequence leaving out v1's optional notification step (SEQ-08, COULD) and its two participants, to stay within contract G-5's 15: 'Accept, leave it out (Recommended)', whose text read: 'v1 keeps the notification step; v2 shows only the offline path and the resync. The summary already lists the removal.' The driving session added this question to the same chat question, because the pause did not ask it.
  - For C1 and C3 staying unchanged: 'Accept, C1 and C3 unchanged (Recommended)', whose text read: 'The notes already give both reasons. No SPEC change.' Also added by the driving session.
- **Still open for the human**: what the hub accepts after the app's JWT expires during a long outage, and how the app trusts the hub's TLS certificate (both kept open by the answer above); the C2 corner crossing (not part of that question; the review decides).
- **Human review and sign-off**: TODO: human.
