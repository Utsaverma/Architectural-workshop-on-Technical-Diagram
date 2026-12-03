# TASK-09: Polish and final QA

- Depends on: TASK-08
- Branch: task/TASK-09-polish-final-qa
- Tasks: T043–T046 (specs/001-smart-home-architecture/tasks.md, Phase 10)
- Story: none (cross-cutting)
- Requirements: DEL-03, DEL-04, GEN-06 (no overlapping labels in the rendered output), assignment.md §12 (all sections)
- Security-relevant: no
- Runs beside: nothing

## Goal

Complete the AI & MCP notes, finish the README index, fix the known render findings by layout only, and pass the full Definition of Done.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `assignment.md` §5.8, §12
- `logs/ai-interactions.jsonl` (source for "Prompts used")
- `docs/ai-mcp-notes.md`, `docs/evidence/`, `README.md`
- `specs/001-smart-home-architecture/quickstart.md` Scenario 4
- For T046 only: the sources, renders and previews of the views it edits, and the tests under `tests/` that read them (they must stay green)
- For T045 only, read-only: `assignment.md` §2.1, §3.2, §5.1–§5.7 and §7; `specs/001-smart-home-architecture/contracts/diagram-contracts.md`; `docs/architecture.md`; every view's source, render and preview under `diagrams/`, `rendered/` and `docs/views/`; the Evidence sections of `plans/TASK-0*-*.md` (where the review-only checks C3-g, S-i and D-g were confirmed). The human chose this: 'Add them read-only (Recommended)' (log `20261203T114812Z-human-TASK-09-readiness`).

## Write scope

`docs/ai-mcp-notes.md`, `README.md`, and this plan's Evidence section.

For T046 only: layout-only edits to `diagrams/c4/c3-component-device-control.mmd`, `diagrams/sequence/seq-switch-on-light.mmd`, `diagrams/deployment/deployment.mmd` and `diagrams/v2/*.mmd`, each with its render under `rendered/` and its preview under `docs/views/`.

## Steps

1. T043: complete the five DEL-03 sections: **Prompts used** (quoted from the log, with dates), **AI-generated improvements** (link the AIR findings and v2), **MCP setup/configuration**, **Tools explored**, **Limitations encountered**. Use real content only. Gaps stay `TODO: human`. In "Architecture evolution", replace TASK-08's line "Human review of the AI output (AI-05): TODO: human" with the human's logged answer at the TASK-08 sign-off: 'Yes, record it as the review (Recommended)' (log `20261203T113125Z-human-TASK-08-signoff-3`, recorded 2026-12-03T11:31:25Z), quoted with that log id and time.
2. T044: add the bonus deliverables to the README index.
3. T046: fix the render findings listed below by layout only: participant or note width, `<br/>` line breaks, `UpdateRelStyle` offsets, element order, layout config. Do not change any element, relationship, label or note wording, or narrative. Re-render after every edit, update the preview, and keep the gate green. Check-first: the findings below are the red; the driving session re-runs the `diagram-render-check` skill on the lane's renders as the green, and the Evidence records both runs. The human accepted this as check-first for these layout-only edits: 'Yes, render-check runs count (Recommended)' (log `20261203T114812Z-human-TASK-09-readiness`). A finding that cannot be fixed by layout alone stays open for the human, with the reason.
   - Found on `main` after the TASK-07 merge (`b65d3f6`; these renders have not changed since). The human chose this step at the TASK-07 sign-off: 'Add a polish step to TASK-09 (Recommended)' (log `20261203T073356Z-human-TASK-07-signoff-10`).
   - C3, 1 warning: `detached-label` eventPublisher -> eventBus: technology '[Kafka/AMQP]' sits 78 px from its own line.
   - Sequence, 5 errors, `text-outside-shape`: 'Device Control Service' spills 5 px outside its shape; 'Device State Service' 6 px; note text 'Light shown as pending, / not yet ON' 8 px outside the note; 'Notification Service' 4 px; 'Push Notification Services' 9 px.
   - Deployment, 4 warnings: `edge-through-text` notification -> msgGateway 'HTTPS 443 (optional)' runs through the group title 'External services'; web -> cdn 'HTTPS 443 (SPA assets)' runs through 'Cloud edge / Public subnet'; `near-miss-alignment` cdn / waf and waf / mqttBroker are 3.5 px off row alignment.
   - The v2 views (TASK-08, merged as `0eae5a7`), render check on `main` `f078449`: the v2 sequence has the same 3 errors as v1 (participants 'Device Control Service' 5 px and 'Device State Service' 6 px, note 'Light shown as pending, / not yet ON' 8 px); the v2 deployment has the same 4 warnings as v1. Not in T046: the C2 LAN arrow through the Realtime Gateway box (FND-08-01) and the v2 deployment LAN edge through the 'User Mobile Device [iOS / Android]' title, which the human accepted at the TASK-08 sign-off ('Accept both (Recommended)', log `20261203T113125Z-human-TASK-08-signoff-3`).
