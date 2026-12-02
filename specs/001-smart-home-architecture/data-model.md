# Data Model: Smart Home Automation Architecture Package

Phase 1 output. The "data" of this feature is the **architecture vocabulary** the views share. §1 is the **element catalogue**. It is machine-read by `tests/helpers.py`, so keep the table shapes, the column order and the backtick-wrapped aliases unchanged. Changing an entry is a spec change (Constitution IV).

Alias rules (checked by `tests/test_consistency.py`):

- An alias is a Mermaid identifier (`[A-Za-z][A-Za-z0-9]*`), unique across the whole catalogue.
- Wherever a view declares an element with a catalogue alias, its label MUST be the canonical name:
  - C4 element: the label argument equals the name, e.g. `Container(deviceControl, "Device Control Service", ...)`.
  - Sequence participant or actor: the `as` text equals the name, e.g. `participant mobile as Mobile App`.
  - Flowchart node: the label's first line (text before the first `<br>`, `<br/>` or newline) equals the name, e.g. `deviceControl["Device Control Service<br/>[Kubernetes Deployment]"]`.
- A view MAY declare a non-catalogue element only for local detail, such as a zone, a note or a sub-node, and its alias MUST NOT collide with a catalogue alias.

## 1. Element catalogue

### 1.1 People and systems (C1 and up)

| Key | Alias | Canonical name | Kind | Technology (REC) | Views |
|---|---|---|---|---|---|
| P-OWN | `owner` | Homeowner | Person | — | C1, C2, SEQ |
| P-MEM | `member` | Household Member | Person | — | C1, C2 |
| S-SHP | `smartHome` | Smart Home Platform | Software System | — | C1, C2 (boundary), C3 |
| X-HUB | `hub` | Smart Home Hub | External system | Embedded Linux gateway, MQTT client | C1, C2, C3, SEQ, DEP |
| X-DEV | `devices` | Smart Devices (Lights, Thermostats, Switches) | External system | Zigbee / Z-Wave / Thread-Matter / Wi-Fi | C1, C2, DEP |
| X-LIGHT | `light` | Smart Light | External device (instance of X-DEV) | Zigbee bulb | SEQ |
| X-IDP | `idp` | Identity Provider | External system | OIDC (e.g. Auth0, Cognito, Keycloak) | C1, C2, DEP |
| X-PUSH | `push` | Push Notification Services | External system | APNs, FCM | C1, C2, SEQ (opt), DEP |
| X-MSG | `msgGateway` | Email/SMS Gateway | External system (optional) | e.g. SES / Twilio | C1, C2, DEP |

### 1.2 Containers (C2 and up)

| Key | Alias | Canonical name | Kind | Technology (REC) | Views |
|---|---|---|---|---|---|
| C-MOB | `mobile` | Mobile App | Container | iOS/Android (React Native or Flutter) | C2, SEQ, DEP |
| C-WEB | `web` | Web App | Container | React SPA via CDN | C2, SEQ, DEP |
| C-GW | `apiGateway` | API Gateway | Container | Managed API gateway / Kong / Envoy | C2, C3, SEQ, DEP |
| C-RT | `realtime` | Realtime Gateway | Container | WebSocket service (Node.js/Go) | C2, SEQ, DEP |
| C-USR | `userHome` | User & Home Service | Container | REST service | C2, DEP |
| C-REG | `registry` | Device Registry Service | Container | REST service (inventory, provisioning, capabilities) | C2, C3, DEP |
| C-CMD | `deviceControl` | Device Control Service | Container (C3 target) | REST + MQTT publisher | C2, C3, SEQ, DEP |
| C-STA | `deviceState` | Device State Service | Container | Event consumer; device shadow + history | C2, SEQ, DEP |
| C-AUT | `automation` | Automation & Scheduling Engine | Container | Rule engine + scheduler | C2, DEP |
| C-NOT | `notification` | Notification Service | Container | Event consumer → APNs/FCM | C2, SEQ (opt), DEP |
| B-MQTT | `mqttBroker` | IoT MQTT Broker | Container (broker) | Managed MQTT (e.g. AWS IoT Core / EMQX / HiveMQ) | C2, C3, SEQ, DEP |
| B-BUS | `eventBus` | Event Bus | Container (broker) | Kafka / RabbitMQ / NATS | C2, C3, SEQ, DEP |
| D-SQL | `coreDb` | Core DB | Container (DB) | PostgreSQL | C2, C3, SEQ, DEP |
| D-TS | `telemetryDb` | Telemetry DB | Container (DB) | TimescaleDB / InfluxDB | C2, DEP |
| D-KV | `stateCache` | State Cache | Container (DB) | Redis | C2, DEP |

