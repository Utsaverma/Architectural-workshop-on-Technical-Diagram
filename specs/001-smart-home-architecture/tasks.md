---

description: "Task list for the Smart Home Automation Architecture Package"
---

# Tasks: Smart Home Automation Architecture Package

**Input**: Design documents from `specs/001-smart-home-architecture/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/diagram-contracts.md](contracts/diagram-contracts.md), [quickstart.md](quickstart.md)

**Tests**: REQUIRED. Constitution III (Check-First) makes them non-negotiable. In every story phase, the test task comes first and must be seen failing before the diagram is written.

**Organization**: Tasks are grouped by user story. Each phase is one bounded task plan in `plans/` (shown in the phase heading), and it runs on its own branch. Mark items `[X]` only on `main` after the plan merges (an after-merge step).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel inside its phase (different files, no dependency on unfinished items)
- **[Story]**: the user story from spec.md (US1–US6)
- Paths are repository-relative. `<p>` maps `diagrams/<p>.mmd` → `rendered/<p>.svg` → `docs/views/<p>.md`.

---

## Phase 1: Setup (shared infrastructure) · `TASK-01`

**Purpose**: Toolchain, folder skeleton, renderer

- [X] T001 Create the folder skeleton with `.gitkeep` files: `diagrams/c4/`, `diagrams/sequence/`, `diagrams/deployment/`, `diagrams/v2/`, `rendered/`, `docs/views/`, `docs/evidence/`; create `tests/__init__.py` (so `python3 -m unittest tests.<module>` works from the repo root)
- [X] T002 Add `package.json` with an exact-pinned devDependency `@mermaid-js/mermaid-cli` (the newest release that is at least 2 weeks old) and run `npm install` to create `package-lock.json` (network access: human go-ahead first)
- [X] T003 Implement `scripts/render.py` (Python 3.8, stdlib): render each `diagrams/<p>.mmd` (all, or the paths given as arguments) to `rendered/<p>.svg` with `node_modules/.bin/mmdc`, then prepend `<!-- source: diagrams/<p>.mmd sha256:<hex> -->` (research R-03); exit non-zero on any render error
- [X] T004 [P] Create the `README.md` skeleton with a "Tooling" section (Node.js and mermaid-cli versions copied from real `--version` output) and a "Render and verify" section (quickstart Scenarios 1–2)

---

## Phase 2: Foundational (blocking prerequisites) · `TASK-01`

**Purpose**: Shared parsing and the cross-view checks every story relies on

**⚠️ CRITICAL**: No user story work can begin until this phase is merged

- [X] T005 Write `tests/helpers.py`: parse Mermaid sources (diagram type, title or front matter, `%% Satisfies` IDs with ranges, C4 element declarations alias → kind/label/technology/enclosing boundary, `Rel`/`BiRel` with label and technology, sequence participants and ordered messages with `alt`/`opt`/`par` blocks, flowchart nodes, labelled edges and nested subgraphs) and load the catalogue tables from `specs/001-smart-home-architecture/data-model.md` §1
- [X] T006 [P] Write `tests/test_helpers.py`: parser unit tests on inline fixture snippets for `C4Context`/`C4Container`/`C4Component`, `sequenceDiagram` and `flowchart` (including nested subgraphs and front matter)
- [X] T007 [P] Write `tests/test_catalogue.py`: data-model §1 aliases are unique valid identifiers, names are unique, and every key in `assignment.md` §7 appears with the same canonical name (ignoring the `*(optional)*` marker)
- [X] T008 [P] Write `tests/test_consistency.py`: for every `diagrams/**/*.mmd`, catalogue aliases carry canonical names, non-catalogue aliases do not collide (contracts G-4), and size limits hold (G-5); passes vacuously while no diagrams exist
- [X] T009 Smoke-check the toolchain: render throwaway snippets of `C4Context` (with a `%%` comment line), `sequenceDiagram` and `flowchart` (with front matter) to a temp dir, delete them, record the real result in `plans/TASK-01-toolchain-foundation.md` → Evidence, and run `python3 scripts/verify.py` (green)

**Checkpoint**: Foundation ready. TASK-02, TASK-03 and TASK-05 can start, two lanes at a time.

---

## Phase 3: User Story 1 - See the system's scope and building blocks (Priority: P1) 🎯 MVP · `TASK-02`

**Goal**: C4 Context and Container views with renders and previews

**Independent Test**: `python3 -m unittest tests.test_c1_context tests.test_c2_container` passes, and both previews show the elements listed in spec.md US1

### Tests for User Story 1 (write first, see them fail) ⚠️

- [X] T010 [P] [US1] Write `tests/test_c1_context.py` for contracts §1 (C1-a..C1-g); run `python3 scripts/verify.py` and confirm it fails because the source is missing
- [X] T011 [P] [US1] Write `tests/test_c2_container.py` for contracts §2 (C2-a..C2-g); confirm red

### Implementation for User Story 1

- [X] T012 [US1] Author `diagrams/c4/c1-context.mmd` (header `%% Satisfies: C1-01..C1-06, GEN-01, GEN-03, GEN-04, GEN-09`) until `tests/test_c1_context.py` passes
- [X] T013 [US1] Author `diagrams/c4/c2-container.mmd` (header `%% Satisfies: C2-01..C2-09, FC-01..FC-05, GEN-01, GEN-03, GEN-04, GEN-09`) using relationships R-01..R-14 from data-model §3, until `tests/test_c2_container.py` passes
- [X] T014 [US1] Run `python3 scripts/render.py diagrams/c4/c1-context.mmd diagrams/c4/c2-container.mmd` to produce `rendered/c4/c1-context.svg` and `rendered/c4/c2-container.svg`; inspect both for overlapping labels (GEN-06) and tune the layout
- [X] T015 [P] [US1] Write `docs/views/c4/c1-context.md` (H1, `## Narrative` with 3–6 bullets, image link, ` ```mermaid ` block equal to the source)
- [X] T016 [P] [US1] Write `docs/views/c4/c2-container.md` (same structure; the narrative maps capabilities FC-01..FC-05 to containers)