4. T045 (last): run `python3 scripts/verify.py --complete --bonus`, walk every section of §12, and record the results. For the Quality box, DEL-05 covers the five core views only, so `docs/architecture.md` need not link the v2 views; record that reading with the human's decision 'No, core views only (Recommended)' (log `20261203T114812Z-human-TASK-09-readiness`).

## Done when

`python3 scripts/verify.py --complete --bonus` exits 0. Every §12 box is true, or is listed as an open item with the human's decision. The render check reports none of the T046 findings, or the human has accepted the ones left.

## Not in this task

Changing any diagram's content: elements, relationships, label or note wording, or narrative (stop with `blocker` and name the owning task). T046 allows layout-only edits, nothing else.

## Evidence

Pipeline step "TASK-09 #1 implement", implementer (Claude Code, model `claude-opus-5-5`), lane `task/TASK-09-polish-final-qa` from `main` `a6afa8d`. Times are UTC from `date -u`. Log line returned to the driving session: `20261203T121034Z-implementer-TASK-09`.

Pipeline step "TASK-09 #2 implement", same implementer and model, continuing from the lane's commits at `84b573e`: recorded the human's answer to blocker 1 of step #1, 'Accept the four (Recommended)' (chat question, answered 2026-12-03T12:59:01Z, log `20261203T125901Z-human-TASK-09-blocker-1`), here (T046, the §12 walk, Open items) and in the notes (`026b50a`), and cited the driving session's render check as T046's green. No view changed. Gate on `84b573e` before the edits, 13:00:23Z–13:00:33Z: `GATE PASS` (586 tests OK, skipped=1; 8 sources rendered). Log line returned to the driving session: `20261203T130038Z-implementer-TASK-09`.

**Files changed** (`git diff --stat a6afa8d..2162ca7`: 17 files, 164 insertions, 27 deletions; then `84b573e..026b50a`: 1 file, 5 insertions, 3 deletions), plus this Evidence section:

