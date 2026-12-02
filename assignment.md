# Assignment Specification — Architectural Workshop on Technical Diagrams

**Subject:** Smart Home Automation System (Mobile + Web) designed with Diagram-as-Code
**Spec version:** 1.0 (baseline) · **Date:** 2026-12-01
**Source of truth:** [`Assignment Architectural Workshop on Technical Diagrams (1).docx`](<Assignment Architectural Workshop on Technical Diagrams (1).docx>) (repo root)

> This file restates the source assignment as a structured, testable spec for the process that will produce the deliverables. It changes no scope. Where this file and the `.docx` disagree, the `.docx` wins. Anything this file adds is tagged `DER` or `REC` (see §0) so it is never mistaken for an original requirement.

---

## 0. How to read this spec

| Tag | Meaning |
|---|---|
| `SRC` | Stated in the source document. Section refs such as `§3.A.1` point to the `.docx` headings. |
| `DER` | Derived: needed to meet a `SRC` requirement properly, or to resolve an ambiguity. |
| `REC` | Recommended default. The next process may override it, but must record the reason (see §9). |

| Priority | Meaning |
|---|---|
| **MUST** | Core. The assignment is incomplete without it. |
| **SHOULD** | Expected quality bar. Skip only with a recorded reason. |
| **BONUS** | Section B of the source. Optional, but asked for. |
| **COULD** | Stretch. Do it only after everything above is done. |

- Requirement IDs (`GEN-01`, `C2-04`, …) are stable. Reference them in file headers, commit messages and the final checklist (§12).
- Each requirement has acceptance criteria (AC) that someone can check by reading the repo.
- Pre-made decisions are in §9. Open questions, none of which block work, are in §10. The ordered work plan is in §11.

---

## 1. Objective

| ID | Objective | Origin |
|---|---|---|
| OBJ-1 | Design and document the architecture of a **Smart Home Automation System** that serves **both a Mobile app and a Web app**. | `SRC §1` |
| OBJ-2 | Produce every diagram with **Diagram-as-Code**: text-based sources that are version-controlled and rendered by tooling. | `SRC §1, §3.A` |
| OBJ-3 | Explore how **AI assistants and MCP (Model Context Protocol)** can help generate, validate, review and refine the diagrams and docs. | `SRC §1, §3.B` (bonus) |
| OBJ-4 | This is a **design and documentation** exercise. No application is built. | `SRC §1` |

---

## 2. Problem statement: capabilities the architecture must support

The designed system must support the capabilities below (`SRC §2`). They are not implemented. They must be **visibly supported** by the diagrams.

| ID | Capability | Notes |
|---|---|---|
| FC-01 | Control smart devices (**lights, thermostats, switches**) from the **mobile and web** apps. | All three device types should appear at least once, in C1 or C2. |
| FC-02 | Monitor device status **in real time across clients**. | A state change seen on one client must reach every connected client. |
| FC-03 | Create **schedules** and **automation rules**. | Time-based triggers (schedules) and event/condition-based triggers (rules). |
| FC-04 | Control devices **remotely**. | From outside the home network, over the internet through the cloud. |
| FC-05 | Receive **notifications** based on device events. | Push notifications to mobile (and optionally web, email or SMS). |

### 2.1 Capability → diagram coverage matrix

Every ✔ is an expectation that the reviewer checks (§12). The elements `tests/test_coverage.py` asserts for each cell are listed in `specs/001-smart-home-architecture/contracts/diagram-contracts.md` §7.

| Capability | C1 Context | C2 Container | C3 Component | Sequence | Deployment |
|---|---|---|---|---|---|
| FC-01 Control devices | ✔ users → system → hub/devices | ✔ Mobile App, Web App, Device Control Service | ✔ (Device Control is the C3 target, §9 D-02) | ✔ | ✔ |
| FC-02 Real-time status | ✔ (implied by relationships) | ✔ Realtime Gateway, Device State Service, event bus | ✔ command outcome event publishing (`DeviceStateChanged` comes from the Device State Service) | ✔ fan-out to **both** clients | ✔ |
| FC-03 Schedules & rules | — | ✔ Automation & Scheduling Engine | — | — | ✔ |
| FC-04 Remote control | ✔ users reach the system over the internet | ✔ API Gateway | — | ✔ cloud path | ✔ home ↔ cloud boundary |
| FC-05 Notifications | ✔ Push Notification Services (external) | ✔ Notification Service | — | COULD (SEQ-08) | ✔ external services |

---

## 3. Scope

### 3.1 In scope

1. **C4 diagrams** at Level 1 (Context), Level 2 (Container) and Level 3 (Component, for **one** core backend service). `SRC §3.A.1`
2. **One sequence diagram**: switching ON a smart light, end to end. `SRC §3.A.2`
3. **One deployment diagram**: hosting, message brokers, and network/security boundaries between home and cloud. `SRC §3.A.3`
4. **Diagram sources plus rendered versions or Markdown previews** for every diagram. `SRC §4`
5. **Bonus:** AI- and MCP-assisted generation, review and evolution of the architecture, plus written notes. `SRC §3.B, §4`

### 3.2 Out of scope

