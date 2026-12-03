# TASK-07: Bonus, AI and MCP validation and review (US5)

- Depends on: TASK-06
- Branch: task/TASK-07-ai-mcp-review
- Tasks: T033–T036 (specs/001-smart-home-architecture/tasks.md, Phase 8)
- Story: US5, priority P5 (spec.md)
- Requirements: AI-01, AI-02, AI-04, AI-05
- Security-relevant: yes (the MCP configuration must not leak secrets; the reviewer checks `.mcp.json` and `docs/evidence/`)
- Network: yes (MCP server). Go-ahead given 2026-12-02 (log `20261202T045949Z-human-mcp-go-ahead`): a community Mermaid MCP server, downloaded and run on this machine via `npx` at a pinned version; diagram sources stay local. The human enables the server in the session that drives the lane.
- Runs beside: nothing

## Goal

An AI assistant connected through MCP to a diagram tool validates or renders at least one core diagram and reviews all five for missing components, bottlenecks and single points of failure. The human decides each finding, and the accepted changes are applied.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md` (§8 log format), `.specify/memory/constitution.md` (VI)
- `assignment.md` §5.7, §6.2 (MCP row)
- `specs/001-smart-home-architecture/research.md` R-09
- `specs/001-smart-home-architecture/spec.md` → User Story 5, Edge Cases (MCP unavailable)
- `specs/001-smart-home-architecture/data-model.md` §1, §2, §5 (names, views, finding severity)
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md`
- `tests/helpers.py`, `tests/test_coverage.py`, and the test module of each view an accepted fix touches
- every `diagrams/**/*.mmd` and `docs/views/**/*.md`; `docs/architecture.md` and `README.md` (to keep them true)

## Write scope

`.mcp.json` (no secrets), `docs/ai-mcp-notes.md` (sections "MCP setup/configuration", "Review findings", "Limitations encountered"), `docs/evidence/*`, and the accepted fixes to `diagrams/**/*.mmd` with their `rendered/**` and `docs/views/**`. `docs/architecture.md` and `README.md` only to keep their statements true after an accepted fix. Also this plan's Evidence section. New test files of this task under `tests/`: `tests/test_ai_mcp.py` and `tests/test_labels_probe.py` (added by the test-writer in this lane) and `tests/test_ai_review_fixes.py` (step 5a). A catalogue or contract change, or a change to a test file that exists on `main`, is never made in this lane: it is a `SPEC:` commit on `main` (step 4), and the lane rebases onto it.

## Steps

