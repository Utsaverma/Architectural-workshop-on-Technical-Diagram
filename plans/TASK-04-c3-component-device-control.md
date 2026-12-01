# TASK-04: C3 Component view, Device Control Service (US3)

- Depends on: TASK-01, TASK-02 (contract C3-d cross-checks the merged C2 view)
- Branch: task/TASK-04-c3-component-device-control
- Tasks: T021–T024 (specs/001-smart-home-architecture/tasks.md, Phase 5)
- Story: US3, priority P3 (spec.md)
- Requirements: C3-01..C3-05, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no
- Runs beside: TASK-03, TASK-05

## Goal

The Component view of the Device Control Service: at least the seven required components inside its boundary, plus the external containers, brokers and DB, consistent with the merged C2 view. A reader can trace intake → dispatch → ack → event.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 3
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §3
- `specs/001-smart-home-architecture/data-model.md` §1.2, §1.3, §4, §5 (MQTT topics, event names)
- `specs/001-smart-home-architecture/research.md` R-05
- `assignment.md` §5.4 (C3-01..C3-05; C3-05 asks for a correlation ID)
- `diagrams/c4/c2-container.mmd` (read only)
- `diagrams/sequence/seq-switch-on-light.mmd` (read only: the command path order and the event names C3 must match)
- `tests/helpers.py`

## Write scope

`tests/test_c3_component.py`, `diagrams/c4/c3-component-device-control.mmd`, `rendered/c4/c3-component-device-control.svg`, `docs/views/c4/c3-component-device-control.md`, and this plan's Evidence section.

## Steps (check-first)

1. T021: write the test from contracts §3, including C3-d against `c2-container.mmd`. Gate red. Record it.
2. T022: write the source. The command path follows data-model §4: authorize → validate → store PENDING → dispatch → ack → publish. `eventPublisher→eventBus` carries only `DeviceCommandAcknowledged` / `DeviceCommandFailed`; `DeviceStateChanged` belongs to the Device State Service (C2). Use the §5 topic names. Put the `commandId` / idempotency, correlation ID and retry/timeout notes in the labels (C3-05, reviewed by hand).
3. T023: render and inspect.
4. T024: write the preview. The narrative traces the command path and the state machine (data-model §4).
5. Gate green.

## Done when

The gate exits 0. Every external element matches C2 by name. The command path is readable from the labels.

## Not in this task

Changing `c2-container.mmd`. If C2 lacks something C3 needs, stop with `spec-gap`.

## Evidence

<!-- Implementer fills this before sign-off. -->

Implementer (lane agent), branch `task/TASK-04-c3-component-device-control`, recorded 2026-12-01T17:32:50Z.

**Setup.** `npm ci` (lockfile install, allowed by the logged go-ahead `20261201T095702Z-human-npm-run-go-ahead`): 2026-12-01T17:09:07Z to 17:09:12Z, "added 192 packages ... found 0 vulnerabilities". Baseline `python3 scripts/verify.py` at 2026-12-01T17:09:15Z: GATE PASS (213 tests, 3 sources rendered).

**T021, check-first (red).** Wrote `tests/test_c3_component.py` from contracts §3 (C3-a..C3-f, C3-d cross-checked against `c2-container.mmd`) plus the §0 rules for this view (G-1 placement, G-2..G-5). It also checks three source rules the plan states in step T022: every element is a data-model §1 entry whose Views column lists C3; `eventPublisher→eventBus` names `DeviceCommandAcknowledged` and `DeviceCommandFailed` and no relationship names `DeviceStateChanged` (data-model §4); the §5 MQTT topics appear on `dispatcher→mqttBroker` and `mqttBroker→responseConsumer`. "Expected" elements (`registryClient`, `timeoutHandler`, `cmdRepo`, `registry`) are checked for placement when present, not required. C3-g is review-only and not automated.

- 2026-12-01T17:11:18Z `python3 -m unittest tests.test_c3_component`: Ran 19 tests, FAILED (failures=19), each "diagrams/c4/c3-component-device-control.mmd does not exist yet".
- 2026-12-01T17:11:18Z `python3 scripts/verify.py`: exit 1. PASS structure, PASS diagrams, PASS scope, FAIL tests (Ran 232 tests, FAILED (failures=19)), PASS render, GATE FAIL.
- Test committed alone as `6b90553`.

