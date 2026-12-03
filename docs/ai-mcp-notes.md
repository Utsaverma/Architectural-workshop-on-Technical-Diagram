# AI & MCP notes

The record of the AI- and MCP-assisted work for the bonus (`assignment.md` §5.7, DEL-03). TASK-07 writes the sections "MCP setup/configuration", "Review findings" and "Limitations encountered". Later tasks add the other DEL-03 sections.

## MCP setup/configuration

| Item | Value |
|---|---|
| AI host and MCP client | Claude Code desktop app, Code tab (the MCP client is built into the host) |
| MCP server | `@peng-shawn/mermaid-mcp-server`, version **0.3.0** (MIT), a community Mermaid server. It reports itself as `mermaid-mcp-server` 0.3.0 when the host connects. |
| Chosen by | the human (log `20261202T051944Z-human-TASK-07-blocker-1`) |
| Transport | stdio: a local process started with `npx`, no hosted service and no account |
| Tool | `generate`: renders Mermaid code to SVG or PNG with the Mermaid library it bundles, in a headless Chrome driven by Puppeteer. Parameters: `code` (required), `outputFormat` (`png` or `svg`), `theme`, `backgroundColor`, `name`, `folder`. Its source (`dist/index.js`) returns a Mermaid parse or render failure as a tool error (`isError`) with the text "Mermaid syntax error: …". With `name` and `folder`, it also writes the SVG it returns to `<folder>/<name>.svg` on this machine, in any folder the user can write to, the repository included (T034 saw the file appear, see the evidence). Calls should leave out `folder` and `name`, or point `folder` at a scratch folder outside the repository, as T034 did. |
| Secrets | none: the server needs no token or API key, so `env` is empty. A secret, if one is ever needed, goes in as an environment-variable placeholder, never as a value. |
| Configured | 2026-12-02T05:20:06Z (UTC), commit `541a1e7`. First connection: 2026-12-02T05:26:25Z. |

**Why this server.** The human chose a local community Mermaid MCP server, run with `npx` at a pinned version so the diagram sources stay on this machine (`research.md` R-09), and then picked this one. It renders with Mermaid 12.x, the same major version as the project's renderer, and returns Mermaid parse errors, so it can both render and validate (AI-01). Its 0.3.0 release (2026-10-22) is the `latest` tag.

**Considered and not chosen.** The lane's first pick at T033 was `@rtuin/mcp-mermaid-validator` 0.7.0 (configured at 2026-12-02T05:11:35Z, replaced in commit `541a1e7`). It validates through Mermaid CLI `^11.4.2`, a major version behind the project's pinned CLI 12.2.0, and its last release is from 2025-08-26. Its registry metadata stays in the evidence file, labelled. `mcp-mermaid` (latest 0.4.1, renders through Playwright) was also looked at at T033, through registry metadata only.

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

**Scope and approval.** The server is project-scoped: `.mcp.json` sits at the repository root, so Claude Code offers the `mermaid` server in every session opened in this repository, including the `main` checkout and later lanes once TASK-07 merges. The host asks each user to approve it before it starts; the repository tracks no setting that approves it. Starting it runs `npx`, which downloads the package and its dependencies over the network. The network go-ahead for it (log `20261202T045949Z-human-mcp-go-ahead`) covered TASK-07 only, so a later start of the server, in another lane or on `main`, needs its own go-ahead (constitution, network access (b)). At triage 3 the human chose to keep `.mcp.json` on these terms (log `20261202T090310Z-human-TASK-07-triage-3`).

**Setup steps actually used.**

