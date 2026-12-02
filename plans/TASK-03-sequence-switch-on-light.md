# TASK-03: Sequence view, switch ON a smart light (US2)

- Depends on: TASK-01
- Branch: task/TASK-03-sequence-switch-on-light
- Tasks: T017–T020 (specs/001-smart-home-architecture/tasks.md, Phase 4)
- Story: US2, priority P2 (spec.md)
- Requirements: SEQ-01..SEQ-08, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no
- Runs beside: TASK-02, TASK-04, TASK-05

## Goal

The end-to-end "switch ON a light" sequence. It shows async acceptance (`202` + `commandId`, pending), device communication through the hub, real-time confirmation to **both** the Mobile App and the Web App, and an offline/timeout failure branch.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 2, Edge Cases
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §4
- `specs/001-smart-home-architecture/data-model.md` §1.1, §1.2, §4, §5
- `assignment.md` §4 (A-02..A-05), §5.5
- `tests/helpers.py`

## Write scope

`tests/test_seq_switch_on_light.py`, `diagrams/sequence/seq-switch-on-light.mmd`, `rendered/sequence/seq-switch-on-light.svg`, `docs/views/sequence/seq-switch-on-light.md`, and this plan's Evidence section.

## Steps (check-first)

1. T017: write the test from contracts §4 (S-a..S-h). Gate red (source missing). Record it.
2. T018: write the source. Happy path, then a `par` fan-out to `mobile` and `web` over WSS, then an `alt` block for the device offline / ack timeout (`TIMED_OUT`/`FAILED`, both clients told). Use the MQTT topics from data-model §5. Optionally add an `opt` notification (S-i).
3. T019: render and inspect.
4. T020: write the preview. The narrative covers acceptance vs confirmation and the failure branch.
5. Gate green.

## Done when

The gate exits 0. The preview shows both clients receiving the ON state and the failure branch.

## Not in this task

Any C4 or deployment file. Catalogue changes (`spec-gap`).

## Evidence

<!-- Implementer fills this before sign-off. -->

Implementer: lane agent (implementer role), lane branch `task/TASK-03-sequence-switch-on-light`. All times are UTC from `date -u`.

### Setup

- 2026-12-01T11:18:36Z: `npm ci` (committed lockfile, network go-ahead `20261201T095702Z-human-npm-run-go-ahead`). Result: "added 192 packages ... found 0 vulnerabilities", exit 0.
- 2026-12-01T11:18:43Z: baseline `python3 scripts/verify.py`: GATE PASS (116 tests OK, "no diagram sources yet").

### Check-first (T017)

- Test: `tests/test_seq_switch_on_light.py`, 13 tests. They cover contracts §4 S-a..S-h plus G-2 (title), G-3 (labels), G-4 (`check_aliases`), G-5 (`check_size`) and a "parser reads every line" check. S-i is review-only and is not automated.
- **Red**, 2026-12-01T11:21:55Z: `python3 -m unittest tests.test_seq_switch_on_light` gave `Ran 13 tests ... FAILED (failures=13)`, each failing with "diagrams/sequence/seq-switch-on-light.mmd cannot be read: [Errno 2] No such file or directory". `python3 scripts/verify.py` gave `FAIL tests` (`Ran 129 tests ... FAILED (failures=13)`) and `GATE FAIL`, exit 1.
- The red test was committed alone as `198aa9b`, before the source existed.
- **Green**, 2026-12-01T11:23:29Z: after T018, `python3 -m unittest -v tests.test_seq_switch_on_light` gave `Ran 13 tests ... OK`.

### Build (T018-T020)

- T018 source: `diagrams/sequence/seq-switch-on-light.mmd`, with `%% Satisfies: SEQ-01..SEQ-08, GEN-01..GEN-09` on line 1. It has 14 declared participants (limit 15), all catalogue aliases with their canonical names, and 30 autonumbered messages. It contains:
  - a happy path;
  - a `par` WSS fan-out to `mobile` and `web`;
  - an `alt`/`else` failure branch (`TIMED_OUT`, `FAILED` on a device error), with its own `par` to both clients;
  - an `opt` notification (`notification` → `push`, S-i).
  - The MQTT topics come from data-model §5.