**T022, source.** `diagrams/c4/c3-component-device-control.mmd`: `C4Component`, title "Component view: Device Control Service", one `Container_Boundary(deviceControl, "Device Control Service")` with all ten §1.3 components, and outside it the five C3 externals from §1.2 (`apiGateway`, `registry`, `coreDb`, `eventBus`, `mqttBroker`) with the same macro, name and technology as `c2-container.mmd`. 15 elements, 15 relationships, each with a technology. The numbered labels give the data-model §4 order: intake, 1 authorize (403, nothing stored), 2 validate (422, nothing stored), 3 record PENDING, 4 dispatch and SENT, 5 publish to `homes/{homeId}/devices/{deviceId}/commands`, 6 state report on `homes/{homeId}/devices/{deviceId}/state`, 7 ACKED or FAILED, 8 terminal state, 9 `DeviceCommandAcknowledged` or `DeviceCommandFailed`. C3-05 text, for the reviewer (C3-g): idempotency key and correlation ID on the intake label, `{commandId, correlation ID}` and "expiry = ack timeout" on step 5, `{commandId}` on steps 6 and 9, the idempotency key in the Command Repository description, "retry with same commandId, then TIMED_OUT" on the Timeout & Retry Handler link.

- 2026-12-01T17:14:56Z `python3 -m unittest tests.test_c3_component`: 1 failure, `test_mqtt_topics_follow_conventions` (a `<br/>` split the state topic). Fixed in the source, not the test.

**T023, render and inspect.** `python3 scripts/render.py diagrams/c4/c3-component-device-control.mmd` after every edit (last run: "1 rendered, 0 failed"). Inspected each render as a PNG. Layout notes for the next editor:

- 6 shapes per row needs `c4ShapeMargin` 45 with `width` 190; 48, 50, 55 and 60 were tried and wrap to 5 per row in the pinned render (boundary width 1430 at 48), so the row layout below no longer holds.
- Row 1 holds the six components that talk to an external container, so every external link is short. The pinned renderer draws only the first `Rel` straight and the rest as curves, so the one long link (`cmdApi→tracker`, step 3) is declared first. No line crosses a box.
- `UpdateRelStyle` offsets place every label clear of boxes, lines and the boundary. A label has at most two lines, because a third line overlaps the technology line in this renderer.

**T024, preview.** `docs/views/c4/c3-component-device-control.md`: H1, 6-bullet `## Narrative` (command path, state machine, C2 name match), image link to the render, and the source in one `mermaid` block, copied byte for byte.

**Gate (green).** 2026-12-01T17:31:54Z and again on the final files at 2026-12-01T17:32:34Z: `python3 -m unittest tests.test_c3_component` Ran 19 tests, OK; `python3 scripts/verify.py` exit 0, PASS structure, diagrams, scope, tests (Ran 232 tests, OK), render (4 sources rendered), GATE PASS. Source, render and preview committed together as `9d4d2ff`.

**Done when.** Gate exits 0. Every element outside the boundary matches C2 by name (`test_c3d_every_outside_element_matches_c2_by_name`). The command path reads from the numbered labels. `c2-container.mmd` is unchanged.

**Notes for review (no spec change made).**

1. C2 also shows `automation → deviceControl` ("Issues rule commands"). The C3 view leaves the Automation & Scheduling Engine out, because data-model §1.2 lists it for C2 and DEP only and C3-03 covers the containers the components use. If the human wants that caller drawn in C3, the catalogue Views column changes first (a `SPEC:` change).
2. Retries: data-model §4 has "timeout/retries exhausted → TIMED_OUT", so C3 shows retry with the same `commandId` before TIMED_OUT. The sequence diagram shows only the timeout branch, so the two views agree.
3. The controller loads the device (its home and capabilities) through the Device Registry Client before steps 1 and 2. That link is unnumbered, because data-model §4 orders only authorize, validate and record.