| ID | Excluded item | Origin | Note for the next process |
|---|---|---|---|
| OOS-01 | Building the application: backend, mobile, web, or device firmware code | `SRC §1` | Write no runnable application code. Diagram sources and render scripts are fine. |
| OOS-02 | C4 Level 4 (Code / Class) diagrams | `SRC §3.A.1` | The source says "Class (C4): Exclude". Draw no class diagrams. |
| OOS-03 | Component (C3) diagrams for more than **one** backend service | `DER` | The source asks for one. More are not required and earn nothing. |
| OOS-04 | Provisioning real infrastructure (Terraform, Helm, Kubernetes manifests, cloud accounts) | `DER` | The deployment diagram only describes the target infrastructure. |
| OOS-05 | Real device integration, protocol stacks, hardware selection | `DER` | Name protocols (Zigbee, MQTT, …) as labels only. |
| OOS-06 | UI/UX design, wireframes, mockups | `DER` | |
| OOS-07 | Full API contracts (OpenAPI/AsyncAPI), database schemas, ERDs | `DER` | Endpoint, topic and table names may appear as diagram labels. |
| OOS-08 | Cost estimates, capacity numbers, load or performance testing | `DER` | Qualitative notes on bottlenecks are in scope (AI-02). |
| OOS-09 | A formal threat model or compliance assessment (STRIDE, GDPR, …) | `DER` | Security **boundaries** in the deployment diagram are in scope (DEP-03, DEP-04). |
| OOS-10 | Sequence diagrams for flows other than "switch ON a smart light" | `DER` | Optional only. Do them after everything else is done. |
| OOS-11 | Building a custom MCP server | `DER` | The bonus asks to **use** existing MCP servers. |
| OOS-12 | Committing to one specific cloud vendor | `DER` | Keep labels vendor-neutral. Illustrative vendor examples are fine (§9 D-09). |

---

## 4. Domain assumptions

These fill gaps in the source and keep all diagrams consistent with each other. The next process may change one only if it records the change in §9.

| ID | Assumption | Origin |
|---|---|---|
| A-01 | Smart devices sit on the **home LAN** and connect to a **Smart Home Hub (gateway)** over local protocols such as Zigbee, Z-Wave, Thread/Matter or Wi-Fi. The source names "smart devices/hubs". | `REC` |
| A-02 | The hub keeps a **persistent, outbound-only, TLS-secured connection** to the cloud, so the home router opens no inbound ports. Remote control (FC-04) works through this connection. | `REC` |
| A-03 | Hub ↔ cloud messaging uses **MQTT** (publish/subscribe, QoS 1) through a cloud **IoT MQTT broker**. Devices authenticate with **X.509 certificates (mTLS)**. | `REC` |
| A-04 | App → cloud calls use **HTTPS/REST** through the **API Gateway**. Cloud → app real-time updates use **WebSocket** (WSS) through a **Realtime Gateway**. | `REC` |
| A-05 | Device commands are **asynchronous**. The API accepts a command (e.g. `202 Accepted` + `commandId`), and the real device state is confirmed later through an event. | `REC` |
| A-06 | Users authenticate with **OAuth 2.0 / OIDC** and send JWT access tokens. The identity provider is shown as an external system. | `REC` |
| A-07 | Push notifications go through **APNs (iOS)** and **FCM (Android/Web)**. Email/SMS is optional. | `REC` |
| A-08 | A **home** has one or more members. Members control the devices of their home. **Multi-home role-based access** is a bonus evolution option, not the baseline. | `REC` |
| A-09 | Internal services talk asynchronously over an **event bus** (e.g. Kafka, RabbitMQ or NATS), separate from the device-facing MQTT broker. | `REC` |
| A-10 | Deliverables live in this Git repository. **GitHub-flavoured Markdown with native Mermaid rendering** is the baseline for previews. | `REC` |

---

## 5. Requirements

### 5.1 Cross-cutting: Diagram-as-Code quality (GEN)

