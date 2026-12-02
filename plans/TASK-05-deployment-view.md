# TASK-05: Deployment view (US4)

- Depends on: TASK-01
- Branch: task/TASK-05-deployment-view
- Tasks: T025–T028 (specs/001-smart-home-architecture/tasks.md, Phase 6)
- Story: US4, priority P4 (spec.md)
- Requirements: DEP-01..DEP-08, GEN-01..GEN-07, GEN-09 (GEN-08 is the README index, delivered by TASK-06)
- Security-relevant: no (it describes security boundaries but has no code; the reviewer checks DEP-03/DEP-04 by hand)
- Runs beside: TASK-02, TASK-03, TASK-04

## Goal

The deployment view. It shows the fixed trust zones (client devices, Home LAN, Internet, public cloud edge, private app subnet, private data subnet, external services), the placement of every C2 container, both brokers, the secrets manager, and the outbound-only mTLS hub link.

## Read only this context

- `CLAUDE.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`
- `specs/001-smart-home-architecture/spec.md` → User Story 4
- `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §0, §5
- `specs/001-smart-home-architecture/data-model.md` §1.1, §1.2, §1.4
- `specs/001-smart-home-architecture/research.md` R-06
- `assignment.md` §4 (A-01..A-04), §5.6
- `tests/helpers.py`

## Write scope

`tests/test_deployment.py`, `diagrams/deployment/deployment.mmd`, `rendered/deployment/deployment.svg`, `docs/views/deployment/deployment.md`, and this plan's Evidence section.

## Steps (check-first)

1. T025: write the test from contracts §5 (D-a..D-f and the zone placement table). Gate red. Record it.
2. T026: write the source as a `flowchart TB` with YAML front matter `title:` on line 1 and the `%% Satisfies:` line straight after the front matter (Constitution II, 1.0.2), using the fixed zone ids. Label every edge. Optional: multi-AZ notes and `observability` (D-g).
3. T027: render and inspect.
4. T028: write the preview. The narrative covers the trust boundaries, the hub's outbound-only mTLS link, and where secrets live.
5. Gate green.

## Done when

The gate exits 0. Every C2 container is placed in its zone. The home/cloud boundary and the connection security are readable.

## Not in this task

IaC, cloud vendor specifics beyond illustrative labels (OOS-04, OOS-12), catalogue changes (`spec-gap`).

## Evidence

<!-- Implementer fills this before sign-off. -->

Lane branch `task/TASK-05-deployment-view`, based on `0cfbaeb` after the rebase (first branched from `f915781`). Pipeline steps: #1 implement, #3 probes, rebase, #7 review fixes, #9 this Evidence. Times are from `date -u`.

**Files changed** (`git diff main...HEAD`, all inside the Write scope)

- `tests/test_deployment.py` (new): `DeploymentViewTest`, 14 contract tests (contracts §5 D-a..D-f, the zone placement table, G-1, G-3, G-4, G-5); `DeploymentProbeTest`, 15 probe tests (DEP-01..DEP-08, US4 scenarios 1 and 2, R-06, G-5 grouping, D-g for the claimed IDs, the T028 narrative); `DeploymentReviewFixTest`, 10 regression tests for FND-05-01..04, three of which read the committed render.
- `diagrams/deployment/deployment.mmd` (new): `flowchart TB`, front-matter title on line 1, `%% Satisfies: DEP-01..DEP-08, GEN-01..GEN-07, GEN-09` on line 4. 27 nodes, 20 labelled edges, 12 subgraphs: the six fixed zones, the wrappers `internet`, `cloudRegion` and `vpc`, and the deployment nodes `userPhone`, `userBrowser` and `k8sCluster`.
- `rendered/deployment/deployment.svg` (new), stamp `sha256:c1a4dc287ce01c84bdbfbc78a8eeaabc49df3295a8594e03b55db17ddd56c5bc`.
- `docs/views/deployment/deployment.md` (new): H1, a 6-bullet narrative (placement, trust boundaries, hub link, clients and internal traffic, secrets, notation), the render, a full-size SVG link and the source.
- This Evidence section.
- Commits: `0f73d98` contract test, `f2eaad6` view, `de00c10` Evidence, `1c24619` probe tests, `8fa493d` regression tests, `1852fcf` view fix, `790879f` Evidence, and this commit.

**Check-first (red)**

- T025: 2026-12-01T16:47:50Z `python3 -m unittest tests.test_deployment`: `Ran 14 tests`, `FAILED (failures=14)`. Every failure: "diagrams/deployment/deployment.mmd does not exist yet (contracts section 5)". 2026-12-01T16:47:56Z `python3 scripts/verify.py`: exit 1, `GATE FAIL`. Structure, diagrams, scope and render PASS. Tests FAIL: `Ran 170 tests` / `FAILED (failures=14)`, all in `tests/test_deployment.py`.
- Correction (FND-05-05): the contract test was not committed at the red step. Its commit `7be70f3` (now `0f73d98`) and the view commit `c7a5abb` (now `f2eaad6`) both have the author time 16:52:02Z, after the green run at 16:50:45Z. Nothing records whether the file changed between the red run and that commit. Re-check at 2026-12-01T17:33:53Z: the test from `0f73d98`, exported with `git archive` to a scratch folder, gives `Ran 14 tests` / `FAILED (failures=14)` with the same message. So the committed test is red without the view. That does not prove it is byte-identical to the file seen red at 16:47:50Z.
- Review fixes: 2026-12-01T17:32:16Z `python3 -m unittest tests.test_deployment`: `Ran 39 tests`, `FAILED (failures=10)`, all ten new tests. 2026-12-01T17:32:20Z `python3 scripts/verify.py`: exit 1, `GATE FAIL` (tests `Ran 252 tests` / `FAILED (failures=10)`). The tests were committed at the red step (`8fa493d`, 17:32:45Z), before any view change.
- Probe tests (#3) were written against the finished view and passed at once. Ten mutation probes, P1 to P10, each made a break and were then restored byte for byte (`git diff --quiet` exit 0). P1 and P2 also failed a contract test. P3 to P10 failed only a new probe test, so they were breaks the 14 contract tests missed.

**Green and final gate**

- 2026-12-01T16:50:45Z `python3 -m unittest tests.test_deployment`: `Ran 14 tests`, `OK`. 2026-12-01T16:51:37Z `python3 scripts/verify.py`: exit 0, `GATE PASS` (170 tests).
- 2026-12-01T16:53:25Z gate on `054e5a4` (now `de00c10`): exit 0, `GATE PASS` (170 tests OK, 2 sources rendered). 2026-12-01T16:59:21Z gate with the probe tests: exit 0, `GATE PASS` (185 tests OK). After the rebase, the gate passed on `1c24619` (the pipeline recorded no time).
- 2026-12-01T17:33:02Z `python3 -m unittest tests.test_deployment`: `Ran 39 tests`, `OK`. 2026-12-01T17:33:06Z gate: exit 0, `GATE PASS` (252 tests OK, 4 sources rendered).
- Final gate on the last content commit `790879f`, clean tree: 2026-12-01T17:36:15Z (pipeline) and 2026-12-01T17:37:25Z (this step) `python3 scripts/verify.py`: exit 0, `GATE PASS`. Structure, diagrams, scope PASS; tests `Ran 252 tests` / `OK`; render, 4 sources rendered.
- 2026-12-01T17:38:56Z, the same command with this Evidence section edited and not yet committed (only this file changed): exit 0, `GATE PASS` (252 tests OK, 4 sources rendered).

**Render and readability**

- 2026-12-01T17:32:50Z `python3 scripts/render.py diagrams/deployment/deployment.mmd`: "1 rendered, 0 failed", with the stamp above. The viewBox is 1,842 × 3,839; before the fix round it was 1,987 × 3,453.
- Inspection (fix round): the render was viewed as PNG with the pinned `mmdc` at 1:1, in full and in sections (scratch files, not committed). No edge label overlaps another label or a node. Two edge lines still cross a zone title: `web` → `cdn` crosses "Cloud edge / Public subnet", and the dotted `notification` → `msgGateway` crosses "External services". Before the fix there were three such crossings. The SVG itself was not viewed in a browser.
- Layout limits, found in scratch renders: the renderer puts the External services zone below the whole cloud region, and the Internet zone between the Home LAN and the cloud. Declaration order, `---->` link lengths and the `nodeSpacing` / `rankSpacing` settings did not change this. So the render stays tall, and the JWKS edge (`apiGateway` → `idp`, 2,550 units, was 3,106) and the APNs/FCM edge stay long. The cluster-level edges attach where the services' own edges attach, whatever the declaration order.
- The preview scales the image to the page width and links the full-size SVG.

**Review findings** (FND-05-01..05, all "fix" in the pipeline's triage record)

- FND-05-01, fixed: the hub link label names its route (Home Router NAT, the public Internet). The LAN uplink says "Ethernet / Wi-Fi". A new edge `homeRouter` → `internet` says "NAT egress only, no inbound ports".
- FND-05-02, fixed by label and colour only: the six cluster-level edges say "services:" and are drawn blue (`linkStyle 11,13,14,15,16,17`). Their attach points did not move.
- FND-05-03, partly fixed: full-size link and shorter bracket text. What remains is under Render and readability.
- FND-05-04, fixed: the client bullet names both client entry points (WAF and Load Balancer for API and WSS calls, the CDN for SPA assets). The Notation bullet explains the zone colours, the dashed borders and the blue arrows.
- FND-05-05, fixed in this Evidence (the correction above). It has no automated test, because commit hashes and times change on rebase and merge.

**Notes for the reviewer**

- The only non-catalogue ids are the zone wrappers `internet`, `cloudRegion` and `vpc`; the data-model alias rules allow zones. `userPhone`, `userBrowser` and `k8sCluster` are subgraphs whose first label line is the catalogue name.
- The hub link is drawn straight from `hub` to `mqttBroker`, as D-d requires. The router egress edge shows the NAT path beside it.
- Cluster-level edges show network paths and their security. Per-service relationships belong to the C2 view (TASK-02).
- Client to Identity Provider login edges are left out because they crossed the whole region. The login is in the client → WAF label ("OIDC JWT") and the narrative, and `apiGateway` → `idp` (JWKS) keeps the IdP connected.
- D-g is review-only. Multi-AZ is marked on `loadBalancer`, `mqttBroker`, `eventBus` (3 AZs), `coreDb`, `telemetryDb`, `stateCache` and the `k8sCluster` node groups, and `observability` is drawn (dotted OTLP edge). The plan asks the reviewer to check DEP-03 and DEP-04 by hand.

**Setup and rebase**

- 2026-12-01T16:44:08Z `npm ci` (go-ahead `20261201T095702Z-human-npm-run-go-ahead`): "added 192 packages ... found 0 vulnerabilities", finished 16:44:13Z.
- Clean rebase onto `0cfbaeb` (`main` with the TASK-02 merge), committer time 17:00:24Z: `7be70f3` → `0f73d98`, `c7a5abb` → `f2eaad6`, `054e5a4` → `de00c10`, `f7aa9af` → `1c24619`. Since then `main` has gained `1eca6c3` ("CHORE: record pipeline status and log"). It changes only `plans/_status.md` and `logs/ai-interactions.jsonl`, which this branch does not touch.

**Open items**

- Triage (filled on main from the log): 'Fix all five (Recommended)' (chat question, 2026-12-01T17:07:20Z, log `20261201T170720Z-human-TASK-05-triage-1`).
- Human review of the diff and the renders, explain-back and sign-off (filled on main from the log): 'Merge (Recommended)' (chat question, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-05-signoff-2`).
- FND-05-03 is only partly fixed: a tall render, two long edges and two edge lines across zone titles. Accepted at sign-off: 'Merge (Recommended)' (chat question, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-05-signoff-2`).
- FND-05-02: the attach points of the cluster edges did not move; only labels and colour carry the meaning. Accepted at sign-off: 'Merge (Recommended)' (chat question, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-05-signoff-2`).
- FND-05-05: nothing proves the committed contract test is the file seen red at 16:47:50Z. The Evidence correction was accepted at sign-off: 'Merge (Recommended)' (chat question, 2026-12-01T17:52:45Z, log `20261201T175245Z-human-TASK-05-signoff-2`).
