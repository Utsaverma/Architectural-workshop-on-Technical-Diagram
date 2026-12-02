# AI & MCP notes

The record of the AI- and MCP-assisted work for the bonus (`assignment.md` §5.7, DEL-03). TASK-07 writes the sections "MCP setup/configuration", "Review findings" and "Limitations encountered". Later tasks add the other DEL-03 sections.

## MCP setup/configuration

| Item | Value |
|---|---|
| AI host and MCP client | Claude Code desktop app, Code tab (the MCP client is built into the host) |
| MCP server | `@peng-shawn/mermaid-mcp-server`, version **0.3.0** (MIT), a community Mermaid server. It reports itself as `mermaid-mcp-server` 0.3.0 when the host connects. |
| Chosen by | the human (log `20261202T051944Z-human-TASK-07-blocker-1`) |
| Transport | stdio: a local process started with `npx`, no hosted service and no account |
| Tool | `generate`: renders Mermaid code to SVG or PNG with the Mermaid library it bundles, in a headless Chrome driven by Puppeteer. Parameters: `code` (required), `outputFormat` (`png` or `svg`), `theme`, `backgroundColor`, `name`, `folder`. Its source (`dist/index.js`) returns a Mermaid parse or render failure as a tool error (`isError`) with the text "Mermaid syntax error: …". |
| Secrets | none: the server needs no token or API key, so `env` is empty. A secret, if one is ever needed, goes in as an environment-variable placeholder, never as a value. |
| Configured | 2026-12-02T05:20:06Z (UTC), commit `d9677ab`. First connection: 2026-12-02T05:26:25Z. |

**Why this server.** The human chose a local community Mermaid MCP server, run with `npx` at a pinned version so the diagram sources stay on this machine (`research.md` R-09), and then picked this one. It renders with Mermaid 12.x, the same major version as the project's renderer, and returns Mermaid parse errors, so it can both render and validate (AI-01). Its 0.3.0 release (2026-10-22) is the `latest` tag.

**Considered and not chosen.** The lane's first pick at T033 was `@rtuin/mcp-mermaid-validator` 0.7.0 (configured at 2026-12-02T05:11:35Z, replaced in commit `d9677ab`). It validates through Mermaid CLI `^11.4.2`, a major version behind the project's pinned CLI 12.2.0, and its last release is from 2025-08-26. Its registry metadata stays in the evidence file, labelled. `mcp-mermaid` (latest 0.4.1, renders through Playwright) was also looked at at T033, through registry metadata only.

**Configuration** (project scope, committed as [`.mcp.json`](../.mcp.json)):

```json
{
  "mcpServers": {
    "mermaid": {
      "type": "stdio",
      "command": "npx",
      "args": [
        "-y",
        "@peng-shawn/mermaid-mcp-server@0.3.0"
      ],
      "env": {}
    }
  }
}
```

**Setup steps actually used.**