1. T033: the human chose a local community Mermaid MCP server (R-09). Configure `.mcp.json` for it at a pinned version, with environment-variable placeholders for any secret. Record the setup steps, server name and version.
1a. **Pause for the human**: the human enables the server in the session that drives the lane (and restarts it if the host needs that). T034 starts only once the MCP tools are loaded.
2. T034: validate or render at least one core diagram through an MCP tool call. Save a transcript excerpt or screenshot in `docs/evidence/`. Return the log line.
3. T035: AI review prompt over the five views. Record findings `AIR-01..` (category, severity per data-model §5, rationale) with Decision = `TODO: human`.
4. **Pause for the human**: a decision per finding (accept, reject, defer) with a reason. For an accepted finding that needs a catalogue, contract or test change, the human (or the orchestrator, with the human's review) makes the `SPEC:` commit on `main` between runs, and the lane rebases onto it before T036.
5. T036: apply the accepted findings test-first (the contract change first if needed), re-render, update the previews, gate green.
5a. Review of T036, triage 3 (human, log `20261202T090310Z-human-TASK-07-triage-3`):
   - Fix FND-07-01, 03, 05, 06, 07, 09, 10 and SEC-07-03 as the review suggests. For FND-07-01: the sentence calling the scratch checks acceptable came from the driving session's relaunch note for pause `TASK-07:blocker:2`, not from the human; say so. For FND-07-03: quote the logged option `'AI's recommendation (Recommended)'`, not a paraphrase.
   - FND-07-02: put the 26 T036 checks into `tests/test_ai_review_fixes.py` (using `tests/helpers.py`). Record red against the last lane commit before the T036 fixes (a scratch `git archive` of it) and green on the lane head.
   - FND-07-04: the human accepted the drawn AIR-14 retry and the C2 re-layout. Record that in the decision lines of AIR-14, AIR-04 and AIR-12.
   - FND-07-08 and SEC-07-02: keep `.mcp.json`. In "MCP setup/configuration", say that the server is project-scoped, that the host asks each user to approve it, and that the network go-ahead covered TASK-07 only, so a later start needs its own go-ahead.
   - SEC-07-01: the human accepts the remaining supply-chain risk (only the top-level package is pinned, its 237-package tree floats, and Puppeteer may download Chrome). Record the acceptance with the log id under "Limitations encountered".

## Done when

The gate exits 0. The notes contain the MCP setup, evidence of a real tool call, and a findings table in which every row has the human's decision.

## Not in this task

Faking a tool call. If MCP is unavailable, record it under "Limitations encountered" and do AI-01 without MCP. No v2 views (TASK-08).

## Evidence

<!-- Implementer fills this before sign-off. -->

### Run 1 (pipeline step "TASK-07 #1 implement"): T033 done, paused at step 1a

- Setup: `npm ci` at 2026-12-02T05:09:54Z (192 packages, 0 vulnerabilities). Baseline `python3 scripts/verify.py` at 2026-12-02T05:10:00Z: GATE PASS (355 tests, OK, skipped=1; 5 sources rendered).
- Check-first: this lane writes no tests (Write scope), and the contracts have no rule for `.mcp.json` or the notes. The red check is the bonus completeness gate. `python3 scripts/verify.py --complete --bonus` at 2026-12-02T05:10:09Z: GATE FAIL with `missing deliverable: docs/ai-mcp-notes.md` (plus the v2 views, TASK-08, and the README notes link, TASK-09 T044). After the notes, at 2026-12-02T05:12:23Z, that line is gone and no heading is reported missing for "MCP setup" or "Limitations encountered". The remaining bonus failures are the v2 views, the README link and the DEL-03 headings outside this plan's write scope ("prompts used", "AI-generated improvements", "tools explored").
- T033: the server is `@rtuin/mcp-mermaid-validator` 0.7.0 (stdio, `npx`), configured in `.mcp.json` at 2026-12-02T05:11:35Z with no secret (`env` empty). Registry metadata, read without installing (`npm view ... --json` at 2026-12-02T05:11:41Z): `docs/evidence/TASK-07-mcp-server-registry.txt`. Setup steps, the reason for the choice and the limitations: `docs/ai-mcp-notes.md`.
- Gate: `python3 scripts/verify.py` at 2026-12-02T05:12:33Z: GATE PASS (355 tests, OK, skipped=1; 5 sources rendered).
- Not done yet: step 1a (the human enables the server), T034 (MCP tool call), T035 (review findings), step 4 (the human's decisions), T036 (accepted fixes). No MCP tool call has been made.

### Run 2 (separate Claude Code session in the lane folder): server switch recorded, T034 done, stopped before T035

- Server: the human chose `@peng-shawn/mermaid-mcp-server` 0.3.0 over the lane's first pick `@rtuin/mcp-mermaid-validator` 0.7.0, and chose to run T034 in a session started in this folder (log `20261202T051944Z-human-TASK-07-blocker-1`). `.mcp.json` server `mermaid` (commit `d9677ab`, 2026-12-02T05:20:06Z). The host connected over stdio at 2026-12-02T05:26:25Z; the server reported `mermaid-mcp-server` 0.3.0. Resolved by `npx`: `mermaid` 12.4.1, `puppeteer` 25.19.0, `@modelcontextprotocol/sdk` 1.32.2 (the project pins Mermaid CLI 12.2.0 with Mermaid 12.3.0).
- T034: five real MCP calls of tool `generate`, `outputFormat` `"svg"`, `code` = the file text, between 2026-12-02T05:27:44Z and 05:29:20Z (`date -u` before each call, host MCP log for start and end). Results, all ok with no `isError`: `c1-context.mmd` 42,015-character SVG; `c2-container.mmd` 96,208; `c3-component-device-control.mmd` 76,163; `seq-switch-on-light.mmd` 72,698; `deployment.mmd` 67,643. Each source's sha256 equals its render stamp. For calls 2–5 the host's output-size message ("exceeds maximum allowed tokens") appeared; it is not a tool error. Transcript excerpts, hashes and times: `docs/evidence/TASK-07-mcp-tool-calls.md`; the SVG of call 1: `docs/evidence/TASK-07-mcp-generate-c1-context.svg`. `rendered/**` unchanged.
- Notes and evidence: `docs/ai-mcp-notes.md` "MCP setup/configuration" and "Limitations encountered" rewritten for the chosen server; `docs/evidence/TASK-07-mcp-server-registry.txt` now holds `npm view @peng-shawn/mermaid-mcp-server@0.3.0 ...` (2026-12-02T05:30:13Z) and keeps the rtuin metadata, labelled "considered and not chosen".
- Check-first: this run adds no view and no test (Write scope); the red check of run 1 still applies.
- Gate: `python3 scripts/verify.py` at 2026-12-02T05:33:42Z: GATE PASS (355 tests, OK, skipped=1; 5 sources rendered).
- Not done yet: T035 (review findings), step 4 (the human's decisions), T036 (accepted fixes).

### Run 3 (pipeline step "TASK-07 #2 implement"): T035 done, paused at step 4

- Start: 2026-12-02T05:37:36Z on `be49368`, working tree clean; `node_modules/.bin/mmdc --version` 12.2.0 (installed in run 1). No MCP call in this run (none loaded; the step said to make no more).
- Check-first: the contracts have no rule for the findings table, and `tests/` is outside this plan's write scope, so the check is a scratch `unittest` module outside the repository (a `.py` file in `docs/` would break G-9), run with `LANE_ROOT=<lane> python3 -I check_review_findings.py -v`. Its 9 checks encode AI-02 and `data-model.md` §5 for `docs/ai-mcp-notes.md` "Review findings": the section exists; a table with the columns ID, Finding, Category, Severity, Views, Decision, Resulting change; IDs `AIR-01..` in order; category missing, bottleneck or SPOF; severity High, Medium or Low, rows ordered by severity; views among C1, C2, C3, SEQ, DEP; Decision `TODO: human`; a `### AIR-nn` block per row with Rationale, Proposed change, Spec impact and AI recommendation; the five core sources named as inputs. Red at 2026-12-02T05:43:20Z: 8 of 9 failed (only "section exists" passed; the section said "Not started"). Green at 2026-12-02T05:47:49Z: 9 of 9 OK.
- Bonus completeness before the change, `python3 scripts/verify.py --complete --bonus` at 2026-12-02T05:38:22Z: GATE FAIL with the README link to the notes (TASK-09 T044), the three v2 views (TASK-08) and the DEL-03 headings "prompts used", "AI-generated improvements", "tools explored" (outside this plan's sections). The same six items and nothing new at 2026-12-02T05:48:12Z.
- T035: the AI review read the five core sources (sha256 equal to their render stamps and to the T034 inputs, checked at 2026-12-02T05:42:49Z), their previews and the overview. 15 findings `AIR-01..AIR-15` (3 High, 10 Medium, 2 Low; 8 missing, 4 bottleneck, 3 SPOF), each with rationale, proposed change, spec impact and the AI's recommendation (13 accept, 2 defer: AIR-01 to TASK-08, AIR-13), Decision `TODO: human`. None needs a `SPEC:` change as proposed; AIR-04, AIR-12 and AIR-13 (a new C2 relationship) and AIR-05 (a command state) name the unread `data-model.md` §3 or §4 that could. Notes: `docs/ai-mcp-notes.md` "Review findings", "Limitations encountered" (three T035 items) and the status line; prompt, method and hashes: `docs/evidence/TASK-07-ai-review.md`. Commit `2cbab62`. No diagram, render or preview changed.
- Gate: `python3 scripts/verify.py` at 2026-12-02T05:48:07Z: GATE PASS (355 tests, OK, skipped=1; 5 sources rendered), exit 0.
- Not done yet: step 4 (the human's decision on each of AIR-01..AIR-15, with a reason), then T036 (the accepted findings, test-first, re-render, previews, gate).

### Run 4 (pipeline step "TASK-07 #3 implement"): T036 done

- Start: 2026-12-02T06:04:33Z on `555e5b0`, working tree clean; baseline `python3 scripts/verify.py` at 2026-12-02T06:07:23Z: GATE PASS (355 tests, OK, skipped=1). No MCP call in this run.
- Decisions applied: the human's logged answer, the option 'AI's recommendation (Recommended)' (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded at 2026-12-02T06:02:56Z): 13 accepted with the variants named there, AIR-01 deferred to TASK-08, AIR-13 deferred. No `SPEC:` change needed (the driving session checked `data-model.md` §3 and that no test pins the relationship count); no file under `tests/` changed.
- Check-first: a scratch `unittest` module outside the repository (`tests/` was outside the write scope; the implementer's choice, as in T035. Corrected in run 5: this line first said the human had allowed it, but that came from the driving session's relaunch note for pause `TASK-07:blocker:2`, not from the human, FND-07-01), 26 checks, one or more per accepted row plus three on the decisions table. Red at 2026-12-02T06:46:18Z: 26 tests, 70 failures counting subtests, none passed. Views done at 07:24:43Z: 23 view checks ok, 3 notes checks failing. Green at 07:26:43Z: 26 of 26 ok. The checks and runs: `docs/evidence/TASK-07-t036-fixes.md`.
- Changes: C2 (AIR-02, 03, 04, 06, 07, 10, 11, 12; two new relationships, three relabelled), C3 (AIR-03, 05), SEQ (AIR-06, 14; a drawn retry, steps 26-32), DEP (AIR-02, 03, 07, 08, 09, 15), `docs/architecture.md` §5 (AIR-08). Each source re-rendered with `python3 scripts/render.py` and its preview block replaced. `docs/ai-mcp-notes.md`: Decision and Resulting change on every row, a "Human decision" and "Resulting change" line in every block, status line, six T036 limitations.
- C2 layout: the two new arrows ran through other boxes with the earlier order, so the elements are declared four per row in a new order (`$c4ShapeInRow` 4, `c4ShapeMargin` 85) found with a scratch layout model, all 34 offsets re-tuned from measured geometry, four labels and one technology wrapped (same words). Method: the evidence file.
- Render checks (`diagram-render-check` skill) at 2026-12-02T07:26:21Z: C2 0 errors, 0 warnings (before: 5 errors, 2 warnings); C3, SEQ and DEP exactly their earlier findings (1 warning, 5 errors, 4 warnings), none new. The SEQ errors (names and a note touching their box borders) are pre-existing and left for the human to triage.
- Gate: `python3 scripts/verify.py` at 2026-12-02T07:25:51Z: GATE PASS (355 tests, OK, skipped=1; 5 sources rendered). `--complete --bonus` at 07:26:01Z: the same six items as run 3, nothing new. After the view, notes and evidence commits, `python3 scripts/verify.py` on `0ac2113` at 2026-12-02T07:28:23Z: GATE PASS (355 tests, OK, skipped=1; 5 sources rendered), exit 0.
- Commits: `46fe087` C3, `f1c5d23` sequence, `2004208` deployment and overview, `377d8e6` C2, `2b7dc07` notes, `0ac2113` evidence.
- Not in this run: rebasing onto `main` (`1409dc7`, CHORE only since TASK-06), which the pipeline does before merge; the reviews and the human's sign-off.

### Run 5 (pipeline step "TASK-07 #10 fix (review)"): triage 3 fixes

- Start: 2026-12-02T09:07:07Z on `2b55da2`, working tree clean. Decisions applied: step 5a (human, log `20261202T090310Z-human-TASK-07-triage-3`). No MCP call, no network use.
- Check-first (FND-07-02): `tests/test_ai_review_fixes.py` holds the 26 T036 checks (`AcceptedFindingsTest`, written again from the table in `docs/evidence/TASK-07-t036-fixes.md`, because the T036 scratch module is not available) and 12 regression checks for the triage 3 findings (`TriageThreeFixesTest`). Red on `2b55da2` at 2026-12-02T09:14:19Z: `Ran 38 tests`, `FAILED (failures=21)` counting subtests; all 12 triage checks failed, the 26 T036 checks passed (`OK` at 09:14:22Z). Red for the T036 checks on a scratch `git archive 91b9727` (the last lane commit before T036, the rebased copy of `555e5b0`) at 09:14:45Z: `Ran 26 tests`, `FAILED (failures=71)`, all 26 failed, exit 1. Committed as `ec2bd44` before any fix.
- Fixes: SEQ step 4 forwards the idempotency key (FND-07-05, `448ef91`); C3 stores a dispatch deadline at PENDING (FND-07-06, `9254c07`); C2 presence label `(birth message / Last Will)` and the C2 narrative trimmed to at most 515 characters per bullet (FND-07-07, FND-07-10, `71f892c`); notes: the logged option 'AI's recommendation (Recommended)' quoted and "recorded 2026-12-02T06:02:56Z" in every decision line, the triage 3 answers on the drawn retry and the C2 re-layout, the server's scope, approval and go-ahead, the file write of `generate`, the accepted supply-chain risk, and the corrected record of the scratch checks (FND-07-01, 03, 04, 08, SEC-07-01, 02, 03, `844bfe3`); T036 evidence: Prompt section, correction, test runs, triage 3 changes (FND-07-09, `376b467`). Run 4 above is corrected in place (FND-07-01, FND-07-03).
- FND-07-01: the run 4 claim that the human allowed the scratch approach came from the driving session's relaunch note for pause `TASK-07:blocker:2`, not from the human; the notes, the T036 evidence and run 4 now say so.
- Renders: each changed source re-rendered with `python3 scripts/render.py` (C2, C3, SEQ at 09:15:06Z; SEQ again at 09:16:52Z after its step 4 label first ran past the API Gateway lifeline) and its preview block replaced. Checked by eye in screenshots from the pinned headless Chrome (`node_modules/puppeteer`, scratch script); the `diagram-render-check` skill was not used, because it lives in the human's main checkout. Details: `docs/evidence/TASK-07-t036-fixes.md` "Triage 3".
- Green: `python3 -m unittest tests.test_ai_review_fixes tests.test_ai_mcp` OK after the fixes; full suite `python3 -m unittest discover -s tests -t .` at 2026-12-02T10:23:08Z: `Ran 421 tests`, `OK (skipped=1)`.
- Gate: `python3 scripts/verify.py` at 2026-12-02T09:20:54Z: `GATE FAIL`, one failure in the tests group from a test that runs the real renderer (a Puppeteer `evaluate` error, "0 rendered, 1 failed"; the test's name was cut from the captured output); the run also took far longer than usual. Not reproduced: the full suite passed at 10:23:08Z, and `python3 scripts/verify.py` at 2026-12-02T11:21:56Z: `GATE PASS` (421 tests, OK, skipped=1; 5 sources rendered).
- Not in this run: the optional label change on Timeout & Retry Handler → Command Tracker (FND-07-06); rebasing, reviews and the human's sign-off.

### Run 6 (pipeline step "TASK-07 #15 fix (review)"): SEC-07-04

- Start: 2026-12-03T06:08:08Z on `b633fa6`, working tree clean. Decision applied: the human's answer 'Fix it now', the option 'Add a home-path and email detector to the secrets scan, with test fixtures. Then the gate, another security re-check, then sign-off.' (log `20261203T060649Z-human-TASK-07-triage-5`). No MCP call, no network use.
- Fix: `tests/test_ai_mcp.py` gets `PERSONAL_DATA_PATTERNS` and `personal_data_findings`: absolute home-folder paths (`/Users/<name>/`, `/home/<name>/`, and the dashed `-Users-<name>-` form that names a session's scratch folder), the macOS per-user temp folder (`/private/var/folders/`, `/var/folders/`) and email addresses. A placeholder segment (`<scratchpad>`, `<name>`, `${USER}`, `$HOME`) never matches. `NoSecretsTest` runs it over the same files as the secret scan (`.mcp.json`, `docs/ai-mcp-notes.md`, `docs/evidence/`). Two fixture tests: six positive samples (a made-up name, assembled at run time) and nine clean samples plus the existing secret-scan clean samples (placeholders, `homes/{homeId}/…` topics, a URL path `/home/index/`, npm package specs, the SVG's `@keyframes`).
- Red, 2026-12-03T06:10:19Z, with the pattern list empty: `python3 -m unittest tests.test_ai_mcp.DetectorFixtureTest tests.test_ai_mcp.NoSecretsTest`: `Ran 9 tests`, `FAILED (failures=6)`, one failure per positive sample.
- Green, 2026-12-03T06:10:34Z, with the patterns: the same command `Ran 9 tests`, `OK`; `python3 -m unittest tests.test_ai_mcp`: `Ran 27 tests`, `OK`. The real files hold no home-folder path and no email address.
- The scan itself, 2026-12-03T06:10:49Z: a scratch `git archive HEAD` copy outside the repository with the new test file and two planted lines (a `/Users/<made-up name>/` path and a made-up email) appended to `docs/evidence/TASK-07-mcp-tool-calls.md`, run with Python 3.8.10: `FAILED (failures=1)`, naming that file's lines 149 (home-folder path) and 150 (email address), never the values.
- Notes: "Limitations encountered" has no item on redaction, so the notes are unchanged.
- Gate: `python3 scripts/verify.py` at 2026-12-03T06:10:53Z: `GATE PASS` (424 tests, OK, skipped=1; 5 sources rendered).
- Commit: `359550f` (test). Not in this run: the security re-check and the human's sign-off.

### Run 7 (pipeline step "TASK-07 #19 fix (review)"): SEC-07-05, SEC-07-06

- Start: 2026-12-03T06:22:00Z on `29372e3`, working tree clean. Decisions applied: SEC-07-05 'Fix it (Recommended)', the option 'Widen the patterns and add the bare, backtick and quote samples.', and SEC-07-06 'Fix it', the option 'Add the run-time identity check: it reports only file and line, and skips short or generic names.' (log `20261203T061834Z-human-TASK-07-triage-6`). No MCP call, no network use.
- Tests first (`tests/test_ai_mcp.py`): nine SEC-07-05 samples with a made-up name (a home folder at end of line, closed by a backtick, closed by a quote, the dashed `-Users-` form at the end, the dashed `-home-` form, `C:\Users\…`, its JSON-escaped `C:\\Users\\…`, `\/Users\/…` and `%2FUsers%2F…`) and two clean samples (placeholders in the new forms; `smart-home` and `TASK-07-Users-guide` words); for SEC-07-06 three fixture tests on a made-up identity (an `ls -l` owner column, `whoami` output, a host name in a log line, a git author without its address, the git email in other case; whole-name matching, so a longer word does not match; missing, short and generic values skipped) and a scan of `.mcp.json`, the notes and `docs/evidence/` for this machine's account name, short host name, git user.name and user.email, read at run time, whose failure names file, line and kind, never the value. The SEC-07-06 functions first returned nothing.
- Red, 2026-12-03T06:22:47Z: `python3 -m unittest tests.test_ai_mcp.DetectorFixtureTest tests.test_ai_mcp.NoSecretsTest`: `Ran 13 tests`, `FAILED (failures=16, skipped=1)`: the nine SEC-07-05 samples, five identity samples and two identity fixture tests; the real-file identity scan skipped (no identifier).
- Green, 2026-12-03T06:23:04Z, with the widened patterns and the identity check: the same command `Ran 13 tests`, `OK` (no skip: all four identity kinds were readable, long enough and not generic); `python3 -m unittest tests.test_ai_mcp`: `Ran 31 tests`, `OK`. The real files hold no home-folder path in the new forms and none of this machine's identifiers.
- The scan itself, 2026-12-03T06:23:34Z, Python 3.8.10: two scratch `git archive HEAD` copies outside the repository, each with one `ls -l` line naming this machine's account (written at run time with `getpass.getuser()`, never printed) appended to `docs/evidence/TASK-07-mcp-tool-calls.md`. With the test file of `29372e3`: `Ran 2 tests`, `OK` (blind). With the new test file: `FAILED (failures=1)`, `docs/evidence/TASK-07-mcp-tool-calls.md line 150: local account name`, no value. The copies were deleted. (A first run at 06:23:18Z picked up Python 3.12 in the scratch folder, with the same result; repeated with 3.8.10.)
- Not flagged on purpose: `/root/…` (names no person), as the review's suggested fix did not list it.
- Gate: `python3 scripts/verify.py` at 2026-12-03T06:23:38Z: `GATE PASS` (428 tests, OK, skipped=1; 5 sources rendered).
- Commit: `acaae15` (test). Not in this run: the security re-check and the human's sign-off.

### Run 8 (pipeline step "TASK-07 #23 fix (review)"): SEC-07-07, SEC-07-08

- Start: 2026-12-03T07:08:44Z on `0240793`, working tree clean. Decision applied: the human's answer 'Fix 08, record 07 (Recommended)', the option 'Add the full name, the account and home-folder names, and the spaced computer-name form to the identity check. SEC-07-07 goes under 'Limitations encountered': the detector is a best-effort backstop.' (log `20261203T070711Z-human-TASK-07-triage-8`). No MCP call, no network use.
- Tests first (`tests/test_ai_mcp.py`), on a made-up identity: samples for a passwd account name, a home folder name, a full name (two spaces, a tab), the host name `Alexs-Laptop` written `Alex's Laptop`, `Alex’s Laptop` and `Alexs Laptop`, and a computer name `Alex’s Studio` written `Alex's Studio` and `alexs-studio.local`; clean samples `Alex Laptop`, `Alexandra Doer`, `Alexandra`; spaced generic names (`MacBook Pro`, `Mac mini`) and a repeat in other case skipped; a reader test for the four new kinds and the GECOS full name; a reader test with `USER`, `LOGNAME`, `LNAME`, `USERNAME` and `HOME` naming another account. No test prints a value.
- Red, 2026-12-03T07:15:00Z: `python3 -m unittest tests.test_ai_mcp.DetectorFixtureTest tests.test_ai_mcp.NoSecretsTest`: `Ran 15 tests`, `FAILED (failures=12)` counting subtests: three host-name forms, two computer-name forms, the four unread kinds and the full-name value, the `USER`/`LOGNAME`/`HOME` test and the skip test.
- Fix: `local_identities` also reads `pwd.getpwuid(os.getuid()).pw_name`, `Path.home().name`, the first GECOS field and `scutil --get ComputerName` (None where missing); `identity_pattern` joins a host or computer name's words with `[\s'’-]*` and lets a final `s` follow an apostrophe; `usable_identifiers` compares generic names with spaces as dashes and drops case-insensitive repeats.
- Green, 2026-12-03T07:15:32Z: the same command `Ran 15 tests`, `OK`; `python3 -m unittest tests.test_ai_mcp`: `Ran 33 tests`, `OK`. On this machine six kinds are looked for (the passwd and home-folder names equal the account name and are dropped as repeats); the real files hold none of them.
- The scan itself, 2026-12-03T07:15:43Z, Python 3.8.10: two scratch `git archive HEAD` copies outside the repository, each with three lines appended to `docs/evidence/TASK-07-mcp-tool-calls.md` (the GECOS full name, the ComputerName, the host name with spaces for dashes; written at run time, never printed). With the test file of `0240793`: `Ran 3 tests`, `OK` (blind). With the new test file: `FAILED (failures=1)`, naming lines 149 (account full name), 150 and 151 (host name, computer name), no value. The copies were deleted.
- SEC-07-07 (record only): a probe at 2026-12-03T07:15:55Z with a made-up name showed the identity check still finds the account name in the prefixed, lowercase `users` and `~<name>/` forms, but not after `%5C`. `docs/ai-mcp-notes.md` "Limitations encountered" names the missed forms, says the scan is a best-effort backstop and gives the log id. The path patterns are unchanged.
- Gate: `python3 scripts/verify.py` at 2026-12-03T07:16:08Z: `GATE PASS` (430 tests, OK, skipped=1; 5 sources rendered).
- Commits: `396607b` (test), `eceb2be` (notes). Not in this run: the security re-check and the human's sign-off.
