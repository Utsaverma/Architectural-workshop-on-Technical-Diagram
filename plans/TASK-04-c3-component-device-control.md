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

Implementer (lane agent), branch `task/TASK-04-c3-component-device-control`, base `main` at `1eca6c3`. Condensed at 2026-12-01T18:33:11Z from the build, the probes and two review fix rounds. Times come from `date -u`.

**Files changed** (`git diff --stat main...HEAD`: five files, all new except this plan):

- `tests/test_c3_component.py`, 48 tests: contracts §3 C3-a..C3-f, with C3-d checked against `c2-container.mmd`; the §0 rules G-1..G-7 for this view; the plan's T022 and T024 rules (only C3 catalogue entries, only the two outcome events on the Event Bus, the §5 topics, the path order of the sequence diagram); regression tests for FND-04-01..04, -06 and -07.
- `diagrams/c4/c3-component-device-control.mmd`: `C4Component`, one `Container_Boundary(deviceControl)` with the ten §1.3 components, and outside it the five §1.2 externals with their C2 macro, name and technology. 15 relationships, each with a technology. Labels 1 to 9 give the data-model §4 order. The device lookup is unnumbered, because §4 orders only authorize, validate and record.
- `rendered/c4/c3-component-device-control.svg`: hash-stamped by `scripts/render.py`.
- `docs/views/c4/c3-component-device-control.md`: H1, a 6-bullet narrative, the image link, and the source in one `mermaid` block equal to the `.mmd`.
- This Evidence section. `c2-container.mmd` and `seq-switch-on-light.mmd` are unchanged.

**Setup.** `npm ci` (go-ahead `20261201T095702Z-human-npm-run-go-ahead`), 2026-12-01T17:09:07Z to 17:09:12Z: "added 192 packages ... found 0 vulnerabilities". Baseline `python3 scripts/verify.py` at 17:09:15Z: GATE PASS (213 tests, 3 sources rendered).

**Check-first (red).**

- T021: 2026-12-01T17:11:18Z `python3 -m unittest tests.test_c3_component`: Ran 19 tests, FAILED (failures=19), each "diagrams/c4/c3-component-device-control.mmd does not exist yet". `python3 scripts/verify.py`: exit 1, FAIL tests (Ran 232 tests, FAILED (failures=19)), GATE FAIL. Test committed alone as `6b90553`. At 17:14:56Z one test still failed (`test_mqtt_topics_follow_conventions`, a `<br/>` split the state topic); the source was fixed, not the test.
- Fix round #7: 18:04:52Z the module ran 47 tests, FAILED (failures=17), all in the seven new FND tests. 18:04:56Z `python3 scripts/verify.py`: exit 1 (Ran 260 tests, FAILED (failures=17)), GATE FAIL. Committed alone as `0416347`, with a docstring-only follow-up `85c93d6`.
- Fix round #8: 18:28:36Z the module ran 48 tests, FAILED (failures=1), in `test_authz_names_the_forwarded_token_claims`. 18:28:40Z `python3 scripts/verify.py`: exit 1 (Ran 261 tests, FAILED (failures=1)), GATE FAIL. Committed alone as `d5bab0e`.
- Probes (test-writer, #3): 21 tests in `9183e93`, all passing on the view. Eleven mutation probes (A to K, 17:41:25Z to 17:41:36Z) each made their target tests fail, and each was reverted (`git diff --quiet`). Probe I needed a second version, because the Timeout & Retry Handler label also names TIMED_OUT, which the test accepts by design.

**Review fixes.** Triaged "fix": FND-04-01, -02, -03, -04, -06, -07. The human's answer to TASK-04:triage:1 ("Apply recommended", chat, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-04-triage-1`) settled FND-04-07 and kept option (b) for FND-04-01.

- FND-04-01 (b): the first narrative bullet names the Automation & Scheduling Engine as a second caller and says it is left out, because data-model §1.2 lists it for C2 and DEP only. Catalogue unchanged.
- FND-04-02: front matter `width: 170`, `c4ShapeMargin: 55` (still 6 shapes per row); every `UpdateRelStyle` offset placed again.
- FND-04-03: every two-line label ends with an empty `<br/>` line, so the technology line sits 17px below the last label line.
- FND-04-04: "3. Record PENDING, new commandId" and "4. Dispatch"; SENT moves to "Saves state; SENT once published", after step 5. The narrative also marks SENT after the publish.
- FND-04-06: the first narrative bullet gives purpose and scope (research R-05).
- FND-04-07: the `authz` description names the userId and homeId that the API Gateway forwards from the validated JWT. No element or relationship added.
- Commits, each with source, render and preview together: `e640969` (FND-04-01..04, -06), `02f5b95` (FND-04-07).

**Render and readability.** `python3 scripts/render.py diagrams/c4/c3-component-device-control.mmd` after every source edit (last run: "1 rendered, 0 failed"). Facts for the next editor:

- 6 shapes per row needs a row width of 1680 (`width` 190 with margin 45, or 170 with 55); other pairs tried wrap to 5 per row.
- The pinned renderer draws only the first `Rel` straight, so the one long link (`cmdApi → tracker`, step 3) is declared first.
- A label's left edge is at the arrow midpoint's x plus `offsetX`, its centre line at the midpoint's y plus `offsetY`.

A scratch probe (not committed) on a Chromium render found no label over a box, arrow, other label or the boundary border, each label nearer its own arrow than any other, and every text at least 10px from the border. After #8 the Authorization Checker box grew from 146 to 184px and the boundary's bottom moved from y=1063 to y=1100. A WebKit raster (macOS Quick Look) of the committed SVG, viewed at 2026-12-01T18:33Z, shows every label readable and clear of the boxes; the step-5 label ends just left of its own arrow.

**Final gate.** 2026-12-01T18:34:05Z to 18:34:10Z, `cab8670` with this Evidence in place: `python3 scripts/verify.py` exit 0, PASS structure, diagrams, scope, tests (Ran 261 tests, OK), render (4 sources rendered), GATE PASS. A run on `cab8670` itself at 18:32:11Z to 18:32:16Z printed the same GATE PASS.

**Done when.** The gate exits 0. Every element outside the boundary matches C2 by name, macro and technology. The command path reads from labels 1 to 9. `c2-container.mmd` is unchanged.

**Open items.**

1. Rebase: `main` is now `d1d0f86` (TASK-05 merged, and `04747ec` SPEC). `git diff --stat 1eca6c3 main` touches nothing in this write scope. Rebase, then run the gate again before the merge.
2. FND-04-05 (retry policy not quantified, and not in the sequence's TIMED_OUT branch): not changed on this branch. Triage (filled on main from the log): deferred. The human chose 'Apply recommended (Recommended)', which set FND-04-01 = fix by a narrative note only, FND-04-02, -03, -04, -06 = fix, FND-04-07 = fix by the forwarded-JWT description, and FND-04-05 = defer (chat question, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-04-triage-1`). The fix blocker on FND-04-07 and FND-04-01 was answered from that same answer (log `20261201T182501Z-orchestrator-TASK-04-fix-blocker-2`).
3. C3-g is review-only: the commandId and idempotency, correlation ID and retry/timeout text in the labels is checked by hand at sign-off.
4. Sign-off (explain-back and merge) (filled on main from the log): 'Merge (Recommended)' (chat question, answered before 2026-12-02T01:33:12Z, the time it was recorded; log `20261202T013312Z-human-TASK-04-signoff-3`). The human accepted the FND-04-05 deferral, the forwarded-JWT wording for the Authorization Checker, and tests that check label wording and read the C2 and sequence sources.
