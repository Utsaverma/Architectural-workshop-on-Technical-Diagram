# TASK-07 T036: the accepted review findings, applied check-first

The record behind the "Resulting change" column of [`../ai-mcp-notes.md`](../ai-mcp-notes.md) "Review findings" (AI-02, AI-05). Every time is UTC from `date -u`.

## Who, when, decision

| Item | Value |
|---|---|
| Applied by | AI: Claude Code, model `claude-opus-5-5`, as the implementer of pipeline step "TASK-07 #3 implement" |
| Where | the TASK-07 lane checkout, branch `task/TASK-07-ai-mcp-review`, starting at commit `555e5b0` |
| When | step started 2026-12-02T06:04:33Z; checks red at 06:46:18Z; checks green at 07:26:43Z |
| Decision applied | the human's answer, 2026-12-02T06:02:56Z, chat (AskUserQuestion), log `20261202T060256Z-human-TASK-07-blocker-2`: accept 13 findings with the variants named there, defer AIR-01 (to TASK-08) and AIR-13 |
| Not applied | AIR-01 and AIR-13 (deferred): resulting change `none (deferred)` |

## Check-first

`tests/` is outside this plan's write scope, and a test change would be a `SPEC:` commit on `main`, so the checks for the accepted rows ran as a scratch `unittest` module outside the repository, as for T035 (the human allowed this approach for T036 in the same answer). It reads the lane's files with the lane's own parser, `tests/helpers.py`, and was run as `LANE_ROOT=<lane> python3 -I check_t036.py -v`. It is not part of the gate.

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

Runs (the real output, summarised):

- **Red**, 2026-12-02T06:46:18Z, on `555e5b0` before any change: `Ran 26 tests`, `FAILED (failures=70)` (70 counts the subtests), exit 1; no check passed.
- **Views done, notes not yet**, 2026-12-02T07:24:43Z: the 23 view checks `ok`; the 3 notes checks failed (45 subtest failures), exit 1.
- **Green**, 2026-12-02T07:26:43Z: `Ran 26 tests`, `OK`, exit 0.

The views' own contract tests in `tests/` were not changed and pass: `python3 -m unittest tests.test_c2_container tests.test_c3_component tests.test_seq_switch_on_light tests.test_deployment tests.test_coverage tests.test_consistency` gave `Ran 201 tests`, `OK` (2026-12-02T07:24Z).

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
