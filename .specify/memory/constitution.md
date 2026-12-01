# Smart Home Architecture Workshop Constitution

## Core Principles

### I. Diagram-as-Code Only (NON-NEGOTIABLE)

- Every diagram MUST exist as a text source committed under `diagrams/`. Mermaid (`.mmd`) is
  the default language; another text language needs a recorded decision in `research.md`.
- A diagram that exists only as an image, or only in a GUI tool (draw.io, Visio, Lucidchart),
  does not count as delivered.
- Every source MUST render without errors with the pinned command-line renderer. Every
  committed render MUST be produced from the current source (`scripts/render.py` stamps the
  source hash into the SVG; the gate checks it).

Rationale: the assignment is a Diagram-as-Code exercise (`assignment.md` GEN-01, GEN-05).

### II. Spec Traceability

- `assignment.md` is the requirements baseline. The source `.docx` is the origin and wins on
  conflict. Neither is edited by task work.
- Every diagram source MUST carry a `%% Satisfies:` line within its first 10 lines, listing the
  requirement IDs it covers. It goes on line 1, or straight after the YAML front matter when the
  view uses front matter, because the renderer only reads front matter on line 1. Every ID MUST
  exist in `assignment.md`.
- Work outside `assignment.md` §3.1, or inside its out-of-scope list (§3.2), MUST NOT be done.
  That covers application code, C4 Level 4 / class diagrams, IaC and API contracts.

Rationale: reviewers check the deliverables against requirement IDs. Untraceable work is
unreviewable scope creep.

### III. Check-First (NON-NEGOTIABLE)

- Before a diagram is authored, its acceptance criteria MUST be written as automated checks
  under `tests/`, and they MUST fail (red).
- The diagram is then written until the checks pass (green). The full gate
  (`python3 scripts/verify.py`) MUST pass before a task is offered for sign-off.
- A check MAY be loosened only through a spec change (Governance), never to make a diagram
  pass.

Rationale: this is the diagram equivalent of test-first. It makes acceptance objective.

### IV. One Vocabulary Across Diagrams

- Element names and Mermaid aliases MUST come from the element catalogue in
  `specs/001-smart-home-architecture/data-model.md`. Wherever an alias is used, it MUST carry
  its canonical name.
- Adding or renaming a catalogue entry is a spec change. It is made in its own `SPEC:` commit
  before any diagram uses it. If the entry also appears in `assignment.md` §7, §7 is updated
  in the same commit.

Rationale: C1, C2, C3, the sequence diagram and the deployment diagram describe one system
and must be readable together (GEN-03, C3-03, SEQ-07).

### V. Readable C4 Notation

- Each diagram MUST have a title and labelled relationships. From C2 down, the labels MUST
  include the protocol or technology. A diagram SHOULD have about 25 elements or fewer.
- Each diagram MUST have a preview page in `docs/views/`, with a 3–6 line narrative and the
  rendered image.

Rationale: the audience is a workshop reviewer reading the diagrams cold (GEN-04, GEN-06,
GEN-07).

### VI. Honest AI Record

- AI-assisted work MUST be recorded in `logs/ai-interactions.jsonl`: the request, the
  suggestion, the human decision and the real verification. Times come from `date -u`.
  Commands and results are never invented.
- A human reviews every AI-produced change before it merges.
- Secrets (MCP tokens, API keys) MUST NOT be committed. Configuration samples use
  placeholders or environment variables.

Rationale: the bonus deliverable (DEL-03) is built from this record, and its value depends
on it being true.

## Scope and Technology Constraints

- Deliverables are diagram sources, renders, Markdown previews, the architecture overview,
  the README and the AI & MCP notes. No runnable application code is written (OOS-01).
- Toolchain: Node.js LTS with a locally pinned `@mermaid-js/mermaid-cli` (`package.json`,
  `package-lock.json`). Python 3.8+ standard library only, for the gate and checks. No other
  runtime dependencies without a `research.md` decision.
- Architecture labels stay vendor-neutral. Illustrative vendor names go in parentheses
  (assignment.md D-09).
- Network access is allowed only for (a) `npm install` in TASK-01 and `npm ci` from the
  committed lockfile in any later lane or on `main` (human go-ahead given 2026-12-01T09:57:02Z,
  log `20261201T095702Z-human-npm-run-go-ahead`), and (b) MCP use in TASK-07, which needs its
  own go-ahead.

## Development Workflow and Quality Gates

- Spec Kit flow: constitution → `spec.md` → `plan.md` (research, data model, contracts,
  quickstart) → `tasks.md`. Build work is cut into bounded task plans
  `plans/TASK-nn-*.md`, each owning a disjoint write scope.
- Each task runs on its own branch `task/TASK-nn-<slug>`. The `task-pipeline` workflow may
  drive it in a git-worktree lane: check-first build → gate → probes → review → triage →
  evidence → human sign-off → `--no-ff` merge into `main`.
- Gate: `python3 scripts/verify.py`. For the phase close and final QA:
  `python3 scripts/verify.py --complete`.
- Merges into `main` need the human's sign-off. `plans/_status.md` and
  `logs/ai-interactions.jsonl` are written only on the base checkout, by the orchestrator.
- Commits: `TASK-nn: <type>(<scope>): <summary>` inside a task. Outside a task: `SPEC:`,
  `DOCS:` or `CHORE:`. Never use `--no-verify` or `--force`.

## Governance

- This constitution overrides other process documents. `CONTRIBUTING.md` and `CLAUDE.md`
  apply it and MUST NOT contradict it.
- Amendments: propose the change in a `SPEC:` commit that updates this file, the Sync Impact
  Report and every dependent document (`assignment.md`, the spec artifacts, task plans and
  checks). The human approves before merge.
- Versioning: MAJOR for a removed or redefined principle; MINOR for a new principle or
  section; PATCH for wording.
- Compliance: the reviewer role checks every task against these principles. The phase close
  re-checks them against `assignment.md` §12.

**Version**: 1.0.2 | **Ratified**: 2026-12-01 | **Last Amended**: 2026-12-01