### 1.3 Components of the Device Control Service (C3)

| Key | Alias | Canonical name | Kind | Technology (REC) | Views |
|---|---|---|---|---|---|
| K-API | `cmdApi` | Command API Controller | Component | REST controller | C3 |
| K-AUTHZ | `authz` | Authorization Checker | Component | Policy check (user ↔ home ↔ device) | C3 |
| K-VAL | `cmdValidator` | Command Validator | Component | Capability + schema validation | C3 |
| K-REGC | `registryClient` | Device Registry Client | Component | HTTP client | C3 |
| K-DISP | `dispatcher` | Command Dispatcher | Component | MQTT publisher (QoS 1) | C3 |
| K-RESP | `responseConsumer` | Device Response Consumer | Component | MQTT subscriber (ack/state) | C3 |
| K-TRK | `tracker` | Command Tracker | Component | State machine (§4) | C3 |
| K-TMO | `timeoutHandler` | Timeout & Retry Handler | Component | Scheduler | C3 |
| K-EVT | `eventPublisher` | Domain Event Publisher | Component | Event bus producer | C3 |
| K-REPO | `cmdRepo` | Command Repository | Component | SQL repository | C3 |

### 1.4 Deployment infrastructure (DEP only)

| Key | Alias | Canonical name | Kind | Technology (REC) | Views |
|---|---|---|---|---|---|
| I-PHONE | `userPhone` | User Mobile Device | Client runtime | iOS / Android | DEP |
| I-BROWSER | `userBrowser` | Web Browser | Client runtime | Evergreen browser | DEP |
| I-ROUTER | `homeRouter` | Home Router / Firewall | Network device | NAT, no inbound ports | DEP |
| I-CDN | `cdn` | CDN | Edge service | e.g. CloudFront | DEP |
| I-WEBHOST | `webHosting` | Static Web Hosting | Managed storage | Object storage bucket | DEP |
| I-WAF | `waf` | WAF | Edge service | Managed WAF | DEP |
| I-LB | `loadBalancer` | Load Balancer | Edge service | L7 load balancer (TLS termination) | DEP |
| I-K8S | `k8sCluster` | Kubernetes Cluster | Compute | Managed Kubernetes, multi-AZ node groups | DEP |
| I-SECRETS | `secretsManager` | Secrets Manager | Managed service | e.g. AWS Secrets Manager / Vault | DEP |
| I-OBS | `observability` | Observability Stack | Managed service (optional) | OpenTelemetry → metrics/logs/traces | DEP |

### 1.5 Offline local fallback elements (v2 views, TASK-08)

| Key | Alias | Canonical name | Kind | Technology (REC) | Views |
|---|---|---|---|---|---|
| V-LAPI | `localApi` | Local Control API | Hub component | HTTPS/WebSocket on LAN, mDNS discovery | v2 C2, v2 SEQ, v2 DEP |
| V-LAUT | `localAutomation` | Local Automation Engine | Hub component | Cached schedules and rules | v2 C2, v2 DEP |
| V-SYNC | `cloudSync` | Cloud Sync Agent | Hub component | Queue + reconnect sync | v2 C2, v2 SEQ, v2 DEP |
| V-LSTORE | `localStore` | Local State Store | Hub component | Embedded DB (SQLite) | v2 C2, v2 DEP |

## 2. Views

| View | Source | Render | Preview | Diagram type | Requirements | Task |
|---|---|---|---|---|---|---|
| C1 Context | `diagrams/c4/c1-context.mmd` | `rendered/c4/c1-context.svg` | `docs/views/c4/c1-context.md` | `C4Context` | C1-01..06, GEN-01..GEN-07, GEN-09 | TASK-02 |
| C2 Container | `diagrams/c4/c2-container.mmd` | `rendered/c4/c2-container.svg` | `docs/views/c4/c2-container.md` | `C4Container` | C2-01..09, GEN-01..GEN-07, GEN-09 | TASK-02 |
| C3 Component | `diagrams/c4/c3-component-device-control.mmd` | `rendered/c4/c3-component-device-control.svg` | `docs/views/c4/c3-component-device-control.md` | `C4Component` | C3-01..05, GEN-01..GEN-07, GEN-09 | TASK-04 |
| Sequence | `diagrams/sequence/seq-switch-on-light.mmd` | `rendered/sequence/seq-switch-on-light.svg` | `docs/views/sequence/seq-switch-on-light.md` | `sequenceDiagram` | SEQ-01..08, GEN-01..GEN-07, GEN-09 | TASK-03 |
| Deployment | `diagrams/deployment/deployment.mmd` | `rendered/deployment/deployment.svg` | `docs/views/deployment/deployment.md` | `flowchart` | DEP-01..08, GEN-01..GEN-07, GEN-09 | TASK-05 |
| v2 Container | `diagrams/v2/c2-container.mmd` | `rendered/v2/c2-container.svg` | `docs/views/v2/c2-container.md` | `C4Container` | AI-03 | TASK-08 |
| v2 Sequence | `diagrams/v2/seq-switch-on-light.mmd` | `rendered/v2/seq-switch-on-light.svg` | `docs/views/v2/seq-switch-on-light.md` | `sequenceDiagram` | AI-03 | TASK-08 |
| v2 Deployment | `diagrams/v2/deployment.mmd` | `rendered/v2/deployment.svg` | `docs/views/v2/deployment.md` | `flowchart` | AI-03 | TASK-08 |