1. T033: the lane read the registry metadata of `@rtuin/mcp-mermaid-validator@0.7.0` without installing it and configured it in `.mcp.json`. The run paused at plan step 1a, because no MCP tools were loaded in the session that drove the lane.
2. The human chose `@peng-shawn/mermaid-mcp-server@0.3.0` instead, and chose to run the tool-call step in a separate Claude Code session started in the lane's folder, so that the host loads that folder's `.mcp.json` (log `20261202T051944Z-human-TASK-07-blocker-1`). The driving session changed `.mcp.json` to the configuration above (commit `541a1e7`). The version is pinned in the `npx` argument; `-y` skips npx's install prompt.
3. A new Claude Code session started in the lane folder. The host started the project server `mermaid`: `npx` downloaded the package and its dependencies from the npm registry into the npx cache (network use under the human's go-ahead, log `20261202T045949Z-human-mcp-go-ahead`). The host's MCP log shows the stdio connection at 2026-12-02T05:26:25Z, after 11.9 s, with `"serverVersion":{"name":"mermaid-mcp-server","version":"0.3.0"}`.
4. Checked that the `generate` tool was loaded, then called it through MCP on the five core sources (T034, 2026-12-02T05:27:44Z to 05:29:20Z). All five calls returned an SVG, none returned `isError`. Times, hashes of the code passed, results and transcript excerpts: [`evidence/TASK-07-mcp-tool-calls.md`](evidence/TASK-07-mcp-tool-calls.md). One returned SVG is kept as evidence: [`evidence/TASK-07-mcp-generate-c1-context.svg`](evidence/TASK-07-mcp-generate-c1-context.svg). Nothing in `rendered/**` was replaced.
5. Read the registry metadata of the chosen version and the versions `npx` resolved (2026-12-02T05:30Z): [`evidence/TASK-07-mcp-server-registry.txt`](evidence/TASK-07-mcp-server-registry.txt). The tarball integrity `sha512-CcJV+IcW5YSUj55wfoKFGYtjazzKHJGgxbp4j84x53uzC25BBhYeRSkRbw7k6gcILE83bBz98pUUay6R+8jH6A==` in the npx lockfile equals the registry's.

Status: T033, T034, T035 and T036 done. The human decided every review finding (13 accepted, 2 deferred), and T036 applied the accepted ones; see "Review findings". The review of T036 was triaged by the human at triage 3 (log `20261202T090310Z-human-TASK-07-triage-3`), and its fixes are applied. At the sign-off the human asked for a rework (log `20261203T073356Z-human-TASK-07-signoff-10`, recorded 2026-12-03T07:33:56Z): the optional FND-07-06 label on the C3 Timeout & Retry Handler → Command Tracker arrow (see AIR-05) and current commit ids; both are applied. Commit ids in these notes and in `evidence/` are the ids on the branch after the lane's last rebase onto `main`; the work they name was done on earlier copies of the same patches (`git patch-id --stable`), which the plan's Evidence maps.

## Review findings

The AI reviewed the five core views for missing components, bottlenecks and single points of failure (AI-02, T035). The AI proposed, and the human decided every row: accepted, rejected or deferred, each with a reason (`data-model.md` §5, AI-05). T036 applied the accepted rows check-first and filled in "Resulting change"; a deferred row's resulting change is `none (deferred)`.

- **Reviewer**: AI, Claude Code (model `claude-opus-5-5`) as the implementer of pipeline step "TASK-07 #2 implement", 2026-12-02 (UTC).
- **Decisions**: the human, in chat (AskUserQuestion), log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z (UTC); the answer came before that time. The logged answer is the option 'AI's recommendation (Recommended)', and the line also lists the decision per finding: AIR-01 deferred to TASK-08, AIR-13 deferred, the other 13 accepted. So none is rejected; each row's reason below is the reason these notes give for it (rationale and AI recommendation), which the human adopted with that option. Where a finding offered variants, the row names the variant the AI recommended.
- **Applied**: T036, pipeline step "TASK-07 #3 implement", check-first; the checks, their red and green runs and the render checks are in [`evidence/TASK-07-t036-fixes.md`](evidence/TASK-07-t036-fixes.md). Since triage 3 the checks are in [`tests/test_ai_review_fixes.py`](../tests/test_ai_review_fixes.py), which the gate runs, and the review fixes of triage 3 have changed some of the resulting changes below (each says so).
- **Prompt, method and input hashes**: [`evidence/TASK-07-ai-review.md`](evidence/TASK-07-ai-review.md). The prompt was plan step 3 and the pipeline step's T035 instruction, both quoted there.
- **Inputs**: the five core sources, byte-identical to the T034 MCP calls: `diagrams/c4/c1-context.mmd`, `diagrams/c4/c2-container.mmd`, `diagrams/c4/c3-component-device-control.mmd`, `diagrams/sequence/seq-switch-on-light.mmd`, `diagrams/deployment/deployment.mmd`; their preview pages; `docs/architecture.md`. Line numbers below refer to these T035 versions (hashes in the evidence file); T036 has since changed the C2, C3, sequence and deployment sources.
- **Views**: C1 = System Context, C2 = Container, C3 = Component (Device Control Service), SEQ = sequence "switch ON a smart light", DEP = deployment.
- **Severity** (`data-model.md` §5): **High**: likely outage, data loss or security exposure, or a MUST requirement unmet. **Medium**: degrades reliability, scale or clarity of a key flow, or a SHOULD unmet. **Low**: minor, local or cosmetic.
- **Spec impact**: whether accepting the proposal needs a catalogue, contract or test change, which is a `SPEC:` commit on `main` before T036 (plan step 4). No proposal below needs one. The caveats noted on AIR-04, AIR-05, AIR-12 and AIR-13 were settled before T036: the driving session checked that `data-model.md` §3 lists the minimum C2 relationships and that no test pins the relationship count, so the two new C2 relationships need no `SPEC:` change (log `20261202T060256Z-human-TASK-07-blocker-2`), and AIR-05 was accepted with re-dispatch, which adds no state transition.

| ID | Finding | Category | Severity | Views | Decision | Resulting change |
|---|---|---|---|---|---|---|
| AIR-01 | No local control path: every device action and every schedule needs the cloud and the home's internet link | SPOF | High | C1, C2, SEQ, DEP | **deferred** to TASK-08: the v1 views may not hold the offline-fallback elements (catalogue §1.5, contract V-d); the v2 offline-fallback views cover this | none (deferred) |
| AIR-02 | The WebSocket path bypasses the only JWT check, and no view says who may receive a home's live state | missing | High | C2, SEQ, DEP | **accepted**, label and description variant: no view showed a token or membership check on the WebSocket path (security exposure); the smallest change that makes the control visible, with no new arrow | C2 Realtime Gateway: validates the JWT on connect, pushes a home's state only to its members. DEP: `WSS /ws (TLS), JWT checked on connect`; client bullet corrected |
| AIR-03 | The broker's per-hub topic authorization is not shown: mTLS proves which hub connects, not which home's topics it may use | missing | High | C2, C3, DEP | **accepted**: mTLS proves which hub connects, not which home's topics it may use, so one hub could read or forge another home's messages | C2 and C3 IoT MQTT Broker: each hub certificate only its own `homes/{homeId}/` topics. DEP hub-link label `topic ACL: its own homeId topics only`; Hub link bullet |
| AIR-04 | The apps have no drawn path to read current device state or history | missing | Medium | C2, SEQ | **accepted**: an app needs the current state when it starts or reconnects, and no drawn path reached the Device State Service | C2 `Rel(apiGateway, deviceState, "Routes state reads", "HTTPS (internal)")`; FC-02 bullet; C2 re-laid out (4 per row) to keep it clear |
| AIR-05 | A command can stay PENDING for ever if the Device Control Service stops between the 202 and the MQTT publish | missing | Medium | C3, SEQ | **accepted**, re-dispatch variant: a command could stay PENDING with no end after a stop between the 202 and the publish; re-dispatch reuses the drawn PENDING → SENT step | C3 Timeout & Retry Handler: re-dispatches PENDING commands past their dispatch deadline and SENT ones past their ack deadline (same commandId), then times them out; Core DB and Command Repository hold both deadlines; Record and Acknowledge bullets; its arrow to the Command Tracker: `Unsent: re-send; no ack: retry, then TIMED_OUT` |
| AIR-06 | Hub online/offline status is not tracked, so commands to an offline hub wait the full timeout and the apps show stale state | missing | Medium | C2, SEQ | **accepted**, label and note variant: commands to an offline hub waited out the timeout and the apps showed stale state, though the hub's MQTT session reports its presence | C2 broker → Device State Service `Forwards state reports and hub online/offline (birth message / Last Will)`; SEQ failure note: the hub is marked offline; C2 FC-02 and SEQ failure bullets |
| AIR-07 | The Realtime Gateway's fan-out does not say how it works with more than one replica | bottleneck | Medium | C2, SEQ, DEP | **accepted**: the fan-out across Realtime Gateway replicas was undefined, and with an ordinary consumer group most pushes would be lost | C2 Event Bus → Realtime Gateway `State changes, read by every replica`; C2 FC-02 and DEP client bullets: every replica reads all state events; routing by `homeId` is the scale path |
| AIR-08 | No redundancy shown for the API Gateway or the service replicas, the only hops on the command path not marked Multi-AZ | SPOF | Medium | C2, DEP | **accepted**: the API Gateway and the service pods were the only hops on the command path not marked redundant | DEP API Gateway `[..., Multi-AZ]`, Kubernetes Cluster `[..., 2+ replicas per service]`; DEP Placement and Notation bullets; overview Resilience bullet |
| AIR-09 | The Identity Provider is on every API call unless the JWKS is cached, and no view says it is | SPOF | Medium | DEP | **accepted**: an uncached key fetch puts the Identity Provider on every API call; a cache limits its outage to sign-in and token refresh | DEP `HTTPS 443 (JWKS for JWT validation, cached)`; DEP client bullet: an Identity Provider outage blocks only new sign-ins and token refresh |
| AIR-10 | Schedules fire in bursts into a synchronous command path, and the scheduler's redundancy is not shown | bottleneck | Medium | C2, SEQ | **accepted**: schedules fire in bursts into a synchronous path, and one scheduler instance is a single point of failure for every schedule | C2 `Issues rule commands (jittered, rate-limited)`; FC-03 bullet: several replicas, each schedule owned by one (leader election or sharding by `homeId`) |
| AIR-11 | One Core DB serves four services and takes three writes per command | bottleneck | Medium | C2, SEQ, DEP | **accepted**, narrative only: keeps the C2-05 decision and names its trade-off and scale path | C2 Key decisions bullet: one Core DB's trade-off; read replicas first, then a database of its own for the Device Control Service's commands |
| AIR-12 | The Notification Service has no source for recipients, push tokens or notification preferences | missing | Medium | C2, SEQ | **accepted**: the Notification Service had no source for recipients, push tokens or preferences, so FC-05 could not address a push | C2 Notification Service → User & Home Service `Reads recipients, push tokens, preferences` `[HTTPS (internal)]`; FC-05 bullet: the apps register push tokens through the API Gateway → User & Home Service route |
| AIR-13 | Hub onboarding and the device-certificate lifecycle (issue, register, revoke) are not shown | missing | Medium | C2, DEP | **deferred**: onboarding and the certificate lifecycle are outside FC-01..FC-05, the arrow would add to the densest view, and AIR-03's topic rule closes the cross-home exposure | none (deferred) |
| AIR-14 | The sequence leaves out the client's idempotency key and the retry before TIMED_OUT, both shown in C3 | missing | Low | C3, SEQ | **accepted**: a resent POST needs the idempotency key, and the sequence and C3 showed two different failure behaviours | SEQ steps 2 and 4 carry the idempotency key; the failure branch draws a retry publish (step 26) and the timer expires after retries (step 27); Acceptance and Failure bullets |
| AIR-15 | Nothing shows hubs backing off when they reconnect, so a broker failover can become a reconnect storm | bottleneck | Low | DEP | **accepted**, narrative only: after a broker failover all hubs reconnect at once and can keep the broker overloaded | DEP Hub link bullet: hubs reconnect with exponential backoff and random jitter |

### AIR-01: no local control path

- **Category, severity**: SPOF, High.
- **Rationale**: the only command path is app → API Gateway → Device Control Service → IoT MQTT Broker → hub (C2 relationships; SEQ messages 2–12), and the hub reaches the broker only through the Home Router's NAT over the public Internet (DEP `deployment.mmd` lines 65–66). Schedules and rules run only in the cloud Automation & Scheduling Engine (DEP, private application subnet), and DEP shows one cloud region. So a home internet outage, a router failure or a region outage stops every switch, even for a user standing in the home, and every schedule. The SEQ failure branch shows the symptom: the command ends `TIMED_OUT`.
- **Proposed change**: none in the v1 views. This is the AI-03 offline local fallback (§9 D-05), planned as the v2 views of TASK-08 with the catalogue §1.5 elements (Local Control API, Local Automation Engine, Cloud Sync Agent, Local State Store). Contract V-d keeps those aliases out of the v1 sources. Optional: one sentence in the DEP preview naming the limit and pointing to the v2 views once they exist. A second region is not proposed: no requirement this review read asks for one, and DEP-07 (contract D-g) asks for Multi-AZ, which DEP shows.
- **Spec impact**: none. The elements and the v2 contracts exist; TASK-08 owns them.
- **AI recommendation**: defer to TASK-08, because the v1 views may not hold the §1.5 elements. Resulting change: `none (deferred)`.
- **Human decision**: deferred to TASK-08, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: none (deferred). TASK-08's v2 offline-fallback views are where the local control path is drawn.

### AIR-02: the WebSocket path skips the JWT check

- **Category, severity**: missing, High.
- **Rationale**: in DEP the Load Balancer sends `WSS /ws` straight to the Realtime Gateway (`deployment.mmd` line 73), while JWT validation is drawn only at the API Gateway (line 32 "JWT validation"; C2 description "JWT validation, routing, rate limiting"). C2 says the Realtime Gateway "Pushes live device state to every connected app", and the SEQ note says only that each app has a WSS connection open. No view shows the Realtime Gateway checking the token, or checking that the user belongs to the home, before it streams that home's device state. If it does not, any signed-in user, or a holder of a stolen or expired token, can watch another home's devices (security exposure). The DEP narrative says the API Gateway validates the JWTs of these connections, which the drawn path does not do.
- **Proposed change**: state the check where the connection ends. C2: Realtime Gateway description "Validates the JWT on connect; pushes a home's state only to that home's members". DEP: Load Balancer → Realtime Gateway label "WSS /ws (TLS), JWT checked on connect", and correct the DEP narrative sentence. Alternative: route the WebSocket upgrade through the API Gateway (two DEP edges and the C2 relationships change).
- **Spec impact**: none. Labels and descriptions only; contract D-e still holds (an edge involving `realtime` keeps `WSS`).
- **AI recommendation**: accept the label and description variant: the smallest change that makes the control visible, with no new arrow.
- **Human decision**: accepted, label and description variant, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: C2: Realtime Gateway description "Validates the JWT on connect; pushes a home's live device state only to that home's members." DEP: Load Balancer → Realtime Gateway `WSS /ws (TLS),<br/>JWT checked on connect`, and the "Clients and internal traffic" bullet rewritten: the API Gateway validates each API call's JWT, the Realtime Gateway checks the JWT when a WebSocket connects and pushes a home's state only to its members. No arrow added, as in the variant; where the Realtime Gateway gets the Identity Provider's keys is not drawn (see "Limitations encountered").

### AIR-03: no per-hub topic authorization at the broker

- **Category, severity**: missing, High.
- **Rationale**: C2 labels the hub link `MQTT/TLS 8883, mTLS (hub-initiated)` and DEP `mTLS with X.509 device certificate`: both say how the hub is authenticated. The topics carry the home (`homes/{homeId}/devices/{deviceId}/…`, `data-model.md` §5), but no view says the broker limits each hub certificate to its own `homeId`. Without that rule, one compromised or cloned hub could subscribe to other homes' commands or publish false state for them, which the Device State Service and the Device Control Service would take as real (security exposure across homes).
- **Proposed change**: IoT MQTT Broker description in C2, and in C3 which repeats it: add "each hub certificate may use only its own homes/{homeId}/… topics". DEP: add "topic ACL: own homeId only" to the hub-link label, or one sentence to the "Hub link" narrative bullet if the label gets too long to lay out.
- **Spec impact**: none. C2-g (`MQTT`, `TLS`) and D-d (`MQTT`, `TLS`, `8883`, `outbound`, `mTLS` or `X.509`) still hold.
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: C2 and C3: IoT MQTT Broker description "...; each hub certificate may use only its own homes/{homeId}/ topics." DEP: the hub-link label gets a fourth line `topic ACL: its own homeId topics only`, and the "Hub link" bullet a sentence on the topic ACL.

### AIR-04: no read path to current device state

- **Category, severity**: missing, Medium.
- **Rationale**: the State Cache holds the "Current state of every device" and the Telemetry DB its history, both owned by the Device State Service (C2). The only relationship into the Device State Service comes from the IoT MQTT Broker; the API Gateway routes to the User & Home, Device Registry, Automation & Scheduling and Device Control services only (`c2-container.mmd` lines 51–54). Yet the SEQ preview says a client that was not connected "reads the current state when it reconnects", and an app that starts needs every device's state before the first WSS push. As drawn, that read has nowhere to go, so FC-02 (real-time status) covers only changes made while the app is connected.
- **Proposed change**: C2: `Rel(apiGateway, deviceState, "Routes state reads", "HTTPS (internal)")` with a label offset, and a phrase in the C2 FC-02 narrative bullet. DEP needs no change: its API Gateway → Kubernetes Cluster edge stands for every service.
- **Spec impact**: none from the catalogue or the contracts (both are C2 elements; C2-f allows more relationships than it lists). Caveat: `data-model.md` §3 (reference relationships) was not read; if it is meant as the complete list, the new relationship goes there first, in a `SPEC:` commit.
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z). At triage 3 the human also accepted the C2 re-layout that T036 made for this arrow, which goes beyond the proposed label offset (log `20261202T090310Z-human-TASK-07-triage-3`).
- **Resulting change**: C2: `Rel(apiGateway, deviceState, "Routes state reads", "HTTPS (internal)")`, and the FC-02 bullet: on start or reconnect, the API Gateway routes state reads to the Device State Service. Layout: with the current element order this arrow ran through other boxes, so the C2 elements are now declared four per row in a new order (`$c4ShapeInRow` 4, `c4ShapeMargin` 85), every label offset was re-tuned, and a few labels are wrapped onto more lines with the same words; no element, name or relationship meaning changed.

