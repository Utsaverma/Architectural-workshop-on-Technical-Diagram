# TASK-07 T036: the accepted review findings, applied check-first

The record behind the "Resulting change" column of [`../ai-mcp-notes.md`](../ai-mcp-notes.md) "Review findings" (AI-02, AI-05). Every time is UTC from `date -u`. Commit ids in this file are the ids on the branch after the lane's last rebase onto `main`; the work they name was done on earlier copies of the same patches (`git patch-id --stable`), which differ only in files from `main`. The plan's Evidence maps the earlier ids.

## Who, when, decision

| Item | Value |
|---|---|
| Applied by | AI: Claude Code, model `claude-opus-5-5`, as the implementer of pipeline step "TASK-07 #3 implement" |
| Where | the TASK-07 lane checkout, branch `task/TASK-07-ai-mcp-review`, starting at commit `b0f6c92` |
| When | step started 2026-12-02T06:04:33Z; checks red at 06:46:18Z; checks green at 07:26:43Z |
| Decision applied | the human's logged answer, the option 'AI's recommendation (Recommended)', chat (AskUserQuestion), log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z (the answer came before that time). The line also lists the decision per finding: AIR-01 deferred to TASK-08, AIR-13 deferred, the other 13 accepted, each with the variant the AI recommended |
| Not applied | AIR-01 and AIR-13 (deferred): resulting change `none (deferred)` |

## Prompt

T036 ran on these instructions. Together they are the prompt for the AI-assisted diagram changes of this task (AI-01).

1. The task plan, [`plans/TASK-07-ai-mcp-review.md`](../../plans/TASK-07-ai-mcp-review.md) step 5, quoted (unchanged since T036 started):

   > 5. T036: apply the accepted findings test-first (the contract change first if needed), re-render, update the previews, gate green.

2. The decision it applied: the human's logged answer, the option 'AI's recommendation (Recommended)' (log `20261202T060256Z-human-TASK-07-blocker-2`). With it the human adopted the AI recommendation of every `### AIR-nn` block in [`../ai-mcp-notes.md`](../ai-mcp-notes.md); the "Proposed change" line of each accepted block is the change T036 was asked to make.

3. The text of the pipeline step "TASK-07 #3 implement" was written by the workflow script that drives the lane, not typed by the human. This lane holds no copy of it, so it is not quoted here. Under CONTRIBUTING.md §8 each step's request goes into its line of `logs/ai-interactions.jsonl`, which the orchestrator writes on `main` and which the bonus "Prompts used" section (TASK-09) is built from; lanes do not read or write that log.

## Check-first

In T036, `tests/` was outside this plan's write scope, and a test change would have been a `SPEC:` commit on `main`. The implementer chose to run the checks for the accepted rows as a scratch `unittest` module outside the repository, as T035 had done. It read the lane's files with the lane's own parser, `tests/helpers.py`, and was run as `LANE_ROOT=<lane> python3 -I check_t036.py -v`, outside the gate.

**Correction (triage 3, FND-07-01).** An earlier version of this file said that approach had the human's permission, given in the same answer. It did not: the logged answer `20261202T060256Z-human-TASK-07-blocker-2` says nothing about tests, and the sentence calling the scratch checks acceptable came from the driving session's relaunch note for pause `TASK-07:blocker:2`, not from the human.

**Now in the gate (triage 3, FND-07-02).** At triage 3 the human had the checks put into [`tests/test_ai_review_fixes.py`](../../tests/test_ai_review_fixes.py), class `AcceptedFindingsTest`, using `tests/helpers.py` (log `20261202T090310Z-human-TASK-07-triage-3`). The scratch module was outside the repository and is not available to the triage 3 run, so the 26 checks were written again from the table below, with the same names and assertions. One assertion is stricter than the table says: an accepted row's resulting change may not read "pending the decision", the placeholder the table had before T036.

