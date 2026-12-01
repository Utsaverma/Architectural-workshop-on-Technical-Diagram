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

### Sign-off summary

- **Files changed**: on `8dc4b65`, `git diff --shortstat main...HEAD` (merge base `8494c33`) gives 22 files, 5853 insertions, no deletions. This summary adds only Evidence lines. They are the write-scope files listed under "Files changed" below, plus the test-writer's 5 probe files. `scripts/verify.py` is unchanged. There is no `scripts/puppeteer-config.json`.
- **Check-first red**: 10:07:52Z (`0ec98ae`, was `834dd3c`). `python3 -m unittest tests.test_helpers` exited 1 (`ImportError`, `Ran 1 test … FAILED (errors=1)`), and `python3 scripts/verify.py` exited 1 (`GATE FAIL`). Green at 10:12:47Z (`ff712eb`, 35 tests OK). The two fix rounds were also red first: 10:40:11Z (`FAILED (failures=3)`) and 10:58:13Z (`Ran 48 tests … FAILED (failures=6, errors=15)`).
- **Final gate**: 11:04:26Z to 11:04:28Z, the pipeline ran `python3 scripts/verify.py` on `8dc4b65`, the last commit before this summary. It exited 0 with `GATE PASS` and 116 tests OK. The commit that adds this summary changes only this Evidence section. Its own gate run goes back to the orchestrator with the step result.
- **Render and readability**: TASK-01 adds no diagram source, render or preview page. So the gate's diagrams and render groups had nothing to check (`no diagram sources yet`, 11:03:38Z), and the readability rules (Constitution V) have nothing to apply to yet. The toolchain proof is the T009 smoke render below. The pinned `mmdc` 12.2.0 rendered a C4, a sequence and a front-matter flowchart (exit 0 each). The `render.py` stamps matched the source hashes, and the stamped SVGs parse as XML. `mmdc` writes no XML declaration, so the stamp on line 1 keeps the SVG well-formed; `render.py` refuses an SVG that has one. Rendering needs the Chromium that Puppeteer keeps in `~/.cache/puppeteer`, outside the repository.
- **Open items**: see the last section.

### Files changed

- `package.json`, `package-lock.json` (lockfile v3)
- `scripts/render.py`
- `README.md`
- `tests/__init__.py`, `tests/helpers.py`, `tests/test_helpers.py`, `tests/test_catalogue.py`, `tests/test_consistency.py`
- `.gitkeep` in `diagrams/c4/`, `diagrams/sequence/`, `diagrams/deployment/`, `diagrams/v2/`, `rendered/`, `docs/views/`, `docs/evidence/`
- this Evidence section
- Written by the test-writer (probes), not by the implementer: `tests/test_render.py`, `tests/test_toolchain.py`, `tests/test_satisfies.py`, `tests/test_catalogue_contracts.py`, `tests/test_helpers_probe.py`.
- Not changed: `scripts/verify.py` (no check was wrong; the G-1 placement check of the review fix round lives in `tests/helpers.py`, see below). No `scripts/puppeteer-config.json`, because Chromium rendered without one.

### Commits

`d7577da` skeleton · `3e476e4` toolchain pin · `834dd3c` helper tests (red) · `2f8a958` helpers (green) · `1185db7` catalogue and consistency checks · `8ebe651` render script · `ac12a27` README · `c67a7d9` Evidence · after the human's answer: `f87791c` README Satisfies placement · then the Evidence update that records it.

The pipeline's rebase onto `8494c33` gave these commits new hashes, in the same order: `a89e463` · `7c671d8` · `0ec98ae` · `ff712eb` · `61b04ef` · `bed6564` · `43828f6` · `2c10c12` · `6509cb8` · `8d2a5fe`. The probe and zone-fix commits named below as `0d6c1bc` (fix) and its Evidence are now `106070d` and `eb29f13` (probes: `1f3039e`, `8257dfc`, `d987297`). Hashes taken from `git reflog`.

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
- **Unparsed lines**: lines the parser cannot read go to `Diagram.warnings` and `Diagram.unparsed`. Since the review fix round (FND-01-06), `check_aliases` fails such a line when it names a catalogue alias as a whole word, because the name it gives that alias cannot be checked. Other unparsed lines only warn. The G-8 render check catches syntax errors, so a later lane never has to edit `tests/helpers.py` just because the parser lacks a syntax, unless that syntax carries a catalogue alias.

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
- Closed in the review fix round (FND-01-02): `tests/helpers.py` `check_satisfies` checks the placement, and `tests/test_consistency.py` runs it on every view, so the gate's tests group fails a misplaced line. See "Fix round after review" below.

### Re-run after the human's answer

- 10:25:02Z: `node_modules/.bin/mmdc --version` printed `12.2.0`, and `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` gave `Ran 42 tests … OK`, exit 0.
- 10:25:06Z, before the README follow-up: `python3 scripts/verify.py` passed every group and printed `GATE PASS`, exit 0.
- The gate result after the README follow-up is recorded under "Final gate" below.