### AIR-05: a command can stay PENDING for ever

- **Category, severity**: missing, Medium.
- **Rationale**: SEQ stores the command as `PENDING`, answers `202`, and only then publishes it and stores `SENT` with "ack timer started"; C3 does the same in steps 3 to 5. The C3 Timeout & Retry Handler "Finds overdue SENT commands". If the service instance stops (a crash or a redeploy) after the `202` and before the publish, the command never becomes `SENT` and has no ack timer: nothing retries it, times it out or publishes `DeviceCommandFailed`. The app shows the light as pending with no end, and the user cannot tell whether to tap again.
- **Proposed change**: C3: Timeout & Retry Handler description "Finds overdue PENDING and SENT commands; re-dispatches with the same commandId, then times out", and a phrase in the C3 "Acknowledge" narrative bullet (and `docs/architecture.md` section 3 if its sentence becomes untrue). Re-dispatching reuses the drawn PENDING → SENT step through the Command Dispatcher.
- **Spec impact**: none with re-dispatch. If the human prefers to fail such commands directly (PENDING → TIMED_OUT), the command state model in `data-model.md` §4 decides whether that transition exists; §4 was not read in this lane.
- **AI recommendation**: accept, with re-dispatch.
- **Human decision**: accepted, re-dispatch variant, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: C3: Timeout & Retry Handler description "Re-dispatches PENDING commands past their dispatch deadline and SENT ones past their ack deadline (same commandId), then times them out.", and a sentence in the "Acknowledge" bullet (re-dispatch through the Command Dispatcher, PENDING → SENT). T036 wrote "Finds overdue PENDING and SENT commands", but only SENT commands had a deadline; triage 3 (FND-07-06) added a dispatch deadline, stored at PENDING: the Core DB and Command Repository descriptions name "dispatch and ack deadlines", the "Record and dispatch" bullet saves it, and the "Acknowledge" bullet adds that the hub ignores a commandId it has already applied, as QoS 1 can deliver duplicates anyway. The overview's section 3 sentence stays true, so it is unchanged. At the sign-off rework (log `20261203T073356Z-human-TASK-07-signoff-10`) the optional FND-07-06 label change was made: the Timeout & Retry Handler → Command Tracker label `No ack: retry,<br/>then TIMED_OUT<br/>` became `Unsent: re-send;<br/>no ack: retry,<br/>then TIMED_OUT<br/><br/>`, so it names both cases. The driving session's example wording, 'Stuck PENDING: re-dispatch; no ack: retry, then TIMED_OUT', was not used as written: `tests/test_c3_component.py` (on `main`) reads `PENDING` and `dispatch` in any label as command-path stages, whose arrows must start at an element reached from the API Gateway, and nothing calls the Timeout & Retry Handler. "Unsent" is the same case: a command becomes SENT only once it is published.

