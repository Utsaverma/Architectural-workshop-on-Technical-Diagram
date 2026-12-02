# Smart Home Platform: architecture overview

This page walks through the five core views of the Smart Home Platform in C4 order: System Context (C1), Containers (C2), Components of the Device Control Service (C3), the "switch ON a smart light" sequence, and the deployment. Each section gives a short narrative, the reference render, and links to the view's preview page and Mermaid source. The page column scales the larger renders down, so each section also links its full-size SVG, where the labels read at 100 percent. The preview pages hold the full narrative and the checked Mermaid copy of each source (§9 D-04), so this page has no Mermaid blocks of its own.

Requirements come from [`assignment.md`](../assignment.md). Element names come from the catalogue in [`data-model.md`](../specs/001-smart-home-architecture/data-model.md) §1, so the same element has the same name in every view. The renders were made by the pinned `mmdc` (see the [README](../README.md)); a live Mermaid preview may lay labels out differently.

| # | View | Question it answers | Preview | Source |
|---|---|---|---|---|
| 1 | C1 System Context | Who uses the platform, and what does it depend on? | [c1-context.md](views/c4/c1-context.md) | [c1-context.mmd](../diagrams/c4/c1-context.mmd) |
| 2 | C2 Container | Which apps, services, brokers and stores make up the platform? | [c2-container.md](views/c4/c2-container.md) | [c2-container.mmd](../diagrams/c4/c2-container.mmd) |
| 3 | C3 Component | How does the Device Control Service handle a command? | [c3-component-device-control.md](views/c4/c3-component-device-control.md) | [c3-component-device-control.mmd](../diagrams/c4/c3-component-device-control.mmd) |
| 4 | Sequence | What happens, end to end, when a user switches a light ON? | [seq-switch-on-light.md](views/sequence/seq-switch-on-light.md) | [seq-switch-on-light.mmd](../diagrams/sequence/seq-switch-on-light.mmd) |
| 5 | Deployment | Where does everything run, and where are the trust boundaries? | [deployment.md](views/deployment/deployment.md) | [deployment.mmd](../diagrams/deployment/deployment.mmd) |

## 1. C1 System Context

- **Scope:** the Smart Home Platform (the mobile and web apps and their cloud backend) is one software system, drawn with no internals (C1-01, C1-06).
- **Users:** the Homeowner and the Household Member control devices and watch live status through the mobile and web apps, at home or remotely over the internet. The Homeowner also manages schedules and rules (C1-02).
- **Home side:** the Smart Home Hub sits on the home network and drives the Smart Devices (Lights, Thermostats, Switches). The platform sends device commands to the hub and receives device state over the hub's outbound link (C1-03).
- **External services:** the Identity Provider signs users in, and Push Notification Services (APNs, FCM) deliver alerts on device events (C1-04). Every arrow says what flows; protocols start at the Container level (C1-05).

![C1 System Context diagram of the Smart Home Platform](../rendered/c4/c1-context.svg)

Preview: [docs/views/c4/c1-context.md](views/c4/c1-context.md). Source: [diagrams/c4/c1-context.mmd](../diagrams/c4/c1-context.mmd). Full size: [open the full-size SVG](../rendered/c4/c1-context.svg) to read its labels.

## 2. C2 Container

- **Scope:** the Smart Home Platform boundary opens into 15 containers: the Mobile App and Web App, the API Gateway, seven services, two message brokers and three data stores. Every container shows its technology and every arrow its protocol (C2-01..C2-09).
- **Control (FC-01, FC-04):** the apps sign in at the Identity Provider (OIDC) and call the API Gateway over HTTPS/REST with a JWT. The gateway routes commands to the Device Control Service, which looks the device up in the Device Registry Service, records the command in the Core DB and publishes it to the IoT MQTT Broker. The Smart Home Hub holds an outbound MQTT/TLS link (8883, mTLS) to the broker.
- **Real-time status (FC-02):** the broker forwards state reports to the Device State Service, which updates the State Cache and the Telemetry DB and publishes `DeviceStateChanged` on the Event Bus. The Realtime Gateway pushes the change to both apps over WSS.
- **Schedules and notifications (FC-03, FC-05):** the Automation & Scheduling Engine keeps its rules in the Core DB, takes triggers from the Event Bus and issues commands through the Device Control Service. The Notification Service turns device events into alerts sent through Push Notification Services.
- **Key choices:** two brokers, a device-facing IoT MQTT Broker and an internal Event Bus (C2-06); the API Gateway is the only entry for app HTTP calls (C2-03); the Core DB is one PostgreSQL with a schema per owning service (C2-05).

![C2 Container diagram of the Smart Home Platform](../rendered/c4/c2-container.svg)