| Commit | Step | Files |
|---|---|---|
| `f059d4c` | T046 C3 | `diagrams/c4/c3-component-device-control.mmd`, its render and preview |
| `2a0fa6c` | T046 sequences | `diagrams/sequence/seq-switch-on-light.mmd`, `diagrams/v2/seq-switch-on-light.mmd`, their renders and previews |
| `5515c70` | T046 deployments | `diagrams/deployment/deployment.mmd`, `diagrams/v2/deployment.mmd`, their renders and previews |
| `1318195` | T043 | `docs/ai-mcp-notes.md` |
| `2162ca7` | T044 | `README.md` |
| `026b50a` | T043, T046 (step #2) | `docs/ai-mcp-notes.md`: the human's acceptance of the four title crossings, the driving session's green run, the step #2 prompt |

Setup: `npm ci` 2026-12-03T11:52:00Z–11:52:04Z, exit 0 ("added 192 packages"), under the go-ahead `20261201T095702Z-human-npm-run-go-ahead`. Gate on the untouched lane, 11:52:07Z–11:52:17Z: `GATE PASS` (586 tests OK, skipped=1; 8 sources rendered).

**Check-first, T043 and T044.** `tests/` is outside this plan's write scope, so no new test was written: the red is the existing completeness checks. `python3 scripts/verify.py --complete --bonus`, 11:52:22Z–11:52:31Z, exit 1: `PASS structure`, `PASS diagrams`, `PASS scope`, `FAIL tests` (586 tests, failures=1: `test_readme_links_ai_mcp_notes (tests.test_coverage_probe.OverviewProbeTests)`, "README.md must link the AI & MCP notes docs/ai-mcp-notes.md (GEN-08, DEL-04)"), `PASS render`, `FAIL complete (+bonus)` ("no section heading containing 'prompts used'", "... 'ai-generated improvements'", "... 'tools explored'" (DEL-03)), `GATE FAIL`. After the notes and the README were written, 12:13:50Z–12:14:00Z, exit 1: `PASS complete (+bonus)`, but `FAIL tests`: `test_notes_and_evidence_cite_only_commits_on_the_branch` flagged two pre-rebase lane commit ids inside quoted prompts (`docs/ai-mcp-notes.md` lines 34 and 47). Each was replaced, in square brackets, by the current id of the same patch, found with `git patch-id --stable` over `main`: `0f1d3ea` and `3346eb8`, both ancestors of the lane head; "Prompts used" says so. Then 12:14:50Z–12:14:59Z, exit 0: every group `PASS`, `PASS complete (+bonus)` (586 tests OK), `GATE PASS`.

**T043, the notes.** New sections "Prompts used" (the `request` fields of the log's AI lines, quoted with their log ids and recorded times, grouped by phase; the log's summary markers kept), "AI-generated improvements" (the views, the triaged FND/SEC findings with their triage log ids, AIR-01..AIR-15 with anchors, the v2 views, the T046 polish) and "Tools explored"; the intro names all five DEL-03 sections; four TASK-09 bullets under "Limitations encountered". In "Architecture evolution" the AI-05 line quotes the human's answer at the TASK-08 sign-off, 'Yes, record it as the review (Recommended)' (chat question, answered before 2026-12-03T11:31:25Z, the time it was recorded; log `20261203T113125Z-human-TASK-08-signoff-3`), and two sentences written before that sign-off now say what it decided (the design-choices paragraph, and Open point 1, accepted there with 'Accept both (Recommended)').

**T044, the README.** A "Bonus deliverables" section: the three v2 views (source, render, preview, Satisfies), the notes, `.mcp.json` and the five `docs/evidence/` files; the layout table names the notes and `.mcp.json`; "Render and verify" adds `python3 scripts/verify.py --complete --bonus`; the authoring note on front matter now covers every view that uses it (the flowcharts, the C4 views and, after T046, the sequences).

**T046, check-first by render check** (the human's choice 'Yes, render-check runs count (Recommended)', log `20261203T114812Z-human-TASK-09-readiness`). The checker is `check_render.py` of the `diagram-render-check` skill, which is not in this repository: it ran read-only from the skill's folder in the main checkout, from the lane root, on the lane's renders, with screenshots and JSON in the session scratchpad (not committed).

- Red, 11:53:12Z–11:53:22Z, on the renders of `a6afa8d`, the six T046 views: exit 1, "6 view(s): 8 error(s), 11 warning(s)", exactly the findings this plan lists: C3 F01 `detached-label` ('[Kafka/AMQP]' 78 px); sequence F01–F05 `text-outside-shape` ('Device Control Service' 5 px, 'Device State Service' 6 px, note 'Light shown as pending, / not yet ON' 8 px, 'Notification Service' 4 px, 'Push Notification Services' 9 px); deployment F01, F02 `edge-through-text`, F03, F04 `near-miss-alignment` 3.5 px; v2 sequence F01–F03 (the three v1 copies); v2 deployment F02–F05 (the four v1 copies) plus F01 and v2 C2 F01, both accepted at the TASK-08 sign-off.
- **C3** (`f059d4c`): the eventPublisher → eventBus label keeps its words on three lines ('9. DeviceCommandAcknowledged' / 'or DeviceCommandFailed' / '{commandId}', then two empty `<br/>` for the label-pitch rule of `tests/test_c3_component.py`), offset (21, 98) → (12, 98). The label is about 216 px wide in two lines and centred over its technology, so no offset could keep it clear of its vertical arrow with the technology within 60 px; narrower lines can. Offsets 14 and 16 brought the warning back (62 and 64 px). The checker does not flag a label crossed by its own arrow, so each candidate was also cropped and viewed: at (12, 98) about 4 px separate the arrow from "9."; with the old two lines at offset 0 and −10 the arrow touched or crossed "9. DeviceCommand...".
- **Sequences** (`2a0fa6c`): YAML front matter `config: sequence: width: 215` on line 1 of both sources, the `%% Satisfies:` line straight after it (line 6). The renderer sized these boxes and the one-participant note narrower than the text it drew (for example 'Device Control Service' 179.84 px of text in a 170 px box). Tried on scratch copies first: width 180 left 'Push Notification Services' (a 191 px box) and the note; `wrapPadding: 24` left the note and added four `text-overlap` errors on autonumber badges; width 215 cleared all. Rendered width: v1 3,662 → 4,121 px, v2 3,730 → 4,114 px. Participant names stay on one line, as G-4 requires.
- **Deployments** (`5515c70`): the WAF label is `WAF<br/>[Managed<br/>WAF]` in both views, three lines like the IoT MQTT Broker's wrapped label; the WAF centre moves from y 1416 to 1419.5, the row of the CDN and the IoT MQTT Broker. Tried on scratch copies: CDN and WAF both on three lines also clears it; CDN alone or declaring the WAF first does not (no box moves).
- **Not fixed by layout, accepted by the human**: in both deployment views, web → cdn through the 'Cloud edge / Public subnet' title and notification → msgGateway through the 'External services' title (4 warnings). Each group title is centred over its group, and the middle box of the group's top row has its arrow from above at the title's centre. Tried on scratch copies, with positions read from the SVG: the declaration order of the boxes in both groups (no box moved), the edge order (`mobile & web → waf` first: the row became IoT MQTT Broker, WAF, CDN and the WAF's arrow crosses the title instead), splitting `mobile & web` into two statements (no change), `<br/>` in both titles (the narrower title stays on the same arrow), re-wrapping the web → cdn label and the hub label (no change), a longer link `-..->` for the optional edge, and `nodeSpacing` (front matter and an `init` directive) and `rankSpacing` (front matter): byte-identical output, and `nodeSpacing: 300` did not change even a three-box flowchart. What would clear them changes a group or an arrow's ends, which is content, not layout (owning tasks TASK-05 for v1, TASK-08 for v2). **Accepted by the human**: returned as blocker 1 of step "TASK-09 #1 implement", answered 'Accept the four (Recommended)' (chat question, answered 2026-12-03T12:59:01Z, log `20261203T125901Z-human-TASK-09-blocker-1`); the option read 'Recorded as accepted; T046 is done. TASK-09 goes on to gate, review, triage and sign-off.' Both deployment views keep the four warnings as drawn, and T046 is done.
- Previews: each changed source's ```` ```mermaid ```` block re-synced to the source (G-7); no narrative changed.
- After the edits, gate 12:09:05Z–12:09:14Z: `GATE PASS` (586 tests OK, skipped=1; 8 sources rendered).
- Re-run as a review aid on the lane head `2162ca7`, all eight renders, 12:16:46Z–12:16:57Z: exit 0, "8 view(s): 0 error(s), 6 warning(s)": C1, C2, C3 and both sequences 0 and 0; deployment F01, F02 and v2 deployment F02, F03 (the four title crossings above); v2 C2 F01 and v2 deployment F01 (accepted at the TASK-08 sign-off). The plan's green is the driving session's re-run on the lane's renders.
- **Green, the driving session's run** (reported to this step in its instruction; not re-run here): `diagram-render-check` on all eight renders of the lane at `84b573e`, 2026-12-03T12:23:10Z: exit 0, 0 errors, 6 warnings, which are the two accepted at the TASK-08 sign-off (v2 C2 F01, v2 deployment F01) and the four title crossings above. None of the plan's other T046 findings is reported. The renders it checked are the renders of the lane head: `git diff --stat 84b573e..026b50a -- diagrams rendered docs/views` is empty. Before asking the human, the same session ran both gates on `84b573e`: `python3 scripts/verify.py` 12:22:46Z–12:22:56Z, pass (586 tests), and `python3 scripts/verify.py --complete --bonus` to 12:23:05Z, pass.

**T045, final gate.** On `2162ca7`, clean tree: `python3 scripts/verify.py --complete --bonus` 12:17:29Z–12:17:39Z: `PASS structure`, `PASS diagrams`, `PASS scope`, `PASS tests` (586 tests OK), `PASS render` (8 sources), `PASS complete (+bonus)`, `GATE PASS`; then `python3 scripts/verify.py` 12:17:39Z–12:17:47Z: `GATE PASS` (586 tests OK, skipped=1; 8 sources rendered).

Re-run in step "TASK-09 #2 implement" on `026b50a` (step #2's notes edit; this Evidence is the only later change), clean tree: `python3 scripts/verify.py --complete --bonus` 13:01:16Z–13:01:26Z, exit 0: `PASS structure`, `PASS diagrams`, `PASS scope`, `PASS tests` (586 tests OK), `PASS render` (8 sources), `PASS complete (+bonus)`, `GATE PASS`; then `python3 scripts/verify.py` 13:01:26Z–13:01:35Z, exit 0: `GATE PASS` (586 tests OK, skipped=1; 8 sources rendered).

**`assignment.md` §12 walk** on `2162ca7`, 12:16:26Z–12:16:39Z. Per-module runs with `VERIFY_COMPLETE=1 VERIFY_BONUS=1 python3 -m unittest tests.<module>` (the flags `--complete --bonus` set): `test_c1_context` 22 OK, `test_c2_container` 35 OK, `test_c3_component` 48 OK, `test_seq_switch_on_light` 40 OK, `test_deployment` 39 OK, `test_consistency` 3 OK, `test_coverage` 36 OK, `test_v2_offline` 151 OK, `test_ai_mcp` 33 OK, `test_ai_review_fixes` 43 OK. The same ten runs on `026b50a` in step #2, 13:02:29Z–13:02:33Z, gave the same counts, all OK. The boxes below hold for both commits; step #2 adds the human's acceptance of the four title crossings (the GEN-06 note after the lists).

Core:

- [x] Every diagram is text-based and committed (GEN-01, DEL-01): `git ls-files diagrams` lists the five core sources and the three v2 sources.
- [x] C1 shows the system boundary, users, hub/devices and external services (C1-01..04): `test_c1_context` OK.
- [x] C2 shows Mobile App, Web App, API Gateway, services covering FC-01..05, databases and brokers (C2-01..06): `test_c2_container` OK.
- [x] C3 decomposes exactly one core service into 5 or more components, consistent with C2 (C3-01..03): `test_c3_component` OK.
- [x] No C4 Level 4 / class diagram exists (OOS-02): `PASS scope`; `grep -rl classDiagram diagrams` finds none.
- [x] The sequence diagram covers command processing, device communication and confirmation to both clients (SEQ-01..04): `test_seq_switch_on_light` OK.
- [x] The deployment diagram shows hosting, the brokers and labelled home ↔ cloud boundaries (DEP-01..03): `test_deployment` OK.
- [x] Every source has a rendered SVG and a Markdown preview (GEN-02, DEL-02): `PASS diagrams` (G-6, G-7), 8 sources.
- [x] Every source renders without errors with the documented command (GEN-05): `PASS render`, 8 sources.
- [x] The §2.1 coverage matrix holds against the actual diagrams: `test_coverage` OK with `VERIFY_COMPLETE=1`.
- [x] No application code was written (OOS-01): `PASS scope`; `git ls-files` shows no code file outside `scripts/`, `tests/`, `.specify/`, `.claude/`, `pipeline/`.

Quality:

- [x] Names match the §7 catalogue in every diagram (GEN-03): `test_consistency` OK (G-4 on all eight sources).
- [x] Relationships are labelled, with protocols from C2 down (GEN-04, C2-07): `python3 -c "from tests import test_coverage as t; print('\n'.join(t.label_report()))"` at 12:16:39Z: C1 6 relationships, C2 34, C3 15, Sequence 32, Deployment 20 (13 between two nodes, the G-3 scope), 0 unlabelled in each, 0 C2 or C3 relationships without technology, title yes for all five; the v2 views by `test_v2_offline` OK.
- [x] Each diagram has a narrative; the README indexes everything (GEN-07, GEN-08, DEL-04, DEL-05): narratives `PASS diagrams` (G-7); the README links every source, render and preview (v1 and v2), the AI & MCP notes and the render instructions with tool versions (`test_readme_links_ai_mcp_notes` now passes); `docs/architecture.md` links the five core views in C1 → C2 → C3 → Sequence → Deployment order (its lines 9–13). Reading recorded for DEL-05: it covers the five core views only, so the overview need not link the v2 views; the human's decision 'No, core views only (Recommended)' (chat question, answered before 2026-12-03T11:48:12Z, log `20261203T114812Z-human-TASK-09-readiness`).
- [x] The sequence diagram shows async acceptance and a failure path (SEQ-05, SEQ-06): `test_seq_switch_on_light` OK (S-f, S-g).
- [x] The deployment diagram annotates connection security and places externals correctly (DEP-04..06): `test_deployment` OK (D-c..D-f).

Bonus:

- [x] AI used to generate, validate, render or modify a diagram, with prompts recorded (AI-01): every view was written by the AI implementers, their prompts are quoted in the notes' "Prompts used", and five render calls went through the MCP tool `generate` (T034, `docs/evidence/TASK-07-mcp-tool-calls.md`).
- [x] An MCP tool interaction is shown with config and evidence (AI-04): `.mcp.json`, the notes' "MCP setup/configuration", the evidence files; `test_ai_mcp` OK.
- [x] An AI review findings table exists with decisions and the resulting changes (AI-02, AI-05): the notes' "Review findings", AIR-01..AIR-15, each decided by the human (log `20261202T060256Z-human-TASK-07-blocker-2`); `test_ai_mcp` OK. The human review of TASK-08's output is its sign-off (log `20261203T113125Z-human-TASK-08-signoff-3`); TASK-09's is its own sign-off (open below).
- [x] An evolved v2 architecture exists for offline fallback, with a before/after summary (AI-03): three v2 views and "Architecture evolution"; `test_v2_offline` OK.
- [x] `docs/ai-mcp-notes.md` covers prompts, improvements, MCP setup, tools explored and limitations (DEL-03): `PASS complete (+bonus)`.

Review-only rules, checked by hand on the current sources: C3-g, the C3 labels name the idempotency key, `commandId`, the correlation ID, the ack timeout, and "no ack: retry, then TIMED_OUT" (`c3-component-device-control.mmd` lines 32–46); S-i, the v1 sequence's `opt Owner enabled notifications for this device` holds `eventBus-)notification` and `notification-)push` (lines 62–64); D-g, Multi-AZ on the Load Balancer, API Gateway, IoT MQTT Broker, Core DB, Telemetry DB, State Cache and the Kubernetes node groups, the Event Bus on 3 AZs, and the Observability Stack drawn with its dotted OTLP edge. The plans of TASK-03, TASK-04 and TASK-05 record them as review-only, and those tasks' review prompts named them (logs `20261201T113106Z-reviewer-TASK-03`, `20261201T173816Z-reviewer-TASK-04`, `20261201T165933Z-reviewer-TASK-05`).

GEN-06 note (no overlapping labels, a SHOULD; the plan's requirement, read through the render check): §12 has no box of its own for it, and the Done-when asks that the render check report none of the T046 findings or that the human accept the ones left. The driving session's run on `84b573e` (2026-12-03T12:23:10Z, above) reports 0 errors and 6 warnings, and the human has accepted all six: the four deployment title crossings (web → cdn through 'Cloud edge / Public subnet', notification → msgGateway through 'External services', in the v1 and v2 deployment views) with 'Accept the four (Recommended)' (answered 2026-12-03T12:59:01Z, log `20261203T125901Z-human-TASK-09-blocker-1`), and the v2 C2 LAN arrow (FND-08-01) and the v2 deployment LAN edge through the 'User Mobile Device [iOS / Android]' title with 'Accept both (Recommended)' (log `20261203T113125Z-human-TASK-08-signoff-3`).

GEN-09 note: the two sequences now start with front matter and carry `%% Satisfies:` straight after it, as the C4 views and flowcharts already do (constitution II 1.0.2, the human's answer 'A: Amend wording (Recommended)', log `20261201T102144Z-human-TASK-01-blocker-1`); `test_consistency` checks the placement.

**Open items** for the human:

- Closed: the four render-check warnings T046 could not clear by layout (both deployment views: web → cdn through 'Cloud edge / Public subnet', notification → msgGateway through 'External services'). The human accepted them: 'Accept the four (Recommended)' (answered 2026-12-03T12:59:01Z, log `20261203T125901Z-human-TASK-09-blocker-1`).
- The human review and sign-off of this task, including the AI-05 review of its AI output: TODO: human.