| Check | Finding | What it asserts |
|---|---|---|
| `test_air02_c2_realtime_checks_jwt_and_home_membership` | AIR-02 | the C2 Realtime Gateway description names the JWT, "on connect" and "only to that home's members" |
| `test_air02_dep_wss_label_names_jwt_check_on_connect` | AIR-02 | the DEP Load Balancer → Realtime Gateway label keeps `WSS` and says `JWT checked on connect` |
| `test_air02_dep_narrative_has_realtime_gateway_check_the_jwt` | AIR-02 | the DEP client bullet has the Realtime Gateway check the JWT on connect, and no longer says the API Gateway validates the WebSocket JWTs |
| `test_air03_c2_and_c3_broker_limit_each_hub_to_its_own_topics` | AIR-03 | the C2 and C3 IoT MQTT Broker descriptions limit each hub certificate to its own `homes/{homeId}/` topics |
| `test_air03_dep_hub_link_names_the_topic_acl` | AIR-03 | the DEP hub-link label or "Hub link" bullet names the topic ACL |
| `test_air04_c2_api_gateway_routes_state_reads` | AIR-04 | C2 has `Rel(apiGateway, deviceState, "Routes state reads", "HTTPS (internal)")` |
| `test_air04_c2_fc02_bullet_names_the_state_read` | AIR-04 | the C2 FC-02 bullet routes state reads through the API Gateway to the Device State Service |
| `test_air05_c3_timeout_handler_redispatches_pending` | AIR-05 | the C3 Timeout & Retry Handler finds PENDING and SENT commands, re-dispatches with the same commandId, then times out |
| `test_air05_c3_acknowledge_bullet_names_the_pending_redispatch` | AIR-05 | the C3 "Acknowledge" bullet names the PENDING re-dispatch |
| `test_air06_c2_broker_forwards_hub_online_offline` | AIR-06 | the C2 IoT MQTT Broker → Device State Service label names `online/offline` and `Last Will` |
| `test_air06_seq_failure_note_says_hub_marked_offline` | AIR-06 | a SEQ note says the Device State Service marked the hub offline |
| `test_air06_narratives_name_hub_presence` | AIR-06 | the C2 FC-02 and SEQ failure bullets name it |
| `test_air07_c2_event_bus_to_realtime_read_by_every_replica` | AIR-07 | the C2 Event Bus → Realtime Gateway label says `every replica` |
| `test_air07_narratives_name_the_fan_out_design_and_scale_path` | AIR-07 | the C2 and DEP narratives say every replica reads all state events and name `homeId` routing |
| `test_air08_dep_api_gateway_and_services_redundant` | AIR-08 | DEP API Gateway `Multi-AZ`; Kubernetes Cluster `2+ replicas per service` |
| `test_air08_dep_and_overview_narratives` | AIR-08 | the DEP narrative and the overview's "Resilience and observability" bullet name the API Gateway and two replicas |
| `test_air09_dep_jwks_is_cached` | AIR-09 | the DEP JWKS label says `cached`; the narrative limits an Identity Provider outage to sign-ins and token refresh |
| `test_air10_c2_rule_commands_jittered_and_rate_limited` | AIR-10 | the C2 rule-command label says `jittered, rate-limited`; the FC-03 bullet names jitter and "leader election or sharding by homeId" |
| `test_air11_c2_key_decisions_name_the_core_db_scale_path` | AIR-11 | the C2 "Key decisions" bullet names read replicas and a database of its own for the Device Control Service |
| `test_air12_c2_notification_reads_recipients` | AIR-12 | C2 has `notification → userHome` "Reads recipients, push tokens, preferences" over `HTTPS (internal)`; the FC-05 bullet names push tokens |
| `test_air14_seq_request_carries_the_idempotency_key` | AIR-14 | the SEQ request message carries the idempotency key |
| `test_air14_seq_failure_branch_retries_before_timed_out` | AIR-14 | the SEQ ack-timer message says `after retries`, a retry publish is drawn before it, and the Acceptance bullet names the key |
| `test_air15_dep_hub_link_bullet_names_backoff_and_jitter` | AIR-15 | the DEP "Hub link" bullet names exponential backoff and jitter |
| `test_every_row_has_the_human_decision_with_a_reason` | all | every row of the table is `**accepted**` or `**deferred**` (AIR-01, AIR-13) with a reason, no `TODO: human` |
| `test_resulting_change_filled` | all | every accepted row has a resulting change; the deferred rows say `none (deferred)` |
| `test_blocks_record_the_decision_source` | all | every `### AIR-nn` block has "Human decision" with the log id, and "Resulting change" |

T036 runs of the scratch module (the real output, summarised):

- **Red**, 2026-12-02T06:46:18Z, on `b0f6c92` before any change: `Ran 26 tests`, `FAILED (failures=70)` (70 counts the subtests), exit 1; no check passed.
- **Views done, notes not yet**, 2026-12-02T07:24:43Z: the 23 view checks `ok`; the 3 notes checks failed (45 subtest failures), exit 1.
- **Green**, 2026-12-02T07:26:43Z: `Ran 26 tests`, `OK`, exit 0.