**Skills / tools:** Diagram-as-Code syntax for the chosen tool; C4 notation; a renderer CLI; Markdown; Git.

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| GEN-01 | Author every diagram as **text** in Mermaid, PlantUML, D2, Graphviz or an equivalent. | `SRC §3.A` | MUST | Every diagram has a committed text source (`.mmd`, `.puml`, `.d2`, `.dot`, …). No diagram exists only as an image or only in a GUI tool (draw.io, Visio, Lucidchart). |
| GEN-02 | Give every diagram a **rendered version and/or Markdown preview**. | `SRC §4` | MUST | Each source has an exported SVG (or PNG) **and/or** a `.md` file in which it renders, such as a fenced ` ```mermaid ` block. §9 D-04 recommends both. |
| GEN-03 | Keep **names consistent** across all diagrams. | `DER` | SHOULD | Elements use the canonical names in §7. The same element never has two names in two diagrams. |
| GEN-04 | Give each diagram a **title**, short element descriptions, **labelled relationships**, and a legend where the notation isn't self-evident. | `DER` (C4 notation) | SHOULD | No unlabelled arrows. From C2 down, relationship labels include the protocol or technology (e.g. "Publishes command [MQTT/TLS]"). |
| GEN-05 | Make every source **render without errors** with the tool's CLI. | `DER` | MUST | A documented render command (§6.2) runs cleanly for every source. The committed outputs match the sources. |
| GEN-06 | Keep diagrams **readable**. | `DER` | SHOULD | About 25 elements or fewer per diagram. Split or group with boundaries if larger. No overlapping labels in the rendered output. |
| GEN-07 | Give each diagram a **3–6 line narrative**: purpose, scope, key decisions. | `DER` | SHOULD | The narrative sits next to the diagram in its Markdown preview. |
| GEN-08 | Provide a **README index**. | `DER` | SHOULD | `README.md` links every diagram source, render and preview, the AI/MCP notes, and the render instructions with tool versions. |
| GEN-09 | Keep a **traceability header** in every diagram source. | `DER` | SHOULD | Each source starts with a comment listing the requirement IDs it satisfies, e.g. `%% Satisfies: C2-01..C2-09`. |

### 5.2 C4 Level 1: System Context (C1)

**Skills / tools:** C4 model (Person, Software System, External System, boundary); Mermaid `C4Context` or C4-PlantUML `C4_Context`.

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| C1-01 | Show the **Smart Home Platform** as a single software system with a clear **system boundary**. | `SRC §3.A.1` | MUST | Exactly one in-scope software system box, with no internals shown. |
| C1-02 | Show the **users**. | `SRC §3.A.1` | MUST | At least **Homeowner** and **Household Member** appear as Person elements, each interacting through the mobile and web apps. |
| C1-03 | Show **smart devices and hubs** outside the cloud system boundary. | `SRC §3.A.1` | MUST | **Smart Home Hub** and **Smart Devices (lights, thermostats, switches)** appear, with relationships to the platform. |
| C1-04 | Show **external services**. | `SRC §3.A.1` | MUST | At minimum: **Push Notification Services (APNs/FCM)** and an **Identity Provider (OIDC)**. COULD add: Email/SMS Gateway, Weather API, Voice Assistants. |
| C1-05 | Label every relationship with **what flows** (intent). | `DER` | SHOULD | e.g. "Sends device commands", "Reports device state", "Sends push notifications". |
| C1-06 | Leave out technology internals. | `DER` | SHOULD | No databases, brokers or services appear at this level. |

### 5.3 C4 Level 2: Containers (C2)

**Skills / tools:** C4 container modelling; microservice decomposition; event-driven architecture; data store selection; Mermaid `C4Container` or C4-PlantUML `C4_Container`.

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| C2-01 | Show the **Mobile App** container. | `SRC §3.A.1` | MUST | Present, with technology noted (e.g. iOS/Android, React Native/Flutter). |
| C2-02 | Show the **Web App** container. | `SRC §3.A.1` | MUST | Present, with technology noted (e.g. React SPA served from a CDN). |
| C2-03 | Show the **API Gateway**. | `SRC §3.A.1` | MUST | Every client → backend HTTP call goes through it. Note its responsibilities: auth/JWT validation, routing, rate limiting. |
| C2-04 | Show **backend services** covering FC-01 to FC-05. | `SRC §3.A.1` + `DER` | MUST | Each of FC-01..FC-05 is served by at least one service. Reference set (§7): User & Home Service, Device Registry Service, **Device Control Service**, Device State Service, **Automation & Scheduling Engine**, Notification Service, Realtime Gateway. |
| C2-05 | Show **databases**. | `SRC §3.A.1` | MUST | Data stores are shown with their technology and owning service. Reference set: relational Core DB, time-series Telemetry DB, key-value State Cache. |
| C2-06 | Show **message brokers**. | `SRC §3.A.1` | MUST | At least one broker is shown. `REC`: two brokers, a device-facing **IoT MQTT Broker** and an internal **Event Bus**. |
| C2-07 | Label relationships with **protocol**. | `DER` | SHOULD | e.g. HTTPS/REST, WSS, MQTT over TLS, Kafka/AMQP, SQL/TCP. |
| C2-08 | Show the C1 externals (hub, devices, IdP, push services) **around** the system boundary. | `DER` | SHOULD | Externals sit outside the boundary, and the C1 relationships are refined to container level. |
| C2-09 | Annotate every container with its **technology choice**. | `DER` | SHOULD | Each container shows a `[technology]` label. |

### 5.4 C4 Level 3: Components (C3)

**Skills / tools:** component design inside a service; asynchronous command/acknowledgement patterns; idempotency; Mermaid `C4Component` or C4-PlantUML `C4_Component`.

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| C3-01 | Decompose **exactly one** core backend service from C2. | `SRC §3.A.1` | MUST | The diagram title names the service. `REC` (§9 D-02): **Device Control Service**. Allowed alternative: Automation & Scheduling Engine. |
| C3-02 | Show its **internal components**, with responsibility and technology. | `SRC §3.A.1` + `DER` | MUST | At least 5 meaningful components. Reference set for Device Control: **Command API Controller**, **Authorization Checker** (user ↔ home ↔ device ownership), **Command Validator** (device capabilities), **Device Registry Client**, **Command Dispatcher** (MQTT publisher), **Device Response Consumer** (ack/state), **Command Tracker** (state machine `PENDING → SENT → ACKED / FAILED / TIMED_OUT`), **Timeout & Retry Handler**, **Domain Event Publisher**, **Command Repository**. |
| C3-03 | Show the **container boundary** and every external container, broker or DB the components use, consistent with C2. | `DER` (C4 rule) | MUST | Every element outside the boundary also appears in C2 under the same name. |
| C3-04 | Make the **command path** through the components readable from the labelled relationships. | `DER` | SHOULD | A reader can follow API → authorize → validate → persist (`PENDING`, `commandId`) → dispatch → ack → publish the command outcome event, the order the sequence diagram shows. A request that fails a check is rejected at once (403/422) and stores no command. |
| C3-05 | Make the **reliability concerns** visible. | `DER` | COULD | Idempotency key / `commandId`, correlation ID, retry/timeout policy appear in labels or notes. |

> Alternative reference set, if the Automation & Scheduling Engine is chosen: Rule API Controller, Rule Repository, Schedule Trigger (cron/time), Event Trigger Consumer, Condition Evaluator, Action Executor (calls Device Control), Execution Log.

### 5.5 Sequence diagram: switch ON a smart light (SEQ)

**Skills / tools:** UML sequence notation (`alt`/`opt`/`par` blocks, async vs sync arrows); MQTT pub/sub; WebSocket push; async request-reply; Mermaid `sequenceDiagram` or PlantUML.

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| SEQ-01 | Show the **end-to-end** flow from the user's tap/click to the light being on and confirmed on the clients. | `SRC §3.A.2` | MUST | Starts with a user action in the Mobile App. Ends with the confirmed state on **both** clients. |
| SEQ-02 | Show **command processing**. | `SRC §3.A.2` | MUST | Includes JWT validation (API Gateway), authorization (user may control this device), command validation, command persistence/tracking (`commandId`), and publishing to the broker. |
| SEQ-03 | Show **device communication**. | `SRC §3.A.2` | MUST | Cloud → IoT MQTT Broker → Smart Home Hub (MQTT/TLS) → Smart Light (local protocol, e.g. Zigbee) → state report / ack → Hub → Broker → cloud. |
| SEQ-04 | Show **real-time status confirmation to both Mobile and Web clients**. | `SRC §3.A.2` | MUST | Separate **Mobile App** and **Web App** participants **each** receive a status-update message, e.g. a WSS push from the Realtime Gateway after a `DeviceStateChanged` event. `par` is recommended. |
| SEQ-05 | Separate **command acceptance** from **state confirmation**. | `DER` | SHOULD | An immediate `202 Accepted {commandId}` reply, a "pending" UI state, and a later confirmed state. |
| SEQ-06 | Show at least one **failure path**. | `DER` | SHOULD | An `alt` block for device offline / ack timeout → command `TIMED_OUT/FAILED` → clients told, the light state does not change. |
| SEQ-07 | Use **consistent participants and labelled messages**. | `DER` | SHOULD | Participant names match C2/C3 (§7). Messages carry protocol and key data (`deviceId`, `commandId`, `state: ON`). |
| SEQ-08 | Show an **event-driven notification**. | `DER` (FC-05) | COULD | e.g. `opt` "notify on state change" → Notification Service → APNs/FCM. |

**Reference participants (REC):** Homeowner · Mobile App · Web App (same user, also signed in) · API Gateway · Device Control Service · Core DB · IoT MQTT Broker · Smart Home Hub · Smart Light · Device State Service · Event Bus · Realtime Gateway · (optional) Notification Service.

### 5.6 Deployment diagram (DEP)

**Skills / tools:** cloud network design (VPC, subnets, load balancer, WAF, CDN); container orchestration (Kubernetes or managed containers); managed brokers and databases; home networking (NAT/firewall); zero-trust and TLS/mTLS; Mermaid `flowchart` with nested `subgraph`s or `C4Deployment`, or a PlantUML deployment diagram.

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| DEP-01 | Show the **hosting infrastructure**. | `SRC §3.A.3` | MUST | Cloud region → network (VPC) → compute (e.g. Kubernetes cluster / node groups) → where **each C2 container** runs → managed data stores. Static web hosting (CDN + object storage) for the Web App. |
| DEP-02 | Show the **message brokers** as deployed. | `SRC §3.A.3` | MUST | The IoT MQTT Broker is a managed endpoint reachable from homes (mTLS, port 8883). The Event Bus is in a private subnet. |
| DEP-03 | Show **network and security boundaries between the home network and the cloud**. | `SRC §3.A.3` | MUST | Labelled, nested zones at minimum: **Home LAN** (devices, hub, home router/NAT/firewall) · **Internet** · **Cloud edge / public subnet** (CDN, WAF, load balancer, API Gateway, MQTT endpoint) · **Private application subnet** (services) · **Private data subnet** (databases, cache). |
| DEP-04 | Annotate **connection security**. | `DER` | SHOULD | Hub → cloud is **outbound-only MQTT over TLS with X.509 client certs**. Clients → cloud is **HTTPS/WSS on 443**. Internal traffic is TLS. Secrets come from a secrets manager. |
| DEP-05 | Show the **client runtimes**. | `DER` | SHOULD | User mobile devices (iOS/Android) and browsers sit outside the cloud, connected over the Internet. |
| DEP-06 | Place the **external services** outside the cloud boundary. | `DER` | SHOULD | APNs/FCM, Identity Provider and (optional) Email/SMS appear as separate external nodes. |
| DEP-07 | Indicate **resilience**. | `DER` | COULD | Multi-AZ replicas for stateful stores, the broker and the service node groups. This feeds AI-02 (SPOF review). |
| DEP-08 | Indicate **observability**. | `DER` | COULD | A logging/metrics/tracing stack (e.g. OpenTelemetry → monitoring backend). |

### 5.7 Bonus: AI- and MCP-assisted design (AI)

**Skills / tools:** prompting an AI assistant for diagrams; MCP concepts (host, client, server, tools); configuring an MCP server in an AI host; critical review of AI output; architecture review techniques (SPOF, bottleneck, scalability, resilience).

| ID | Requirement | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| AI-01 | Use an AI assistant (ChatGPT, Claude or GitHub Copilot), **preferably connected to an MCP server** (e.g. Mermaid Chart MCP), to **generate, validate, render or modify** diagrams. | `SRC §3.B` | BONUS | At least one diagram was generated or modified with AI help, with the prompt recorded. At least one validate or render step went through an MCP tool call. |
| AI-02 | Use AI to **review** the diagrams for **missing components, bottlenecks and single points of failure**. | `SRC §3.B` | BONUS | A findings table: ID, finding, category (missing / bottleneck / SPOF), severity, decision (accepted/rejected/deferred + why), and the resulting change. Severity scale and decisions: `data-model.md` §5. |
| AI-03 | **Evolve** the architecture for **one new requirement**, either **offline local fallback** or **multi-home role-based access**. | `SRC §3.B` | BONUS | "v2" versions of every affected diagram, a before/after summary, and the list of changed elements. `REC` (§9 D-05): offline local fallback. |
| AI-04 | **Demonstrate the AI using external tools through MCP**, where supported. | `SRC §3.B` | BONUS | Evidence: MCP configuration (secrets redacted), transcript excerpts or screenshots of tool calls and their results. |
| AI-05 | **Validate AI output by hand**. | `DER` | SHOULD | Every AI-produced change was reviewed by a human. The notes record what was accepted, edited or rejected. |

**Evolution options for AI-03 (pick at least one):**

| Option | What changes | Affected diagrams |
|---|---|---|
| **Offline local fallback** (REC) | The hub runs a **Local Automation Engine** and a **Local Control API** (LAN, e.g. mDNS discovery + local HTTPS/WebSocket). Apps on the same LAN control devices directly when the cloud is unreachable. The hub queues state and events and **syncs on reconnect** (conflict rule: last-writer-wins or device-authoritative). Schedules and rules are cached on the hub. | C2 (hub internals or a new hub software system), C3 (if the dispatcher becomes connectivity-aware), SEQ (a new "cloud unreachable" `alt`), DEP (LAN-only path, hub runtime) |
| **Multi-home RBAC** | A user belongs to many homes with roles (Owner / Admin / Member / Guest), plus time-boxed guest access. Authorization moves to a policy component or service, and tokens carry home scoping. | C1 (new Guest persona), C2 (Access/Policy service), C3 (Authorization Checker → policy engine), SEQ (role check step) |

### 5.8 Deliverables (DEL)

| ID | Deliverable | Origin | Priority | Acceptance criteria |
|---|---|---|---|---|
| DEL-01 | **Diagram sources**: every text-based diagram file (`.mmd`, `.puml`, `.d2`, …). | `SRC §4` | MUST | 5 core sources exist (C1, C2, C3, SEQ, DEP), plus v2 sources if AI-03 is done. |
| DEL-02 | **Rendered versions or Markdown previews** of every source. | `SRC §4` | MUST | Meets GEN-02 for every DEL-01 file. |
| DEL-03 | **AI & MCP notes** (bonus) covering: **prompts used**, **AI-generated improvements**, **MCP setup/configuration**, **tools explored**, **limitations encountered**. | `SRC §4` | BONUS | `docs/ai-mcp-notes.md` has one section for each of the five topics, plus the AI-02 findings table and the AI-03 change summary. |
| DEL-04 | **README index** and render instructions. | `DER` | SHOULD | Meets GEN-08. |
| DEL-05 | **Architecture overview**: one Markdown page that walks through all diagrams with narratives and key decisions. | `DER` | SHOULD | `docs/architecture.md` embeds or links every diagram in C1 → C2 → C3 → SEQ → DEP order. |

---

## 6. Skills and tools

### 6.1 Skills matrix

| Area | Skills / knowledge needed | Used by |
|---|---|---|
| C4 model | Levels 1–3, element types (Person, Software System, Container, Component), boundaries, relationship labelling, notation and legend conventions | C1-*, C2-*, C3-*, GEN-04 |
| Diagram-as-Code | Mermaid (`C4Context`, `C4Container`, `C4Component`, `C4Deployment`, `sequenceDiagram`, `flowchart` + `subgraph`, `classDef` styling); alternatives: C4-PlantUML, D2, Structurizr DSL, Graphviz | GEN-01, all diagrams |
| IoT architecture | Hub/gateway pattern; MQTT (topics, QoS, retained messages, Last Will); device shadow/twin; local protocols (Zigbee, Z-Wave, Thread/Matter, Wi-Fi); command/ack; device provisioning | C1-03, C2-06, C3-02, SEQ-03, DEP-02 |
| Distributed backend design | Microservice decomposition; API gateway; event-driven pub/sub; async request-reply (`202` + callback/event); idempotency and correlation IDs; schedulers; real-time push (WebSocket/SSE) | C2-03..06, C3-*, SEQ-02..06 |
| Data | Choosing relational, time-series and key-value/cache stores; data ownership per service | C2-05, DEP-01 |
| Cloud and deployment | Regions/AZs, VPC and subnets, load balancer/WAF/CDN, Kubernetes or managed containers, managed brokers and DBs, NAT, multi-AZ high availability | DEP-* |
| Security | OAuth 2.0/OIDC and JWT; mTLS with X.509 device identity; TLS everywhere; outbound-only home connectivity; trust zones; RBAC; secrets management | C1-04, SEQ-02, DEP-03/04, AI-03 (RBAC) |
| Clients | Mobile push (APNs/FCM); SPA hosting; WebSocket client sessions; optimistic UI states | C2-01/02, SEQ-04/05, FC-05 |
| Architecture review | SPOF analysis, bottleneck identification, scalability and resilience patterns (retry, timeout, circuit breaker, queue buffering) | AI-02, DEP-07 |
| AI and MCP | Prompting for diagram generation and review; MCP host/client/server concepts; adding MCP servers to an AI host; judging AI output critically | AI-01..05, DEL-03 |
| Technical writing | Markdown, short diagram narratives, decision records | GEN-07, DEL-03..05 |

### 6.2 Tooling

Confirm versions at setup time and record them in `README.md`. The next process installs **only** the tools for the diagram language it chooses (§9 D-01).

| Tool | Purpose | Install / use (verify before relying on it) | Needed for |
|---|---|---|---|
| Node.js (LTS) + **@mermaid-js/mermaid-cli** (`mmdc`) | Render `.mmd` → SVG | Exact version pinned as a devDependency in `package.json`; `npm ci` (downloads a headless Chromium once); `python3 scripts/render.py [diagrams/<p>.mmd …]` wraps `node_modules/.bin/mmdc -i <src> -o rendered/<p>.svg` and stamps the source hash | GEN-02, GEN-05 |
| Python 3.8+ (standard library) | The quality gate and the check-first contract tests | `python3 scripts/verify.py [--complete [--bonus]]`; `python3 -m unittest tests.<module>` | GEN-*, every contract |
| GitHub Spec Kit (`specify` CLI) + `task-pipeline` workflow | Spec-driven workflow: constitution → spec → plan → tasks; bounded task plans run in lanes with gate, review and sign-off | `.claude/skills/speckit-*`; `plans/TASK-nn-*.md`; `pipeline/task-pipeline.args.json` (see `CONTRIBUTING.md`) | Process |
| GitHub / VS Code Markdown preview | Native Mermaid rendering in ` ```mermaid ` blocks | VS Code may need a Mermaid preview extension | GEN-02, DEL-02/05 |
| PlantUML + C4-PlantUML *(only if PlantUML is chosen)* | Render `.puml` | Java + Graphviz; `java -jar plantuml.jar -tsvg file.puml`; C4 via `!include <C4/C4_Container>` (bundled stdlib) | Alternative for C1–C3 / DEP |
| D2 *(only if chosen)* | Render `.d2` | `d2 input.d2 output.svg` | Alternative |
| AI assistant | Generate, review and evolve diagrams | Claude (Claude Code / Claude Desktop), ChatGPT or GitHub Copilot | AI-01..03 |
| MCP server for diagrams | Let the AI validate, render or edit diagrams through tool calls | **Mermaid Chart MCP** (named in the brief) or another Mermaid/diagram MCP server. Get the install and config steps from the provider's current docs. In Claude Code: `claude mcp add …` or a project `.mcp.json` | AI-01, AI-04 |
| Git | Version the sources, renders and notes | — | All |