1. T033: the lane read the registry metadata of `@rtuin/mcp-mermaid-validator@0.7.0` without installing it and configured it in `.mcp.json`. The run paused at plan step 1a, because no MCP tools were loaded in the session that drove the lane.
2. The human chose `@peng-shawn/mermaid-mcp-server@0.3.0` instead, and chose to run the tool-call step in a separate Claude Code session started in the lane's folder, so that the host loads that folder's `.mcp.json` (log `20261202T051944Z-human-TASK-07-blocker-1`). The driving session changed `.mcp.json` to the configuration above (commit `d9677ab`). The version is pinned in the `npx` argument; `-y` skips npx's install prompt.
3. A new Claude Code session started in the lane folder. The host started the project server `mermaid`: `npx` downloaded the package and its dependencies from the npm registry into the npx cache (network use under the human's go-ahead, log `20261202T045949Z-human-mcp-go-ahead`). The host's MCP log shows the stdio connection at 2026-12-02T05:26:25Z, after 11.9 s, with `"serverVersion":{"name":"mermaid-mcp-server","version":"0.3.0"}`.
4. Checked that the `generate` tool was loaded, then called it through MCP on the five core sources (T034, 2026-12-02T05:27:44Z to 05:29:20Z). All five calls returned an SVG, none returned `isError`. Times, hashes of the code passed, results and transcript excerpts: [`evidence/TASK-07-mcp-tool-calls.md`](evidence/TASK-07-mcp-tool-calls.md). One returned SVG is kept as evidence: [`evidence/TASK-07-mcp-generate-c1-context.svg`](evidence/TASK-07-mcp-generate-c1-context.svg). Nothing in `rendered/**` was replaced.
5. Read the registry metadata of the chosen version and the versions `npx` resolved (2026-12-02T05:30Z): [`evidence/TASK-07-mcp-server-registry.txt`](evidence/TASK-07-mcp-server-registry.txt). The tarball integrity `sha512-CcJV+IcW5YSUj55wfoKFGYtjazzKHJGgxbp4j84x53uzC25BBhYeRSkRbw7k6gcILE83bBz98pUUay6R+8jH6A==` in the npx lockfile equals the registry's.

Status: T033, T034 and T035 done. Next: the human's decision on each review finding (plan step 4), then T036 applies the accepted ones.

## Review findings

The AI reviewed the five core views for missing components, bottlenecks and single points of failure (AI-02, T035). The AI proposes, and the human decides every row: accepted, rejected or deferred, each with a reason (`data-model.md` §5, AI-05). Until then every Decision is `TODO: human`. T036 applies the accepted rows test-first and fills in "Resulting change"; a deferred row's resulting change is `none (deferred)`.

- **Reviewer**: AI, Claude Code (model `claude-opus-5-5`) as the implementer of pipeline step "TASK-07 #2 implement", 2026-12-02 (UTC). No human has reviewed these findings yet.
- **Prompt, method and input hashes**: [`evidence/TASK-07-ai-review.md`](evidence/TASK-07-ai-review.md). The prompt was plan step 3 and the pipeline step's T035 instruction, both quoted there.
- **Inputs**: the five core sources, byte-identical to the T034 MCP calls: `diagrams/c4/c1-context.mmd`, `diagrams/c4/c2-container.mmd`, `diagrams/c4/c3-component-device-control.mmd`, `diagrams/sequence/seq-switch-on-light.mmd`, `diagrams/deployment/deployment.mmd`; their preview pages; `docs/architecture.md`. Line numbers below refer to these versions.
- **Views**: C1 = System Context, C2 = Container, C3 = Component (Device Control Service), SEQ = sequence "switch ON a smart light", DEP = deployment.
- **Severity** (`data-model.md` §5): **High**: likely outage, data loss or security exposure, or a MUST requirement unmet. **Medium**: degrades reliability, scale or clarity of a key flow, or a SHOULD unmet. **Low**: minor, local or cosmetic.
- **Spec impact**: whether accepting the proposal needs a catalogue, contract or test change, which is a `SPEC:` commit on `main` before T036 (plan step 4). No proposal below needs one, with the caveats noted on AIR-04, AIR-05, AIR-12 and AIR-13.

| ID | Finding | Category | Severity | Views | Decision | Resulting change |
|---|---|---|---|---|---|---|
| AIR-01 | No local control path: every device action and every schedule needs the cloud and the home's internet link | SPOF | High | C1, C2, SEQ, DEP | TODO: human | pending the decision |
| AIR-02 | The WebSocket path bypasses the only JWT check, and no view says who may receive a home's live state | missing | High | C2, SEQ, DEP | TODO: human | pending the decision |
| AIR-03 | The broker's per-hub topic authorization is not shown: mTLS proves which hub connects, not which home's topics it may use | missing | High | C2, C3, DEP | TODO: human | pending the decision |
| AIR-04 | The apps have no drawn path to read current device state or history | missing | Medium | C2, SEQ | TODO: human | pending the decision |
| AIR-05 | A command can stay PENDING for ever if the Device Control Service stops between the 202 and the MQTT publish | missing | Medium | C3, SEQ | TODO: human | pending the decision |
| AIR-06 | Hub online/offline status is not tracked, so commands to an offline hub wait the full timeout and the apps show stale state | missing | Medium | C2, SEQ | TODO: human | pending the decision |
| AIR-07 | The Realtime Gateway's fan-out does not say how it works with more than one replica | bottleneck | Medium | C2, SEQ, DEP | TODO: human | pending the decision |
| AIR-08 | No redundancy shown for the API Gateway or the service replicas, the only hops on the command path not marked Multi-AZ | SPOF | Medium | C2, DEP | TODO: human | pending the decision |
| AIR-09 | The Identity Provider is on every API call unless the JWKS is cached, and no view says it is | SPOF | Medium | DEP | TODO: human | pending the decision |
| AIR-10 | Schedules fire in bursts into a synchronous command path, and the scheduler's redundancy is not shown | bottleneck | Medium | C2, SEQ | TODO: human | pending the decision |
| AIR-11 | One Core DB serves four services and takes three writes per command | bottleneck | Medium | C2, SEQ, DEP | TODO: human | pending the decision |
| AIR-12 | The Notification Service has no source for recipients, push tokens or notification preferences | missing | Medium | C2, SEQ | TODO: human | pending the decision |
| AIR-13 | Hub onboarding and the device-certificate lifecycle (issue, register, revoke) are not shown | missing | Medium | C2, DEP | TODO: human | pending the decision |
| AIR-14 | The sequence leaves out the client's idempotency key and the retry before TIMED_OUT, both shown in C3 | missing | Low | C3, SEQ | TODO: human | pending the decision |
| AIR-15 | Nothing shows hubs backing off when they reconnect, so a broker failover can become a reconnect storm | bottleneck | Low | DEP | TODO: human | pending the decision |

### AIR-01: no local control path

- **Category, severity**: SPOF, High.
- **Rationale**: the only command path is app → API Gateway → Device Control Service → IoT MQTT Broker → hub (C2 relationships; SEQ messages 2–12), and the hub reaches the broker only through the Home Router's NAT over the public Internet (DEP `deployment.mmd` lines 65–66). Schedules and rules run only in the cloud Automation & Scheduling Engine (DEP, private application subnet), and DEP shows one cloud region. So a home internet outage, a router failure or a region outage stops every switch, even for a user standing in the home, and every schedule. The SEQ failure branch shows the symptom: the command ends `TIMED_OUT`.
- **Proposed change**: none in the v1 views. This is the AI-03 offline local fallback (§9 D-05), planned as the v2 views of TASK-08 with the catalogue §1.5 elements (Local Control API, Local Automation Engine, Cloud Sync Agent, Local State Store). Contract V-d keeps those aliases out of the v1 sources. Optional: one sentence in the DEP preview naming the limit and pointing to the v2 views once they exist. A second region is not proposed: no requirement this review read asks for one, and DEP-07 (contract D-g) asks for Multi-AZ, which DEP shows.
- **Spec impact**: none. The elements and the v2 contracts exist; TASK-08 owns them.
- **AI recommendation**: defer to TASK-08, because the v1 views may not hold the §1.5 elements. Resulting change: `none (deferred)`.

### AIR-02: the WebSocket path skips the JWT check

- **Category, severity**: missing, High.
- **Rationale**: in DEP the Load Balancer sends `WSS /ws` straight to the Realtime Gateway (`deployment.mmd` line 73), while JWT validation is drawn only at the API Gateway (line 32 "JWT validation"; C2 description "JWT validation, routing, rate limiting"). C2 says the Realtime Gateway "Pushes live device state to every connected app", and the SEQ note says only that each app has a WSS connection open. No view shows the Realtime Gateway checking the token, or checking that the user belongs to the home, before it streams that home's device state. If it does not, any signed-in user, or a holder of a stolen or expired token, can watch another home's devices (security exposure). The DEP narrative says the API Gateway validates the JWTs of these connections, which the drawn path does not do.
- **Proposed change**: state the check where the connection ends. C2: Realtime Gateway description "Validates the JWT on connect; pushes a home's state only to that home's members". DEP: Load Balancer → Realtime Gateway label "WSS /ws (TLS), JWT checked on connect", and correct the DEP narrative sentence. Alternative: route the WebSocket upgrade through the API Gateway (two DEP edges and the C2 relationships change).
- **Spec impact**: none. Labels and descriptions only; contract D-e still holds (an edge involving `realtime` keeps `WSS`).
- **AI recommendation**: accept the label and description variant: the smallest change that makes the control visible, with no new arrow.

### AIR-03: no per-hub topic authorization at the broker

- **Category, severity**: missing, High.
- **Rationale**: C2 labels the hub link `MQTT/TLS 8883, mTLS (hub-initiated)` and DEP `mTLS with X.509 device certificate`: both say how the hub is authenticated. The topics carry the home (`homes/{homeId}/devices/{deviceId}/…`, `data-model.md` §5), but no view says the broker limits each hub certificate to its own `homeId`. Without that rule, one compromised or cloned hub could subscribe to other homes' commands or publish false state for them, which the Device State Service and the Device Control Service would take as real (security exposure across homes).
- **Proposed change**: IoT MQTT Broker description in C2, and in C3 which repeats it: add "each hub certificate may use only its own homes/{homeId}/… topics". DEP: add "topic ACL: own homeId only" to the hub-link label, or one sentence to the "Hub link" narrative bullet if the label gets too long to lay out.
- **Spec impact**: none. C2-g (`MQTT`, `TLS`) and D-d (`MQTT`, `TLS`, `8883`, `outbound`, `mTLS` or `X.509`) still hold.
- **AI recommendation**: accept.

### AIR-04: no read path to current device state

- **Category, severity**: missing, Medium.
- **Rationale**: the State Cache holds the "Current state of every device" and the Telemetry DB its history, both owned by the Device State Service (C2). The only relationship into the Device State Service comes from the IoT MQTT Broker; the API Gateway routes to the User & Home, Device Registry, Automation & Scheduling and Device Control services only (`c2-container.mmd` lines 51–54). Yet the SEQ preview says a client that was not connected "reads the current state when it reconnects", and an app that starts needs every device's state before the first WSS push. As drawn, that read has nowhere to go, so FC-02 (real-time status) covers only changes made while the app is connected.
- **Proposed change**: C2: `Rel(apiGateway, deviceState, "Routes state reads", "HTTPS (internal)")` with a label offset, and a phrase in the C2 FC-02 narrative bullet. DEP needs no change: its API Gateway → Kubernetes Cluster edge stands for every service.
- **Spec impact**: none from the catalogue or the contracts (both are C2 elements; C2-f allows more relationships than it lists). Caveat: `data-model.md` §3 (reference relationships) was not read; if it is meant as the complete list, the new relationship goes there first, in a `SPEC:` commit.
- **AI recommendation**: accept.

### AIR-05: a command can stay PENDING for ever

- **Category, severity**: missing, Medium.
- **Rationale**: SEQ stores the command as `PENDING`, answers `202`, and only then publishes it and stores `SENT` with "ack timer started"; C3 does the same in steps 3 to 5. The C3 Timeout & Retry Handler "Finds overdue SENT commands". If the service instance stops (a crash or a redeploy) after the `202` and before the publish, the command never becomes `SENT` and has no ack timer: nothing retries it, times it out or publishes `DeviceCommandFailed`. The app shows the light as pending with no end, and the user cannot tell whether to tap again.
- **Proposed change**: C3: Timeout & Retry Handler description "Finds overdue PENDING and SENT commands; re-dispatches with the same commandId, then times out", and a phrase in the C3 "Acknowledge" narrative bullet (and `docs/architecture.md` section 3 if its sentence becomes untrue). Re-dispatching reuses the drawn PENDING → SENT step through the Command Dispatcher.
- **Spec impact**: none with re-dispatch. If the human prefers to fail such commands directly (PENDING → TIMED_OUT), the command state model in `data-model.md` §4 decides whether that transition exists; §4 was not read in this lane.
- **AI recommendation**: accept, with re-dispatch.

### AIR-06: hub online/offline status is not tracked

- **Category, severity**: missing, Medium.
- **Rationale**: SEQ learns that the hub is offline only when the ack timer expires ("Ack timer expires, no state report for commandId"). C2 forwards only "state reports" from the broker to the Device State Service (`c2-container.mmd` line 60). No view shows the broker's connect and disconnect events or an MQTT Last Will reaching the platform, although the hub's long-lived MQTT session provides both. So while a hub is offline, the apps show its devices' last known state as current, and every command to it, from a user or a schedule, waits out the ack timeout before it fails.
- **Proposed change**: C2: label of IoT MQTT Broker → Device State Service "Forwards state reports and hub online/offline (Last Will)". SEQ: the failure branch's note adds that the Device State Service has marked the hub offline. One phrase in each narrative. Not proposed for v1: a fail-fast branch in which the Device Control Service refuses commands to a hub known to be offline (it would rewrite the S-g branch).
- **Spec impact**: none. Labels and a note only; S-d and S-g still hold.
- **AI recommendation**: accept the label and note variant.

### AIR-07: Realtime Gateway fan-out across replicas

- **Category, severity**: bottleneck, Medium.
- **Rationale**: each WebSocket stays on one Realtime Gateway replica (DEP: a Kubernetes Deployment behind the Load Balancer), and C2 draws one Event Bus → Realtime Gateway relationship. With an ordinary consumer group, each state event reaches one replica, which usually does not hold that home's connections, so most pushes would be lost. If every replica reads every event instead, each replica processes the whole platform's event stream, so its load grows with the number of homes, not with its own connections. With one replica, the gateway is a single point of failure for FC-02. The SEQ `par` "fan-out to every connected client of the home" depends on this choice, and no view or narrative makes it.
- **Proposed change**: name the design. C2: label of Event Bus → Realtime Gateway "State changes, read by every replica"; one sentence in the C2 and DEP narratives: every replica reads all state events in its own consumer group and pushes to its own connections, which fits a moderate number of homes; the scale path is routing by `homeId` (homeId-sticky connections or a per-home channel).
- **Spec impact**: none. A label and narrative sentences.
- **AI recommendation**: accept, with "every replica reads all events" stated and the scale path named.

### AIR-08: redundancy of the API Gateway and the services not shown

- **Category, severity**: SPOF, Medium.
- **Rationale**: DEP marks the Load Balancer, the IoT MQTT Broker, the Event Bus, the three data stores and the Kubernetes node groups as Multi-AZ, but not the API Gateway (`deployment.mmd` line 32, "Managed gateway, JWT validation"), which C2 makes the only entry for app HTTP calls, and not the seven Kubernetes Deployments. The Device Control Service is on every command, from users and from schedules, and the Realtime Gateway on every live update. A reader cannot tell whether one gateway instance or one pod can take the control path down.
- **Proposed change**: DEP labels: API Gateway "[Managed gateway, JWT validation, Multi-AZ]"; Kubernetes Cluster "[Managed Kubernetes, Multi-AZ node groups, 2+ replicas per service]". One phrase in the DEP narrative and in the "Resilience and observability" bullet of `docs/architecture.md`.
- **Spec impact**: none. Each node's first label line keeps its canonical name (G-4).
- **AI recommendation**: accept.

### AIR-09: the Identity Provider on the request path

- **Category, severity**: SPOF, Medium.
- **Rationale**: DEP draws API Gateway → Identity Provider "HTTPS 443 (JWKS for JWT validation)" (`deployment.mmd` line 76). If the gateway fetches the keys per call, an Identity Provider outage stops every API call, including commands from users who are already signed in. With a key cache, an outage stops only sign-in and token refresh. No view or narrative says which.
- **Proposed change**: DEP label "HTTPS 443 (JWKS for JWT validation, cached)", and one phrase in the DEP narrative: an Identity Provider outage then blocks new sign-ins and token refresh only.
- **Spec impact**: none.
- **AI recommendation**: accept.

### AIR-10: schedule bursts and scheduler redundancy

- **Category, severity**: bottleneck, Medium.
- **Rationale**: C2 draws Automation & Scheduling Engine → Device Control Service "Issues rule commands", `HTTPS (internal)` (`c2-container.mmd` line 55). Schedules cluster at the same moments across homes (on the hour, at sunset), and each command costs a synchronous call, three Core DB writes (SEQ: PENDING, SENT, ACKED) and an MQTT publish. Nothing shows jitter, a rate limit or a buffer, so a burst loads the Device Control Service and the shared Core DB at the same time (see AIR-11). Also, a single scheduler instance is a single point of failure for every home's schedules, and several uncoordinated replicas would fire each schedule more than once.
- **Proposed change**: C2 label "Issues rule commands (jittered, rate-limited)"; one sentence in the C2 FC-03 narrative bullet: schedules are spread with jitter, and the engine runs several replicas with each schedule owned by one of them (leader election or sharding by `homeId`). Not proposed: sending rule commands through the Event Bus, which would remove the `automation→deviceControl` relationship that C2-f and the FC-03 coverage cell require (a contract change).
- **Spec impact**: none for the proposed change.
- **AI recommendation**: accept.

### AIR-11: one Core DB for four services

- **Category, severity**: bottleneck, Medium.
- **Rationale**: in C2 the Core DB holds the schemas of the User & Home Service, the Device Registry Service, the Automation & Scheduling Engine and the Device Control Service (`c2-container.mmd` line 30). Multi-AZ (DEP) covers a node failure, but a failover window or an overload, for example the schedule burst of AIR-10, stops user, device, rule and command calls together. The command path writes the same command three times (SEQ: PENDING, SENT, ACKED), so command volume is the first load to outgrow the shared instance.
- **Proposed change**: keep the C2-05 decision (one PostgreSQL, a schema per owning service). Add one sentence to the "Key decisions" bullet of the C2 narrative naming the trade-off and the scale path: read replicas first, then a database of its own for the Device Control Service's commands, which its schema boundary already allows.
- **Spec impact**: none for the sentence. Splitting the store in the views would change the C2-05 decision and the catalogue (a `SPEC:` change), which is not proposed.
- **AI recommendation**: accept, narrative only.

### AIR-12: no source for notification recipients

- **Category, severity**: missing, Medium.
- **Rationale**: C2 gives the Notification Service two relationships only: Event Bus → Notification Service and Notification Service → Push Notification Services (`c2-container.mmd` lines 64 and 66). To send an APNs or FCM push it needs the home's users, each app installation's push token, and whether the owner "enabled notifications for this device" (the SEQ `opt` guard). The events drawn carry none of that (SEQ: `DeviceStateChanged {deviceId, state: ON}`), and the service has no store and no call to another service. As drawn, FC-05 cannot address a push.
- **Proposed change**: C2: `Rel(notification, userHome, "Reads recipients, push tokens, preferences", "HTTPS (internal)")`, and one phrase in the C2 FC-05 narrative bullet: the apps register their push tokens through the existing API Gateway → User & Home Service route ("Routes user calls").
- **Spec impact**: none from the catalogue or the contracts. Same `data-model.md` §3 caveat as AIR-04.
- **AI recommendation**: accept.

### AIR-13: hub onboarding and certificate lifecycle

- **Category, severity**: missing, Medium.
- **Rationale**: the hub authenticates with an X.509 device certificate (C2, DEP), and the Device Registry Service's technology says "inventory, provisioning, capabilities", but no relationship shows how a hub is claimed into a home, how its certificate is issued and registered with the broker, or how it is revoked when the hub is stolen, sold or replaced. Without revocation, a hub that leaves the home keeps its access to that home's topics.
- **Proposed change**: C2: `Rel(registry, mqttBroker, "Registers and revokes hub certificates and topic policy", "HTTPS (broker admin API)")`, or a narrative sentence only. A Certificate Authority element is not proposed: it is not in the catalogue, so adding it would be a `SPEC:` change.
- **Spec impact**: none for the relationship or the sentence. Same `data-model.md` §3 caveat as AIR-04.
- **AI recommendation**: defer. Onboarding is outside the five capabilities FC-01..FC-05 these views cover, the arrow adds to the densest view, and AIR-03's topic rule already closes the cross-home exposure. Resulting change: `none (deferred)`.

### AIR-14: the sequence leaves out two C3 reliability details

- **Category, severity**: missing, Low.
- **Rationale**: C3 gives the intake as "POST command with idempotency key + correlation ID" and the Timeout & Retry Handler as "No ack: retry, then TIMED_OUT". The SEQ request is "HTTPS POST command {deviceId, state: ON} with JWT bearer token", and its failure branch goes from "Ack timer expires" straight to `TIMED_OUT`. A mobile app that resends the POST after a lost response needs the key to avoid a second command, and a reader comparing the two views sees two different failure behaviours.
- **Proposed change**: SEQ: add "idempotency key" to the Mobile App → API Gateway message and "after retries" to the ack-timer message; one phrase in the SEQ narrative.
- **Spec impact**: none. The S-d order, the S-e words and S-g still hold.
- **AI recommendation**: accept.

### AIR-15: hub reconnect storm

- **Category, severity**: bottleneck, Low.
- **Rationale**: every hub holds one long-lived MQTT/TLS session with mTLS (DEP). After a broker failover or a regional network outage, all hubs reconnect at once, each with a full TLS handshake and a fresh subscription, which can keep the broker overloaded after the cause is gone. Low, because the managed Multi-AZ broker makes the trigger rare and the effect is limited to recovery time.
- **Proposed change**: one phrase in the "Hub link" bullet of the DEP narrative: hubs reconnect with exponential backoff and random jitter.
- **Spec impact**: none.
- **AI recommendation**: accept, narrative only.

### Considered and not raised

- **IoT MQTT Broker and Event Bus as single points of failure**: DEP draws both as managed and Multi-AZ (`Managed MQTT, 8883, Multi-AZ`; `Managed Kafka, 3 AZs`), the mitigation contract D-g (DEP-07) asks for.
- **One hub per home**: inherent to hub-based connectivity (§9 D-07, `docs/architecture.md`). Its cloud dependency is AIR-01 and its presence AIR-06.
- **Secrets Manager and Observability Stack**: managed services off the command path; the services need the Secrets Manager mainly when they start.
- **The optional Email/SMS Gateway, absent from C1 and C2**: a recorded choice in both narratives.
- **Firmware updates and energy analytics**: outside the capabilities FC-01..FC-05.
- **Layout of the renders** (overlaps, clipping): not part of AI-02. This review read the sources, not the renders.

## Limitations encountered

- **A different Mermaid from the project's.** The server's range `mermaid ^12.2.0` resolved to Mermaid **12.4.1**, while the project pins Mermaid CLI 12.2.0 with Mermaid **12.3.0** (`package.json`, `package-lock.json`). An MCP result is a second opinion. The project's own render (`scripts/render.py` with the pinned `mmdc`) and the gate's render check (contract G-8) stay authoritative, so the MCP SVGs are not committed as renders.
- **The pin covers the server only.** `npx` fixes `@peng-shawn/mermaid-mcp-server` at 0.3.0, but its dependencies are ranges (`mermaid ^12.2.0`, `puppeteer ^25.15.0`, `@modelcontextprotocol/sdk ^1.6.1`, `import-meta-resolve ^4.1.0`). On this start they resolved to 12.4.1, 25.19.0, 1.32.2 and 4.2.0 (237 packages). No lockfile fixes that tree, so it can change on a later fresh start.
- **Puppeteer may download its own Chrome.** The server renders in a headless Chrome driven by Puppeteer, which can download a Chrome build into `~/.cache/puppeteer`, outside the repository and with network use. That folder held Chrome builds 157.0.8103.50 (created 2026-12-01T10:02:28Z) and 158.0.8127.88 (created 2026-12-02T05:01:47Z), both before this session's `npx` install (2026-12-02T05:26:16Z), so no new build folder appeared during T034. This lane did not trace which install fetched which build.
- **The host caps tool output in the conversation.** Four of the five SVGs (67,643 to 96,208 characters) were over Claude Code's limit. For those, the host showed "Error: result … exceeds maximum allowed tokens" and saved the full response to a file. That is the host's message, not a tool error (the host's MCP log reports success), but a reader of a transcript can mistake it for a failed call.
- **The exact argument is not echoed.** The tool result does not repeat the code it received. The evidence gives each source file's sha256, with and without its final newline, because whether the host kept that newline cannot be seen from the result.
- **Checked by structure, not by eye.** The returned SVGs were checked for a well-formed start and end, the diagram type, the title text and the absence of an error marker. Nobody compared them visually with the committed renders.
- **Supply chain checked lightly.** It is a community package with one listed maintainer. This task read its registry metadata and the request handler in its installed `dist/index.js`, not its README or its dependencies.
- **The review (T035) read text and made no MCP call.** The AI read the five Mermaid sources, their preview narratives and the overview. It did not look at the renders, and it called no MCP tool: none were loaded in the session that ran T035, and that step's instruction was to make no further MCP calls. So the MCP part of AI-01 rests on the T034 render calls only.
- **The review saw only the plan's context.** `data-model.md` §3 (reference relationships) and §4 (command state model) and the requirement sections of `assignment.md` other than §5.7 were outside it. The severities therefore follow the outage, security and reliability wording of `data-model.md` §5 and never claim that a MUST or SHOULD is unmet. Where a proposal adds a relationship (AIR-04, AIR-12, AIR-13) or touches a command state (AIR-05), the finding names the section that may turn it into a `SPEC:` change.
- **One AI proposed the findings and would apply them.** The same AI wrote the findings and, in T036, would make the accepted changes. Its severities and recommendations are proposals; only the human's decision on each row (AI-05) lets T036 change a view.
