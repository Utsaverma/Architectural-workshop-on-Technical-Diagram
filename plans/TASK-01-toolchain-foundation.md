# TASK-01: Toolchain and foundation

- Depends on: none
- Branch: task/TASK-01-toolchain-foundation
- Tasks: T001–T009 (specs/001-smart-home-architecture/tasks.md, Phases 1–2)
- Story: none (Setup + Foundational; blocks every story)
- Requirements: GEN-02, GEN-03, GEN-05, GEN-08 (setup part), Constitution I, III, IV
- Security-relevant: no
- Network: yes, `npm install` once. Human go-ahead given: 'Run, allow npm (Recommended)' (chat, 2026-12-01T09:57:02Z, log 20261201T095702Z-human-npm-run-go-ahead).
- Runs beside: nothing

## Goal

A pinned local renderer, a hash-stamping render script, the folder skeleton, the README skeleton, and the shared Mermaid parser plus cross-view checks. After this task, every story task can write its contract tests and diagrams on top.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/plan.md` (Technical Context, Project Structure)
- `specs/001-smart-home-architecture/research.md` R-02, R-03, R-04
- `specs/001-smart-home-architecture/data-model.md` §1 (table shapes and alias rules) and §2
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0
- `specs/001-smart-home-architecture/quickstart.md`
- `assignment.md` §7 (for `tests/test_catalogue.py`)
- `scripts/verify.py` (read; extend only if a check is wrong, and say so in Evidence)

## Write scope

`package.json`, `package-lock.json`, `scripts/render.py`, `scripts/puppeteer-config.json` (only if needed, with the reason in Evidence), `README.md`, `tests/__init__.py`, `tests/helpers.py`, `tests/test_helpers.py`, `tests/test_catalogue.py`, `tests/test_consistency.py`, the `.gitkeep` files under `diagrams/`, `rendered/`, `docs/views/`, `docs/evidence/`, and this plan's Evidence section.

## Steps (check-first)

1. T001: create the skeleton and `tests/__init__.py`.
2. T002: pin `@mermaid-js/mermaid-cli` to an exact version (the newest that is at least 2 weeks old) in `package.json` devDependencies, then run `npm install` (the go-ahead is recorded above). Commit `package-lock.json`.
3. T005–T008, written test-first: `tests/test_helpers.py` with fixtures first (red), then `tests/helpers.py` (green). Then `tests/test_catalogue.py` and `tests/test_consistency.py`.
4. T003: write `scripts/render.py` (stdlib, Python 3.8). Use `mmdc -i <src> -o <out>`, plus `-p scripts/puppeteer-config.json` if that file exists. Prepend the stamp line. Exit non-zero on failure.
5. T009: render throwaway snippets of `C4Context` (with a `%%` line), `sequenceDiagram` and `flowchart` (with YAML front matter) to a temp dir to prove the toolchain. Delete them. Record the real output.
6. T004: write the README skeleton with the real `node --version` and `node_modules/.bin/mmdc --version` output.
7. Run `python3 scripts/verify.py` until it is green.

## Done when

- `node_modules/.bin/mmdc --version` prints the pinned version.
- `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` passes.
- `python3 scripts/verify.py` exits 0.
- The smoke render of all three diagram types succeeded, with the evidence recorded below.

## Not in this task

Any real diagram, preview page or overview. Changes to the catalogue: if `assignment.md` §7 and data-model §1 disagree, stop with `spec-gap`.

## Evidence

<!-- Implementer fills this before sign-off: files changed; commands run with their real results and UTC times (date -u); check-first red→green proof; open items. -->

Filled by the implementer (lane agent) on branch `task/TASK-01-toolchain-foundation`. All times are UTC, taken from `date -u`. Throwaway files lived only in the session scratchpad, outside the repository.

### Files changed

- `package.json`, `package-lock.json` (lockfile v3)
- `scripts/render.py`
- `README.md`
- `tests/__init__.py`, `tests/helpers.py`, `tests/test_helpers.py`, `tests/test_catalogue.py`, `tests/test_consistency.py`
- `.gitkeep` in `diagrams/c4/`, `diagrams/sequence/`, `diagrams/deployment/`, `diagrams/v2/`, `rendered/`, `docs/views/`, `docs/evidence/`
- this Evidence section
- Not changed: `scripts/verify.py` (no check was wrong). No `scripts/puppeteer-config.json`, because Chromium rendered without one.

### Commits

`d7577da` skeleton · `3e476e4` toolchain pin · `834dd3c` helper tests (red) · `2f8a958` helpers (green) · `1185db7` catalogue and consistency checks · `8ebe651` render script · `ac12a27` README · `c67a7d9` Evidence · after the human's answer: `f87791c` README Satisfies placement · then the Evidence update that records it.

### T002: pinned renderer

- Cutoff: `date -u -v-14d` gave `2026-11-17T10:01:56Z`.
- 10:01:56Z to 10:02:31Z: `npm install --save-dev --save-exact --before=2026-11-17T10:01:56Z --no-audit --no-fund @mermaid-js/mermaid-cli` printed `added 192 packages in 34s`. The `--before` option makes npm pick the newest release published before the cutoff. It resolved to `12.2.0`, which is now in `package.json` devDependencies.
- `npm view --offline @mermaid-js/mermaid-cli time` (from the cache that this install filled; no extra network use) shows `12.2.0` published `2026-11-02T13:27:29.227Z`, with dist-tag `latest` = `12.2.0`. So the newest release is also at least two weeks old.
- 10:02:37Z: `node_modules/.bin/mmdc --version` printed `12.2.0`, and `node --version` printed `v22.23.3`. The lockfile pulls in `mermaid` 12.3.0 and `puppeteer` 25.17.0.

### Check-first, red to green (T005–T008)

- Red, 10:07:52Z (`834dd3c`), with `tests/test_helpers.py` written and `tests/helpers.py` not yet present:
  - `python3 -m unittest tests.test_helpers` exited 1 with `ImportError: cannot import name 'helpers' from 'tests'` and `Ran 1 test … FAILED (errors=1)`.
  - `python3 scripts/verify.py` exited 1 with `FAIL tests` and `GATE FAIL`.
- 10:12:35Z: the first run with `helpers.py` gave 35 tests and 1 error. The catalogue key pattern rejected `I-K8S`, so the pattern became `[A-Z]+-[A-Z0-9]+`.
- Green, 10:12:47Z (`2f8a958`): `python3 -m unittest tests.test_helpers` gave `Ran 35 tests … OK`, exit 0.
- 10:13:37Z: `python3 -m unittest -v tests.test_catalogue tests.test_consistency` gave 7 tests OK on the real spec. `assignment.md` §7 agrees with data-model §1, so there is no spec-gap.
- 10:13:46Z, mutation probes that prove the new checks can fail. They used scratch copies only, deleted afterwards:
  - A data-model copy with P-OWN renamed `Home Owner` made `test_catalogue` fail (`FAILED (failures=1)`, "disagree on the canonical name of P-OWN (spec-gap)"), exit 1.
  - A scratch `diagrams/` holding one C4Context with `Person(owner, "Owner")`, `System(Hub, …)` and 17 elements made `test_consistency` fail (`FAILED (failures=2)`), exit 1. The failures were the G-4 messages (`'owner'` must carry `'Homeowner'`; `'Hub'` would collide with `'hub'`) and the G-5 message (17 elements, more than the 15 allowed).

### T003: render script

- `python3 scripts/render.py` with no sources printed `no diagram sources under diagrams/` and exited 0.
- `python3 scripts/render.py diagrams/nope.mmd` printed `error: no such file` and exited 2.

### T009: toolchain smoke test (10:14:57Z to 10:15:36Z)

The snippets are the inline fixtures of `tests/test_helpers.py`, so this run also shows that the parser fixtures are valid Mermaid input for the pinned renderer.

Direct `node_modules/.bin/mmdc -i <snippet> -o <tmp>/<name>.svg`:

| Snippet | Result |
|---|---|
| `C4Context`, with `%% Satisfies:` and a `%%` comment line | exit 0 |
| `sequenceDiagram`, with front matter and a `%%` line | exit 0 |
| `flowchart`, with YAML front matter `title:` and the `%%` line after it | exit 0 |
| `C4Container`, `C4Component`, `graph TD` (extra) | exit 0 each |
| Negative: the same flowchart with the `%%` line before the front matter | exit 1: `Parse error on line 1: Expecting 'NEWLINE', 'SPACE', 'GRAPH', got 'LINK'` |
| Negative: a syntax-error snippet | exit 1 |

- Every SVG starts with `<svg id="my-svg"` (no XML declaration). The titles appear in the SVG text.
- 10:15:24Z: a copy of `scripts/render.py`, run in a scratch tree with `node_modules` symlinked, printed `3 rendered, 0 failed` and exited 0.
  - Each first line matched `verify.py`'s G-6 stamp regex and the SHA-256 of its source (3 × MATCH), with `<svg ` on line 2.
  - The stamped SVGs parse with `xml.etree`.
  - The syntax-error source printed `0 rendered, 1 failed`, exited 1, and wrote no SVG.
- 10:15:36Z: all smoke files deleted.

### T004 and gate

- 10:15:54Z: README versions copied from `node --version` (`v22.23.3`), `node_modules/.bin/mmdc --version` (`12.2.0`) and `python3 --version` (`Python 3.8.10`).
- 10:17:17Z on `ac12a27`, with all deliverables in place:
  - `python3 scripts/verify.py` passed every group and printed `GATE PASS`, exit 0. The tests group reported `Ran 42 tests … OK`. The diagrams and render groups noted `no diagram sources yet`.
  - `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` exited 0.

### Interpretations for the reviewer

- **G-4, "non-catalogue aliases do not collide"**: reusing a catalogue alias exactly is checked as a catalogue element, so its label must be the canonical name. Two more cases are flagged:
  - an alias that equals a catalogue alias except for case;
  - one alias given two different names in the same view.
  An unlabelled flowchart node or an undeclared sequence participant shows its alias, so a catalogue alias used that way fails.
- **G-5 counting**: C4 boundaries and flowchart subgraphs are not counted, while implicit sequence participants are. Diagram types not listed in data-model §2 get no limit.
- **Unparsed lines**: lines the parser cannot read go to `Diagram.warnings` and do not fail a test. The G-8 render check catches syntax errors, so a later lane never has to edit `tests/helpers.py` just because the parser lacks a syntax.

### Context read

The listed context, plus `specs/001-smart-home-architecture/tasks.md` lines 24–49 (Phases 1–2, T001–T009). This plan's `- Tasks:` line names those lines as the definition of its tasks. Nothing else was read.

### Resolved: Satisfies line and front matter

- The conflict was:
  - Constitution II and `CLAUDE.md` said a source *starts with* `%% Satisfies:`.
  - Contract G-2 requires flowchart titles in YAML front matter.
  - Mermaid reads front matter only on line 1 (T009 negative probe above).
  - G-1 and `verify.py` accept the line anywhere in the first 10 lines.
- Human answer (chat, AskUserQuestion, 2026-12-01T10:21:44Z, log `20261201T102144Z-human-TASK-01-blocker-1`): "Yes. Amend the wording in Constitution II and CLAUDE.md to 'within the first 10 lines, after any front matter' in a SPEC: commit (PATCH bump to 1.0.2)."
- Applied on `main` in `8494c33` (constitution 1.0.2): the line goes on line 1, or straight after YAML front matter, within the first 10 lines. Contract G-1 and `CLAUDE.md` changed too. This branch picks the commit up at the pipeline's rebase step. `README.md`, `plans/TASK-01-toolchain-foundation.md`, `scripts/verify.py` and `tests/` are not touched by it, so no conflict is expected.
- Follow-up on this branch, 10:25:16Z: the README authoring note now states the amended rule (line 1, or straight after the front matter). It also says the render check fails a source whose front matter is not on line 1.
- 10:25:32Z to 10:25:34Z, re-probe of that README claim with the pinned `mmdc`, using scratchpad files that were then deleted:
  - A flowchart with front matter on line 1 and `%% Satisfies:` straight after it rendered (exit 0).
  - The same flowchart with `%% Satisfies:` before the front matter failed (exit 1, `Error: Parse error on line 1:`).
  - `verify.py`'s render group runs the same `mmdc -i <src> -o <out>` and fails on a non-zero exit.
- For the reviewer: `verify.py` still checks only the 10-line window. It does not check that a source without front matter has the line on line 1, because `8494c33` left the check unchanged. That placement is a review item. TASK-01 does not change `verify.py`.

### Re-run after the human's answer

- 10:25:02Z: `node_modules/.bin/mmdc --version` printed `12.2.0`, and `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` gave `Ran 42 tests … OK`, exit 0.
- 10:25:06Z, before the README follow-up: `python3 scripts/verify.py` passed every group and printed `GATE PASS`, exit 0.
- The gate result after the README follow-up is recorded under "Final gate" below.

### Final gate

- 10:25:52Z on `f87791c`, with this Evidence update uncommitted in the working tree: `python3 scripts/verify.py` passed every group and printed `GATE PASS`, exit 0. The tests group reported `Ran 42 tests … OK`, and the diagrams and render groups noted `no diagram sources yet`.
- At the same time, `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` exited 0.

### Fix after the probes: flowchart zone membership

- Probe finding: `tests.test_helpers_probe.FlowchartProbeTests.test_zone_membership_follows_the_renderer` (written by the test-writer) failed because `tests/helpers.py` was wrong. `Node.parent` came from the subgraph where the node was first labelled (else first seen), and a later top-level label reset it to `None`. The pinned `mmdc` draws a node in the first subgraph, in closing order, whose own body mentions it, by label or only in an edge. A top-level line never takes it out. This affects D-b, D-f and V-c.
- Red, 10:40:11Z: `python3 -m unittest tests.test_helpers_probe.FlowchartProbeTests` gave `Ran 6 tests … FAILED (failures=3)`, one per subtest (`'cloudEdge' != 'homeLan'`, `None != 'cloudEdge'` twice).
- Fix (`0d6c1bc`, `tests/helpers.py` only): `_parse_flowchart` records the node ids each open subgraph's own body mentions. At the subgraph's `end` it gives each id not yet placed to that subgraph. So an inner subgraph wins over its outer one, an earlier zone wins over a later one, and top-level lines never move a node. An unclosed subgraph still warns, and its nodes are placed best effort at the end of the source. The unused `Node.labelled` field is gone. The tests were not changed.
- Green, 10:41:19Z: `python3 -m unittest tests.test_helpers_probe` gave `Ran 25 tests … OK`. `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` gave `Ran 42 tests … OK`. All of `tests/` gave `Ran 105 tests … OK`.
- Renderer cross-check, 10:41:51Z to 10:42:05Z, scratchpad files only, deleted afterwards: a stdlib script rendered each case with `node_modules/.bin/mmdc` (exit 0 each). It took the smallest cluster rectangle in the SVG that holds each node's centre and compared that with `Node.parent`. Result: 36 nodes, 0 mismatches. The cases were:
  - the three probe sources;
  - three nested sources: an inner subgraph beats its outer one; a node edge-mentioned in an outer body and labelled in a later zone stays in the earlier nested zone; a sibling zone that closes first beats a nested one;
  - the `FLOWCHART` and `GRAPH` fixtures of `tests/test_helpers.py`.
- Not changed: `Subgraph.parent` is still the subgraph a `subgraph` line sits in. Mermaid could also nest a subgraph whose id is mentioned in an edge inside an earlier zone. No probe or contract covers that case.
- Gate, 10:42:10Z, with the fix in the working tree (then committed unchanged as `0d6c1bc`): `python3 scripts/verify.py` passed every group and printed `GATE PASS`. The tests group reported `Ran 105 tests … OK`.

### Open items

- `tasks.md` checkboxes, `plans/_status.md` and the log lines are for the orchestrator, on `main`.