---

## 7. Reference element catalogue (canonical names)

All diagrams use these names (GEN-03). The next process may refine the list. If it does, it updates this table in the same change. Technologies are `REC` examples, not mandates.

| Key | Canonical name | Kind | Technology (REC example) | Appears in |
|---|---|---|---|---|
| P-OWN | Homeowner | Person | — | C1, C2, SEQ |
| P-MEM | Household Member | Person | — | C1, C2 |
| S-SHP | Smart Home Platform | Software System (in scope) | — | C1 (boundary in C2) |
| X-HUB | Smart Home Hub | External system (home LAN) | Embedded Linux gateway, MQTT client | C1, C2, C3, SEQ, DEP |
| X-DEV | Smart Devices (Lights, Thermostats, Switches) | External system (home LAN) | Zigbee / Z-Wave / Thread-Matter / Wi-Fi | C1, C2, SEQ (as **Smart Light**), DEP |
| X-IDP | Identity Provider | External system | OIDC (e.g. Auth0, Cognito, Keycloak) | C1, C2, DEP |
| X-PUSH | Push Notification Services | External system | APNs, FCM | C1, C2, DEP |
| X-MSG | Email/SMS Gateway *(optional)* | External system | e.g. SES / Twilio | C1, C2, DEP |
| C-MOB | Mobile App | Container | iOS/Android (React Native or Flutter) | C2, SEQ, DEP |
| C-WEB | Web App | Container | React SPA via CDN | C2, SEQ, DEP |
| C-GW | API Gateway | Container | Managed API gateway / Kong / Envoy | C2, C3, SEQ, DEP |
| C-RT | Realtime Gateway | Container | WebSocket service (Node.js/Go) | C2, SEQ, DEP |
| C-USR | User & Home Service | Container | REST service | C2, DEP |
| C-REG | Device Registry Service | Container | REST service (inventory, provisioning, capabilities) | C2, C3, DEP |
| C-CMD | Device Control Service | Container (**C3 target**) | REST + MQTT publisher | C2, C3, SEQ, DEP |
| C-STA | Device State Service | Container | Event consumer; device shadow + history | C2, SEQ, DEP |
| C-AUT | Automation & Scheduling Engine | Container | Rule engine + scheduler | C2, DEP |
| C-NOT | Notification Service | Container | Event consumer → APNs/FCM | C2, SEQ (opt), DEP |
| B-MQTT | IoT MQTT Broker | Container (broker) | Managed MQTT (e.g. AWS IoT Core / EMQX / HiveMQ) | C2, C3, SEQ, DEP |
| B-BUS | Event Bus | Container (broker) | Kafka / RabbitMQ / NATS | C2, C3, SEQ, DEP |
| D-SQL | Core DB | Container (DB) | PostgreSQL (users, homes, devices, rules, commands) | C2, C3, SEQ, DEP |
| D-TS | Telemetry DB | Container (DB) | TimescaleDB / InfluxDB | C2, DEP |
| D-KV | State Cache | Container (DB) | Redis (current device state, WebSocket session registry) | C2, DEP |

