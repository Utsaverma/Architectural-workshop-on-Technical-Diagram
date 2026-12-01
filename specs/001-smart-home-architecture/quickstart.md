# Quickstart: build, verify and preview the architecture package

A validation guide for this feature. It covers what to run and what a pass looks like. Implementation steps live in [tasks.md](tasks.md) and `plans/TASK-nn-*.md`.

## Prerequisites

| Need | Check | Expected |
|---|---|---|
| Python 3.8+ | `python3 --version` | `Python 3.8` or newer |
| Node.js ≥ 22.13.0 (required by mermaid-cli 12.2.0) | `node --version` | `v22.13.0` or newer (v22.23.3 on this machine) |
| Local renderer (after TASK-01) | `node_modules/.bin/mmdc --version` | the version pinned in `package.json` |

First-time setup (TASK-01 does this once; it needs network access and the human's go-ahead):

```bash
npm ci
```

## Scenario 1: the gate (every task, before sign-off)

```bash
python3 scripts/verify.py
```

A pass prints `PASS` for each check group and exits `0`:

- **structure**: process files present; task plans parse (IDs, `Depends on`, `Branch`, no cycles); every plan has a status row; every `tasks.md` item is claimed by exactly one plan.
- **diagrams**: for every `diagrams/**/*.mmd`: the `%% Satisfies:` IDs exist; the render stamp matches the source; the preview page is complete ([contracts](contracts/diagram-contracts.md) §0 G-1, G-6, G-7).
- **scope**: no `classDiagram`, and no application or infrastructure code (G-9).
- **tests**: `python3 -m unittest discover -s tests -t .` passes (per-view contracts, catalogue, consistency).
- **render**: every source renders with `node_modules/.bin/mmdc` (G-8). Skipped, with a note, while no diagrams exist.

Check-first, expected failure: right after a task writes its view tests and before the view exists, the gate exits `1`, and the new tests fail because the file is missing. That red state is the proof that the checks run.

## Scenario 2: render after editing a source

```bash
python3 scripts/render.py            # all sources
python3 scripts/render.py diagrams/c4/c2-container.mmd   # one source
```

Both scripts pass `scripts/puppeteer-config.json` (a 1800×1400 browser window, research R-02) to `mmdc`, so wide C4 views get room for 5 shapes per row.

Expected: `rendered/<same path>.svg` is (re)written, and its first line is `<!-- source: diagrams/<path>.mmd sha256:<hex> -->`. Running the gate again shows the render-stamp check passing. Commit the source, the render and the preview together.

## Scenario 3: preview

- **On GitHub**: open `docs/views/<path>.md`. The fenced ` ```mermaid ` block renders live.
- **Offline**: open `rendered/<path>.svg`, or the same preview page in an editor with a Markdown preview.
- **Whole package (after TASK-06)**: open `docs/architecture.md` and walk C1 → C2 → C3 → SEQ → DEP.

## Scenario 4: completeness (TASK-06 and the phase close)

```bash
python3 scripts/verify.py --complete          # core: all 5 views + README + docs/architecture.md
python3 scripts/verify.py --complete --bonus  # also the v2 views + docs/ai-mcp-notes.md (TASK-09)
```

Expected: exit `0`. Then walk `assignment.md` §12 by hand. The checkboxes it leaves for review (C3-g, S-i, D-g) are confirmed by the reviewer.

## Scenario 5: drive tasks with the pipeline (optional)

Report what is ready, read-only (no changes):

```text
Workflow({ name: "task-pipeline", args: <pipeline/task-pipeline.args.json with mode "plan", baseHead filled> })
```

Expected: `result.status == "plan"`. The ready set is `TASK-01` while nothing is merged. Starting `mode: "run"` needs the human's go-ahead (CONTRIBUTING.md §10).