### AIR-06: hub online/offline status is not tracked

- **Category, severity**: missing, Medium.
- **Rationale**: SEQ learns that the hub is offline only when the ack timer expires ("Ack timer expires, no state report for commandId"). C2 forwards only "state reports" from the broker to the Device State Service (`c2-container.mmd` line 60). No view shows the broker's connect and disconnect events or an MQTT Last Will reaching the platform, although the hub's long-lived MQTT session provides both. So while a hub is offline, the apps show its devices' last known state as current, and every command to it, from a user or a schedule, waits out the ack timeout before it fails.
- **Proposed change**: C2: label of IoT MQTT Broker → Device State Service "Forwards state reports and hub online/offline (Last Will)". SEQ: the failure branch's note adds that the Device State Service has marked the hub offline. One phrase in each narrative. Not proposed for v1: a fail-fast branch in which the Device Control Service refuses commands to a hub known to be offline (it would rewrite the S-g branch).
- **Spec impact**: none. Labels and a note only; S-d and S-g still hold.
- **AI recommendation**: accept the label and note variant.
- **Human decision**: accepted, label and note variant, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: C2: IoT MQTT Broker → Device State Service `Forwards state reports and<br/>hub online/offline<br/>(birth message / Last Will)<br/><br/>`. T036 wrote `hub online/offline (Last Will)`, but the broker publishes a Last Will only when a hub drops off without a clean disconnect, so it reports offline only; triage 3 (FND-07-07) names the hub's birth message for the online side, in the label and in the C2 FC-02 bullet. SEQ: the failure-branch note starts "Hub offline: the Device State Service has marked it offline (MQTT Last Will)." One phrase each in the C2 FC-02 and the SEQ failure bullets. No fail-fast branch, as proposed.

### AIR-07: Realtime Gateway fan-out across replicas

- **Category, severity**: bottleneck, Medium.
- **Rationale**: each WebSocket stays on one Realtime Gateway replica (DEP: a Kubernetes Deployment behind the Load Balancer), and C2 draws one Event Bus → Realtime Gateway relationship. With an ordinary consumer group, each state event reaches one replica, which usually does not hold that home's connections, so most pushes would be lost. If every replica reads every event instead, each replica processes the whole platform's event stream, so its load grows with the number of homes, not with its own connections. With one replica, the gateway is a single point of failure for FC-02. The SEQ `par` "fan-out to every connected client of the home" depends on this choice, and no view or narrative makes it.
- **Proposed change**: name the design. C2: label of Event Bus → Realtime Gateway "State changes, read by every replica"; one sentence in the C2 and DEP narratives: every replica reads all state events in its own consumer group and pushes to its own connections, which fits a moderate number of homes; the scale path is routing by `homeId` (homeId-sticky connections or a per-home channel).
- **Spec impact**: none. A label and narrative sentences.
- **AI recommendation**: accept, with "every replica reads all events" stated and the scale path named.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: C2: Event Bus → Realtime Gateway `State changes, read<br/>by every replica<br/>`. DEP "Clients and internal traffic" bullet: every replica reads all state events and pushes to its own connections, which fits a moderate number of homes; routing by `homeId` (homeId-sticky connections or a per-home channel) is the scale path. The C2 FC-02 bullet keeps one clause of it, "every replica reads all state events (scale path: routing by homeId)"; triage 3 (FND-07-10) moved the rest here to keep the C2 narrative short.

### AIR-08: redundancy of the API Gateway and the services not shown

- **Category, severity**: SPOF, Medium.
- **Rationale**: DEP marks the Load Balancer, the IoT MQTT Broker, the Event Bus, the three data stores and the Kubernetes node groups as Multi-AZ, but not the API Gateway (`deployment.mmd` line 32, "Managed gateway, JWT validation"), which C2 makes the only entry for app HTTP calls, and not the seven Kubernetes Deployments. The Device Control Service is on every command, from users and from schedules, and the Realtime Gateway on every live update. A reader cannot tell whether one gateway instance or one pod can take the control path down.
- **Proposed change**: DEP labels: API Gateway "[Managed gateway, JWT validation, Multi-AZ]"; Kubernetes Cluster "[Managed Kubernetes, Multi-AZ node groups, 2+ replicas per service]". One phrase in the DEP narrative and in the "Resilience and observability" bullet of `docs/architecture.md`.
- **Spec impact**: none. Each node's first label line keeps its canonical name (G-4).
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: DEP: API Gateway `[Managed gateway, JWT validation, Multi-AZ]`; Kubernetes Cluster `[Managed Kubernetes, Multi-AZ node groups, 2+ replicas per service]`. DEP Placement bullet ("with at least two replicas each") and Notation bullet (Multi-AZ marks the API Gateway too); overview section 5 "Resilience and observability" bullet.