### Gate after the README follow-up (superseded by the Sign-off summary)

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

### Fix round after review (FND-01-01 to FND-01-06)

Pipeline step "TASK-01 #10 fix (review)", on the lane after the rebase onto `8494c33`. Every finding had the triage decision "fix". The review quoted `tests/helpers.py` as it was before `106070d` (its line numbers match `d987297`). Scratchpad files only, deleted afterwards. Baseline, 10:54:30Z: `python3 scripts/verify.py` printed `GATE PASS` (`Ran 105 tests … OK`).

Renderer probes with the pinned `node_modules/.bin/mmdc` (12.2.0):

- 10:54:46Z, C4: `Rel(alpha, beta, …)` and `Rel_Back(alpha, beta, …)` rendered (exit 0) with the same line coordinates. `Rel` has `marker-end` at the `beta` end. `Rel_Back` has only `marker-start` (the `arrowend` marker) at the `alpha` end, so it is drawn beta → alpha. `Rel_Neighbor` and `Rel_Back_Neighbor` do not render (exit 1, `Lexical error on line 5`). 10:55:19Z: `BiRel` has both markers.
- 10:55:43Z: the three new `ZONES` fixtures of `tests/test_helpers.py` rendered (exit 0 each). The smallest cluster rectangle holding each node's centre matched `Node.parent` for all 9 nodes (0 mismatches).
- 10:56:42Z: a multi-line `accDescr { … }` rendered in a flowchart, a sequence and a C4 source (exit 0 each). The parser warned on each description line, and in C4 the closing `}` was read as closing a boundary. The edge-id line `hub["Wrong Name"] e1@--> mqttBroker` rendered (exit 0), and `check_aliases` returned `[]` with the real catalogue.

Test first:

- Red, 10:58:13Z: with the new tests in `tests/test_helpers.py` and `tests/test_consistency.py`, and `tests/helpers.py` unchanged, `python3 -m unittest tests.test_helpers tests.test_consistency` gave `Ran 48 tests … FAILED (failures=6, errors=15)`.
- FND-01-01 was already fixed in `106070d`. Its new fixtures pass on the lane (10:58:21Z, `Ran 2 tests … OK`). 10:58:33Z: the same `ZoneMembershipTests`, run against `tests/helpers.py` from `d987297` (before the fix), gave `FAILED (failures=2)`: `'store': 'zoneB'` and `'store': None` where the renderer draws `zoneA`.
- 10:59:43Z: `tests.test_helpers` and `tests.test_consistency` passed, but all of `tests/` gave `Ran 116 tests … FAILED (failures=1)`. The probe test `tests.test_helpers_probe.C4ProbeTests.test_rel_label_with_a_comma_and_relindex` (test-writer's file, outside this write scope) expects `Rel_Back` source and target as written. So FND-01-03 takes the finding's second option: source and target stay as written, and `C4Rel.directed_pairs` gives the drawn arrows.
- Green, 11:00:14Z: `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` gave `Ran 53 tests … OK`. All of `tests/` gave `Ran 116 tests … OK`.
- Without the fix, 11:00:23Z: the final `tests/test_helpers.py`, run against `tests/helpers.py` from `eb29f13` (this step's base), gave `Ran 45 tests … FAILED (failures=5, errors=16)`.
- View-level mutation probe, 11:00:33Z, repeated with the final message at 11:01:47Z: a scratch tree held `diagrams/deployment/probe.mmd`, with front matter, then a `%%` note, then `%% Satisfies: DEP-01`, then `hub["Wrong Name"] e1@--> mqttBroker`. It renders (mmdc exit 0). The old `tests/test_consistency.py` with the old helpers gave `Ran 2 tests … OK`, a false pass. The new ones gave `Ran 3 tests … FAILED (failures=2)`: "the '%% Satisfies: <IDs>' line must be on line 4, straight after the front matter (G-1)", and "line 7: the parser cannot read this line, so it cannot check the name of catalogue aliases 'hub', 'mqttBroker' … (G-4)".

What changed, per finding:

- **FND-01-01** (zone membership): the code fix is `106070d`, and the `Node.parent` comment states the renderer's rule. New in `tests/test_helpers.py`: `ZONES` fixtures and `ZoneMembershipTests`. They cover an edge in sibling zone A that names a node labelled later in zone B (A), a node labelled at the top level and then mentioned in a zone (that zone), and an inner zone beating its outer one (with `ancestors`).
- **FND-01-02** (Satisfies placement): `helpers.check_satisfies(d)`. The line must be line 1, or the line straight after front matter that starts on line 1 and closes with `---`, within the first 10 lines, with at least one ID. `tests/test_consistency.py` runs it on every view. `SatisfiesPlacementTests` holds 4 good and 10 bad fixtures, among them a title line before the Satisfies line. This is the finding's option 2, because `scripts/verify.py` is not in this plan's write scope. The probe `tests/test_satisfies.py` has its own `placement_problem`, and the two agree on all 23 fixtures of both files (11:02:38Z, 0 disagreements).
- **FND-01-03** (Rel_Back): `C4Rel.directed_pairs` gives `[(target, source)]` for `Rel_Back`, both directions for `BiRel`, and `[(source, target)]` otherwise. The `C4Rel` docstring says a direction check uses `directed_pairs`, never `(source, target)`. Test: `C4Tests.test_rel_direction_follows_the_drawn_arrow`.
- **FND-01-04** (Node floor): `package.json` declares `"engines": {"node": ">=22.13.0"}`. 11:01:06Z to 11:01:07Z: `npm install --package-lock-only --offline --ignore-scripts --no-audit --no-fund` printed `up to date in 353ms` (offline, no network). `package-lock.json` changed only by the same `engines` block in its root entry (+3 lines). `npm ls --offline --depth=0` exited 0, and `mmdc --version` printed `12.2.0`. The README Tooling section states the minimum, and that an engine mismatch is only a warning under npm's default `engine-strict=false` (`npm config get engine-strict` printed `false` here). The `quickstart.md` and `plan.md` rows were corrected on `main` in `588e3dd` (SPEC). This lane picks that commit up at the next rebase and does not touch those files.
- **FND-01-05** (Chromium cache): the README now says that npm packages go into `node_modules/` only, and that Puppeteer's install step downloads the browser once into `~/.cache/puppeteer`, outside the repository. That folder holds `chrome` and `chrome-headless-shell` on this machine, and `package-lock.json` marks `puppeteer` 25.17.0 `hasInstallScript: true`.
- **FND-01-06** (unparsed lines and G-4): the parser records each line it cannot read in `Diagram.unparsed`: "not understood" lines in all three families, and unknown C4 macros. `check_aliases` reports such a line when it names a catalogue alias as a whole word. Tests: `AliasCheckTests.test_unparsed_lines_that_name_a_catalogue_alias_fail` (flowchart edge id, unknown C4 macro, unreadable sequence line) and `test_unparsed_lines_without_a_catalogue_alias_only_warn`. To keep that rule from failing plain description text, `_statements` now skips a multi-line `accDescr { … }` block up to its `}`. That also stops the `}` from closing a C4 boundary (`AccessibilityTextTests`).
- The README authoring note now says that the tests group checks the Satisfies placement.

Commits: `ef0f8cc` regression tests (red) · `03a8a36` helpers fix · `a28b86b` `package.json`, lockfile and README · `8dc4b65` the Evidence that records them.

Gate, 11:01:40Z to 11:01:42Z, with these changes in the working tree: `python3 -m unittest tests.test_helpers tests.test_catalogue tests.test_consistency` gave `Ran 53 tests … OK`. `python3 scripts/verify.py` passed every group and printed `GATE PASS`. The tests group reported `Ran 116 tests … OK`.

Gate, 11:03:38Z to 11:03:40Z, on `a28b86b` with this Evidence update uncommitted: `python3 scripts/verify.py` passed every group and printed `GATE PASS`, exit 0. The tests group reported `Ran 116 tests … OK`, and the diagrams and render groups noted `no diagram sources yet`.

Context read in this step: the listed context (`CLAUDE.md`, `CONTRIBUTING.md`, the constitution, contracts §0 and the contracts header lines above it, `quickstart.md`, `scripts/verify.py`), this plan, the files in its write scope, the test-writer's probe tests (to keep them green), and the diff of `588e3dd` on `main` (`plan.md` Technical Context and the `quickstart.md` prerequisites row). `node_modules/` sources were not read. The renderer was only run.

### Open items

- The lane is based on `8494c33`. `main` is at `588e3dd`, two commits ahead (`304c70d` CHORE, `588e3dd` SPEC Node floor). The lane needs a rebase before merge. After it, `quickstart.md` and `plan.md` state the same Node floor as `package.json` and the README.
- Human sign-off (CONTRIBUTING.md §6 items 5 and 6) is still open. That includes confirming the six review fixes (FND-01-01 to FND-01-06) and the interpretations above: G-4, G-5 counting, unparsed lines, the G-1 placement check in `tests/` (FND-01-02), and `directed_pairs` for `Rel_Back` (FND-01-03).
- `scripts/verify.py` G-1 still checks only the 10-line window. Placement is enforced by the gate's tests group (`tests/test_consistency.py`). Moving that check into `verify.py` would be a change outside this plan's write scope.
- Not covered: Mermaid may nest a subgraph whose id is mentioned in an edge inside an earlier zone. `Subgraph.parent` does not follow that rule. No contract or probe needs it yet.
- Every later lane runs `npm ci` before its first gate run, and needs Node `>=22.13.0`.
- `tasks.md` checkboxes (T001–T009), `plans/_status.md` and the log lines are for the orchestrator, on `main`, after the merge.
