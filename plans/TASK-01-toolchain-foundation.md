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