### AIR-09: the Identity Provider on the request path

- **Category, severity**: SPOF, Medium.
- **Rationale**: DEP draws API Gateway → Identity Provider "HTTPS 443 (JWKS for JWT validation)" (`deployment.mmd` line 76). If the gateway fetches the keys per call, an Identity Provider outage stops every API call, including commands from users who are already signed in. With a key cache, an outage stops only sign-in and token refresh. No view or narrative says which.
- **Proposed change**: DEP label "HTTPS 443 (JWKS for JWT validation, cached)", and one phrase in the DEP narrative: an Identity Provider outage then blocks new sign-ins and token refresh only.
- **Spec impact**: none.
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: DEP: API Gateway → Identity Provider `HTTPS 443 (JWKS for JWT validation, cached)`, and the client bullet: an Identity Provider outage then blocks only new sign-ins and token refresh.

### AIR-10: schedule bursts and scheduler redundancy

- **Category, severity**: bottleneck, Medium.
- **Rationale**: C2 draws Automation & Scheduling Engine → Device Control Service "Issues rule commands", `HTTPS (internal)` (`c2-container.mmd` line 55). Schedules cluster at the same moments across homes (on the hour, at sunset), and each command costs a synchronous call, three Core DB writes (SEQ: PENDING, SENT, ACKED) and an MQTT publish. Nothing shows jitter, a rate limit or a buffer, so a burst loads the Device Control Service and the shared Core DB at the same time (see AIR-11). Also, a single scheduler instance is a single point of failure for every home's schedules, and several uncoordinated replicas would fire each schedule more than once.
- **Proposed change**: C2 label "Issues rule commands (jittered, rate-limited)"; one sentence in the C2 FC-03 narrative bullet: schedules are spread with jitter, and the engine runs several replicas with each schedule owned by one of them (leader election or sharding by `homeId`). Not proposed: sending rule commands through the Event Bus, which would remove the `automation→deviceControl` relationship that C2-f and the FC-03 coverage cell require (a contract change).
- **Spec impact**: none for the proposed change.
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: C2: Automation & Scheduling Engine → Device Control Service `Issues rule commands<br/>(jittered, rate-limited)<br/>`; FC-03 bullet: commands are jittered and rate-limited, the engine runs several replicas and each schedule is owned by one of them (leader election or sharding by `homeId`). The `automation→deviceControl` relationship stays, as contract C2-f requires.

### AIR-11: one Core DB for four services

- **Category, severity**: bottleneck, Medium.
- **Rationale**: in C2 the Core DB holds the schemas of the User & Home Service, the Device Registry Service, the Automation & Scheduling Engine and the Device Control Service (`c2-container.mmd` line 30). Multi-AZ (DEP) covers a node failure, but a failover window or an overload, for example the schedule burst of AIR-10, stops user, device, rule and command calls together. The command path writes the same command three times (SEQ: PENDING, SENT, ACKED), so command volume is the first load to outgrow the shared instance.
- **Proposed change**: keep the C2-05 decision (one PostgreSQL, a schema per owning service). Add one sentence to the "Key decisions" bullet of the C2 narrative naming the trade-off and the scale path: read replicas first, then a database of its own for the Device Control Service's commands, which its schema boundary already allows.
- **Spec impact**: none for the sentence. Splitting the store in the views would change the C2-05 decision and the catalogue (a `SPEC:` change), which is not proposed.
- **AI recommendation**: accept, narrative only.
- **Human decision**: accepted, narrative only, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: the trade-off in full: one PostgreSQL is one store to run, but a failover or an overload stops user, device, rule and command calls together, and each command is written three times (PENDING, SENT, ACKED); the scale path is read replicas first, then a database of its own for the Device Control Service's commands, which its schema boundary already allows. The C2 "Key decisions" bullet keeps one clause of it, with the scale path; triage 3 (FND-07-10) moved the rest here to keep the C2 narrative short. The store is not split.

### AIR-12: no source for notification recipients

- **Category, severity**: missing, Medium.
- **Rationale**: C2 gives the Notification Service two relationships only: Event Bus → Notification Service and Notification Service → Push Notification Services (`c2-container.mmd` lines 64 and 66). To send an APNs or FCM push it needs the home's users, each app installation's push token, and whether the owner "enabled notifications for this device" (the SEQ `opt` guard). The events drawn carry none of that (SEQ: `DeviceStateChanged {deviceId, state: ON}`), and the service has no store and no call to another service. As drawn, FC-05 cannot address a push.
- **Proposed change**: C2: `Rel(notification, userHome, "Reads recipients, push tokens, preferences", "HTTPS (internal)")`, and one phrase in the C2 FC-05 narrative bullet: the apps register their push tokens through the existing API Gateway → User & Home Service route ("Routes user calls").
- **Spec impact**: none from the catalogue or the contracts. Same `data-model.md` §3 caveat as AIR-04.
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z). At triage 3 the human also accepted the C2 re-layout described under AIR-04 (log `20261202T090310Z-human-TASK-07-triage-3`).
- **Resulting change**: C2: `Rel(notification, userHome, "Reads recipients,<br/>push tokens,<br/>preferences<br/><br/>", "HTTPS (internal)")` (the proposed words, accepted by the human, wrapped over three lines so the label fits between the two boxes), and the FC-05 bullet: the Notification Service reads recipients, push tokens and preferences from the User & Home Service, and the apps register push tokens through the API Gateway's route to it. The C2 layout change is described under AIR-04.

### AIR-13: hub onboarding and certificate lifecycle

- **Category, severity**: missing, Medium.
- **Rationale**: the hub authenticates with an X.509 device certificate (C2, DEP), and the Device Registry Service's technology says "inventory, provisioning, capabilities", but no relationship shows how a hub is claimed into a home, how its certificate is issued and registered with the broker, or how it is revoked when the hub is stolen, sold or replaced. Without revocation, a hub that leaves the home keeps its access to that home's topics.
- **Proposed change**: C2: `Rel(registry, mqttBroker, "Registers and revokes hub certificates and topic policy", "HTTPS (broker admin API)")`, or a narrative sentence only. A Certificate Authority element is not proposed: it is not in the catalogue, so adding it would be a `SPEC:` change.
- **Spec impact**: none for the relationship or the sentence. Same `data-model.md` §3 caveat as AIR-04.
- **AI recommendation**: defer. Onboarding is outside the five capabilities FC-01..FC-05 these views cover, the arrow adds to the densest view, and AIR-03's topic rule already closes the cross-home exposure. Resulting change: `none (deferred)`.
- **Human decision**: deferred, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: none (deferred). No relationship and no narrative sentence added.

### AIR-14: the sequence leaves out two C3 reliability details