Preview: [docs/views/c4/c2-container.md](views/c4/c2-container.md). Source: [diagrams/c4/c2-container.mmd](../diagrams/c4/c2-container.mmd). Full size: [open the full-size SVG](../rendered/c4/c2-container.svg) to read its labels.

## 3. C3 Component: Device Control Service

- **Scope:** the one Component view decomposes the Device Control Service (§9 D-02) into ten components. The five containers it uses (API Gateway, Device Registry Service, Core DB, IoT MQTT Broker, Event Bus) sit outside the boundary under their C2 names (C3-01..C3-03).
- **Command path (C3-04):** the Command API Controller takes the request with its idempotency key and correlation ID, looks the device up through the Device Registry Client, then (1) authorizes and (2) validates; a failed check answers 403 or 422 and stores nothing. (3) The Command Tracker records the command as `PENDING` with a new `commandId` through the Command Repository, and the controller answers 202. (4–5) The Command Dispatcher publishes it on `homes/{homeId}/devices/{deviceId}/commands` over MQTT/TLS, QoS 1.
- **Outcome:** (6) the Device Response Consumer matches the hub's state report by `commandId`, and (7) the tracker marks the command `ACKED`, or `FAILED` on a device error. With no ack by the deadline, the Timeout & Retry Handler retries with the same `commandId` and then marks it `TIMED_OUT`. (8–9) The Domain Event Publisher publishes `DeviceCommandAcknowledged` or `DeviceCommandFailed` on the Event Bus.
- **Reliability (C3-05):** idempotency key, `commandId`, correlation ID, and an MQTT message expiry equal to the ack timeout appear in the labels.

![C3 Component diagram of the Device Control Service](../rendered/c4/c3-component-device-control.svg)

Preview: [docs/views/c4/c3-component-device-control.md](views/c4/c3-component-device-control.md). Source: [diagrams/c4/c3-component-device-control.mmd](../diagrams/c4/c3-component-device-control.mmd). Full size: [open the full-size SVG](../rendered/c4/c3-component-device-control.svg) to read its labels.

## 4. Sequence: switch ON a smart light

- **Acceptance (SEQ-01, SEQ-02, SEQ-05):** the Homeowner taps Switch ON in the Mobile App, which sends the command over HTTPS with a JWT. The API Gateway validates the token; the Device Control Service authorizes the user, validates the command, stores it in the Core DB as `PENDING` and answers `202 Accepted {commandId}`. The app shows the light as pending, not ON.
- **Device round trip (SEQ-03):** the command goes over MQTT (QoS 1, TLS) through the IoT MQTT Broker to the Smart Home Hub, on the hub's outbound mTLS link, and the hub switches the Smart Light ON over Zigbee. The light's report comes back on the state topic.
- **Confirmation on both clients (SEQ-04):** the Device Control Service marks the command `ACKED` and publishes `DeviceCommandAcknowledged`. The Device State Service publishes `DeviceStateChanged` on the Event Bus, and the Realtime Gateway pushes the ON state over WSS to **both** the Mobile App and the Web App (`par`).
- **Failure and notification (SEQ-06, SEQ-08):** in the `alt` branch the hub is offline, no ack arrives before the timeout, the command ends `TIMED_OUT`, `DeviceCommandFailed` is published, and both clients are told; the light does not change. An `opt` block sends a push through the Notification Service and Push Notification Services.

![Sequence diagram: switch ON a smart light](../rendered/sequence/seq-switch-on-light.svg)

Preview: [docs/views/sequence/seq-switch-on-light.md](views/sequence/seq-switch-on-light.md). Source: [diagrams/sequence/seq-switch-on-light.mmd](../diagrams/sequence/seq-switch-on-light.mmd). Full size: [open the full-size SVG](../rendered/sequence/seq-switch-on-light.svg) to read its labels.

## 5. Deployment

- **Hosting (DEP-01, DEP-02):** one cloud region (illustrative: AWS eu-west-1) holds a VPC across three Availability Zones. The public subnet holds the CDN, Static Web Hosting, WAF, Load Balancer, API Gateway and the IoT MQTT Broker endpoint (8883). The private application subnet holds the Kubernetes Cluster, which runs the seven services, and the Event Bus. The private data subnet holds the Core DB, Telemetry DB and State Cache.
- **Trust boundaries (DEP-03, DEP-05, DEP-06):** the Home LAN sits behind the Home Router / Firewall's NAT with no inbound ports. The User Mobile Device and Web Browser are on the untrusted Internet. The Identity Provider, Push Notification Services and the optional Email/SMS Gateway sit outside the cloud boundary.
- **Connection security (DEP-04):** the Smart Home Hub dials out to the IoT MQTT Broker over MQTT on TLS, port 8883, outbound-only, with mTLS and an X.509 device certificate. Clients use HTTPS and WSS on 443 through the WAF and Load Balancer. Internal hops use TLS, and services get their credentials from the Secrets Manager.
- **Resilience and observability (DEP-07, DEP-08):** data stores, brokers, the API Gateway and node groups are marked Multi-AZ, every service runs at least two replicas, and the services send metrics, logs and traces to the Observability Stack over OTLP.