**MQTT topic convention (REC):** `homes/{homeId}/devices/{deviceId}/commands` (cloud → hub) and `homes/{homeId}/devices/{deviceId}/state` (hub → cloud).
**Domain events (REC):** `DeviceCommandRequested`, `DeviceCommandAcknowledged`, `DeviceCommandFailed`, `DeviceStateChanged`.

---

## 8. Recommended repository layout

```text
.
├── assignment.md                       # this spec
├── README.md                           # DEL-04: index, render instructions, tool versions
├── CONTRIBUTING.md, CLAUDE.md          # SDD workflow rules and agent orientation
├── Assignment Architectural Workshop on Technical Diagrams (1).docx   # source (unchanged)
├── .specify/memory/constitution.md     # Spec Kit constitution
├── specs/001-smart-home-architecture/  # spec, plan, research, data model, contracts, quickstart, tasks
├── plans/                              # _status.md + bounded task plans TASK-01..TASK-09
├── pipeline/task-pipeline.args.json    # args for the task-pipeline workflow
├── diagrams/                           # DEL-01: sources only
│   ├── c4/
│   │   ├── c1-context.mmd
│   │   ├── c2-container.mmd
│   │   └── c3-component-device-control.mmd
│   ├── sequence/
│   │   └── seq-switch-on-light.mmd
│   ├── deployment/
│   │   └── deployment.mmd
│   └── v2/                             # AI-03 evolved diagrams (bonus)
│       └── *.mmd
├── rendered/                           # DEL-02: SVGs mirroring diagrams/ paths, hash-stamped
├── docs/
│   ├── views/                          # DEL-02: one preview page per source, mirroring diagrams/ paths
│   ├── architecture.md                 # DEL-05: overview C1 → C2 → C3 → SEQ → DEP
│   ├── ai-mcp-notes.md                 # DEL-03 (bonus)
│   └── evidence/                       # AI-04 evidence (bonus)
├── tests/                              # check-first contract tests (unittest)
├── logs/ai-interactions.jsonl          # AI interaction log (source for DEL-03 "Prompts used")
└── scripts/
    ├── verify.py                       # the quality gate
    └── render.py                       # GEN-05: renders sources into rendered/ with a source-hash stamp
```