- **Category, severity**: missing, Low.
- **Rationale**: C3 gives the intake as "POST command with idempotency key + correlation ID" and the Timeout & Retry Handler as "No ack: retry, then TIMED_OUT". The SEQ request is "HTTPS POST command {deviceId, state: ON} with JWT bearer token", and its failure branch goes from "Ack timer expires" straight to `TIMED_OUT`. A mobile app that resends the POST after a lost response needs the key to avoid a second command, and a reader comparing the two views sees two different failure behaviours.
- **Proposed change**: SEQ: add "idempotency key" to the Mobile App → API Gateway message and "after retries" to the ack-timer message; one phrase in the SEQ narrative.
- **Spec impact**: none. The S-d order, the S-e words and S-g still hold.
- **AI recommendation**: accept.
- **Human decision**: accepted, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z). At triage 3 the human also accepted the drawn retry message (step 26), which goes beyond the proposed words (log `20261202T090310Z-human-TASK-07-triage-3`).
- **Resulting change**: SEQ: step 2 is "HTTPS POST command {deviceId, state: ON} with JWT bearer token and idempotency key", and step 4 forwards it: "Forward command {userId, homeId, deviceId, state: ON, idempotency key} (HTTPS/REST)" (added at triage 3, FND-07-05, because T036 left the key out of step 4, so the service that de-duplicates never received it). The failure branch now draws the retry: step 26 "Ack deadline passed: retry MQTT PUBLISH {commandId, state: ON} (same commandId and topic, QoS 1, TLS, message expiry = ack timeout)", then step 27 "Ack timer expires after retries, ..." (the branch is steps 26-32). The proposal named only the words; the retry message is drawn because the existing check FND-03-02 (`tests/test_seq_switch_on_light.py`) lets the failure branch name retries only when it draws a republish. The Acceptance and Failure bullets say both.

### AIR-15: hub reconnect storm

- **Category, severity**: bottleneck, Low.
- **Rationale**: every hub holds one long-lived MQTT/TLS session with mTLS (DEP). After a broker failover or a regional network outage, all hubs reconnect at once, each with a full TLS handshake and a fresh subscription, which can keep the broker overloaded after the cause is gone. Low, because the managed Multi-AZ broker makes the trigger rare and the effect is limited to recovery time.
- **Proposed change**: one phrase in the "Hub link" bullet of the DEP narrative: hubs reconnect with exponential backoff and random jitter.
- **Spec impact**: none.
- **AI recommendation**: accept, narrative only.
- **Human decision**: accepted, narrative only, for the reason above (chat, log `20261202T060256Z-human-TASK-07-blocker-2`, recorded 2026-12-02T06:02:56Z).
- **Resulting change**: DEP "Hub link" bullet: after a broker failover, hubs reconnect with exponential backoff and random jitter, so their reconnects do not arrive as one storm.

### Considered and not raised

- **IoT MQTT Broker and Event Bus as single points of failure**: DEP draws both as managed and Multi-AZ (`Managed MQTT, 8883, Multi-AZ`; `Managed Kafka, 3 AZs`), the mitigation contract D-g (DEP-07) asks for.
- **One hub per home**: inherent to hub-based connectivity (§9 D-07, `docs/architecture.md`). Its cloud dependency is AIR-01 and its presence AIR-06.
- **Secrets Manager and Observability Stack**: managed services off the command path; the services need the Secrets Manager mainly when they start.
- **The optional Email/SMS Gateway, absent from C1 and C2**: a recorded choice in both narratives.
- **Firmware updates and energy analytics**: outside the capabilities FC-01..FC-05.
- **Layout of the renders** (overlaps, clipping): not part of AI-02. This review read the sources, not the renders.

## Architecture evolution

AI-03 (bonus) with decision D-05: **offline local fallback**. TASK-08 evolves the design so that devices stay controllable and automations keep running on the home LAN when the cloud is unreachable, and the hub resynchronizes afterwards (spec.md User Story 6). The v2 views sit beside the v1 views, which are unchanged. This is the before/after summary (T042); it also answers finding AIR-01, which was deferred to this task.

### Affected views

| View | Before (v1) | After (v2) | v2 preview |
|---|---|---|---|
| C2 Container | `diagrams/c4/c2-container.mmd` | `diagrams/v2/c2-container.mmd` | [`views/v2/c2-container.md`](views/v2/c2-container.md) |
| Sequence "switch ON a smart light" | `diagrams/sequence/seq-switch-on-light.mmd` | `diagrams/v2/seq-switch-on-light.mmd` | [`views/v2/seq-switch-on-light.md`](views/v2/seq-switch-on-light.md) |
| Deployment | `diagrams/deployment/deployment.mmd` | `diagrams/v2/deployment.mmd` | [`views/v2/deployment.md`](views/v2/deployment.md) |

Not affected: **C1 System Context**, where the Smart Home Hub stays an external system of the platform (the `assignment.md` §5.7 option table lists no C1 change), and **C3 Component**, because the Device Control Service's dispatcher is not made connectivity-aware: a cloud command sent while the hub is unreachable still expires and ends `TIMED_OUT`, as in v1.

### Before and after

- **Before (v1)**: every device action and every schedule went through the cloud (app → API Gateway → Device Control Service → IoT MQTT Broker → hub), and the hub reached the broker only through the Home Router's NAT. A home internet outage, a router failure or a region outage stopped every switch and every schedule, even for a user standing in the home (AIR-01).
- **After (v2)**: the Smart Home Hub runs four components (`data-model.md` §1.5). On the home LAN, the Mobile App finds the hub by mDNS and controls devices through the **Local Control API** over HTTPS/WSS with TLS; the hub checks the app's JWT against cached Identity Provider keys and authorizes the user for the home. The **Local Automation Engine** runs the cached schedules and rules on the hub. The **Cloud Sync Agent** holds the hub's outbound MQTT/TLS session, queues state changes in the **Local State Store** (SQLite) while the cloud is unreachable, and replays them on reconnect, after which the Device State Service, the Event Bus and the Realtime Gateway update every client. The cloud path, the trust zones and the hub's outbound-only link are as in v1.

### Changed elements

Every element added, removed or declared differently between a v1 view and its v2 view (`tests/test_v2_offline.py` computes this list from the sources and checks that each one is named here):

| View | Element | Change |
|---|---|---|
| C2 | Smart Home Hub (`hub`) | From an external system (`System_Ext`) to `System_Boundary(hub, "Smart Home Hub")` holding the four new containers, still inside the Home network boundary. |
| C2 | Local Control API (`localApi`) | Added: the hub's one command path, for LAN apps, local rules and cloud commands. |
| C2 | Local Automation Engine (`localAutomation`) | Added: runs the cached schedules and rules on the hub. |
| C2 | Cloud Sync Agent (`cloudSync`) | Added: holds the hub's MQTT session, queues state changes and replays them on reconnect. |
| C2 | Local State Store (`localStore`) | Added: last known device state and the queue of changes for the cloud, owned by the Cloud Sync Agent. |
| SEQ | Local Control API, Cloud Sync Agent | Added participants in the Home LAN box (the two §1.5 elements the catalogue lists for this view). |
| SEQ | Notification Service, Push Notification Services | Removed, with the v1 optional notification step (SEQ-08, COULD), to stay within 15 participants (contract G-5). |
| DEP | Smart Home Hub (`hub`) | From a node to a zone inside the Home LAN that holds the four components; its runtime is now `[Embedded Linux gateway]`, because the MQTT client is the Cloud Sync Agent. |
| DEP | Local Control API, Local Automation Engine, Cloud Sync Agent, Local State Store | Added inside the Smart Home Hub zone. |

Relationships and steps that changed (they are not elements, but a reader comparing the views needs them):