- T019 render, 2026-12-01T11:24:48Z: `python3 scripts/render.py diagrams/sequence/seq-switch-on-light.mmd` gave "1 rendered, 0 failed", exit 0. The stamp `sha256:deb32de8…935eef` matches `shasum -a 256` of the source.
- Inspection: a PNG made with `mmdc` in the scratch folder, not committed. The first draft was 5071 px wide, so the long labels were wrapped with `<br/>`. The final SVG viewBox is 3581 × 2848. It shows all 30 steps, both `par` blocks, the `opt` block and the `else` branch. There is no syntax-error output.
- T020 preview: `docs/views/sequence/seq-switch-on-light.md` has an H1, a 6-bullet `## Narrative` and a render link. The narrative covers acceptance vs confirmation, the single-connected-client edge case, the failure branch and the `opt` notification. Its `mermaid` block is written from the source file, byte for byte.
- Commit `1f699a5` holds the source, render and preview together.

### Gate

- 2026-12-01T11:25:02Z: `python3 scripts/verify.py` on `1f699a5`: PASS structure, diagrams, scope, tests (`Ran 129 tests ... OK`) and render ("1 source(s) rendered"). GATE PASS, exit 0.

### Notes for review

1. **How Device Control learns about the acknowledgement.** The state report goes from the IoT MQTT Broker to the Device State Service, which is what the "then a message into `deviceState`" step of S-d needs. The Device Control Service then marks the command `ACKED` when it consumes `DeviceStateChanged` from the Event Bus. Data-model §4 says "On ACKED, DeviceStateChanged follows", so this order is a reading of §4, not a literal copy. The other option is that the broker sends the ack to the Device Control Service first. That choice belongs with the C2 and C3 views (TASK-02, TASK-04) and is not settled here.
2. **The S-g test is stricter than the contract.** The test asks that one *branch* of the `alt` names `TIMED_OUT`/`FAILED` and also sends messages to both clients, which is how SEQ-06 says "clients told". The contract text asks this of the whole block. The diagram meets both readings.
3. **The Satisfies line follows the plan.** It uses the plan's Requirements line (`SEQ-01..SEQ-08, GEN-01..GEN-09`). The text of GEN-01..GEN-09 (assignment.md §5.1) was outside this task's read-only context, so it was not checked one ID at a time. The gate confirms that every ID exists.
4. **Box labels.** The labels `Clients`, `Smart Home Platform` and `Home LAN` group participants only. They declare no aliases.

Notes 1, 3 and 4 are superseded by FND-03-01, FND-03-07 and FND-03-06 in the review fix round below.

### Probe tests

- Commit `4f67e69` adds 14 tests (27 in all). Eight probes each changed the source or preview once, ran the tests and restored the file (`git diff --quiet`, exit 0). Every probe made at least one test fail.
- Probe P4 found a gap: with the happy-path `realtime-)web` push deleted, the original S-d test still passed, because the failure-branch push to `web` satisfied it. The new S-d and SEQ-01 tests fail on that change.
- 2026-12-01T11:30:33Z: `python3 scripts/verify.py` gave GATE PASS (143 tests OK), exit 0.

### Rebase onto main

- 2026-12-01T11:32:07Z: `git rebase main` printed "Current branch task/TASK-03-sequence-switch-on-light is up to date." (main was `8cbe086`), exit 0. No commit was rewritten.

### Review fix round (step 7)

Findings FND-03-01..FND-03-08 reached this lane with the decision `fix`.