Naming: lowercase kebab-case. Paths mirror each other: `diagrams/<p>.mmd` → `rendered/<p>.svg` → `docs/views/<p>.md` (e.g. `diagrams/v2/c2-container.mmd` → `rendered/v2/c2-container.svg`). This keeps v1 and v2 apart and lets parallel task lanes write disjoint files.

---

## 9. Decisions and defaults

| ID | Decision | Choice (default) | Rationale |
|---|---|---|---|
| D-01 | Primary diagram language | **Mermaid** for every diagram. Fall back to **C4-PlantUML** for C1–C3 only if Mermaid's C4 layout becomes unreadable. | Renders natively on GitHub. Matches the Mermaid Chart MCP named in the bonus. Mermaid's C4 support is marked experimental, so layout control is limited (`UpdateLayoutConfig`, element order). |
| D-02 | C3 target service | **Device Control Service** | It is on the critical path of the sequence diagram, so C3 and SEQ reinforce each other. |
| D-03 | Deployment notation | Mermaid `flowchart` with nested `subgraph`s as trust zones (`C4Deployment` also acceptable) | Nested zones show security boundaries most clearly (DEP-03). |
| D-04 | Preview format | **Both**: SVG in `rendered/` **and** a ` ```mermaid ` block in each `docs/views/<p>.md` preview page, an exact copy of the source that the gate checks (contract G-7). `docs/architecture.md` embeds the renders and links the preview pages. | The source allows either. Both cover offline viewing and GitHub viewing. One checked copy per source cannot go stale unnoticed. |
| D-05 | AI-03 evolution topic | **Offline local fallback** (multi-home RBAC is COULD) | It touches C2, SEQ and DEP, so it shows real architectural change and resilience thinking. |
| D-06 | Real-time channel | WebSocket through the Realtime Gateway. Push notification when the app is in the background. | A common, well-understood pattern for multi-client fan-out (FC-02). |
| D-07 | Device connectivity | Hub-based, outbound-only MQTT over TLS with mTLS | Supports remote control (FC-04) with no inbound ports on the home network (DEP-03/04). |
| D-08 | Meaning of "Class (C4)" | C4 Level 4 (Code), which in C4 is usually class diagrams. **Excluded.** | Matches the source (`§3.A.1`). |
| D-09 | Cloud vendor | Vendor-neutral labels, with an illustrative vendor in parentheses | No vendor is mandated (OOS-12). |

---

## 10. Open questions (non-blocking; defaults apply)

| ID | Question | Default until answered |
|---|---|---|
| Q-01 | Submission format: repo link, zip, or a live workshop walkthrough or presentation? | A Git repo with a README index. The narratives in `docs/architecture.md` support a walkthrough. |
| Q-02 | Evaluation rubric and weighting? | Treat §12 as the rubric. Core (Section A) before bonus (Section B). |
| Q-03 | Deadline? | Not stated. Follow the §11 order so a partial submission still covers all MUSTs. |
| Q-04 | Is a specific MCP server mandated? | No. The source says "preferably" and gives Mermaid Chart MCP as an example. |
| Q-05 | Are both rendered images **and** Markdown previews required? | The source says "or". This spec delivers both (D-04). |

---

## 11. Execution plan for the next process

Work in this order. Each work package (WP) closes the IDs it lists. All core work (WP-0 to WP-7) comes before any bonus work.

> **Execution:** these WPs are carried out as the Spec Kit tasks in `specs/001-smart-home-architecture/tasks.md` and the bounded task plans in `plans/`. Mapping: WP-0/WP-1 → TASK-01; WP-2, WP-3 → TASK-02; WP-5 → TASK-03; WP-4 → TASK-04; WP-6 → TASK-05; WP-7 → TASK-06 (each story task also renders and previews its own views); WP-8, WP-9 → TASK-07; WP-10 → TASK-08; WP-11, WP-12 → TASK-09. Process rules are in `CONTRIBUTING.md`.

| WP | Work | Closes | Depends on | Output |
|---|---|---|---|---|
| WP-0 | Install and verify the renderer; create the folder layout (§8) and `scripts/render.sh` | GEN-05 (setup) | — | Working `mmdc`, empty structure |
| WP-1 | Freeze the element catalogue (§7) | GEN-03 | WP-0 | §7 confirmed or updated |
| WP-2 | Author C1 Context | C1-01..06 | WP-1 | `diagrams/c4/c1-context.mmd` |
| WP-3 | Author C2 Container | C2-01..09 | WP-2 | `diagrams/c4/c2-container.mmd` |
| WP-4 | Author C3 Component (Device Control) | C3-01..05 | WP-3 | `diagrams/c4/c3-component-device-control.mmd` |
| WP-5 | Author the Sequence diagram | SEQ-01..08 | WP-3, WP-4 | `diagrams/sequence/seq-switch-on-light.mmd` |
| WP-6 | Author the Deployment diagram | DEP-01..08 | WP-3 | `diagrams/deployment/deployment.mmd` |
| WP-7 | Render everything; write previews, narratives, architecture overview and README | GEN-02/04/06/07/08/09, DEL-01/02/04/05 | WP-2..6 | `rendered/*.svg`, `docs/architecture.md`, `README.md` |
| WP-8 | *(Bonus)* Configure the MCP server; use AI to generate, validate or render at least one diagram | AI-01, AI-04 | WP-7 | MCP config (redacted), evidence |
| WP-9 | *(Bonus)* AI review for missing components, bottlenecks and SPOFs; apply accepted fixes and re-render | AI-02, AI-05 | WP-7 | Findings table, updated diagrams |
| WP-10 | *(Bonus)* Evolve for offline local fallback (v2) | AI-03 | WP-9 | `diagrams/v2/*`, before/after summary |
| WP-11 | *(Bonus)* Write the AI & MCP notes | DEL-03 | WP-8..10 | `docs/ai-mcp-notes.md` |
| WP-12 | Final QA against §12; fix any gaps | All | All | Checklist fully ticked |

---

## 12. Definition of Done

### Core (must all pass)

- [ ] Every diagram is text-based and committed (GEN-01, DEL-01).
- [ ] C1 shows the system boundary, users, hub/devices and external services (C1-01..04).
- [ ] C2 shows Mobile App, Web App, API Gateway, backend services covering FC-01..05, databases and message broker(s) (C2-01..06).
- [ ] C3 decomposes exactly one core service into 5 or more components inside its boundary, consistent with C2 (C3-01..03).
- [ ] No C4 Level 4 / class diagram exists (OOS-02).
- [ ] The sequence diagram covers command processing, device communication, and real-time confirmation to **both** Mobile and Web clients (SEQ-01..04).
- [ ] The deployment diagram shows hosting, the brokers, and labelled home ↔ cloud network/security boundaries (DEP-01..03).
- [ ] Every source has a rendered SVG/PNG and/or a Markdown preview (GEN-02, DEL-02).
- [ ] Every source renders without errors with the documented command (GEN-05).
- [ ] The §2.1 coverage matrix holds when checked against the actual diagrams.
- [ ] No application code was written (OOS-01).

### Quality (should pass)

- [ ] Names match the §7 catalogue in every diagram (GEN-03).
- [ ] Relationships are labelled, with protocols from C2 down (GEN-04, C2-07).
- [ ] Each diagram has a narrative; the README indexes everything (GEN-07, GEN-08, DEL-04, DEL-05).
- [ ] The sequence diagram shows async acceptance and a failure path (SEQ-05, SEQ-06).
- [ ] The deployment diagram annotates connection security and places externals correctly (DEP-04..06).

### Bonus

- [ ] AI used to generate, validate, render or modify a diagram, with prompts recorded (AI-01).
- [ ] An MCP tool interaction is shown with config and evidence (AI-04).
- [ ] An AI review findings table exists with decisions and the resulting changes (AI-02, AI-05).
- [ ] An evolved v2 architecture exists for offline fallback or multi-home RBAC, with a before/after summary (AI-03).
- [ ] `docs/ai-mcp-notes.md` covers prompts, improvements, MCP setup, tools explored and limitations (DEL-03).

---

## 13. Source traceability

Each section of the source `.docx` maps to the requirement IDs in this spec.

| Source section | Content (paraphrased) | Requirement IDs |
|---|---|---|
| §1 Objective | Design and document a Smart Home Automation System for Mobile and Web using Diagram-as-Code | OBJ-1, OBJ-2, GEN-01 |
| §1 Objective | Explore AI and MCP for generating, validating, reviewing and refining diagrams and docs | OBJ-3, AI-01..05 |
| §1 Objective | No application implementation required | OBJ-4, OOS-01 |
| §2 Problem Statement | Control lights, thermostats and switches via mobile and web | FC-01 |
| §2 Problem Statement | Real-time device status across clients | FC-02 |
| §2 Problem Statement | Schedules and automation rules | FC-03 |
| §2 Problem Statement | Remote control | FC-04 |
| §2 Problem Statement | Notifications on device events | FC-05 |
| §3.A | Use a text-based tool (Mermaid, PlantUML, D2, Graphviz or similar) | GEN-01, D-01 |
| §3.A.1 C4 – Context | System boundaries, users, smart devices/hubs, external services | C1-01..06 |
| §3.A.1 C4 – Container | Mobile app, web app, API gateway, backend services, databases, message brokers | C2-01..09 |
| §3.A.1 C4 – Component | Internals of one core backend service (e.g. Device Control or Automation Engine) | C3-01..05, D-02 |
| §3.A.1 C4 – Class | Excluded | OOS-02, D-08 |
| §3.A.2 Sequence | Switch ON a smart light, end to end: command processing, device communication, real-time confirmation to both clients | SEQ-01..08 |
| §3.A.3 Deployment | Hosting infrastructure, message brokers, home ↔ cloud network/security boundaries | DEP-01..08 |
| §3.B Bonus | AI assistant, preferably with an MCP server, to generate, validate, render or modify diagrams | AI-01 |
| §3.B Bonus | Review for missing components, bottlenecks, SPOFs | AI-02 |
| §3.B Bonus | Evolve for a new requirement (offline local fallback or multi-home RBAC) | AI-03, D-05 |
| §3.B Bonus | Demonstrate AI ↔ external tools through MCP | AI-04 |
| §4 Deliverables | Diagram sources and rendered versions or Markdown previews | DEL-01, DEL-02, GEN-02 |
| §4 Deliverables | AI & MCP notes: prompts, improvements, MCP setup, tools explored, limitations | DEL-03 |

---

## 14. Glossary

| Term | Meaning |
|---|---|
| **C4 model** | Simon Brown's hierarchical architecture diagrams: Context (L1), Container (L2), Component (L3), Code (L4). |
| **Container (C4)** | A separately deployable or runnable unit, such as an app, service, database or broker. Not necessarily a Docker container. |
| **Diagram-as-Code (DaC)** | Diagrams defined in a text DSL, version-controlled and rendered by tools. |
| **MCP** | Model Context Protocol, an open protocol that lets AI assistants call external tools and data sources through MCP servers. |
| **MQTT** | A lightweight publish/subscribe messaging protocol widely used for IoT devices. |
| **mTLS** | Mutual TLS: client and server both authenticate with certificates. Used here for hub identity. |
| **Smart Home Hub** | An on-premise gateway that bridges local device protocols to the cloud. |
| **Device shadow / twin** | The cloud-side record of a device's reported and desired state. |
| **SPOF** | Single point of failure: a component whose failure takes down a capability. |
| **Offline local fallback** | Local control and automation on the home LAN that keeps working when the cloud is unreachable. |
| **RBAC** | Role-based access control. |
