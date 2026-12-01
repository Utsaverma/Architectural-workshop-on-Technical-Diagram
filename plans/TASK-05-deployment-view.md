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

Implementer (pipeline step "TASK-05 #1 implement"), lane branch `task/TASK-05-deployment-view`, branched from `f915781`. Times are from `date -u`.

**Setup**

- 2026-12-01T16:44:08Z `npm ci` (network use under the logged go-ahead `20261201T095702Z-human-npm-run-go-ahead`): "added 192 packages ... found 0 vulnerabilities", finished 16:44:13Z.

**T025: check-first (red)**

- 2026-12-01T16:47:50Z `python3 -m unittest tests.test_deployment`: `Ran 14 tests`, `FAILED (failures=14)`. Every failure: "diagrams/deployment/deployment.mmd does not exist yet (contracts section 5)".
- 2026-12-01T16:47:56Z `python3 scripts/verify.py`: exit 1, `GATE FAIL`. PASS structure, diagrams, scope, render. FAIL tests: `Ran 170 tests` / `FAILED (failures=14)`, all 14 in `tests/test_deployment.py`.
- Commit `7be70f3` (now `0f73d98`, see the rebase note below) holds the test alone, as a separate commit before the view commit. Correction (FND-05-05): it was not committed at the red step. Both `7be70f3` and the view commit `c7a5abb` carry the author time 2026-12-01T16:52:02Z. That is after the green run (16:50:45Z) and the gate pass (16:51:37Z): the test was split from the view into its own commit after the green run. Whether `tests/test_deployment.py` changed between the red run at 16:47:50Z and that commit is not recorded anywhere, and the fix step (TASK-05 #7, a later agent session) cannot tell. The only match is the count (14 tests). Re-check, 2026-12-01T17:33:53Z: the committed file, exported with `git archive 0f73d98` to a scratch folder, `python3 -m unittest tests.test_deployment` gives `Ran 14 tests` / `FAILED (failures=14)`, every failure "diagrams/deployment/deployment.mmd does not exist yet". So the committed test is red without the view; it does not prove it is byte-identical to the file seen red at 16:47:50Z.

The test encodes contracts §5: D-a (flowchart, front-matter title), D-b (every data-model §1.2 container is a node in its zone; a container with no zone in the table fails as a spec-gap), D-c (the six zones and their label texts, an `internet` node or subgraph), the zone placement table, D-d (hub–mqttBroker edge with MQTT, TLS, 8883, outbound, mTLS/X.509, case-insensitive), D-e (mobile/userPhone into `cloudEdge` with 443/HTTPS; a `realtime` edge with WSS), and D-f (`secretsManager` in a cloud zone or a wrapper that encloses cloud zones only). It also checks G-1 placement (plus DEP-01..DEP-06 listed), G-3, G-4 (no parser warnings), G-5, and that no cloud zone nests with `homeLan`, `clientDevices` or `externalServices` (US4 scenario 1, DEP-03).

**T026–T028: view (green)**

- 2026-12-01T16:50:45Z `python3 -m unittest tests.test_deployment`: `Ran 14 tests`, `OK`.
- 2026-12-01T16:50:48Z `python3 scripts/render.py diagrams/deployment/deployment.mmd`: "ok diagrams/deployment/deployment.mmd -> rendered/deployment/deployment.svg", "1 rendered, 0 failed". Stamp `sha256:91b0cbe34bb974ddf397acccaed6c8524a0cd72016ed030d0ba3ddae1a7f5a2f`.
- T027 inspection: the same source was rendered to PNG with the pinned `node_modules/.bin/mmdc` (scale 1 and 2, scratch files, not committed) and looked at in full and in sections. No labels overlap, and every edge label sits on its own edge. The SVG itself could not be screenshotted in the preview pane (local file). 27 nodes (limit 40), 19 labelled edges, 12 subgraphs. Correction (FND-05-03): edge lines did cross zone titles in that render. The `mobile` and `web` → `waf` edges ran through the "Cloud edge / Public subnet" title, and `notification` → `push` ran through the "External services" title. The sentence above covered edge labels only. See the fix round below for the current render.
- 2026-12-01T16:51:37Z `python3 scripts/verify.py`: exit 0, `GATE PASS` (170 tests OK, 2 sources rendered).
- 2026-12-01T16:52:23Z `python3 scripts/verify.py` on commit `c7a5abb` (now `f2eaad6`; source, render and preview together), clean tree: `GATE PASS`.

**Notes for the reviewer**

- `userPhone`, `userBrowser` and `k8sCluster` are drawn as subgraphs (deployment nodes) around the containers they run, with the catalogue name as the first label line. The only non-catalogue ids are the zones and wrappers `internet`, `cloudRegion` and `vpc` (data-model alias rules allow zones).
- `internet` wraps `clientDevices`. The hub link is drawn straight from `hub` to `mqttBroker`, as D-d requires; its label names the route (Home Router NAT, the public Internet). Since the fix round, `homeRouter` → `internet` shows the NAT egress with no inbound ports.
- Edges from `apiGateway` into `k8sCluster`, and from `k8sCluster` to `mqttBroker`, `eventBus`, `dataSubnet`, `secretsManager` and `observability`, are cluster-level. This shows network paths and their security without restating per-service relationships, which belong to the C2 view (TASK-02). Since the fix round they are labelled "services:" and drawn blue (`linkStyle`).
- Client-to-Identity Provider login edges were left out because they crossed the whole cloud region. The login is named in the client → WAF label and the narrative, and `apiGateway` → `idp` (JWKS) keeps the IdP connected.
- D-g (review): Multi-AZ is marked on `loadBalancer`, `mqttBroker`, `eventBus` (brokers in 3 AZs), `coreDb`, `telemetryDb`, `stateCache` and the `k8sCluster` node groups. `observability` is present (dotted OTLP edge).

**Rebase (later pipeline step, recorded by the fix step)**

- The branch reflog shows `rebase (finish): ... onto 0cfbaeb` (`main` with the TASK-02 merge). All four lane commits got committer time 2026-12-01T17:00:24Z and new hashes: `7be70f3` → `0f73d98` (contract test), `c7a5abb` → `f2eaad6` (view), `054e5a4` → `de00c10` (Evidence), `f7aa9af` → `1c24619` (probe tests). On the rebased branch, the gate runs more tests than the 170 above: 252 including this round's ten new ones.

**Review fix round (pipeline step "TASK-05 #7 fix (review)")**

Findings FND-05-01..FND-05-05, all with the decision "fix". Times are from `date -u`.

- Check-first. The regression tests (class `DeploymentReviewFixTest` in `tests/test_deployment.py`) were written before the view was changed. 2026-12-01T17:32:16Z `python3 -m unittest tests.test_deployment`: `Ran 39 tests`, `FAILED (failures=10)`, all ten new tests (the 29 earlier ones pass). 2026-12-01T17:32:20Z `python3 scripts/verify.py`: `GATE FAIL`, exit 1 (structure, diagrams, scope, render PASS; tests `Ran 252 tests` / `FAILED (failures=10)`). The tests were committed at the red step, 17:32:45Z, as `8fa493d`, before any view change.
- 2026-12-01T17:32:50Z `python3 scripts/render.py diagrams/deployment/deployment.mmd`: "1 rendered, 0 failed", stamp `sha256:c1a4dc287ce01c84bdbfbc78a8eeaabc49df3295a8594e03b55db17ddd56c5bc`. 2026-12-01T17:33:02Z `python3 -m unittest tests.test_deployment`: `Ran 39 tests`, `OK`. 2026-12-01T17:33:06Z `python3 scripts/verify.py`: `GATE PASS`, exit 0 (252 tests OK, 4 sources rendered). Source, render and preview committed together as `1852fcf` (17:33:46Z).
- FND-05-01 (fixed). The hub link label now reads "outbound-only via Home Router NAT, over the public Internet". The LAN uplink is "Ethernet / Wi-Fi LAN uplink". A new edge `homeRouter` → `internet` ("NAT egress only, no inbound ports, carries the hub's TCP 8883 session") ends the router's dead end. The narrative's hub bullet says the same. Side effect: the renderer places a zone that receives an edge from another zone below that zone, so the Internet zone now sits between the Home LAN and the cloud region (Home LAN → Internet → cloud, the DEP-03 order). That makes the render taller.
- FND-05-02 (fixed by labels and colour; the attach points did not move). The six cluster-level edges are labelled "services: ..." (REST: "to the services: ...") and drawn blue with `linkStyle 11,13,14,15,16,17`. The Notation bullet says blue arrows stand for the cluster's services, not the service drawn next to them. Reordering did not move the attach points. Five orders of the `k8sCluster` nodes, three cloud-edge orders, two external-zone orders and a client-zone swap were rendered in scratch, and the attach points stayed the same. Two diagnostic renders removed `loadBalancer` → `realtime` and the Notification edges (scratch only). Only with all of those service edges gone did the cluster edges spread out along the border. So the attach points follow the services' own external edges, not the declaration order. The REST and MQTT edges still meet the cluster border 12 units from the WSS edge into the Realtime Gateway. The egress edges still leave beside the Notification Service's edges. They are now blue and labelled, and the REST arrow ends on the cluster border while the WSS arrow ends on the Realtime Gateway.
- FND-05-03 (partly fixed). The preview now has an "Open the full-size SVG" link. Bracket text is shorter (for example `[Managed MQTT, 8883, Multi-AZ]`, `[OIDC]`), and the external zone title is "External services". Render size went from 1,987 × 3,453 to 1,842 × 3,839 (viewBox width × height), so the scaled image is about 8% larger at the same page width. It is taller because of the FND-05-01 router edge. The longest edge (`apiGateway` → `idp`, JWKS) went from 3,106 to 2,550 units, and `loadBalancer` → `realtime` from 2,135 to 650. The external zone still sits below the whole cloud region. The renderer always does this: a scratch test with one node outside a zone, reached by an edge from inside, came out below the zone. Declaration order and `---->` link lengths did not change it, and the `nodeSpacing` / `rankSpacing` front-matter settings had no effect. So the JWKS and APNs/FCM edges stay long. Re-inspection: the render was checked as PNG (pinned `mmdc`, 1:1, in full and in sections; scratch files, not committed). No edge label overlaps another label or a node. Two edge lines still cross a zone title, and this replaces the old "No labels overlap" claim. `web` → `cdn` crosses "Cloud edge / Public subnet", and the dotted `notification` → `msgGateway` edge crosses "External services". In both zones, three top-row nodes each take an edge from above, and the renderer centres the title over the middle one. Before the fix there were three such crossings (`mobile`/`web` → `waf`, `notification` → `push`). In both renders, the `k8sCluster` → `dataSubnet` arrow ends on that zone's border, straight above the "Private data subnet" title (it points at the zone), without running through the text.
- FND-05-04 (fixed). The client bullet now reads: API calls (HTTPS 443) and WebSocket updates (WSS 443) go through the WAF and Load Balancer, and the Web App's SPA assets come from the CDN over HTTPS 443. The Notation bullet now explains the zone styling: dashed = outside the trust boundary (red Internet, purple external services), green = Home LAN, orange = public cloud edge, blue = private subnets. It also explains the blue cluster-level arrows.
- FND-05-05 (fixed in this Evidence; no automated test). The T025 sentence above now gives the real commit time and the scratch re-check of the committed test. This finding concerns commit history and Evidence wording, so a unit test cannot check it: commit hashes and times change on rebase and merge. As the finding asks, the regression tests of this round were committed at the red step (`8fa493d`).
- Regression tests per finding (each failed on the unfixed view at 17:32:16Z): FND-05-01 `test_fnd_05_01_*` (3), FND-05-02 `test_fnd_05_02_*` (3, two of them on the render), FND-05-03 `test_fnd_05_03_*` (2: full-size link; no rendered edge over 2,800 units), FND-05-04 `test_fnd_05_04_*` (2).

**Open items**

- Human review and sign-off: TODO: human.