![Deployment diagram: trust zones, placement and connection security](../rendered/deployment/deployment.svg)

Preview: [docs/views/deployment/deployment.md](views/deployment/deployment.md). Source: [diagrams/deployment/deployment.mmd](../diagrams/deployment/deployment.mmd). Full size: [open the full-size SVG](../rendered/deployment/deployment.svg) to read its labels.

## Capability coverage

The five views together cover every capability of `assignment.md` §2.1. [`tests/test_coverage.py`](../tests/test_coverage.py) checks each ticked cell against the sources, as listed in [contracts](../specs/001-smart-home-architecture/contracts/diagram-contracts.md) §7.

| Capability | C1 | C2 | C3 | Sequence | Deployment |
|---|---|---|---|---|---|
| FC-01 Control devices | users → platform ↔ hub → devices | apps → API Gateway → Device Control Service → IoT MQTT Broker ↔ hub | API Gateway → Command API Controller; Command Dispatcher → IoT MQTT Broker | tap → command → hub → Smart Light | apps on client devices, services in the application subnet, hub and devices in the Home LAN |
| FC-02 Real-time status | platform ↔ hub (device state) | Device State Service, Event Bus, Realtime Gateway ↔ both apps | Domain Event Publisher → Event Bus | WSS push to the Mobile App **and** the Web App | Realtime Gateway, Device State Service, Event Bus in the application subnet |
| FC-03 Schedules & rules | — | Automation & Scheduling Engine → Device Control Service | — | — | Automation & Scheduling Engine in the application subnet |
| FC-04 Remote control | users reach the platform over the internet | API Gateway is the entry for both apps | — | Mobile App → API Gateway; IoT MQTT Broker → hub | Home LAN, Internet and cloud edge zones; outbound hub link |
| FC-05 Notifications | platform → Push Notification Services | Event Bus → Notification Service → Push Notification Services | — | optional `opt` block (SEQ-08) | Notification Service inside, Push Notification Services outside the cloud |

## Key decisions

The defaults of `assignment.md` §9, and where each one shows in the views.

| ID | Decision | Where it shows |
|---|---|---|
| D-01 | Mermaid for every diagram; C4-PlantUML for C1–C3 only if Mermaid's C4 layout becomes unreadable. | All five sources are Mermaid (`.mmd`) and render with the pinned `mmdc`; no PlantUML fallback is used. The experimental Mermaid C4 layout is steered with `UpdateRelStyle` label offsets and `UpdateLayoutConfig` in C1, C2 and C3. |
| D-02 | The C3 target is the Device Control Service. | Section 3 decomposes it. It is on the critical path of the sequence diagram, so the C3 command path and the sequence messages tell the same story. |
| D-03 | The deployment view is a Mermaid `flowchart` with nested `subgraph`s as trust zones. | Section 5: Home LAN, Internet (client devices), cloud edge / public subnet, private application subnet, private data subnet and external services are nested zones. |
| D-04 | Previews are both an SVG in `rendered/` and a ` ```mermaid ` block in each `docs/views/` page. | Every view has a hash-stamped render and a preview page with an exact Mermaid copy of its source, both checked by the gate (G-6, G-7). This page embeds the renders and links the previews, with no Mermaid copies. |
| D-05 | The AI-03 evolution topic is the offline local fallback. | Not part of the core views. The v2 views for it are bonus work (TASK-08, `data-model.md` §2). |
| D-06 | The real-time channel is WebSocket through the Realtime Gateway, with a push notification when the app is in the background. | C2: Realtime Gateway → Mobile App and Web App over WSS, and Notification Service → Push Notification Services. Sequence: the WSS fan-out to both clients. |
| D-07 | Device connectivity is hub-based, outbound-only MQTT over TLS with mTLS. | C1: the hub's outbound link. C2: `MQTT/TLS 8883, mTLS (hub-initiated)`. Deployment: the hub link leaves the Home LAN through NAT with no inbound ports. |
| D-08 | "Class (C4)" means C4 Level 4 (Code), which is excluded. | No class or Level 4 diagram exists; the gate's scope check (G-9) rejects `classDiagram` sources. |
| D-09 | Labels stay vendor-neutral, with illustrative vendors in parentheses. | For example `Managed MQTT (e.g. AWS IoT Core / EMQX / HiveMQ)` in C2 and `Cloud region (illustrative: AWS eu-west-1)` in the deployment view. |