**Checkpoint**: The MVP. The package already answers what the system is and what it is made of.

---

## Phase 4: User Story 2 - Follow "switch ON a light" end to end (Priority: P2) · `TASK-03`

**Goal**: The sequence view with async acceptance, fan-out to both clients, and a failure branch

**Independent Test**: `python3 -m unittest tests.test_seq_switch_on_light` passes, and the preview shows both clients receiving the ON state

### Tests for User Story 2 ⚠️

- [X] T017 [US2] Write `tests/test_seq_switch_on_light.py` for contracts §4 (S-a..S-h); confirm red

### Implementation for User Story 2

- [X] T018 [US2] Author `diagrams/sequence/seq-switch-on-light.mmd` (happy path with a `par` fan-out to `mobile` and `web`, an `alt` timeout/offline branch, `202 Accepted {commandId}` + pending state, MQTT topics from data-model §5) until the tests pass
- [X] T019 [US2] Render to `rendered/sequence/seq-switch-on-light.svg` with `python3 scripts/render.py diagrams/sequence/seq-switch-on-light.mmd`
- [X] T020 [US2] Write `docs/views/sequence/seq-switch-on-light.md` (the narrative explains acceptance vs confirmation and the failure branch)

**Checkpoint**: The behaviour view is complete and independent of the C4 diagrams.

---

## Phase 5: User Story 3 - Understand inside the command-handling service (Priority: P3) · `TASK-04`

**Goal**: The C3 Component view of the Device Control Service, consistent with C2

**Independent Test**: `python3 -m unittest tests.test_c3_component` passes, including the cross-check against `diagrams/c4/c2-container.mmd`

### Tests for User Story 3 ⚠️

- [X] T021 [US3] Write `tests/test_c3_component.py` for contracts §3 (C3-a..C3-f, including the C3-d cross-check against `diagrams/c4/c2-container.mmd`); confirm red

### Implementation for User Story 3

- [X] T022 [US3] Author `diagrams/c4/c3-component-device-control.mmd` with the components from data-model §1.3 and command states from data-model §4 in the labels (`commandId`, retries/timeouts for C3-05), until the tests pass
- [X] T023 [US3] Render to `rendered/c4/c3-component-device-control.svg` with `python3 scripts/render.py diagrams/c4/c3-component-device-control.mmd`
- [X] T024 [US3] Write `docs/views/c4/c3-component-device-control.md` (the narrative traces intake → dispatch → ack → event)