**Review fix round (TASK-04 #7).** Implementer (lane agent), recorded 2026-12-01T18:19:42Z. Findings triaged "fix": FND-04-01, -02, -03, -04, -06, -07.

- Check-first (red): seven regression tests added to `tests/test_c3_component.py`: `test_preview_names_the_c2_neighbours_left_out` (FND-04-01), `test_neighbour_labels_stay_beside_their_arrow` (FND-04-02), `test_label_lines_keep_clear_of_the_technology_line` (FND-04-03), `test_record_step_names_the_new_command_id`, `test_sent_follows_the_publish`, `test_preview_narrative_marks_sent_after_the_publish` (FND-04-04), `test_preview_narrative_opens_with_purpose_and_scope` (FND-04-06). 2026-12-01T18:04:52Z `python3 -m unittest tests.test_c3_component`: Ran 47 tests, FAILED (failures=17), every failure in the seven new tests. 2026-12-01T18:04:56Z `python3 scripts/verify.py`: exit 1, PASS structure, diagrams, scope, FAIL tests (Ran 260 tests, FAILED (failures=17)), PASS render, GATE FAIL. Tests committed alone as `0416347`; a docstring-only follow-up as `85c93d6`.
- FND-04-01, option (b), catalogue unchanged: the first narrative bullet says the Automation & Scheduling Engine also sends rule commands into the same Command API Controller and is left out, because data-model §1.2 lists it for C2 and DEP only. Option (a) would need a `SPEC:` commit that adds C3 to the Views of C-AUT first.
- FND-04-02: front matter `width: 170`, `c4ShapeMargin: 55` (6 shapes per row still fit: 6 × 280 = 1680, the same row width as 190/45). The gap between boxes is now 110px and the boundary's bottom margin 55px. "Device lookup" and "No ack: retry, then TIMED_OUT" sit in the gap beside their arrows; every `UpdateRelStyle` offset was placed again.
- FND-04-03: every two-line label ends with an empty `<br/>` line (source comment explains why), so the technology line sits 17px below the last label line, the same spacing as a one-line label. This replaces the earlier note that a label has at most two lines.
- FND-04-04: "3. Record PENDING, new commandId"; "4. Dispatch"; SENT moves to the tracker → repository label "Saves state; SENT once published" (after step 5, as in the sequence diagram); the narrative marks SENT after the publish. "Retry with the same commandId" moves to the Timeout & Retry Handler description; its arrow reads "No ack: retry, then TIMED_OUT" [scheduled call].
- FND-04-06: first bullet "Purpose and scope" (the one Component view, why this service per research R-05, what it shows and leaves out); the state machine and the C2 name match share one bullet (6 bullets).
- FND-04-07 not fixed: where the Authorization Checker gets the user's home membership and role (forwarded token claims from the API Gateway, or the User & Home Service, which needs a C2 relationship and catalogue change first) is a human decision; the `authz` description is unchanged.
- Render and inspect: `python3 scripts/render.py diagrams/c4/c3-component-device-control.mmd` after every edit (last run "1 rendered, 0 failed"). Checked in a Chromium render with a scratch probe (not committed) that measures every label's text box against boxes, arrows, other labels and the boundary border: no overlaps, each label nearer its own arrow than any other, every text at least 10px from the border, label-to-technology pitch 17px. Checked again in a WebKit raster (macOS Quick Look). Renderer facts used: a label's left edge is at the arrow midpoint's x plus `offsetX`, its centre line at the midpoint's y plus `offsetY`.
- Gate (green): 2026-12-01T18:19:15Z `python3 scripts/verify.py` exit 0, PASS structure, diagrams, scope, tests (Ran 260 tests, OK), render, GATE PASS; again at 2026-12-01T18:20:08Z with this Evidence in place: exit 0, Ran 260 tests, OK, GATE PASS. Source, render and preview committed together as `e640969`.

**Review fix round (TASK-04 #8).** Implementer (lane agent), recorded 2026-12-01T18:30:10Z. The human's answer to TASK-04:triage:1 ("Apply recommended", chat, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-04-triage-1`): FND-04-07, the Authorization Checker uses the userId and homeId the API Gateway forwards from the validated JWT, in the `authz` description only, no spec change; FND-04-01, keep option (b) as applied in #7. FND-04-02, -03, -04 and -06 stay as fixed in `e640969`.

- Check-first (red): `test_authz_names_the_forwarded_token_claims` (FND-04-07) checks that the sequence diagram still has the API Gateway validate the JWT and forward `userId` and `homeId`, that the `authz` description names `userId`, `homeId`, the API Gateway, "forward" and the JWT, and that `cmdApi → authz` stays the checker's only link. 2026-12-01T18:28:36Z `python3 -m unittest tests.test_c3_component`: Ran 48 tests, FAILED (failures=1), "'\buserId\b' not found in 'Checks the user may control this device in this home.'". 2026-12-01T18:28:40Z `python3 scripts/verify.py`: exit 1, PASS structure, diagrams, scope, FAIL tests (Ran 261 tests, FAILED (failures=1)), PASS render, GATE FAIL. Test committed alone as `d5bab0e`.
- FND-04-07 fix: the `authz` description reads "Checks the user may control this device in this home, using the userId and homeId the API Gateway forwards from the validated JWT." The technology stays the catalogue's "Policy check (user ↔ home ↔ device)"; no element, relationship or role model is added. The preview's `mermaid` block was updated to match; the narrative is unchanged.
- Render and inspect: `python3 scripts/render.py diagrams/c4/c3-component-device-control.mmd` "1 rendered, 0 failed". The Authorization Checker box grows from 146 to 184px high, so the boundary's bottom moves from y=1063 to y=1100 (still 55px below the tallest box) and the "1. Authorize" label moves 5px right and 4px down with its arrow. The scratch probe (not committed) reports the same results as on the #7 render apart from those coordinates; a Chromium screenshot of the region shows the label beside its arrow and clear of the boxes.
- Gate (green): 2026-12-01T18:29:59Z `python3 -m unittest tests.test_c3_component` Ran 48 tests, OK; `python3 scripts/verify.py` exit 0, PASS structure, diagrams, scope, tests (Ran 261 tests, OK), render, GATE PASS; again at 2026-12-01T18:30:31Z with this Evidence in place: exit 0, Ran 261 tests, OK, GATE PASS. Source, render and preview committed together as `02f5b95`.
- Open for the merge step: `main` is now `d1d0f86` (TASK-05 merged); nothing in this write scope changed there, and the branch still needs its rebase before merge.