Runs of `tests/test_ai_review_fixes.py` at triage 3 (the real output, summarised; `<scratchpad>` is the session's temporary folder outside the repository):

- **Red**, 2026-12-02T09:14:45Z: a `git archive` of `b0f6c92` extracted to `<scratchpad>/pre-t036`, the module copied in, then `python3 -m unittest tests.test_ai_review_fixes.AcceptedFindingsTest` there: `Ran 26 tests`, `FAILED (failures=71)` (71 counts the subtests), exit 1; all 26 checks failed, none errored. `b0f6c92` is the last lane commit before the T036 fixes, where T036 started.
- **Green on the lane head before the triage 3 fixes**, `27bb5a5`, 2026-12-02T09:14:45Z: `Ran 26 tests`, `OK`.
- **Green on the lane head after the triage 3 fixes**: see the plan's Evidence, run 5.

The views' own contract tests in `tests/` were not changed in T036 and passed: `python3 -m unittest tests.test_c2_container tests.test_c3_component tests.test_seq_switch_on_light tests.test_deployment tests.test_coverage tests.test_consistency` gave `Ran 201 tests`, `OK` (2026-12-02T07:24Z).

## What changed, view by view

| View | Findings | Change |
|---|---|---|
| C2 | AIR-02, 03, 04, 06, 07, 10, 11, 12 | Realtime Gateway and IoT MQTT Broker descriptions; two new relationships (`apiGateway → deviceState`, `notification → userHome`); three relabelled ones (broker → Device State Service, Event Bus → Realtime Gateway, Automation & Scheduling Engine → Device Control Service); four narrative bullets. Layout, see below. |
| C3 | AIR-03, 05 | IoT MQTT Broker and Timeout & Retry Handler descriptions; the "Acknowledge" bullet. Layout unchanged. |
| SEQ | AIR-06, 14 | step 2 carries the idempotency key; the failure branch draws the retry (step 26), the timer expires after retries (step 27), and its note says the Device State Service has marked the hub offline; the branch is steps 26-32; Acceptance and Failure bullets. |
| DEP | AIR-02, 03, 08, 09, 15 (and the AIR-07 sentence) | API Gateway and Kubernetes Cluster labels; hub-link, WSS and JWKS edge labels; Placement, Hub link, client and Notation bullets. Layout unchanged. |
| Overview | AIR-08 | `docs/architecture.md` section 5 "Resilience and observability" bullet. Nothing else there became untrue. |

Each source was re-rendered with `python3 scripts/render.py <source>` after its last edit, and each preview's ` ```mermaid ` block was replaced with the source text.

## The C2 layout

With the earlier element order (five per row), `apiGateway → deviceState` ran straight through the Automation & Scheduling Engine and the Event Bus, and `notification → userHome` crossed the view diagonally. No label offset can move a line, so the order had to change.

1. A scratch model of the pinned renderer's C4 grid (box sizes measured from the committed render) and of its arrows (each a quadratic curve from box edge to box edge, control point at a quarter of the run in x and half in y) reproduced the committed render: no arrow through an unrelated box and 10 line crossings without the new arrows, three box crossings with them.
2. A search over element orders (iterated local search on four, five and six shapes per row) found one order, four per row, in which no arrow crosses an unrelated box, with 13 line crossings. Its top row is Homeowner, Household Member, Identity Provider, Push Notification Services; inside the boundary: Mobile App, Web App, Notification Service, User & Home Service / Realtime Gateway, API Gateway, Automation & Scheduling Engine, Core DB / Device State Service, Event Bus, Device Control Service, Device Registry Service / State Cache, Telemetry DB, IoT MQTT Broker; in the home network the Smart Home Hub comes before the Smart Devices, so it sits nearer the broker.
3. `c4ShapeMargin` went from 68 to 85 for label room, and `$c4ShapeInRow` from 5 to 4.
4. All 34 `UpdateRelStyle` offsets were set to 0, the view rendered, and a scratch tuner chose each offset from the measured geometry (`extract.cjs` of the `diagram-render-check` skill): each label and technology line within 26-38 px of its own line, clear of every box, group border and title, at least 3-6 px from every other line and 8-16 px from every other label, and nearer its own line than any other (the skill's ambiguous-label rule).
5. Wrapped onto more lines, same words: `Routes rule calls` (and its technology `HTTPS (internal)`), `Publishes command events`, `Reads recipients, push tokens, preferences`. Trailing empty `<br/>` lines keep a multi-line label off its technology line, which also fixed the two collisions the render check found before T036 (`Publishes commands, receives acks` and `Actuates and reads`).

No element, name, technology or relationship meaning changed in the layout work.

## Render checks (`diagram-render-check` skill)

`python3 .claude/skills/diagram-render-check/scripts/check_render.py <render> --shots <scratch> --json <scratch>/findings.json`, run from the lane root (the skill's files are in the human's main checkout, untracked; the lane does not have them). Screenshots stayed in the scratch folder.

| View | Before T036 (committed renders, run right after the 2026-12-02T06:07:23Z baseline gate) | After T036 (2026-12-02T07:26:21Z) |
|---|---|---|
| C2 | 5 errors, 2 warnings (two label/technology overlaps, three ambiguous labels, two near-ambiguous) | 0 errors, 0 warnings |
| C3 | 0 errors, 1 warning (`[Kafka/AMQP]` 78 px from its line) | the same 1 warning |
| SEQ | 5 errors (four participant names and the "pending" note spill 4-9 px out of their boxes) | the same 5 errors |
| DEP | 0 errors, 4 warnings (two lines through group titles, two 3.5 px row misalignments) | the same 4 warnings |

The C3, SEQ and DEP findings are older than T036 and outside the accepted findings, so T036 left them; the crops of the SEQ errors confirm them (the text touches the box border). The new SEQ messages and note, the new DEP labels and the new C3 descriptions added no finding. The overviews of all four views and the dense C2 tiles were also looked at by eye: the C2 labels read as their own arrows' labels, and two "Uses" labels that first sat side by side were moved apart by a larger label spacing in the tuner.

## Gate

- `python3 scripts/verify.py` at 2026-12-02T07:25:51Z: `GATE PASS` (355 tests, OK, skipped=1; 5 sources rendered).
- `python3 scripts/verify.py --complete --bonus` at 2026-12-02T07:26:01Z: `GATE FAIL` with the same six items as before T036 and nothing new: the README link to the notes (TASK-09 T044), the three v2 views (TASK-08), and the DEL-03 headings "prompts used", "AI-generated improvements" and "tools explored" (outside this plan's sections).

## Triage 3: review fixes to the T036 result

Pipeline step "TASK-07 #10 fix (review)", the human's triage of the T036 review (log `20261202T090310Z-human-TASK-07-triage-3`, plan step 5a). Each fix has a regression check in `tests/test_ai_review_fixes.py`, class `TriageThreeFixesTest`; all 12 failed on `27bb5a5` before the fixes (2026-12-02T09:14:19Z: `Ran 38 tests`, `FAILED (failures=21)` counting subtests; the 26 T036 checks passed).

| Finding | Change |
|---|---|
| FND-07-05 | SEQ step 4 forwards the idempotency key: `Forward command {userId, homeId,<br/>deviceId, state: ON,<br/>idempotency key} (HTTPS/REST)`, wrapped over three lines so it stays between its two lifelines; the Acceptance bullet says the API Gateway forwards the command with the key. |
| FND-07-06 | C3: a dispatch deadline is stored at PENDING. Core DB "commands, status, dispatch and ack deadlines"; Command Repository "idempotency key, dispatch and ack deadlines"; Timeout & Retry Handler "Re-dispatches PENDING commands past their dispatch deadline and SENT ones past their ack deadline (same commandId), then times them out."; the "Record and dispatch" and "Acknowledge" bullets, the latter with "the hub ignores a commandId it has already applied". The optional label change on Timeout & Retry Handler → Command Tracker was not made at triage 3; it was made at the sign-off rework (below). |
| FND-07-07 | C2 IoT MQTT Broker → Device State Service `Forwards state reports and<br/>hub online/offline<br/>(birth message / Last Will)<br/><br/>`, and the C2 FC-02 bullet. |
| FND-07-10 | C2 FC-02 (782 → 515 characters), FC-03 (527 → 502) and Key decisions (605 → 491) trimmed; the full AIR-07 and AIR-11 sentences moved to the notes' resulting changes. No C2 bullet is longer than 515 characters, the longest one before T036. |
| FND-07-01, 02, 03, 04, 08, 09, SEC-07-01, 02, 03 | Text only: the notes, this file and the plan's Evidence. |

Each changed source was re-rendered with `python3 scripts/render.py <source>` and its preview's ` ```mermaid ` block replaced with the source text. The changed areas were looked at in screenshots taken with the project's pinned headless Chrome (`node_modules/puppeteer`, a scratch script outside the repository; the `diagram-render-check` skill lives in the human's main checkout, which this step does not use). C2: the three-line presence label sits above its own arrow, clear of every box and of the other labels. C3: the Core DB, Command Repository and Timeout & Retry Handler boxes grow by up to two text lines and hold their text; the layout and every label stay where they were. SEQ: the first try, a two-line step 4, ran past the API Gateway lifeline and its step badge, so the label was wrapped over three lines no wider than its first line, which fits.

## Sign-off rework: the FND-07-06 label

Pipeline step "TASK-07 #28 fix (rework)". At the sign-off the human chose 'Fix both before merging' (chat, AskUserQuestion, log `20261203T073356Z-human-TASK-07-signoff-10`, recorded 2026-12-03T07:33:56Z): current commit ids, and the optional FND-07-06 label change, so that the C3 Timeout & Retry Handler → Command Tracker label covers both cases (the driving session's example: 'Stuck PENDING: re-dispatch; no ack: retry, then TIMED_OUT').

- **The example as written breaks a contract test.** In a scratch `git archive` copy of the lane head `953f713` with only that label changed (2026-12-03T07:39:36Z, Python 3.8.10), `python3 -m unittest tests.test_c3_component` gave `FAILED (failures=4)`: `test_c3f_command_path_hangs_off_the_intake` for the stages 'record PENDING' and 'dispatch' ("the 'record PENDING' arrow starts at timeoutHandler, which is not reached from apiGateway"), plus the render stamp and the preview block, which that copy did not update. The test (on `main`) reads `PENDING` and `dispatch` in any label as command-path stages, and nothing calls the Timeout & Retry Handler. Changing it would be a `SPEC:` commit on `main`, so the label uses other words for the same case: "Unsent" (a command becomes SENT only once it is published) and "re-send".
- **Check first.** `tests/test_ai_review_fixes.py`, class `SignoffTenReworkTest`: the label names a never-published command sent again and keeps "no ack ... retry ... TIMED_OUT" (`test_fnd_07_06_timeout_label_covers_both_overdue_cases`), and each label line has at most 16 characters, the 110 px gap between the two boxes (two `c4ShapeMargin`) at about 6.5 px per character (`test_fnd_07_06_timeout_label_fits_between_its_boxes`). Red on `953f713` at 2026-12-03T07:42:43Z: the first failed (`'No ack: retry, then TIMED_OUT'`), the fit check passed, as the old label fits too. Committed as `713a5a0` before the change.
- **Change** (`85ba091`): `Rel(timeoutHandler, tracker, "Unsent: re-send;<br/>no ack: retry,<br/>then TIMED_OUT<br/><br/>", "scheduled call")`, three text lines and two empty ones, so the last text line stays at or above the label point (FND-04-03); `$offsetY` 25 → 37 keeps the first line where the old first line was. `python3 scripts/render.py diagrams/c4/c3-component-device-control.mmd` at 2026-12-03T07:43:02Z: `1 rendered, 0 failed`; the preview's ` ```mermaid ` block replaced with the source.
- **Render, measured.** The old and new SVGs were loaded in the pinned headless Chrome (`node_modules/puppeteer`, a scratch script outside the repository) and every box, line, path and text measured. Only this label changed: the first line is new, "no ack: retry," replaces "No ack: retry,", and "then TIMED_OUT" and "[scheduled call]" move down 12 px; no box, arrow or other text moved. The label spans x 940.1 to 1035.0 in the gap between the boxes (935 to 1045) and y 1032.4 to 1090.4, below its arrow (which ends at y 1030 at most there), as before, and touches no box and no other text. A screenshot crop showed it readable beside its arrow.
- **Green**: `python3 -m unittest tests.test_c3_component tests.test_labels_probe tests.test_consistency tests.test_satisfies tests.test_ai_review_fixes` at 2026-12-03T07:43:35Z: the 48 C3 checks and both label checks `ok`; the three commit-id checks still failed until the notes, this file and the plan were updated. The `diagram-render-check` skill was not run in the lane; the driving session runs it before the sign-off.
