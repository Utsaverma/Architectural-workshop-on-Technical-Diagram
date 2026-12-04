# Container view v2: offline local fallback

The v2 Container view (AI-03, decision D-05: offline local fallback). It keeps every v1 container and relationship and opens the Smart Home Hub into the four hub containers of `data-model.md` §1.5.

Compare with the [v1 Container view](../c4/c2-container.md). Changed elements, affected views and prompts: [before/after summary](../../ai-mcp-notes.md#architecture-evolution).

![Container view v2: offline local fallback](../../../rendered/v2/c2-container.svg)

[Open the full-size SVG](../../../rendered/v2/c2-container.svg)

## Narrative

- **What changed (AI-03)**: the Smart Home Hub is now `System_Boundary(hub)` with four containers: the Local Control API, the Local Automation Engine, the Cloud Sync Agent and the Local State Store (SQLite). The Smart Home Platform keeps its v1 containers; the hub-side relationships, four relationship labels and the Mobile App's LAN path are new.
- **FC-01 and FC-04, local control**: when the cloud is unreachable, the Mobile App on the home LAN finds the hub by mDNS and calls the Local Control API over HTTPS/WSS; the hub checks the app's JWT with cached Identity Provider keys. Remote control (FC-04) still needs the cloud and enters through the API Gateway, as in v1. The Web App has no LAN path: it is served from the CDN, so it waits for the cloud.
- **FC-03, automation**: the Automation & Scheduling Engine still owns schedules and rules, and sends their updates for the hub through the Device Control Service and the IoT MQTT Broker; every hop's label names them. The Local Automation Engine runs the cached schedules and rules on the hub and issues their commands through the Local Control API, also when the cloud is unreachable.
- **FC-02, resync**: the Cloud Sync Agent holds the hub's only cloud link (MQTT/TLS 8883, mTLS, hub-initiated). While the cloud is unreachable it queues state changes in the Local State Store; on reconnect it replays them, and the Device State Service, the Event Bus and the Realtime Gateway update every client. The replayed state is what the device did (device-authoritative); cloud commands sent during the outage expired, as in v1.
- **FC-05, notifications**: unchanged. The Notification Service works from the Event Bus, so a change made during an outage reaches it only after the resync.

## Source

The image above is the reference render, made by `scripts/render.py` with the pinned `mmdc`; the gate checks that it matches the source. A live Mermaid preview of the block below (for example on GitHub) may lay the labels out differently.

Drawing note: the renderer draws the first relationship as a straight line, so the LAN path (Mobile App to Local Control API) is listed first. It runs across the platform and crosses the Realtime Gateway box from top to bottom, through its name and description, 19 to 48 px inside the box's right edge; it has no relation to the Realtime Gateway. No layout found clears it (review finding FND-08-01): other shape widths and margins keep the crossing or reflow the grid; `$c4ShapeInRow="5"` changes nothing, because the renderer keeps four shapes per row; the hub's containers in reverse order move the crossing to the Telemetry DB; the Smart Devices declared after the hub change nothing; and the Home network above the platform reflows the view, with more crossings. The human accepted the crossing at TASK-08 sign-off (log `20261203T113125Z-human-TASK-08-signoff-3`) and again after the render review of 2026-12-04 (chat, 2026-12-04T08:37:35Z; confirmed in log `20261204T093413Z-human-render-review`), which re-checked the renderer's layout options and found none that clears it without more crossings.

The boxes keep the v1 positions. Five relationships shared with v1 have new label offsets, to keep their labels beside their own lines and clear of the new ones: Realtime Gateway to Mobile App, Automation & Scheduling Engine to Device Control Service, Device State Service to Event Bus and to Telemetry DB, and Smart Home Hub to Smart Devices.

```mermaid
---
config:
  c4:
    c4ShapeMargin: 85
    width: 190
---
%% Satisfies: AI-03, C2-01..C2-09, FC-01..FC-05, GEN-01..GEN-07, GEN-09
C4Container
  title Container view v2: Smart Home Platform with offline local fallback on the Smart Home Hub

  Person(owner, "Homeowner", "Controls devices, watches status, manages schedules and rules.")
  Person(member, "Household Member", "Controls devices and watches status.")
  System_Ext(idp, "Identity Provider", "OIDC sign-in and token issuer (e.g. Auth0, Cognito, Keycloak).")
  System_Ext(push, "Push Notification Services", "APNs and FCM deliver alerts to phones and browsers.")

  System_Boundary(smartHome, "Smart Home Platform") {
    Container(mobile, "Mobile App", "iOS/Android (React Native or Flutter)", "Device control, live status, schedules and rules, alerts.")
    Container(web, "Web App", "React SPA via CDN", "Device control, live status, schedules and rules.")
    Container(notification, "Notification Service", "Event consumer to APNs/FCM", "Turns device events into user notifications.")
    Container(userHome, "User & Home Service", "REST service", "Users, homes and household members.")

    Container(realtime, "Realtime Gateway", "WebSocket service (Node.js/Go)", "Validates the JWT on connect; pushes a home's live device state only to that home's members.")
    Container(apiGateway, "API Gateway", "Managed API gateway / Kong / Envoy", "Entry point for every app call: JWT validation, routing, rate limiting.")
    Container(automation, "Automation & Scheduling Engine", "Rule engine + scheduler", "Runs schedules and event rules; issues device commands.")
    ContainerDb(coreDb, "Core DB", "PostgreSQL", "One schema per owning service: User & Home Service, Device Registry Service, Automation & Scheduling Engine, Device Control Service.")

    Container(deviceState, "Device State Service", "Event consumer; device shadow + history", "Keeps current state and history; announces state changes.")
    ContainerQueue(eventBus, "Event Bus", "Kafka / RabbitMQ / NATS", "Internal domain events, e.g. DeviceStateChanged.")
    Container(deviceControl, "Device Control Service", "REST + MQTT publisher", "Accepts device commands, sends them to the hub, tracks each outcome.")
    Container(registry, "Device Registry Service", "REST service (inventory, provisioning, capabilities)", "Which devices each home has and what they can do.")

    ContainerDb(stateCache, "State Cache", "Redis", "Current state of every device, owned by the Device State Service.")
    ContainerDb(telemetryDb, "Telemetry DB", "TimescaleDB / InfluxDB", "Device state history, owned by the Device State Service.")
    ContainerQueue(mqttBroker, "IoT MQTT Broker", "Managed MQTT (e.g. AWS IoT Core / EMQX / HiveMQ)", "Device-facing publish/subscribe; hubs connect outbound; each hub certificate may use only its own homes/{homeId}/ topics.")
  }

  Boundary(homeNet, "Home network", "home LAN") {
    System_Ext(devices, "Smart Devices (Lights, Thermostats, Switches)", "Zigbee, Z-Wave, Thread/Matter or Wi-Fi devices.")
    System_Boundary(hub, "Smart Home Hub") {
      Container(localAutomation, "Local Automation Engine", "Cached schedules and rules", "Runs the home's schedules and rules from its cache on the hub, also when the cloud is unreachable.")
      Container(localApi, "Local Control API", "HTTPS/WebSocket on the LAN, mDNS discovery", "The hub's one command path, for LAN apps, local rules and cloud commands; checks the app's JWT with cached Identity Provider keys.")
      Container(cloudSync, "Cloud Sync Agent", "MQTT client, queue + reconnect sync", "Holds the hub's outbound MQTT session; queues state changes while the cloud is unreachable and replays them on reconnect.")
      ContainerDb(localStore, "Local State Store", "Embedded DB (SQLite)", "Last known device state and the queue of changes for the cloud, owned by the Cloud Sync Agent.")
    }
  }

  Rel(mobile, localApi, "Controls devices when the cloud<br/>is unreachable (home LAN only)<br/><br/>", "HTTPS/WSS on the home LAN, mDNS discovery,<br/>JWT checked with cached keys")
  Rel(owner, mobile, "Uses", "UI")
  Rel(owner, web, "Uses", "UI")
  Rel(member, mobile, "Uses", "UI")
  Rel(member, web, "Uses", "UI")
  Rel(mobile, idp, "Signs in", "OIDC")
  Rel(web, idp, "Signs in", "OIDC")
  Rel(realtime, mobile, "Pushes live state", "WSS")
  Rel(realtime, web, "Pushes live state", "WSS")
  Rel(mobile, apiGateway, "Calls API", "HTTPS/REST + JWT")
  Rel(web, apiGateway, "Calls API", "HTTPS/REST + JWT")
  Rel(apiGateway, registry, "Routes device calls", "HTTPS (internal)")
  Rel(apiGateway, automation, "Routes<br/>rule calls<br/><br/>", "HTTPS<br/>(internal)")
  Rel(apiGateway, userHome, "Routes user calls", "HTTPS (internal)")
  Rel(apiGateway, deviceControl, "Routes commands", "HTTPS (internal)")
  Rel(apiGateway, deviceState, "Routes state reads", "HTTPS (internal)")
  Rel(automation, deviceControl, "Issues rule commands,<br/>sends rule updates<br/>for the hub<br/>(jittered, rate-limited)<br/><br/><br/>", "HTTPS (internal)")
  BiRel(deviceControl, mqttBroker, "Publishes commands and<br/>rule updates, receives acks<br/>", "MQTT/TLS")
  Rel(deviceControl, registry, "Looks up devices", "HTTPS (internal)")
  BiRel(mqttBroker, hub, "Commands and rules down, state up;<br/>queued state on reconnect<br/>", "MQTT/TLS 8883, mTLS (hub-initiated, Cloud Sync Agent)")
  Rel(hub, devices, "Actuates and reads<br/>", "Zigbee / Z-Wave /<br/>Thread / Wi-Fi")
  Rel(mqttBroker, deviceState, "Forwards state reports and<br/>hub online/offline<br/>(birth message / Last Will)<br/><br/>", "MQTT/TLS")
  Rel(deviceControl, eventBus, "Publishes<br/>command events<br/>", "Kafka/AMQP")
  Rel(deviceState, eventBus, "State changes", "Kafka/AMQP")
  Rel(eventBus, realtime, "State changes, read<br/>by every replica<br/>", "Kafka/AMQP")
  Rel(eventBus, notification, "Device events", "Kafka/AMQP")
  Rel(eventBus, automation, "Rule triggers", "Kafka/AMQP")
  Rel(notification, push, "Sends notifications", "HTTPS")
  Rel(notification, userHome, "Reads recipients,<br/>push tokens,<br/>preferences<br/><br/>", "HTTPS (internal)")
  Rel(userHome, coreDb, "Users, homes", "SQL/TCP")
  Rel(registry, coreDb, "Devices", "SQL/TCP")
  Rel(automation, coreDb, "Rules", "SQL/TCP")
  Rel(deviceControl, coreDb, "Commands", "SQL/TCP")
  Rel(deviceState, stateCache, "Current state", "Redis protocol")
  Rel(deviceState, telemetryDb, "State history", "SQL/TCP")
  BiRel(cloudSync, localApi, "Commands, rules in;<br/>state changes out<br/>", "Local IPC")
  BiRel(localAutomation, localApi, "Rule commands out,<br/>rule updates in<br/>", "Local IPC")
  Rel(cloudSync, localStore, "Queues state changes<br/>for the cloud<br/>", "SQLite")

  %% Label offsets keep every label clear of boxes and lines in the pinned mmdc render.
  UpdateRelStyle(mobile, localApi, $offsetX="55", $offsetY="200")
  UpdateRelStyle(owner, mobile, $offsetX="6", $offsetY="18")
  UpdateRelStyle(owner, web, $offsetX="-48", $offsetY="-42")
  UpdateRelStyle(member, mobile, $offsetX="24", $offsetY="-66")
  UpdateRelStyle(member, web, $offsetX="3", $offsetY="27")
  UpdateRelStyle(mobile, idp, $offsetX="-81", $offsetY="-48")
  UpdateRelStyle(web, idp, $offsetX="-81", $offsetY="-12")
  UpdateRelStyle(realtime, mobile, $offsetX="-100", $offsetY="0")
  UpdateRelStyle(realtime, web, $offsetX="-42", $offsetY="-69")
  UpdateRelStyle(mobile, apiGateway, $offsetX="42", $offsetY="18")
  UpdateRelStyle(web, apiGateway, $offsetX="6", $offsetY="0")
  UpdateRelStyle(apiGateway, registry, $offsetX="159", $offsetY="66")
  UpdateRelStyle(apiGateway, automation, $offsetX="9", $offsetY="27")
  UpdateRelStyle(apiGateway, userHome, $offsetX="-12", $offsetY="-12")
  UpdateRelStyle(apiGateway, deviceControl, $offsetX="-69", $offsetY="66")
  UpdateRelStyle(apiGateway, deviceState, $offsetX="-15", $offsetY="-96")
  UpdateRelStyle(automation, deviceControl, $offsetX="0", $offsetY="-45")
  UpdateRelStyle(deviceControl, mqttBroker, $offsetX="3", $offsetY="-3")
  UpdateRelStyle(deviceControl, registry, $offsetX="-18", $offsetY="12")
  UpdateRelStyle(mqttBroker, hub, $offsetX="30", $offsetY="39")
  UpdateRelStyle(hub, devices, $offsetX="-128", $offsetY="-6")
  UpdateRelStyle(mqttBroker, deviceState, $offsetX="9", $offsetY="-36")
  UpdateRelStyle(deviceControl, eventBus, $offsetX="-39", $offsetY="-33")
  UpdateRelStyle(deviceState, eventBus, $offsetX="-10", $offsetY="-40")
  UpdateRelStyle(eventBus, realtime, $offsetX="45", $offsetY="-3")
  UpdateRelStyle(eventBus, notification, $offsetX="54", $offsetY="-135")
  UpdateRelStyle(eventBus, automation, $offsetX="93", $offsetY="-87")
  UpdateRelStyle(notification, push, $offsetX="-84", $offsetY="-90")
  UpdateRelStyle(notification, userHome, $offsetX="-18", $offsetY="-33")
  UpdateRelStyle(userHome, coreDb, $offsetX="6", $offsetY="0")
  UpdateRelStyle(registry, coreDb, $offsetX="9", $offsetY="-3")
  UpdateRelStyle(automation, coreDb, $offsetX="-12", $offsetY="12")
  UpdateRelStyle(deviceControl, coreDb, $offsetX="-21", $offsetY="-87")
  UpdateRelStyle(deviceState, stateCache, $offsetX="6", $offsetY="0")
  UpdateRelStyle(deviceState, telemetryDb, $offsetX="40", $offsetY="15")
  UpdateRelStyle(cloudSync, localApi, $offsetX="-58", $offsetY="-50")
  UpdateRelStyle(localAutomation, localApi, $offsetX="-58", $offsetY="-45")
  UpdateRelStyle(cloudSync, localStore, $offsetX="-65", $offsetY="-45")

  UpdateLayoutConfig($c4ShapeInRow="4", $c4BoundaryInRow="1")
```
