# Diagram Contracts

What each view file must contain. These are the "interfaces" of this feature: the check-first tests in `tests/` encode them, and `scripts/verify.py` enforces §0 for every file. Aliases and names come from [data-model.md](../data-model.md) §1. A rule tagged `(check)` must be automated. A rule tagged `(review)` is checked by the reviewer.

## 0. Rules for every view (enforced by `scripts/verify.py` unless noted)

| Rule | Contract | Req |
|---|---|---|
| G-1 | Within the first 10 lines, one comment line `%% Satisfies: <IDs>` appears: on line 1, or straight after YAML front matter, which must stay on line 1 to render. IDs are comma-separated; a range `C2-01..C2-09` is allowed. Every ID exists in `assignment.md`. (check) | GEN-09 |
| G-2 | The view has a title: a `title ...` statement (C4, sequence) or YAML front matter `title:` (flowchart). (check, tests) | GEN-04 |
| G-3 | Every relationship or message has a non-empty label. From C2 down, every C4 `Rel` has a non-empty technology argument. Every flowchart edge between two nodes has a label. (check, tests) | GEN-04, C2-07 |
| G-4 | Elements declared with a catalogue alias carry the canonical name (data-model alias rules). Non-catalogue aliases never collide with catalogue aliases. (check, `tests/test_consistency.py`) | GEN-03 |
| G-5 | Size limits: C1 ≤ 15 elements; C2, C3 ≤ 25; sequence ≤ 15 participants; deployment ≤ 40 nodes, grouped in zones. (check, tests) | GEN-06 |
| G-6 | `rendered/<p>.svg` exists. Its first line is `<!-- source: diagrams/<p>.mmd sha256:<hex> -->`, matching the current source. (check) | GEN-02, GEN-05 |
| G-7 | `docs/views/<p>.md` exists with: an H1 title; a `## Narrative` section of 3–6 bullet points; an image link to the render whose relative path resolves; and one ` ```mermaid ` block whose content equals the source file exactly. (check) | GEN-02, GEN-07 |
| G-8 | The source renders with `node_modules/.bin/mmdc` with no errors. (check) | GEN-05 |
| G-9 | No `classDiagram` sources. No application or infrastructure code (`.py`, `.js`, `.ts`, `.java`, `.go`, `.kt`, `.swift`, `.tf`, Dockerfiles, Helm charts) outside `scripts/`, `tests/`, `.specify/`, `.claude/`, `pipeline/` and `node_modules/`. (check) | OOS-01, OOS-02, OOS-04 |

## 1. C1 Context: `diagrams/c4/c1-context.mmd` (TASK-02, `tests/test_c1_context.py`)

| Rule | Contract | Req |
|---|---|---|
| C1-a | The diagram type is `C4Context`. | C1-01 |
| C1-b | Exactly one in-scope `System(smartHome, "Smart Home Platform", ...)`. | C1-01 |
| C1-c | `Person(owner, ...)` and `Person(member, ...)` are declared. | C1-02 |
| C1-d | `hub` and `devices` are declared as external systems (`System_Ext` or `SystemDb_Ext`/`SystemQueue_Ext`). | C1-03 |
| C1-e | `idp` and `push` are declared as external systems. `msgGateway` is optional. | C1-04 |
| C1-f | Relationships exist (either direction is fine where it makes sense): `owner→smartHome`, `member→smartHome`, `smartHome↔hub`, `hub→devices`, `smartHome→push`, and `smartHome→idp` or `owner→idp`. All are labelled. | C1-05 |
| C1-g | No `Container*`, `Component*` or `*Db`/`*Queue` (non-Ext) declarations, and no alias from data-model §1.2–§1.5. | C1-06 |

## 2. C2 Container: `diagrams/c4/c2-container.mmd` (TASK-02, `tests/test_c2_container.py`)

| Rule | Contract | Req |
|---|---|---|
| C2-a | The diagram type is `C4Container`, with `System_Boundary(smartHome, "Smart Home Platform")`. | C2-08 |
| C2-b | Inside the boundary, with `Container(...)` and a non-empty technology: `mobile`, `web`, `apiGateway`, `realtime`, `userHome`, `registry`, `deviceControl`, `deviceState`, `automation`, `notification`. | C2-01..04, C2-09 |
| C2-c | Inside the boundary: `ContainerQueue(mqttBroker, ...)` and `ContainerQueue(eventBus, ...)`, each with technology. | C2-06, C2-09 |
| C2-d | Inside the boundary: `ContainerDb(coreDb)`, `ContainerDb(telemetryDb)`, `ContainerDb(stateCache)`, each with technology. | C2-05, C2-09 |
| C2-e | Outside the boundary: `owner`, `member` (Person) and `hub`, `devices`, `idp`, `push` (external). | C2-08 |
| C2-f | Relationships exist, each with a non-empty technology (direction as listed, or the reverse where marked ↔): `mobile→apiGateway`, `web→apiGateway`, `realtime↔mobile`, `realtime↔web`, `apiGateway→deviceControl`, `deviceControl→mqttBroker`, `mqttBroker↔hub`, `hub→devices`, `eventBus→realtime`, `eventBus→notification`, `notification→push`, `automation→deviceControl`, `deviceControl→coreDb`, `deviceState→stateCache`, `deviceState→telemetryDb`, plus at least one of `deviceControl→eventBus` / `deviceState→eventBus`. | C2-07, FC-01..05 |
| C2-g | The technology of the `mqttBroker↔hub` relationship mentions `MQTT` and `TLS`. | C2-07 |

## 3. C3 Component: `diagrams/c4/c3-component-device-control.mmd` (TASK-04, `tests/test_c3_component.py`)

| Rule | Contract | Req |
|---|---|---|
| C3-a | The diagram type is `C4Component`. The title contains `Device Control Service`. | C3-01 |
| C3-b | `Container_Boundary(deviceControl, "Device Control Service")` is the only boundary. | C3-01 |
| C3-c | Inside the boundary, as `Component(...)` with technology: `cmdApi`, `authz`, `cmdValidator`, `dispatcher`, `responseConsumer`, `tracker`, `eventPublisher` (required), plus `registryClient`, `timeoutHandler`, `cmdRepo` (expected). At least 5 in total. | C3-02 |
| C3-d | Outside the boundary: `apiGateway`, `mqttBroker`, `eventBus`, `coreDb` (required) and `registry` (expected). When `c2-container.mmd` exists, each of these is also declared there. | C3-03 |
| C3-e | Relationships exist, with technology: `apiGateway→cmdApi`, `dispatcher→mqttBroker`, `mqttBroker→responseConsumer`, `eventPublisher→eventBus`, and a path to `coreDb` (directly or through `cmdRepo`). | C3-03, C3-04 |
| C3-f | Following relationships from `cmdApi` reaches `dispatcher`; following them from `responseConsumer` reaches `eventPublisher` (path readability). | C3-04 |
| C3-g | (review) Labels or notes mention `commandId` / idempotency and retry/timeout. | C3-05 |

## 4. Sequence: `diagrams/sequence/seq-switch-on-light.mmd` (TASK-03, `tests/test_seq_switch_on_light.py`)

| Rule | Contract | Req |
|---|---|---|
| S-a | The diagram type is `sequenceDiagram`, with a `title`. | SEQ-01 |
| S-b | Declared participants or actors (with `as <canonical name>`): `owner`, `mobile`, `web`, `apiGateway`, `deviceControl`, `mqttBroker`, `hub`, `light`, `deviceState`, `eventBus`, `realtime`. | SEQ-07 |
| S-c | The first message is `owner→mobile`. | SEQ-01 |
| S-d | These messages exist in this order: `mobile→apiGateway`, `apiGateway→deviceControl`, `deviceControl→mqttBroker`, `mqttBroker→hub`, `hub→light`, `light→hub`, `hub→mqttBroker`, then a message into `deviceState`, then `deviceState→eventBus`, then `eventBus→realtime`, then **both** `realtime→mobile` and `realtime→web`. | SEQ-01, SEQ-03, SEQ-04 |
| S-e | The message and note text (case-insensitive) contains: `jwt` or `token`; `authoriz`; `validat`; `commandId`; and `mqtt` on the `deviceControl→mqttBroker` message. | SEQ-02, SEQ-07 |
| S-f | A response containing `202` reaches `mobile` before the `hub→light` message, and the text contains `pending`. | SEQ-05 |
| S-g | An `alt` block exists whose text contains `TIMED_OUT` or `FAILED`, and inside it are messages to both `mobile` and `web`. | SEQ-06 |
| S-h | The `realtime→mobile` and `realtime→web` messages mention `WSS` or `WebSocket`. | SEQ-04 |
| S-i | (review, COULD) An `opt` block sends a notification through `notification→push`. | SEQ-08 |

## 5. Deployment: `diagrams/deployment/deployment.mmd` (TASK-05, `tests/test_deployment.py`)

Zone ids are fixed so placement can be checked. Each is a `subgraph <id>["<label>"]`. Zones may nest, e.g. a region or VPC wrapper around the cloud zones.

| Zone id | Label must contain | Must contain (directly or nested) |
|---|---|---|
| `clientDevices` | `Client` | `userPhone`, `userBrowser`, `mobile`, `web` |
| `homeLan` | `Home LAN` | `homeRouter`, `hub`, `devices` |
| `cloudEdge` | `Public` | `cdn`, `webHosting`, `waf`, `loadBalancer`, `apiGateway`, `mqttBroker` |
| `appSubnet` | `Private` | `realtime`, `userHome`, `registry`, `deviceControl`, `deviceState`, `automation`, `notification`, `eventBus` (services may be nested in a `k8sCluster` subgraph) |
| `dataSubnet` | `Private` | `coreDb`, `telemetryDb`, `stateCache` |
| `externalServices` | `External` | `idp`, `push` |

| Rule | Contract | Req |
|---|---|---|
| D-a | The diagram type is `flowchart`. The front matter has a `title:`. | DEP-01 |
| D-b | Every C2 container alias (data-model §1.2) is declared as a node, in the zone listed above. | DEP-01, DEP-02 |
| D-c | The zones `clientDevices`, `homeLan`, `cloudEdge`, `appSubnet`, `dataSubnet` and `externalServices` exist with the labels above. An `internet` node or subgraph exists. | DEP-03, DEP-05, DEP-06 |
| D-d | An edge connects `hub` to `mqttBroker` (either direction). Its label contains `MQTT`, `TLS`, `8883`, and `outbound` (case-insensitive), plus `mTLS` or `X.509`. | DEP-02, DEP-04 |
| D-e | At least one edge from `mobile` or `userPhone` toward the cloud edge has a label containing `443` or `HTTPS`. At least one edge involving `realtime` has a label containing `WSS`. | DEP-04 |
| D-f | `secretsManager` is declared inside a cloud zone (any of `cloudEdge`, `appSubnet`, `dataSubnet`, or a wrapper around them). | DEP-04 |
| D-g | (review, COULD) Multi-AZ is indicated for data stores and brokers. `observability` is present. | DEP-07, DEP-08 |

## 6. v2 views: offline local fallback (TASK-08, `tests/test_v2_offline.py`)

| Rule | Contract | Req |
|---|---|---|
| V-a | `diagrams/v2/c2-container.mmd` meets every §2 rule, **plus** declares `localApi`, `localAutomation`, `cloudSync` and `localStore` inside a boundary for the hub (`System_Boundary(hub, "Smart Home Hub")` or `Container_Boundary`). It also has a relationship `mobile→localApi` whose technology mentions `LAN`. | AI-03 |
| V-b | `diagrams/v2/seq-switch-on-light.mmd` meets the §4 rules for the cloud path, **plus** an `alt` block whose text contains `cloud unreachable` (case-insensitive), containing `mobile→localApi` and a message to `light`. After that block, a `cloudSync→mqttBroker` message syncs state. | AI-03 |
| V-c | `diagrams/v2/deployment.mmd` meets every §5 rule, **plus** declares `localApi`, `localAutomation`, `cloudSync` and `localStore` inside `homeLan`. It also has an edge `mobile→localApi` labelled with `LAN`. | AI-03 |
| V-d | The v1 sources declare none of the §1.5 aliases (v1 untouched). | AI-03 |

## 7. Coverage: FC-01..FC-05 × view (TASK-06, `tests/test_coverage.py`)

The `assignment.md` §2.1 matrix, cell by cell, as the elements the coverage test asserts. Notation: a bare alias must be declared in the view (C4 element or boundary, sequence participant, or flowchart node); `a→b` must exist as drawn (C4 `directed_pairs`, a sequence message, or a flowchart edge); `a↔b` may run either way; `x in zone` means the zone's subgraph id is among `x`'s ancestors (nesting allowed). `—` means the matrix has no ✔ there. `(review)` is checked by the reviewer, not by the test.

| Capability | C1 Context | C2 Container | C3 Component | Sequence | Deployment |
|---|---|---|---|---|---|
| FC-01 Control devices | `owner`, `member`, `smartHome`, `hub`, `devices`; `owner↔smartHome`, `smartHome↔hub`, `hub↔devices` | `mobile`, `web`, `deviceControl`; `mobile→apiGateway`, `web→apiGateway`, `apiGateway→deviceControl`, `deviceControl→mqttBroker`, `mqttBroker↔hub` | `deviceControl` (boundary), `cmdApi`, `dispatcher`; `apiGateway→cmdApi`, `dispatcher→mqttBroker` | `owner`, `mobile`, `deviceControl`, `hub`, `light`; `owner→mobile`, `deviceControl→mqttBroker`, `hub→light` | `mobile`, `web` in `clientDevices`; `deviceControl` in `appSubnet`; `hub`, `devices` in `homeLan` |
| FC-02 Real-time status | `smartHome↔hub`; (review) its label carries state or status | `realtime`, `deviceState`, `eventBus`; `eventBus→realtime`, `realtime↔mobile`, `realtime↔web`, and `deviceControl→eventBus` or `deviceState→eventBus` | `eventPublisher`; `eventPublisher→eventBus` | `realtime`, `deviceState`, `eventBus`; `realtime→mobile` **and** `realtime→web` | `realtime`, `deviceState`, `eventBus` in `appSubnet` |
| FC-03 Schedules & rules | — | `automation`; `automation→deviceControl` | — | — | `automation` in `appSubnet` |
| FC-04 Remote control | `owner↔smartHome`; (review) the label or narrative says the users reach the system over the internet | `apiGateway`; `mobile→apiGateway`, `web→apiGateway` | — | `apiGateway`, `mqttBroker`; `mobile→apiGateway`, `mqttBroker→hub` | zones `homeLan` and `cloudEdge`, and an `internet` node or subgraph; `apiGateway`, `mqttBroker` in `cloudEdge`; `hub↔mqttBroker` |
| FC-05 Notifications | `push`; `smartHome↔push` | `notification`, `push`; `eventBus→notification`, `notification→push` | — | (review, COULD) the S-i `opt` notification; not asserted | `notification` in `appSubnet`; `push` in `externalServices` |

| Rule | Contract | Req |
|---|---|---|
| COV-a | For every cell that is not `—` and not `(review)`, each listed alias, relationship and placement holds in that view's source (`data-model.md` §2 gives the paths), read with `tests/helpers.py`. A failure names the capability, the view and the missing item. (check) | FC-01..FC-05 |
| COV-b | A view whose source does not exist is skipped, unless `VERIFY_COMPLETE=1` (set by `verify.py --complete`); then a missing view fails. (check) | FC-01..FC-05, DEL-01 |
| COV-c | Every asserted cell is already required by that view's own contract (§1–§5). A coverage failure therefore means a view lost something its contract requires: the coverage task stops with `blocker` and names the owning task, and does not change the view. | FC-01..FC-05 |
