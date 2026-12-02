# Research: Smart Home Automation Architecture Package

Phase 0 output. The Technical Context in [plan.md](plan.md) has no open NEEDS CLARIFICATION items. Every decision below either carries an `assignment.md` §9 default or covers tooling and layout that §9 does not.

## R-01 Diagram language

- **Decision**: Mermaid for all views (`C4Context`, `C4Container`, `C4Component`, `sequenceDiagram`, `flowchart` with nested `subgraph`s). (assignment.md D-01)
- **Rationale**: GitHub renders Mermaid natively, so previews need no build step. The bonus names a Mermaid Chart MCP. One language means one renderer and one parser in the checks.
- **Alternatives considered**: C4-PlantUML (the most faithful C4 notation, but needs Java + Graphviz and does not preview on GitHub; kept as the **fallback** for C1–C3 only if Mermaid's C4 layout becomes unreadable); Structurizr DSL (best model-to-views tooling, but heavier and not GitHub-native); D2 (good layouts, little C4 support, no GitHub preview).
- **Risk**: Mermaid's C4 syntax is marked experimental and gives limited layout control. Mitigations: order the elements carefully, use `UpdateLayoutConfig($c4ShapeInRow, $c4BoundaryInRow)` and `UpdateRelStyle` offsets, and keep views small (≤25 elements). If the layout is still unreadable, the fallback needs a recorded decision in this file.

## R-02 Renderer and pinning

- **Decision**: `@mermaid-js/mermaid-cli` as a **local devDependency** with an exact version in `package.json`, a committed `package-lock.json`, and invocation through `node_modules/.bin/mmdc`. TASK-01 picks the version: the newest release that is at least two weeks old at install time. It records the version in the README.
- **Rationale**: A reproducible render with no global install. The gate finds the binary deterministically.
- **Alternatives considered**: a global `npm i -g` (not reproducible); `npx -p` on every run (network on every gate run); the Docker image `minlag/mermaid-cli` (needs a container runtime).
- **Render window** (decided 2026-12-01, human answer on TASK-02:blocker:1): `scripts/puppeteer-config.json` launches Chromium with `--window-size=1800,1400`. Mermaid's C4 renderer limits a row to the screen width, and the default 800 px made the Container view unreadable (overlapping labels, lines through boxes). `scripts/render.py` and the gate pass the file to `mmdc` with `-p` whenever it exists.
- **Note**: mermaid-cli drives a headless Chromium through Puppeteer. The npm install downloads it once (network, human go-ahead). If Chromium sandboxing fails on the machine, TASK-01 adds `scripts/puppeteer-config.json` and records why.

## R-03 Stale-render detection

- **Decision**: `scripts/render.py` writes `rendered/<path>.svg` and inserts one first-line comment, `<!-- source: diagrams/<path>.mmd sha256:<hex> -->`. `scripts/verify.py` recomputes the source hash and fails when the stamp is missing or differs.
- **Rationale**: Byte-comparing re-renders is unreliable, because Mermaid output can vary between runs and versions. A hash stamp is deterministic. Per-file stamps (rather than one manifest file) keep parallel lanes free of merge conflicts.
- **Alternatives considered**: a `rendered/manifest.json` (a single shared file that conflicts across lanes); `.sha256` sidecar files (twice as many files); git mtime comparisons (unreliable after checkout).

## R-04 Check implementation

- **Decision**: Python 3.8 standard library (`unittest`, `re`, `pathlib`). `tests/helpers.py` parses the Mermaid sources with regular expressions for: diagram type, element declarations (alias → label), relationships and messages, boundaries and subgraphs, and the `%% Satisfies:` header. Per-view tests assert the contract items in [contracts/diagram-contracts.md](contracts/diagram-contracts.md).
- **Rationale**: The local `python3` is 3.8.10. No dependency installation is needed, so the gate runs anywhere.
- **Alternatives considered**: pytest (an extra dependency); parsing the rendered SVG (brittle, renderer-version dependent); `uv run` with Python 3.11 (works, but adds a tool for no benefit).

## R-05 C3 target service

- **Decision**: Device Control Service (assignment.md D-02).
- **Rationale**: It sits on the sequence diagram's critical path, so C3 and SEQ reinforce each other.
- **Alternatives considered**: Automation & Scheduling Engine (valid per the source, but it shares nothing with the required sequence diagram).

## R-06 Deployment notation

- **Decision**: Mermaid `flowchart TB` with nested `subgraph`s as trust zones (Home LAN, Internet, Cloud edge, Private app subnet, Private data subnet, External services). Every C2 container appears as a node labelled `<Canonical name> [runtime]`. (assignment.md D-03)
- **Rationale**: Nested zones show the security boundaries most clearly, and flowchart layout is more stable than `C4Deployment`.
- **Alternatives considered**: Mermaid `C4Deployment` (closer to C4, but weak nesting layout); a PlantUML deployment diagram (fallback language only).

## R-07 Preview pages

- **Decision**: One page per source at `docs/views/<path>.md`. It contains an H1 title, a `## Narrative` section of 3–6 bullets, the embedded render (`![...](../../rendered/<path>.svg)` with the correct relative depth), and a fenced ` ```mermaid ` copy of the source. The check asserts that the fenced block equals the source exactly, including the `%% Satisfies:` line (contract G-7). (assignment.md D-04)
- **Rationale**: The page works offline (SVG) and on GitHub (live Mermaid), and a check catches drift.
- **Alternatives considered**: only the SVG (no live preview); only the fenced block (no offline view); a single combined page (lanes would conflict).

## R-08 Parallel lanes

- **Decision**: After TASK-01, TASK-02, TASK-03 and TASK-05 may run two at a time. TASK-04 waits for TASK-02 (C3-03 cross-check against C2) and may then run beside TASK-03 or TASK-05. Bonus tasks run one at a time.
- **Rationale**: Each lane writes a disjoint path set (its own diagram, render, preview, test file and plan evidence). Shared files (README, overview, `tasks.md` checkboxes, status, log) are written only on `main`, after the merge or in TASK-06/09.

## R-09 MCP options for the bonus

- **Decision**: Try the **Mermaid Chart MCP** first (named in the brief). If it is unavailable or needs an account the human cannot use, try a community Mermaid render or validate MCP server. Get setup steps from the provider's current documentation at TASK-07 time. Register the server in a project `.mcp.json` with no secrets (tokens through environment variables).
- **Rationale**: It matches the brief. Project-scoped config is reviewable.
- **Alternatives considered**: no MCP, AI assistant only (allowed for AI-01, but AI-04 is then reported as a limitation, never faked).
- **Human choice (2026-12-02, log `20261202T045949Z-human-mcp-go-ahead`)**: a local community Mermaid MCP server run via `npx` at a pinned version, so diagram sources stay on this machine. The hosted Mermaid Chart connector was offered and not chosen.

## R-10 Evolution topic

- **Decision**: Offline local fallback (assignment.md D-05). v2 files sit at `diagrams/v2/c2-container.mmd`, `diagrams/v2/seq-switch-on-light.mmd` and `diagrams/v2/deployment.mmd`, and the v1 files stay unchanged.
- **Rationale**: It changes three views and shows resilience thinking.
- **Alternatives considered**: Multi-home RBAC (touches C1, C2, C3 and SEQ, but is mostly an authorization detail; kept as a stretch item).
