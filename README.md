# Smart Home Automation: architecture package

A Diagram-as-Code architecture package for a Smart Home Automation System, built for the workshop described in [`assignment.md`](assignment.md). It holds Mermaid sources, their rendered SVGs and one preview page per view. It contains no application code.

> This README is the TASK-01 skeleton. The view index and the walkthrough link to `docs/architecture.md` are added once the core views exist (TASK-06), and the bonus material after TASK-09.

## Repository layout

| Path | Contents |
|---|---|
| `diagrams/` | Mermaid sources (`.mmd`), the only place a diagram is authored |
| `rendered/` | SVG renders that mirror the `diagrams/` paths, each stamped with its source hash |
| `docs/views/` | one preview page per source (narrative, image, Mermaid block), mirroring `diagrams/` |
| `docs/evidence/` | bonus evidence (TASK-07) |
| `scripts/` | `verify.py` (the gate) and `render.py` (render and stamp) |
| `tests/` | check-first acceptance checks (`unittest`) and the shared parser `tests/helpers.py` |
| `specs/001-smart-home-architecture/` | spec, plan, research, data model (element catalogue), contracts, quickstart, tasks |
| `plans/` | bounded task plans (`TASK-nn-*.md`) |

Path rule: `diagrams/<p>.mmd` → `rendered/<p>.svg` → `docs/views/<p>.md`.

## Tooling

Versions copied from real `--version` output on 2026-12-01 (UTC):

| Tool | Command | Output |
|---|---|---|
| Node.js | `node --version` | `v22.23.3` |
| Mermaid CLI (`@mermaid-js/mermaid-cli`) | `node_modules/.bin/mmdc --version` | `12.2.0` |
| Python | `python3 --version` | `Python 3.8.10` |

- Node.js must be `v22.13.0` or newer: the pinned `@mermaid-js/mermaid-cli` 12.2.0 declares `node >=22.13.0`, and `package.json` declares the same `engines` floor. npm's default `engine-strict=false` makes an engine mismatch a warning only (`EBADENGINE`), so check `node --version` before `npm ci`.
- The renderer is a local devDependency, pinned to an exact version in `package.json` and locked in `package-lock.json`. The npm packages go into `node_modules/` only; nothing is installed with `npm -g`.
- The renderer drives a headless Chromium through Puppeteer. Puppeteer's install step (run by `npm ci`) downloads that browser once into the per-user cache `~/.cache/puppeteer`, outside the repository and separately from the npm packages. So the renderer also depends on that cache.
- The gate, the render script and the checks are Python 3.8 standard library only. No Python packages are needed.

## Render and verify

First-time setup in a fresh checkout. This needs network access, because `node_modules/` is not committed:

```bash
npm ci
```

Render after editing a source ([quickstart](specs/001-smart-home-architecture/quickstart.md) Scenario 2):

```bash
python3 scripts/render.py                                  # every diagrams/**/*.mmd
python3 scripts/render.py diagrams/c4/c2-container.mmd     # one source
```

Each source is written to `rendered/<same path>.svg`. The first line of the SVG is `<!-- source: diagrams/<path>.mmd sha256:<hex> -->`, so the gate can tell when a render is stale. The script exits non-zero if any source fails to render. Commit the source, the render and the preview page together.

Run the gate before asking for sign-off ([quickstart](specs/001-smart-home-architecture/quickstart.md) Scenario 1):

```bash
python3 scripts/verify.py                       # structure, diagrams, scope, tests, render
python3 -m unittest tests.test_consistency      # one check module on its own
```

A pass prints `PASS` for each check group and exits `0`.

Authoring notes:

- Every source carries a `%% Satisfies: <IDs>` line within its first 10 lines: on line 1, or straight after the YAML front matter when the view uses front matter (the flowcharts). Its element names and aliases come from the catalogue in [`data-model.md`](specs/001-smart-home-architecture/data-model.md) §1.
- Mermaid reads YAML front matter only when `---` is the very first line. In the TASK-01 smoke test, a flowchart with a `%%` line placed before its front matter failed to render (`mmdc` exit 1, parse error on line 1), and the same flowchart with the `%%` line after the front matter rendered. The gate's G-1 check looks for the `%% Satisfies:` line in the first 10 lines, its tests group fails a source whose line is anywhere but line 1 or straight after the front matter (`tests/test_consistency.py`), and its render check fails a source whose front matter is not on line 1.