- **Red**, 2026-12-01T12:13:25Z: 13 regression tests were added to `tests/test_seq_switch_on_light.py`: FND-03-01 (2), FND-03-02 (2), FND-03-03 (1), FND-03-04 (2), FND-03-05 (4), FND-03-06 (1) and FND-03-07 (1). On the reviewed source, `python3 -m unittest tests.test_seq_switch_on_light` gave `Ran 40 tests ... FAILED (failures=13)`. Every new test failed, and no earlier test did. `python3 scripts/verify.py` gave `FAIL tests` (`Ran 156 tests ... FAILED (failures=13)`) and `GATE FAIL`, exit 1 (2026-12-01T12:13:34Z). The tests were committed alone as `4daeae1`.
- **Fix**, commit `8b018b6` (source, render and preview together):
  - FND-03-01: after `hub→mqttBroker`, the broker hands the state report to the Device Control Service as the ack (`mqttBroker-)deviceControl`, MQTT subscription). The service then writes `ACKED` to Core DB and publishes `DeviceCommandAcknowledged`. After that, `DeviceStateChanged` follows through `deviceState` and `eventBus` to `realtime` (data-model §4), so S-d still holds. The `eventBus→deviceControl` message is gone.
  - FND-03-02: the command publish carries `MQTT 5 message expiry = ack timeout`. The `else` note says that the queued command expires in the broker at the ack timeout, so a later reconnect cannot switch the light ON. The branch now covers the hub-offline case only, which is the case SEQ-06 names. It no longer names "retries exhausted", "the light does not answer the hub" or "FAILED on a device error", because none of them was drawn. `TIMED_OUT` meets SEQ-06's `TIMED_OUT/FAILED`.
  - FND-03-03: every Event Bus message names `(Kafka / RabbitMQ / NATS)`, the B-BUS Technology value in data-model §1.2, with the vendors in parentheses (Constitution, D-09). The internal `202 Accepted` names `(HTTPS)`.
  - FND-03-04: the self-messages (steps 3, 5, 6, 26) are one line. The failure note spans `mobile..realtime` and has shorter lines.
  - FND-03-05: fields are kept across hops: `commandId` on `eventBus→realtime`, `homeId` and `deviceId` on `DeviceCommandFailed`, and `deviceId` on both `command.failed` pushes. Both clients get the same payload in each fan-out. The note now says that the Mobile App clears its pending state.
  - FND-03-06: the boxes read `Smart Home Platform: client apps` (Mobile App, Web App) and `Smart Home Platform: cloud backend`, so the system name covers the same elements as in C2.
  - FND-03-07: the Satisfies line (source and preview) is `SEQ-01..SEQ-08, GEN-01..GEN-07, GEN-09`.
  - The preview narrative was rewritten for the new ack path, the expiry and the failure branch, with new step ranges (31 messages). Its `mermaid` block was written from the source file.
- **Render**, 2026-12-01T12:14:53Z: `python3 scripts/render.py diagrams/sequence/seq-switch-on-light.mmd` gave "1 rendered, 0 failed", exit 0. The stamp `sha256:5f79876c…2fc354` matches `shasum -a 256` of the source. The viewBox is 3674 × 2998.
- **Inspection**: PNGs were made with `mmdc` (`--size 3700`, and `-s 3` for close-ups) in the scratch folder and not committed. They show all 31 steps, both `par` blocks, the `opt` block and the `else` branch, and there is no syntax-error output. The note texts fit their boxes: the failure note box is 639 px wide, the "Both clients show" note box 250 px and the hub-offline note box 635.5 px. The self-message labels sit on one line above their badges, so no word is hidden. Residual: at 3x zoom, a badge still touches the lower edge of one or two glyphs where the label crosses the lifeline, for example the "tu" in "signature" at step 3.
- **Green**, 2026-12-01T12:17:08Z: `python3 -m unittest tests.test_seq_switch_on_light` gave `Ran 40 tests ... OK`.
- **Gate** (FND-03-08), 2026-12-01T12:17:35Z: `python3 scripts/verify.py` on `8b018b6`, with a clean tree, gave PASS for structure, diagrams, scope, tests (`Ran 156 tests ... OK`) and render ("1 source(s) rendered"). GATE PASS, exit 0. The commit that adds this Evidence changes only this section of the plan.

Notes for review (fix round):