- **C2, new**: Mobile App → Local Control API (`HTTPS/WSS on the home LAN, mDNS discovery, JWT checked with cached keys`); Cloud Sync Agent ↔ Local Control API and Local Automation Engine ↔ Local Control API (`Local IPC`); Cloud Sync Agent → Local State Store (`SQLite`).
- **C2, relabelled**: IoT MQTT Broker ↔ Smart Home Hub (`Commands and rules down, state up; queued state on reconnect`, technology names the Cloud Sync Agent); Device Control Service ↔ IoT MQTT Broker (`Publishes commands and rule updates, receives acks`); Device State Service → Event Bus (`State changes` instead of `DeviceStateChanged`: the same event, a shorter label that fits beside the new LAN arrow); Automation & Scheduling Engine → Device Control Service (`Issues rule commands, sends rule updates for the hub (jittered, rate-limited)`, so every hop of a rule update names it, review finding FND-08-04).
- **SEQ**: the v1 messages are now the "Cloud reachable" branch of a new `alt` block (steps 2–30); the new "Cloud unreachable" branch is steps 31–35 (Mobile App → Local Control API → Smart Light and back), and the new resync `opt` block is steps 36–41 (Cloud Sync Agent → IoT MQTT Broker → Device State Service → Event Bus → Realtime Gateway → both apps). A note before step 1 says the Cloud Sync Agent and the Local Control API run on the Smart Home Hub, and that in the cloud path the Smart Home Hub lifeline stands for the whole hub (its MQTT session, command path and radio); steps 33–34 name the hub radio (review finding FND-08-03).
- **DEP, new edges**: Mobile App → Local Control API (green dotted, home LAN only; its label says the same phone, joined to the home Wi-Fi, starts inside the Home LAN and never passes the Home Router, review finding FND-08-05); Local Control API ↔ Cloud Sync Agent (local IPC). The hub → IoT MQTT Broker label now names the Cloud Sync Agent.

### Design choices for review

These choices are the AI's; the plan and the spec left them open. The human decided on them at the TASK-08 blocker pause (below). The last two were not asked by the pause: the driving session added them to the same chat question.

