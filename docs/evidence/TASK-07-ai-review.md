# TASK-07 T035: AI review of the five core views (prompt, inputs, method)

The record behind the findings `AIR-01..AIR-15` in [`../ai-mcp-notes.md`](../ai-mcp-notes.md) "Review findings" (AI-02). Every time is UTC from `date -u`. Commit ids in this file are the ids on the branch after the lane's last rebase onto `main`; the work they name was done on earlier copies of the same patches (`git patch-id --stable`), which differ only in files from `main`. The plan's Evidence maps the earlier ids.

## Who, when, where

| Item | Value |
|---|---|
| Reviewer | AI: Claude Code, model `claude-opus-5-5`, as the implementer of pipeline step "TASK-07 #2 implement" |
| Where | the TASK-07 lane checkout, branch `task/TASK-07-ai-mcp-review`, at commit `a4d5661` |
| When | step started 2026-12-02T05:37:36Z; inputs hashed 2026-12-02T05:42:49Z; findings written between 2026-12-02T05:44:58Z and 05:47:43Z |
| Tools | reading the text of the files listed below. No MCP call: no MCP tools were loaded in this session, and the step's instruction was to make no further MCP calls. The renders were not looked at. |
| Human decisions | none yet. Every finding's Decision is `TODO: human` until the human answers (plan step 4). |

## Prompt

The review ran on these two instructions, quoted.

1. The task plan, [`plans/TASK-07-ai-mcp-review.md`](../../plans/TASK-07-ai-mcp-review.md) step 3:

   > T035: AI review prompt over the five views. Record findings `AIR-01..` (category, severity per data-model §5, rationale) with Decision = `TODO: human`.

2. The text of the pipeline step (written by the workflow script that drives the lane, not typed by the human):

   > Continue with T035: the AI review of the five core views for missing components, bottlenecks and single points of failure; record findings AIR-01.. in docs/ai-mcp-notes.md 'Review findings' with category, severity per data-model section 5 and rationale, Decision 'TODO: human'; then stop at plan step 4 for the human's decisions.

The categories and the table columns come from `assignment.md` §5.7 AI-02; the severity scale and the decision values from `data-model.md` §5.

## How the AI applied the prompt

This checklist is the AI's own reading of the prompt. It was applied to each view and then across the views.

1. **Missing**: an element or relationship that a flow described in the narratives needs but no view draws; a security control that a trust-boundary crossing needs (authentication and authorization) but no view states; a narrative claim with no drawn path; two views that tell the same step differently.
2. **Bottleneck**: an element that every command, event or connection passes through and whose load grows with the number of homes; synchronous calls on a bursty path; a write-heavy shared store.
3. **Single point of failure (SPOF)**: an element on a key flow (FC-01..FC-05) with no redundancy drawn; an external dependency on the request path; a path with no alternative.
4. **Severity**: the `data-model.md` §5 wording (High: likely outage, data loss or security exposure; Medium: degrades reliability, scale or clarity of a key flow; Low: minor, local or cosmetic). The requirement priorities in `assignment.md` §5.1–§5.6 were not read (outside the plan's context), so no severity rests on a MUST or SHOULD.
5. **Proposed change**: only elements from the catalogue (`data-model.md` §1). Each proposal names the contract rules it must keep (`contracts/diagram-contracts.md`) and whether it needs a `SPEC:` change on `main` first (plan step 4).
6. **Not raised**: what was checked and found covered is listed in the notes, so the reader can see what the review looked at.

## Inputs

The five core sources, byte-identical to the ones the T034 MCP calls rendered ([`TASK-07-mcp-tool-calls.md`](TASK-07-mcp-tool-calls.md)). Each hash equals the source stamp on line 1 of its committed render (checked at 2026-12-02T05:42:49Z).

| View | Source | sha256 |
|---|---|---|
| C1 | `diagrams/c4/c1-context.mmd` | `7c53cb207cec084e929efbd262019c670182aef5a3d9d5b6bb541ea78dd30483` |
| C2 | `diagrams/c4/c2-container.mmd` | `958279e67814f438779cdc08680dd128164d7f5381d08a3e74a3298d357d5e64` |
| C3 | `diagrams/c4/c3-component-device-control.mmd` | `04a27a0afe805119e478b290f9901f1a62532821865fd89a259391f588270b59` |
| SEQ | `diagrams/sequence/seq-switch-on-light.mmd` | `5f79876c9bb6f48f6a0c996235017710fa34e7602b0c6a712ad20f5cda2fc354` |
| DEP | `diagrams/deployment/deployment.mmd` | `c1a4dc287ce01c84bdbfbc78a8eeaabc49df3295a8594e03b55db17ddd56c5bc` |

Also read: the five preview pages in `docs/views/` (narratives), `docs/architecture.md`, `README.md`, `data-model.md` §1, §2 and §5, `contracts/diagram-contracts.md`, `assignment.md` §5.7 and §6.2, `spec.md` User Story 5 and Edge Cases, `research.md` R-09. Not read (outside the plan's context): `data-model.md` §3 (reference relationships) and §4 (command state model), and the other sections of `assignment.md`. Where a proposal adds a relationship or touches a command state, the finding says so.

## Output

`docs/ai-mcp-notes.md` "Review findings": 15 findings, `AIR-01..AIR-15` (3 High, 10 Medium, 2 Low; 8 missing, 4 bottleneck, 3 SPOF), each with views, category, severity, rationale, proposed change, spec impact and the AI's recommendation, and `TODO: human` as the decision. No diagram, render or preview was changed in T035.
