# CLAUDE.md

A Diagram-as-Code architecture package for a Smart Home Automation System (workshop assignment). It contains no application code. The work is spec-driven: Spec Kit produces the spec, and bounded task plans drive the build.

## Read first, in this order

1. `assignment.md`: requirement IDs, scope, out-of-scope (§3.2), defaults (§9), Definition of Done (§12)
2. `.specify/memory/constitution.md`: Diagram-as-Code only, traceability, **check-first**, one vocabulary, readable C4, honest AI record
3. `CONTRIBUTING.md`: workflow, commits, task plan format, DoD, log format, roles
4. The task plan you are working on, `plans/TASK-nn-*.md`. Read **only** the context it lists, and write **only** its write scope.

## Commands

```bash
python3 scripts/verify.py                       # the gate (must be green before sign-off)
python3 scripts/verify.py --complete [--bonus]  # completeness (TASK-06, TASK-09)
python3 scripts/render.py [diagrams/<p>.mmd ...] # render + hash-stamp into rendered/ (after TASK-01)
python3 -m unittest tests.<module>              # one contract test
npm ci                                          # install the pinned renderer (network; allowed in every lane after TASK-01, see CONTRIBUTING.md §7)
```

## Rules that bite

- Names and aliases come only from `specs/001-smart-home-architecture/data-model.md` §1. A missing element is a `spec-gap`: stop, do not invent it.
- Write the contract test from `contracts/diagram-contracts.md` first and see it fail. Then write the diagram.
- Every `.mmd` has `%% Satisfies: <IDs>` within its first 10 lines: on line 1, or straight after the YAML front matter (flowcharts), because front matter must stay on line 1. Re-render after every edit. Commit the source, render and preview together.
- Path mirror: `diagrams/<p>.mmd` → `rendered/<p>.svg` → `docs/views/<p>.md`.
- Python 3.8, standard library only (the local `python3` is 3.8.10).
- Never commit `plans/_status.md` or `logs/ai-interactions.jsonl` from a task branch. Never commit secrets (`.mcp.json` uses environment-variable placeholders).
- Times come from `date -u`. Never invent commands, results or human decisions. Human-owned fields stay `TODO: human` until answered.
- Do not run `/speckit-implement`. Build through the task plans (CONTRIBUTING.md §2, §10).