- **The hub as a boundary**: contract V-a's first option, `System_Boundary(hub, "Smart Home Hub")`. Relationships drawn to the hub's border (in C2 and DEP) stand for the hub as a whole, so the v1 relationships to the hub keep their meaning.
- **One local command path**: LAN apps, the Local Automation Engine and cloud commands all reach the devices through the Local Control API.
- **LAN authentication**: TLS to the hub, and the app's existing JWT, checked by the hub against cached Identity Provider keys, with the user authorized for the home.
- **Conflict rule: device-authoritative** for device state. The replayed state is what the device did; cloud commands sent during the outage have expired (v1's MQTT message expiry), so nothing conflicts. Last-writer-wins is not needed, because schedules and rules are edited only in the cloud and flow one way, to the hub.
- **The Web App has no LAN path**: it is served from the CDN, so it waits for the cloud and catches up after the resync.
- **Rule updates** reach the hub's cache through the Device Control Service and the IoT MQTT Broker; they are named in labels, with no new arrow.
- **The v2 sequence leaves out v1's optional notification step** (SEQ-08, COULD) and its two participants, to stay within contract G-5's 15 participants. v1 keeps the step; v2 shows only the offline path and the resync (see Changed elements).
- **C1 and C3 stay unchanged**, for the reasons under Affected views; no `SPEC:` change.

**Human decision** (chat, AskUserQuestion, answered 2026-12-03T10:27:42Z, log `20261203T102742Z-human-TASK-08-blocker-1`). The human picked these options; their labels and texts are quoted:

- For the choices as drafted here: 'Accept all as drafted (Recommended)', whose text read: 'Accept all as drafted; keep token expiry and hub certificate trust as open points. Then review, triage and sign-off run.'
- For the notification step: 'Accept, leave it out (Recommended)', whose text read: 'v1 keeps the notification step; v2 shows only the offline path and the resync. The summary already lists the removal.'
- For C1 and C3: 'Accept, C1 and C3 unchanged (Recommended)', whose text read: 'The notes already give both reasons. No SPEC change.'

These answers decide the design choices only. The human review of the AI output (AI-05, below) and the sign-off are still open. The C2 arrow crossing (Open points) was not part of the question; the human's triage of the review findings (chat, AskUserQuestion, answered 2026-12-03T10:52:28Z, log `20261203T105228Z-human-TASK-08-triage-2`) sends it to the sign-off if no layout clears it.

### AI use in this task

The prompts used for this evolution (the DEL-03 "Prompts used" section, built from the log, is a later task's):

- **T037–T042**: the AI implementer (Claude Code, model `claude-opus-5-5`) wrote the check-first test, the three v2 sources, their previews and this summary in pipeline step "TASK-08 #1 implement". The prompt was that step's instruction (summarised): implement plan TASK-08 test-first on the lane branch from contract §6 and `data-model.md` §1.5, reusing the v1 assertions, with only the plan's context. Log line `20261203T095056Z-implementer-TASK-08`. No MCP tool was used in this task.
- **Recording the decisions**: in pipeline step "TASK-08 #2 implement", the same AI implementer wrote the human's answers into this section and the plan's evidence, and updated the plan's commit ids after the lane was rebased. The prompt was that step's instruction (summarised): continue plan TASK-08 from the lane's commits, record the human's answers to the blocker pause where the notes and the evidence ask for the decision on the design choices, and replace the pre-rebase commit ids. Log line `20261203T103317Z-implementer-TASK-08`. No view changed.
- **Review fixes**: in pipeline step "TASK-08 #8 fix (review)", the same AI implementer applied the triaged review findings FND-08-01 to FND-08-06, each with a regression test in `tests/test_v2_offline.py`, and fixed by layout the render-check findings new in v2. The prompt was that step's instruction (summarised): apply the findings the human decided to fix, with regression tests that fail without the fix; fix the listed render findings by layout only; keep a finding that layout cannot fix open, with the reason. Log line `20261203T111426Z-implementer-TASK-08`. No MCP tool was used.
- **Human review of the AI output** (AI-05): TODO: human.

### Open points

- **One arrow crosses a box in the C2 render.** The straight LAN arrow (Mobile App → Local Control API) crosses the Realtime Gateway box from top to bottom, through its name and description (review finding FND-08-01). No layout found clears it: a search over element orders of the pinned renderer's grid, and in the review round other shape widths and margins, `$c4ShapeInRow="5"`, the hub's containers in reverse order, the Smart Devices after the hub and the Home network above the platform, each keep a crossing, move it to another box or reflow the view. The C2 preview's drawing note says so. Per the human's triage (log `20261203T105228Z-human-TASK-08-triage-2`), accepting the crossing is the human's decision at sign-off.
- **A token that expires during a long outage**: the views show the hub checking the app's JWT; what the hub accepts after that token expires (a grace period, or a hub-issued local credential) is not decided. The human kept it open (log `20261203T102742Z-human-TASK-08-blocker-1`).
- **How the app trusts the hub's TLS certificate** on the LAN (for example, pinned at pairing) is not drawn. The human kept it open (same log line).
- **What the hub authorizes against, and revocation while offline** (review finding FND-08-06): the views show the hub authorizing the user for the home, but not the data it authorizes against (for example, home membership cached from the User & Home Service through the Cloud Sync Agent, or a home claim in the JWT), nor how a member removed in the cloud loses LAN control while the hub is offline and that member's JWT is still valid. No design is decided; the human's triage keeps it open (log `20261203T105228Z-human-TASK-08-triage-2`).

## Limitations encountered

- **A different Mermaid from the project's.** The server's range `mermaid ^12.2.0` resolved to Mermaid **12.4.1**, while the project pins Mermaid CLI 12.2.0 with Mermaid **12.3.0** (`package.json`, `package-lock.json`). An MCP result is a second opinion. The project's own render (`scripts/render.py` with the pinned `mmdc`) and the gate's render check (contract G-8) stay authoritative, so the MCP SVGs are not committed as renders.
- **The pin covers the server only.** `npx` fixes `@peng-shawn/mermaid-mcp-server` at 0.3.0, but its dependencies are ranges (`mermaid ^12.2.0`, `puppeteer ^25.15.0`, `@modelcontextprotocol/sdk ^1.6.1`, `import-meta-resolve ^4.1.0`). On this start they resolved to 12.4.1, 25.19.0, 1.32.2 and 4.2.0 (237 packages). No lockfile fixes that tree, so it can change on a later fresh start.
- **Puppeteer may download its own Chrome.** The server renders in a headless Chrome driven by Puppeteer, which can download a Chrome build into `~/.cache/puppeteer`, outside the repository and with network use. That folder held Chrome builds 157.0.8103.50 (created 2026-12-01T10:02:28Z) and 158.0.8127.88 (created 2026-12-02T05:01:47Z), both before this session's `npx` install (2026-12-02T05:26:16Z), so no new build folder appeared during T034. This lane did not trace which install fetched which build.
- **The host caps tool output in the conversation.** Four of the five SVGs (67,643 to 96,208 characters) were over Claude Code's limit. For those, the host showed "Error: result … exceeds maximum allowed tokens" and saved the full response to a file. That is the host's message, not a tool error (the host's MCP log reports success), but a reader of a transcript can mistake it for a failed call.
- **The exact argument is not echoed.** The tool result does not repeat the code it received. The evidence gives each source file's sha256, with and without its final newline, because whether the host kept that newline cannot be seen from the result.
- **Checked by structure, not by eye.** The returned SVGs were checked for a well-formed start and end, the diagram type, the title text and the absence of an error marker. Nobody compared them visually with the committed renders.
- **Supply-chain risk accepted by the human.** Only `@peng-shawn/mermaid-mcp-server` is pinned. Its 237-package tree floats with no lockfile, `-y` lets `npx` install that tree and run its install scripts without a prompt on any start with an empty npx cache, and Puppeteer may download a Chrome build. At triage 3 the human accepted this remaining risk (SEC-07-01, log `20261202T090310Z-human-TASK-07-triage-3`); no integrity check of the tree was added.
- **Supply chain checked lightly.** It is a community package with one listed maintainer. This task read its registry metadata and the request handler in its installed `dist/index.js`, not its README or its dependencies.
- **The review (T035) read text and made no MCP call.** The AI read the five Mermaid sources, their preview narratives and the overview. It did not look at the renders, and it called no MCP tool: none were loaded in the session that ran T035, and that step's instruction was to make no further MCP calls. So the MCP part of AI-01 rests on the T034 render calls only.
- **The review saw only the plan's context.** `data-model.md` §3 (reference relationships) and §4 (command state model) and the requirement sections of `assignment.md` other than §5.7 were outside it. The severities therefore follow the outage, security and reliability wording of `data-model.md` §5 and never claim that a MUST or SHOULD is unmet. Where a proposal adds a relationship (AIR-04, AIR-12, AIR-13) or touches a command state (AIR-05), the finding names the section that may turn it into a `SPEC:` change.
- **One AI proposed the findings and applied them.** The same AI wrote the findings and, in T036, made the accepted changes. Its severities and recommendations were proposals; the human's decision on each row (AI-05) is what let T036 change a view, and the human reviews the T036 diff before it merges.
- **The T036 checks first ran outside the gate.** In T036, `tests/` was outside this plan's write scope, so the implementer chose to run the check-first checks for the accepted rows as a scratch `unittest` module outside the repository, as T035 had done. An earlier version of these notes and of the evidence said that approach had the human's permission. It did not: the sentence calling the scratch checks acceptable came from the driving session's relaunch note for pause `TASK-07:blocker:2`, not from the human, and the logged answer `20261202T060256Z-human-TASK-07-blocker-2` says nothing about tests (FND-07-01). At triage 3 the human had the 26 checks put into [`tests/test_ai_review_fixes.py`](../tests/test_ai_review_fixes.py), which the gate runs (FND-07-02, log `20261202T090310Z-human-TASK-07-triage-3`). Their red run against the last lane commit before T036 and their green run on the lane head are in [`evidence/TASK-07-t036-fixes.md`](evidence/TASK-07-t036-fixes.md). The T035 checks of the findings table are still a scratch module; `tests/test_ai_mcp.py` (test-writer) now checks that table in the gate.
- **AIR-02 states the WebSocket check without drawing where its keys come from.** The accepted variant adds no arrow, so DEP still draws the JWKS fetch only from the API Gateway; how the Realtime Gateway gets the Identity Provider's keys is not shown.
- **AIR-14 drew one more message than the proposal named.** The proposal added the words "after retries"; the existing check FND-03-02 lets the failure branch name retries only if it draws a republish, so the branch now draws one retry (step 26). The sequence renumbers: the failure branch is steps 26-32. The human accepted the drawn retry at triage 3 (log `20261202T090310Z-human-TASK-07-triage-3`).
- **The C2 view was re-laid out.** With the earlier element order, the two new arrows (AIR-04, AIR-12) ran through other boxes, which no label offset can fix. A scratch model of the pinned renderer's grid and curves found an order, four per row, in which no arrow crosses an unrelated box; `c4ShapeMargin` went from 68 to 85 for label room, every `UpdateRelStyle` offset was re-tuned from measured geometry, and four labels and one technology are wrapped onto more lines with the same words. Readers who knew the old picture will find the boxes in new places. The human accepted the re-layout at triage 3 (log `20261202T090310Z-human-TASK-07-triage-3`).
- **The home-path scan is a best-effort backstop.** `tests/test_ai_mcp.py` flags `/Users/<name>`, `/home/<name>`, `C:\Users\<name>` and their dashed, JSON-escaped and URL-encoded forms, but not every way to write a home folder. It misses a home folder behind a prefix (`/System/Volumes/Data/Users/<name>`, `/Volumes/<disk>/Users/<name>`, `/mnt/<drive>/Users/<name>` under WSL, `/host_mnt/Users/<name>`), a lowercase `users` segment, a Windows path with `%5C` as its separator, and the `~<name>/` form. The run-time identity check still finds this machine's own account name in all of these forms except after `%5C`; another person's name in them is not found. At triage 8 the human chose to record this gap instead of widening the patterns (SEC-07-07, log `20261203T070711Z-human-TASK-07-triage-8`).
- **Render checks are a review aid.** The `diagram-render-check` skill measured every re-rendered view in headless Chrome. C2 went from 5 errors and 2 warnings before T036 to none; C3, the sequence and the deployment view kept exactly their earlier findings (1, 5 and 4, none new), which T036 did not try to fix. Its results are in the evidence file; the gate does not run it. The re-renders after T036 were not checked with the skill in the lane: at triage 3 (C2, C3, SEQ) by eye in headless-Chrome screenshots, and at the sign-off rework (the C3 label) by measuring the label against the boxes, the arrow and the other text in headless Chrome. The driving session runs the skill before the sign-off.
