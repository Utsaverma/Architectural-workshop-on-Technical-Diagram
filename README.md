# Smart Home Automation: architecture package

A Diagram-as-Code architecture package for a Smart Home Automation System, built for the workshop described in [`assignment.md`](assignment.md). It holds Mermaid sources, their rendered SVGs and one preview page per view. It contains no application code.

Start with the **[architecture overview](docs/architecture.md)**: it walks through all five views in C1 → C2 → C3 → Sequence → Deployment order, with a narrative for each, the FC-01..FC-05 coverage matrix and the key decisions D-01..D-09.

## Where to find things

| You are looking for | Where it is |
|---|---|
| The diagrams to present, as images | [`presentation/`](presentation/): one rendered diagram per view (five in all), in one folder, numbered in reading order ([table below](#diagrams-to-present)) |
| The diagram code (Mermaid sources) | [`diagrams/`](diagrams/): `c4/` (C1 Context, C2 Container, C3 Component), `sequence/`, `deployment/`, and `v2/` for the offline local fallback versions |
| The renders the gate checks | [`rendered/`](rendered/): one SVG per source, at the source's path, its first line stamped with the source's hash |
| Each view explained | [`docs/views/`](docs/views/): one page per view with a narrative, the image and the Mermaid code |
| The whole architecture in one read | [`docs/architecture.md`](docs/architecture.md) |
| The tooling | [`scripts/`](scripts/): `render.py` turns the code into SVGs and `verify.py` is the gate ([Render and verify](#render-and-verify)) |

## Diagrams to present

One diagram per view, in its latest version. The v2 views for offline local fallback replace v1 for the Container, Sequence and Deployment views. C1 and C3 have no v2, because the fallback changes neither. Every image in [`presentation/`](presentation/) is an exact copy of its render in `rendered/`.

| # | Diagram | Version | Image | Source | Satisfies |
|---|---|---|---|---|---|
| 1 | C1 System Context | v1 | [`01-c1-context.svg`](presentation/01-c1-context.svg) | [`diagrams/c4/c1-context.mmd`](diagrams/c4/c1-context.mmd) | C1-01..C1-06 |
| 2 | C2 Container, with offline local fallback | v2 | [`02-c2-container-v2.svg`](presentation/02-c2-container-v2.svg) | [`diagrams/v2/c2-container.mmd`](diagrams/v2/c2-container.mmd) | AI-03, C2-01..C2-09, FC-01..FC-05 |
| 3 | C3 Component: Device Control Service | v1 | [`03-c3-component-device-control.svg`](presentation/03-c3-component-device-control.svg) | [`diagrams/c4/c3-component-device-control.mmd`](diagrams/c4/c3-component-device-control.mmd) | C3-01..C3-05 |
| 4 | Sequence: switch ON a smart light, with offline local fallback | v2 | [`04-seq-switch-on-light-v2.svg`](presentation/04-seq-switch-on-light-v2.svg) | [`diagrams/v2/seq-switch-on-light.mmd`](diagrams/v2/seq-switch-on-light.mmd) | AI-03, SEQ-01..SEQ-07 |
| 5 | Deployment, with offline local fallback on the Home LAN | v2 | [`05-deployment-v2.svg`](presentation/05-deployment-v2.svg) | [`diagrams/v2/deployment.mmd`](diagrams/v2/deployment.mmd) | AI-03, DEP-01..DEP-08 |

Together these five cover every view requirement except SEQ-08, the optional notification step (a COULD). The v2 sequence leaves it out to stay within 15 participants, and the v1 sequence [`seq-switch-on-light.svg`](rendered/sequence/seq-switch-on-light.svg) still shows it. The notification path itself (FC-05) is still drawn in the v2 Container view. The v1 Container, Sequence and Deployment views stay in `rendered/` and are listed in the [View index](#view-index).

The gate does not check these copies, so a re-render does not refresh them. After re-rendering, copy the renders again:

```bash
cp rendered/c4/c1-context.svg presentation/01-c1-context.svg
cp rendered/v2/c2-container.svg presentation/02-c2-container-v2.svg
cp rendered/c4/c3-component-device-control.svg presentation/03-c3-component-device-control.svg
cp rendered/v2/seq-switch-on-light.svg presentation/04-seq-switch-on-light-v2.svg
cp rendered/v2/deployment.svg presentation/05-deployment-v2.svg
```

## View index

Each view has a Mermaid source, an SVG render stamped with the source's hash, and a preview page with a short narrative, the render and an exact copy of the source in a ` ```mermaid ` block.

| # | View | Source | Render | Preview | Satisfies |
|---|---|---|---|---|---|
| 1 | C1 System Context | [`c1-context.mmd`](diagrams/c4/c1-context.mmd) | [`c1-context.svg`](rendered/c4/c1-context.svg) | [`c1-context.md`](docs/views/c4/c1-context.md) | C1-01..C1-06 |
| 2 | C2 Container | [`c2-container.mmd`](diagrams/c4/c2-container.mmd) | [`c2-container.svg`](rendered/c4/c2-container.svg) | [`c2-container.md`](docs/views/c4/c2-container.md) | C2-01..C2-09 |
| 3 | C3 Component: Device Control Service | [`c3-component-device-control.mmd`](diagrams/c4/c3-component-device-control.mmd) | [`c3-component-device-control.svg`](rendered/c4/c3-component-device-control.svg) | [`c3-component-device-control.md`](docs/views/c4/c3-component-device-control.md) | C3-01..C3-05 |
| 4 | Sequence: switch ON a smart light | [`seq-switch-on-light.mmd`](diagrams/sequence/seq-switch-on-light.mmd) | [`seq-switch-on-light.svg`](rendered/sequence/seq-switch-on-light.svg) | [`seq-switch-on-light.md`](docs/views/sequence/seq-switch-on-light.md) | SEQ-01..SEQ-08 |
| 5 | Deployment | [`deployment.mmd`](diagrams/deployment/deployment.mmd) | [`deployment.svg`](rendered/deployment/deployment.svg) | [`deployment.md`](docs/views/deployment/deployment.md) | DEP-01..DEP-08 |

Every source also satisfies GEN-01..GEN-07 and GEN-09, and the C1 and C2 sources list the FC capabilities they show; the `%% Satisfies:` line of each source has its full list.

## Bonus deliverables

The bonus (`assignment.md` §5.7, AI-01..AI-05, DEL-03): an AI- and MCP-assisted review of the core views and an evolved v2 architecture for **offline local fallback** (decision D-05). The v2 views sit beside the v1 views, which they leave unchanged.

| # | View (v2) | Source | Render | Preview | Satisfies |
|---|---|---|---|---|---|
| 6 | C2 Container v2: offline local fallback | [`c2-container.mmd`](diagrams/v2/c2-container.mmd) | [`c2-container.svg`](rendered/v2/c2-container.svg) | [`c2-container.md`](docs/views/v2/c2-container.md) | AI-03, C2-01..C2-09, FC-01..FC-05 |
| 7 | Sequence v2: switch ON a smart light, with offline local fallback | [`seq-switch-on-light.mmd`](diagrams/v2/seq-switch-on-light.mmd) | [`seq-switch-on-light.svg`](rendered/v2/seq-switch-on-light.svg) | [`seq-switch-on-light.md`](docs/views/v2/seq-switch-on-light.md) | AI-03, SEQ-01..SEQ-07 |
| 8 | Deployment v2: offline local fallback on the Home LAN | [`deployment.mmd`](diagrams/v2/deployment.mmd) | [`deployment.svg`](rendered/v2/deployment.svg) | [`deployment.md`](docs/views/v2/deployment.md) | AI-03, DEP-01..DEP-08 |

Each v2 source also satisfies GEN-01..GEN-07 and GEN-09 (its `%% Satisfies:` line has the full list). C1 and C3 have no v2: the offline fallback changes neither (the notes give the reasons).

| Document | Contents |
|---|---|
| [`docs/ai-mcp-notes.md`](docs/ai-mcp-notes.md) | the AI & MCP notes (DEL-03): prompts used, AI-generated improvements, MCP setup/configuration, tools explored and limitations encountered, plus the AI review findings table AIR-01..AIR-15 with the human's decisions (AI-02, AI-05) and the v1 → v2 before/after summary with the changed elements (AI-03) |
| [`.mcp.json`](.mcp.json) | the project-scoped MCP server configuration (a local Mermaid MCP server at a pinned version, no secrets) |
| [`docs/evidence/TASK-07-mcp-tool-calls.md`](docs/evidence/TASK-07-mcp-tool-calls.md) | the MCP tool calls on the five core sources: times, input hashes, results and transcript excerpts (AI-01, AI-04) |
| [`docs/evidence/TASK-07-mcp-generate-c1-context.svg`](docs/evidence/TASK-07-mcp-generate-c1-context.svg) | one SVG returned by the MCP tool, kept as evidence (not a project render) |
| [`docs/evidence/TASK-07-mcp-server-registry.txt`](docs/evidence/TASK-07-mcp-server-registry.txt) | the MCP servers' registry metadata and the versions `npx` resolved |
| [`docs/evidence/TASK-07-ai-review.md`](docs/evidence/TASK-07-ai-review.md) | the AI review's prompt, method and input hashes (AI-02) |
| [`docs/evidence/TASK-07-t036-fixes.md`](docs/evidence/TASK-07-t036-fixes.md) | the check-first red and green runs of the accepted review fixes |

## Specification

| Document | Role |
|---|---|
| [`assignment.md`](assignment.md) | the requirements baseline: requirement IDs, scope, catalogue, defaults, Definition of Done |
| [`.specify/memory/constitution.md`](.specify/memory/constitution.md) | the non-negotiable principles (Diagram-as-Code, traceability, check-first, one vocabulary) |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | the spec-driven workflow: branches, commits, task plans, gate, AI interaction log |
| [`spec.md`](specs/001-smart-home-architecture/spec.md) | the feature specification |
| [`plan.md`](specs/001-smart-home-architecture/plan.md) | the implementation plan |
| [`research.md`](specs/001-smart-home-architecture/research.md) | the research decisions (R-nn) behind the tooling and notation |
| [`data-model.md`](specs/001-smart-home-architecture/data-model.md) | the element catalogue (canonical names and aliases) and the list of views |
| [`contracts/diagram-contracts.md`](specs/001-smart-home-architecture/contracts/diagram-contracts.md) | what each view must contain, as the checks in `tests/` encode it |
| [`quickstart.md`](specs/001-smart-home-architecture/quickstart.md) | how to render, verify and check completeness |
| [`tasks.md`](specs/001-smart-home-architecture/tasks.md) | the task list, cut into the bounded plans in `plans/` |

## Repository layout

| Path | Contents |
|---|---|
| `diagrams/` | Mermaid sources (`.mmd`), the only place a diagram is authored |
| `rendered/` | SVG renders that mirror the `diagrams/` paths, each stamped with its source hash |
| `presentation/` | one render per view, in its latest version (five), numbered, for presenting ([Diagrams to present](#diagrams-to-present)) |
| `docs/architecture.md` | the overview: every view in C1 → C2 → C3 → Sequence → Deployment order, plus the key decisions |
| `docs/views/` | one preview page per source (narrative, image, Mermaid block), mirroring `diagrams/` |
| `docs/ai-mcp-notes.md` | the AI & MCP notes (bonus, DEL-03) |
| `docs/evidence/` | bonus evidence (TASK-07) |
| `.mcp.json` | the project-scoped MCP server configuration (bonus, TASK-07) |
| `scripts/` | `verify.py` (the gate) and `render.py` (render and stamp) |
| `tests/` | check-first acceptance checks (`unittest`) and the shared parser `tests/helpers.py` |
| `specs/001-smart-home-architecture/` | spec, plan, research, data model (element catalogue), contracts, quickstart, tasks |
| `plans/` | bounded task plans (`TASK-nn-*.md`) |

Path rule: `diagrams/<p>.mmd` → `rendered/<p>.svg` → `docs/views/<p>.md`. The copies in `presentation/` are outside this rule.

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

Check that the core package is complete ([quickstart](specs/001-smart-home-architecture/quickstart.md) Scenario 4). This also requires the five core views, this README and the overview, and `tests/test_coverage.py` then fails on a missing view instead of skipping it:

```bash
python3 scripts/verify.py --complete
```

Check that the bonus is complete as well (the same Scenario 4). This adds the v2 views and the five DEL-03 sections of the AI & MCP notes:

```bash
python3 scripts/verify.py --complete --bonus
```

Authoring notes:

- Every source carries a `%% Satisfies: <IDs>` line within its first 10 lines: on line 1, or straight after the YAML front matter when the view uses front matter (the flowcharts for their title, the C4 views and the sequences for layout config). Its element names and aliases come from the catalogue in [`data-model.md`](specs/001-smart-home-architecture/data-model.md) §1.
- Mermaid reads YAML front matter only when `---` is the very first line. In the TASK-01 smoke test, a flowchart with a `%%` line placed before its front matter failed to render (`mmdc` exit 1, parse error on line 1), and the same flowchart with the `%%` line after the front matter rendered. The gate's G-1 check looks for the `%% Satisfies:` line in the first 10 lines, its tests group fails a source whose line is anywhere but line 1 or straight after the front matter (`tests/test_consistency.py`), and its render check fails a source whose front matter is not on line 1.
