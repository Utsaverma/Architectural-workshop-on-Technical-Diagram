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

Implementer (lane agent), branch `task/TASK-06-core-integration`, based on `main` at `28adbb5`. All times are UTC on 2026-12-02, from `date -u`. Scratch copies come from `git archive HEAD` into the session scratchpad, outside the repository (`.../scratchpad/task06-red/a`, `/b`, `.../task06-fix/d`, `/e`). No view, render or preview was changed in the lane.

**Files changed** (`git diff --name-only main...HEAD`):

| Path | Step | Commits | What |
|---|---|---|---|
| `tests/test_coverage.py` | T029, fix round | `f54dbb3`, `861a2c6`, `c0dba88` | contracts §7 as 19 asserted cells (COV-a..COV-c, each failure names the owning task); sanity checks against `assignment.md` §2.1 and `data-model.md` §1, §2; G-2/G-3 label checks and `label_report()`; overview and README index checks (DEL-05, GEN-08) |
| `docs/architecture.md` | T030, fix round | `c768460`, `93f973f` | C1 → C2 → C3 → SEQ → DEP sections, each with a narrative, the embedded render and links to the preview, the source and the full-size SVG; coverage table; Key decisions D-01..D-09; no ` ```mermaid ` block |
| `README.md` | T031 | `a929a27` | view index (source, render, preview for all five views), overview link, Specification table, `docs/architecture.md` layout row, `verify.py --complete` command; Tooling and Render sections kept |
| `tests/test_coverage_probe.py` | probes (test-writer) | `a859379` | 19 probe tests. Not in this plan's Write scope; CONTRIBUTING §9 lets the test-writer write under `tests/` |
| this Evidence section | evidence | `00bbcfe`, `20e52f7`, `d75bc24`, this commit | |

**Setup.** `npm ci` (01:41:37Z–01:41:42Z): added 192 packages, 0 vulnerabilities. Baseline `python3 scripts/verify.py` at 01:41:44Z: `GATE PASS` (300 tests OK, 5 sources rendered).

**T029, check-first** (`tests/test_coverage.py`, commit `f54dbb3`). `OverviewIndexTests` skip a missing document unless `VERIFY_COMPLETE=1`, as COV-b does for a missing view.

| UTC | Where | Command | Real result |
|---|---|---|---|
| 01:44:56Z | lane | `python3 -m unittest tests.test_coverage` | 30 tests, `FAILED (failures=21, skipped=4)`: all 19 matrix cells and 4 sanity tests ok; README index red (T031); 4 overview tests skipped (no `docs/architecture.md`) |
| 01:45:11Z | scratch `a`: `git archive HEAD`, then `rm diagrams/sequence/seq-switch-on-light.mmd` | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage.CoverageMatrixTests` | `FAILED (failures=3)`: "FC-01 Control devices / Sequence: the view source diagrams/sequence/seq-switch-on-light.mmd does not exist; owning task TASK-03 (COV-b, DEL-01)", same for FC-02 and FC-04. Without `VERIFY_COMPLETE`: `OK (skipped=3)` |
| 01:45:16Z | scratch `a` | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage` | exit 1, 30 tests, `FAILED (failures=28)`: the 3 COV-b failures, 4 "missing deliverable docs/architecture.md", 21 README index failures |
| 01:45:20Z | scratch `b`: `git archive HEAD`, then delete `Rel(notification, push, ...)` from `diagrams/c4/c2-container.mmd` | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage.CoverageMatrixTests` | exit 1, `FAILED (failures=1)`: "FC-05 Notifications / C2 Container (diagrams/c4/c2-container.mmd): missing \`notification->push\`; owning task TASK-02 (COV-a, COV-c)" |
| 01:45:27Z | lane (merged views) | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage.CoverageMatrixTests tests.test_coverage.MatrixSanityTests` | 23 tests, `OK`: the §2.1 matrix holds on the merged views |
| 01:45:27Z | lane | `python3 scripts/verify.py --complete --no-render` | exit 1: `FAIL tests` (330 tests, failures=25), `FAIL complete` "missing deliverable: docs/architecture.md" |

**T030–T032.** At 01:47:18Z, after `docs/architecture.md` (`c768460`), `VERIFY_COMPLETE=1 python3 -m unittest -v tests.test_coverage.OverviewIndexTests`: the 4 overview tests and the link-resolution test ok, the 2 README tests still red (failures=21). At 01:48:06Z, after `README.md` (`a929a27`), `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage tests.test_toolchain`: 38 tests `OK`; `node --version` `v22.23.3` and `node_modules/.bin/mmdc --version` `12.2.0` still match the README. At 01:48:12Z on `a929a27`, `python3 scripts/verify.py --complete` exit 0: `PASS` structure, diagrams, scope, tests (330 OK), render (5 sources), complete; `GATE PASS`.

**`assignment.md` §12 walk** (01:48:26Z–01:48:33Z; per-module runs with `VERIFY_COMPLETE=1`: `test_c1_context` 22 OK, `test_c2_container` 35 OK, `test_c3_component` 48 OK, `test_seq_switch_on_light` 40 OK, `test_deployment` 39 OK, `test_consistency` 3 OK, `test_coverage` 30 OK).

Core:

- [x] Every diagram is text-based and committed (GEN-01, DEL-01): `git ls-files diagrams` lists the five core `.mmd` sources.
- [x] C1 shows the system boundary, users, hub/devices and external services (C1-01..04): `test_c1_context` OK.
- [x] C2 shows Mobile App, Web App, API Gateway, services covering FC-01..05, databases and brokers (C2-01..06): `test_c2_container` OK; 15 containers inside the boundary.
- [x] C3 decomposes exactly one core service into 5 or more components, consistent with C2 (C3-01..03): `test_c3_component` OK; 10 components in the Device Control Service boundary.
- [x] No C4 Level 4 / class diagram exists (OOS-02): `PASS scope`; `grep -rl classDiagram diagrams` finds none.
- [x] The sequence diagram covers command processing, device communication and confirmation to both clients (SEQ-01..04): `test_seq_switch_on_light` OK.
- [x] The deployment diagram shows hosting, the brokers and labelled home ↔ cloud boundaries (DEP-01..03): `test_deployment` OK.
- [x] Every source has a rendered SVG and a Markdown preview (GEN-02, DEL-02): `PASS diagrams` (G-6, G-7).
- [x] Every source renders without errors with the documented command (GEN-05): `PASS render`, 5 sources.
- [x] The §2.1 coverage matrix holds against the actual diagrams: `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage` OK.
- [x] No application code was written (OOS-01): `PASS scope`; `git ls-files` shows no code file outside `scripts/`, `tests/`, `.specify/`, `.claude/`, `pipeline/`.

Quality:

- [x] Names match the §7 catalogue in every diagram (GEN-03): `test_consistency` OK (G-4).
- [x] Relationships are labelled, with protocols from C2 down (GEN-04, C2-07): at 04:47:52Z `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage` 36 tests OK, including `RelationshipLabelTests` (contracts G-2 and G-3 on the five views); `python3 -c "from tests import test_coverage as t; print('\n'.join(t.label_report()))"` printed: C1 6 relationships, C2 32, C3 15, Sequence 31, Deployment 20 (13 of them between two nodes, the G-3 scope), 0 unlabelled in each; 0 C2 or C3 relationships without technology; title yes for all five.
- [ ] Each diagram has a narrative; the README indexes everything (GEN-07, GEN-08, DEL-04, DEL-05): **open item.** Narratives (G-7), the overview (DEL-05) and the README index of sources, renders, previews and render instructions with tool versions are done and checked. The GEN-08 link to the AI & MCP notes is missing, because `docs/ai-mcp-notes.md` does not exist yet; owned by TASK-09 (T044).
- [x] The sequence diagram shows async acceptance and a failure path (SEQ-05, SEQ-06): `test_seq_switch_on_light` OK (S-f, S-g).
- [x] The deployment diagram annotates connection security and places externals correctly (DEP-04..06): `test_deployment` OK (D-c..D-f).

Review-only cells of contracts §7, observed by the implementer and left for the reviewer: C1 FC-02, the `smartHome↔hub` label reads "Sends device commands, receives device state"; C1 FC-04, the `owner→smartHome` and `member→smartHome` labels say "(mobile and web apps, over the internet)"; sequence FC-05, an `opt` block holds `notification→push`.

**Probes** (`a859379`, `tests/test_coverage_probe.py`, 19 tests). Six lane mutations (P1–P6, 01:58:44Z–01:58:58Z: a Mermaid block in the overview, a deleted D-07 row, an extra D-10 row, swapped C2/C3 embeds, a deleted Sequence narrative, a dropped README deployment link) and six scratch mutations (S1–S6, 01:59:15Z–01:59:17Z: an item dropped from the contracts §7 cell, from `MATRIX` or from contracts §2 C2-f; `verify.py` not setting `VERIFY_COMPLETE`; the zone check ignored; a missing view always skipped) each turned a test red. P3, P5, S2, S5 and S6 left `tests.test_coverage` green and were caught only by the probe tests. Every lane mutation was restored and `git diff --quiet` held. No probe showed wrong behaviour in the delivered files. `python3 scripts/verify.py` at 01:59:41Z and `--complete` at 01:59:45Z exit 0 (349 tests OK, skipped=1: the bonus-only GEN-08 check `test_readme_links_ai_mcp_notes`).

**Review and triage.** Three Low findings: FND-06-01 (the overview offered a full-size link only for the deployment render), FND-06-02 (`MATRIX` is a hand copy of contracts §7, with no drift check), FND-06-03 (the §12 Quality label claim recorded no command). Triage round 0 as the pipeline recorded it (`by: human (TASK-06)`): FND-06-01 fix, FND-06-02 defer, FND-06-03 fix.

Fix round: regression tests first, in `tests/test_coverage.py` (commit `861a2c6`, `label_report` scope in `c0dba88`): `OverviewIndexTests.test_overview_links_every_full_size_render` and `RelationshipLabelTests` with `label_report()`. Scratch copies `d` and `e` come from `git archive HEAD` at `93f973f` and run with `PYENV_VERSION=3.8.10`.

| UTC | Where | Command | Real result |
|---|---|---|---|
| 04:46:44Z | lane, before the overview fix | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage.OverviewIndexTests.test_overview_links_every_full_size_render tests.test_coverage.RelationshipLabelTests` | exit 1, 6 tests, `FAILED (failures=4)`: "docs/architecture.md must link the full-size render rendered/c4/c1-context.svg ..." and the same for C2, C3 and the sequence; the deployment link and the 5 label tests ok |
| 04:47:52Z | lane, after the fix (the tree then committed as `c0dba88` and `93f973f`) | the same command; then `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage`; then the `label_report()` command above | 6 tests `OK`; 36 tests `OK`; the counts in the §12 Quality item |
| 04:48:08Z | scratch `d`: `docs/architecture.md` from `a859379` (before the fix) | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage.OverviewIndexTests.test_overview_links_every_full_size_render` | exit 1, `FAILED (failures=4)`: C1, C2, C3 and the sequence lack the full-size link |
| 04:48:08Z | scratch `e`: technology dropped from `Rel(notification, push, ...)` in C2, the `owner->>mobile` text emptied, the `hub --> homeRouter` label removed | `VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage.RelationshipLabelTests` | exit 1, `FAILED (failures=3)`: "c2-container.mmd line 66: Rel(notification, push) has no technology (G-3, C2-07)", "seq-switch-on-light.mmd line 27: owner->>mobile has no label (G-3, GEN-04)", "deployment.mmd line 64: hub --> homeRouter has no label (G-3, GEN-04)" |

- FND-06-01 fixed in `docs/architecture.md` (`93f973f`): each of the five sections ends with "Full size: [open the full-size SVG](...) to read its labels"; the intro says the page column scales the larger renders down.
- FND-06-03 fixed: the §12 Quality label item above names its commands, their UTC time and their output.

**Final gate** on `d75bc24` (the next commit changes only this Evidence text): `python3 scripts/verify.py` at 04:51:23Z exit 0, `GATE PASS` (355 tests OK, skipped=1; 5 sources rendered); `python3 scripts/verify.py --complete` at 04:51:29Z exit 0, `PASS complete`, `GATE PASS`. `git status --short` was empty at 04:51:33Z, so the re-render left every committed render unchanged. Earlier passes: `93f973f` at 04:48:24Z and 04:48:29Z, `d75bc24` at 04:50:05Z.

**Render and readability notes.**

- This task changed no source, render or preview. `PASS diagrams` (G-6 hash stamp, G-7 preview copy) and `PASS render` hold for all five views.
- `docs/architecture.md` embeds the five renders; the page column scales the wide ones (the sequence and the deployment) down, so every section also links its full-size SVG (FND-06-01). The overview says a live Mermaid preview may lay labels out differently from the pinned `mmdc` render.
- Every relative link and image in `docs/architecture.md` and `README.md` resolves (`OverviewIndexTests.test_index_links_resolve`).

**Open items.**

1. GEN-08: the README link to the AI & MCP notes waits for `docs/ai-mcp-notes.md`, owned by TASK-09 (T044). `test_readme_links_ai_mcp_notes` turns on with `verify.py --complete --bonus`.
2. FND-06-02 is deferred. `tests/test_coverage_probe.py` `MatrixTranscriptionTests` already compare `MATRIX` with the contracts §7 table item by item (probes S1, S2): the human may decide whether that closes the finding.
3. The three review-only cells of contracts §7 (above) await the reviewer's and the human's reading.
4. `tests/test_coverage_probe.py` lies outside this plan's Write scope (test-writer role); the human accepts or rejects it at sign-off.
5. Human sign-off (diff and renders inspected, explain-back, merge decision) (filled on main from the log): 'Merge (Recommended)' (chat question, answered before 2026-12-02T04:59:49Z, the time it was recorded; log `20261202T045949Z-human-TASK-06-signoff-2`). The same answer confirmed the triage taken from the human's 'continue' (FND-06-01 and FND-06-03 fixed, FND-06-02 deferred; log `20261202T044211Z-human-TASK-06-triage-1`) and accepted that the README's AI/MCP-notes link waits for TASK-09. `tests/test_coverage_probe.py` was merged with it.
