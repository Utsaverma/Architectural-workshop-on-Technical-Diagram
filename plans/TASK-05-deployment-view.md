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
- Commit `7be70f3` holds the test alone, before the view.

The test encodes contracts §5: D-a (flowchart, front-matter title), D-b (every data-model §1.2 container is a node in its zone; a container with no zone in the table fails as a spec-gap), D-c (the six zones and their label texts, an `internet` node or subgraph), the zone placement table, D-d (hub–mqttBroker edge with MQTT, TLS, 8883, outbound, mTLS/X.509, case-insensitive), D-e (mobile/userPhone into `cloudEdge` with 443/HTTPS; a `realtime` edge with WSS), and D-f (`secretsManager` in a cloud zone or a wrapper that encloses cloud zones only). It also checks G-1 placement (plus DEP-01..DEP-06 listed), G-3, G-4 (no parser warnings), G-5, and that no cloud zone nests with `homeLan`, `clientDevices` or `externalServices` (US4 scenario 1, DEP-03).

**T026–T028: view (green)**

- 2026-12-01T16:50:45Z `python3 -m unittest tests.test_deployment`: `Ran 14 tests`, `OK`.
- 2026-12-01T16:50:48Z `python3 scripts/render.py diagrams/deployment/deployment.mmd`: "ok diagrams/deployment/deployment.mmd -> rendered/deployment/deployment.svg", "1 rendered, 0 failed". Stamp `sha256:91b0cbe34bb974ddf397acccaed6c8524a0cd72016ed030d0ba3ddae1a7f5a2f`.
- T027 inspection: the same source was rendered to PNG with the pinned `node_modules/.bin/mmdc` (scale 1 and 2, scratch files, not committed) and looked at in full and in sections. No labels overlap, and every edge label sits on its own edge. The SVG itself could not be screenshotted in the preview pane (local file). 27 nodes (limit 40), 19 labelled edges, 12 subgraphs.
- 2026-12-01T16:51:37Z `python3 scripts/verify.py`: exit 0, `GATE PASS` (170 tests OK, 2 sources rendered).
- 2026-12-01T16:52:23Z `python3 scripts/verify.py` on commit `c7a5abb` (source, render and preview together), clean tree: `GATE PASS`.

**Notes for the reviewer**

- `userPhone`, `userBrowser` and `k8sCluster` are drawn as subgraphs (deployment nodes) around the containers they run, with the catalogue name as the first label line. The only non-catalogue ids are the zones and wrappers `internet`, `cloudRegion` and `vpc` (data-model alias rules allow zones).
- `internet` wraps `clientDevices`. The hub link is drawn straight from `hub` to `mqttBroker`, as D-d requires; the `hub` → `homeRouter` edge and the router label show the NAT egress with no inbound ports.
- Edges from `apiGateway` into `k8sCluster`, and from `k8sCluster` to `mqttBroker`, `eventBus`, `dataSubnet`, `secretsManager` and `observability`, are cluster-level. This shows network paths and their security without restating per-service relationships, which belong to the C2 view (TASK-02).
- Client-to-Identity Provider login edges were left out because they crossed the whole cloud region. The login is named in the client → WAF label and the narrative, and `apiGateway` → `idp` (JWKS) keeps the IdP connected.
- D-g (review): Multi-AZ is marked on `loadBalancer`, `mqttBroker`, `eventBus` (brokers in 3 AZs), `coreDb`, `telemetryDb`, `stateCache` and the `k8sCluster` node groups. `observability` is present (dotted OTLP edge).

**Open items**

- `main` is 13 commits ahead of this lane's base `f915781` (it includes the TASK-02 merge). The rebase onto `main` is a later pipeline step. It was not done here.
- Human review and sign-off: TODO: human.