Path rule: `diagrams/<p>.mmd` → `rendered/<p>.svg` → `docs/views/<p>.md`.

## 3. Reference relationships (C2 level)

The minimum labelled relationships the Container view needs. Labels are guidance, protocols are required. The C3, SEQ and DEP views refine them.

| # | From | To | Intent | Protocol |
|---|---|---|---|---|
| R-01 | `owner`, `member` | `mobile`, `web` | Controls devices, views status, manages rules | UI |
| R-02 | `mobile`, `web` | `apiGateway` | Calls API (commands, rules, devices) | HTTPS/REST + JWT |
| R-03 | `mobile`, `web` | `realtime` | Receives live device state | WSS |
| R-04 | `mobile`, `web` | `idp` | Signs in | OIDC |
| R-05 | `apiGateway` | `deviceControl`, `userHome`, `registry`, `automation` | Routes requests | HTTPS (internal) |
| R-06 | `deviceControl` | `mqttBroker` | Publishes device commands | MQTT/TLS |
| R-07 | `mqttBroker` | `hub` | Delivers commands / receives state | MQTT/TLS 8883, mTLS (hub-initiated) |
| R-08 | `hub` | `devices` | Actuates and reads devices | Zigbee / Z-Wave / Thread / Wi-Fi |
| R-09 | `deviceControl`, `deviceState` | `eventBus` | Publishes domain events | Kafka/AMQP |
| R-10 | `eventBus` | `realtime`, `notification`, `automation` | Consumes `DeviceStateChanged` etc. | Kafka/AMQP |
| R-11 | `notification` | `push` (and `msgGateway`) | Sends notifications | HTTPS |
| R-12 | `automation` | `deviceControl` | Issues scheduled/rule commands | HTTPS (internal) |
| R-13 | services | `coreDb`, `telemetryDb`, `stateCache` | Reads/writes their data | SQL/TCP, Redis protocol |
| R-14 | `mqttBroker` | `deviceState` | Forwards state reports | MQTT/TLS (or broker rule → bus) |

## 4. State model: device command

```text
request --authz or validation fails--> rejected at once (403 / 422), no command stored
request --authorize, validate--> PENDING --dispatch--> SENT --ack(state)--> ACKED
                                                        |--timeout/retries exhausted--> TIMED_OUT
                                                        |--device error--> FAILED
```

- Order: authorize, then validate, then store the command as PENDING (the sequence diagram's order). `commandId` is created at PENDING and is idempotent per client request key.
- Terminal states are ACKED, FAILED and TIMED_OUT. The Device Control Service emits one command outcome event for each: `DeviceCommandAcknowledged` (ACKED) or `DeviceCommandFailed` (FAILED, TIMED_OUT). It does not publish `DeviceStateChanged`: on ACKED, the Device State Service publishes that from the state report, as the C2 view and the sequence show.

## 5. Conventions

- MQTT topics: `homes/{homeId}/devices/{deviceId}/commands` (cloud → hub) and `homes/{homeId}/devices/{deviceId}/state` (hub → cloud).
- Domain events: `DeviceCommandRequested`, `DeviceCommandAcknowledged`, `DeviceCommandFailed`, `DeviceStateChanged`.
- Review finding IDs (bonus): `AIR-nn` in `docs/ai-mcp-notes.md`. Pipeline review findings: `FND-nn-mm`.
- Review finding severity (AI-02): **High**: likely outage, data loss or security exposure, or a MUST requirement unmet. **Medium**: degrades reliability, scale or clarity of a key flow, or a SHOULD unmet. **Low**: minor, local or cosmetic.
- Review finding decision (AI-02): accepted, rejected or deferred, each with a reason. A deferred row's resulting change is `none (deferred)`.