1. **FND-03-01 ack wording.** The ack is the hub's message on the `.../state` topic, because data-model §5 has no separate ack topic. The Device Control Service receives it by subscription.
2. **FND-03-02 guard.** This fix uses the reviewer's first option, the broker message expiry, and not a hub-side deadline check.
3. **FND-03-04 note test.** This is a source heuristic, because research R-04 says tests read the sources, not the SVG. It allows 28 characters per participant gap that a note spans, and it uses the narrowest span the gaps allow, because the span shrinks when other labels get shorter. It also flagged the second line of the old hub-offline note (62 > 56 characters), which had rendered inside a wider 649.5 px box.
4. **FND-03-06 test.** The test accepts either fix the reviewer named: a box that uses the system name holds both apps, or no box uses the system name.
5. **FND-03-07 source.** The fix follows the human's answer in SPEC commit `1270f67` on `main` ("views satisfy GEN-01..GEN-07 and GEN-09"; its message says the answers were logged at 2026-12-01T12:05:07Z). This lane branch predates that commit, so the plan's Requirements line here still reads `GEN-01..GEN-09` until the lane is rebased. That line is outside this step's write scope.
6. **FND-03-08 has no automated test.** A test cannot know which commit is the last one on the lane. The gate run above is on the last commit that changes the view. The pipeline's own gate run covers the final commit.

### Final gate

- 2026-12-01T12:19:36Z to 12:19:42Z (pipeline run) and 2026-12-01T12:20:20Z to 12:20:23Z (this step, clean tree): `python3 scripts/verify.py` on `7325a43` gave PASS for structure, diagrams, scope, tests (`Ran 156 tests ... OK`) and render ("1 source(s) rendered"). GATE PASS, exit 0.
- The commit that adds this section changes only the Evidence section. The gate is run again on that commit, and its result goes back to the pipeline.

### Files changed (`git diff --stat main...HEAD`)

- `tests/test_seq_switch_on_light.py` (new, 40 tests)
- `diagrams/sequence/seq-switch-on-light.mmd` (new)
- `rendered/sequence/seq-switch-on-light.svg` (new, stamp `sha256:5f79876c…2fc354`, which matches the source)
- `docs/views/sequence/seq-switch-on-light.md` (new)
- `plans/TASK-03-sequence-switch-on-light.md` (Evidence section only)

### Open items

1. **The lane is behind main.** `main` now has `074b5e9` and `1270f67`. `1270f67` widens the render window (`scripts/puppeteer-config.json`, 1800x1400) and changes this plan's Requirements line to `GEN-01..GEN-07, GEN-09`. The committed SVG was rendered before that window change. After the next rebase, run `python3 scripts/render.py diagrams/sequence/seq-switch-on-light.mmd` and the gate again, and commit any changed render with its source and preview.
2. **Render residual (FND-03-04).** At 3x zoom, a number badge still touches the lower edge of one or two glyphs where a self-message label crosses the lifeline, for example at step 3.
3. **The failure branch draws only `TIMED_OUT`.** SEQ-06 says `TIMED_OUT/FAILED`. The fix round dropped the undrawn `FAILED` device-error case (FND-03-02). Whether `TIMED_OUT` alone meets SEQ-06 is for the human to confirm. Confirmed at sign-off (below).
4. **The ack path must match C3.** The broker now delivers the ack to the Device Control Service (FND-03-01). The C3 view (TASK-04) is built in another lane and was not read here, so the two views have not been compared.
5. **Triage record.** The pipeline passed the decision `fix` for FND-03-01..FND-03-08 to this lane. The human's logged answer (log id and UTC time) is not in this lane, so the triage field below stayed open in the lane. It was filled on main from the log after the merge.

### Sign-off

- Review (reviewer role): ran. Findings FND-03-01..FND-03-08 were applied in the review fix round above.
- Triage of review findings (filled on main from the log): 'Apply recommended' (fix FND-03-01..06 and FND-03-08; FND-03-07 left to a spec decision) and, in the same answer set, 'Drop GEN-08 (Recommended)', which made FND-03-07 a fix: all eight = fix (chat question, 2026-12-01T12:05:07Z, logs `20261201T120507Z-human-TASK-03-triage-1` and `20261201T120507Z-human-gen-ids`).
- Human sign-off (explain-back + merge decision) (filled on main from the log): 'Merge (Recommended)' (chat question, 2026-12-01T15:58:23Z, log `20261201T155823Z-human-TASK-03-signoff-2`). The human accepted the agent's choices named in the question: the broker hands the hub's state report to the Device Control Service as the ack; the failure branch draws `TIMED_OUT` only, as meeting SEQ-06; the queued command expires in the broker at the ack timeout (MQTT 5); the box names "Smart Home Platform: client apps" and "Smart Home Platform: cloud backend".
