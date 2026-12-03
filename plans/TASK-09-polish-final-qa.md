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

<!-- Implementer fills this before sign-off. -->