**Checkpoint**: All three C4 levels are present and consistent.

---

## Phase 6: User Story 4 - See where everything runs and where the trust boundaries are (Priority: P4) · `TASK-05`

**Goal**: The deployment view with fixed trust zones, placement of every container, and connection security

**Independent Test**: `python3 -m unittest tests.test_deployment` passes, and the preview shows labelled home and cloud zones

### Tests for User Story 4 ⚠️

- [X] T025 [US4] Write `tests/test_deployment.py` for contracts §5 (D-a..D-f and the zone placement table); confirm red

### Implementation for User Story 4

- [X] T026 [US4] Author `diagrams/deployment/deployment.mmd` with the fixed zone ids and the infrastructure aliases from data-model §1.4, until the tests pass
- [X] T027 [US4] Render to `rendered/deployment/deployment.svg` with `python3 scripts/render.py diagrams/deployment/deployment.mmd`
- [X] T028 [US4] Write `docs/views/deployment/deployment.md` (the narrative covers the trust boundaries, the outbound-only mTLS hub link, and where secrets live)

**Checkpoint**: All five core views exist.

---

## Phase 7: Core integration · `TASK-06`

**Purpose**: Cross-view coverage, the overview, the index, and the core completeness check

- [X] T029 Write `tests/test_coverage.py`: the `assignment.md` §2.1 coverage matrix as `contracts/diagram-contracts.md` §7 asserts it. For each FC-01..FC-05, the listed aliases, relationships and placements hold in every view the matrix marks. A view that is not present is skipped unless `VERIFY_COMPLETE=1` (set by `verify.py --complete`). The red run uses a scratch copy outside the repository with one view removed (all views are merged by then)
- [X] T030 Write `docs/architecture.md`: an overview in C1 → C2 → C3 → SEQ → DEP order, embedding each render and linking each preview (no ` ```mermaid ` copies, D-04), plus a "Key decisions" section citing `assignment.md` §9 D-01..D-09
- [X] T031 Complete the `README.md` index: links to every source, render and preview, `docs/architecture.md`, `assignment.md` and the spec artifacts (GEN-08, DEL-04). The AI/MCP-notes link waits for T044 and is recorded as an open item
- [X] T032 Run `python3 scripts/verify.py --complete`, walk `assignment.md` §12 Core and Quality, and record the real results in `plans/TASK-06-core-integration.md` → Evidence

**Checkpoint**: The core assignment (Section A) is deliverable as it stands.

---

## Phase 8: User Story 5 - Use an AI assistant connected to tools to check and improve the design (Priority: P5, bonus) · `TASK-07`

**Goal**: An MCP-connected AI validates or renders diagrams and reviews the design; a human decides each finding

**Independent Test**: `docs/ai-mcp-notes.md` has the MCP setup, evidence of a real tool call in `docs/evidence/`, and a findings table with a human decision per row

- [X] T033 [US5] Configure the human's chosen diagram MCP server (research R-09: a local community Mermaid MCP server at a pinned version) in `.mcp.json` with no secrets; document it in `docs/ai-mcp-notes.md` → "MCP setup/configuration"; then pause until the human has enabled it
- [X] T034 [US5] Use the AI assistant through the MCP server to validate or render at least one core diagram; save evidence (a transcript excerpt or screenshot) under `docs/evidence/` and return the log line for `logs/ai-interactions.jsonl`
- [X] T035 [US5] Run an AI review of the five core views for missing components, bottlenecks and single points of failure; record findings `AIR-01..` in `docs/ai-mcp-notes.md` → "Review findings" (category, severity per data-model §5, decision `TODO: human`)
- [X] T036 [US5] After the human decides each finding, apply the accepted changes to the affected `diagrams/**/*.mmd` (catalogue, contract or test changes go through a `SPEC:` commit on `main` first, then the lane rebases), re-render, update the previews (and `docs/architecture.md` / `README.md` if a statement there changes), and keep the gate green

---

## Phase 9: User Story 6 - Evolve the design for offline local fallback (Priority: P6, bonus) · `TASK-08`

**Goal**: v2 Container, Sequence and Deployment views for offline local fallback, with the v1 views untouched

**Independent Test**: `python3 -m unittest tests.test_v2_offline` passes, and the before/after summary lists every change

### Tests for User Story 6 ⚠️

- [X] T037 [US6] Write `tests/test_v2_offline.py` for contracts §6 (V-a..V-d); confirm red

### Implementation for User Story 6

- [X] T038 [P] [US6] Author `diagrams/v2/c2-container.mmd` (the v1 Container view plus a hub boundary with the data-model §1.5 elements and a LAN path)
- [X] T039 [P] [US6] Author `diagrams/v2/seq-switch-on-light.mmd` (a "cloud unreachable" `alt` with local control, then the reconnect sync)
- [X] T040 [P] [US6] Author `diagrams/v2/deployment.mmd` (the hub-local runtime inside `homeLan`, and a LAN edge from `mobile` to `localApi`)
- [X] T041 [US6] Render the three v2 sources to `rendered/v2/*.svg` and write `docs/views/v2/c2-container.md`, `docs/views/v2/seq-switch-on-light.md` and `docs/views/v2/deployment.md`
- [X] T042 [US6] Write the before/after summary (changed elements, affected views, prompts used) in `docs/ai-mcp-notes.md` → "Architecture evolution"

---

## Phase 10: Polish and final QA · `TASK-09`

**Purpose**: Bonus notes, final index, layout polish of the rendered views, full Definition of Done

- [X] T043 Complete `docs/ai-mcp-notes.md` with the five DEL-03 sections: prompts used (from `logs/ai-interactions.jsonl`), AI-generated improvements, MCP setup/configuration, tools explored, limitations encountered
- [X] T044 Update the `README.md` index with the bonus deliverables (v2 previews, AI & MCP notes, evidence)
- [X] T045 Run `python3 scripts/verify.py --complete --bonus`, walk every section of `assignment.md` §12, and record the real results in `plans/TASK-09-polish-final-qa.md` → Evidence
- [X] T046 Fix the known `diagram-render-check` findings in the v1 and v2 views by layout only (participant or note width, `<br/>` line breaks, `UpdateRelStyle` offsets, element order, layout config), changing no element, relationship, label or note wording, or narrative; re-render, update the previews, and record the findings before and after in `plans/TASK-09-polish-final-qa.md` → Evidence. Do this before T045.

---

## Dependencies and execution order

### Phase dependencies

- **Setup + Foundational (TASK-01)**: no dependencies. Blocks everything.
- **US1 (TASK-02)**, **US2 (TASK-03)**, **US4 (TASK-05)**: depend only on TASK-01. Any two may run at once.
- **US3 (TASK-04)**: depends on TASK-01 and TASK-02 (C3-d cross-checks C2). It may run beside TASK-03 or TASK-05.
- **Core integration (TASK-06)**: depends on TASK-02..05.
- **US5 (TASK-07)** → **US6 (TASK-08)** → **Polish (TASK-09)**: sequential, after TASK-06.

```text
TASK-01 ──┬── TASK-02 ── TASK-04 ──┐
          ├── TASK-03 ─────────────┼── TASK-06 ── TASK-07 ── TASK-08 ── TASK-09
          └── TASK-05 ─────────────┘
```

### Within each story

- The test task first, and it must be seen failing (red) → the diagram until green → render → preview → gate green.
- Commit the source, render and preview together. Never commit a source without its re-render.

## Parallel examples

```text
# After TASK-01 merges: two lanes
Lane A: TASK-02 (T010..T016)   Lane B: TASK-05 (T025..T028)

# Inside TASK-02
T010 tests/test_c1_context.py  ||  T011 tests/test_c2_container.py
T015 docs/views/c4/c1-context.md  ||  T016 docs/views/c4/c2-container.md

# Inside TASK-08
T038 v2 container  ||  T039 v2 sequence  ||  T040 v2 deployment
```

## Implementation strategy

1. **MVP first**: TASK-01 → TASK-02. Stop and review the Context and Container views with the human. They anchor every later view.
2. **Complete the core**: TASK-03, TASK-04 and TASK-05 (lanes), then TASK-06. At this point Section A of the assignment is fully deliverable.
3. **Bonus**: TASK-07 → TASK-08 → TASK-09, one at a time with human decisions in between.
4. **Stop anywhere**: every merged task leaves the gate green and the package coherent.
