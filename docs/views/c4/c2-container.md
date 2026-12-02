# C2 Container view: Smart Home Platform

## Narrative

- Purpose: opens the Smart Home Platform box of the Context view into 15 containers: two client apps, the API Gateway, seven services, two message brokers and three data stores. Every container shows its technology and every arrow its protocol (C2-01..C2-09).
- FC-01 control and FC-04 remote control: the Mobile App and Web App sign in at the Identity Provider (OIDC) and call the API Gateway over HTTPS/REST with a JWT. The gateway routes commands to the Device Control Service, which looks the device up in the Device Registry Service, records the command in the Core DB and publishes it to the IoT MQTT Broker; the hub's ack comes back the same way. The Smart Home Hub keeps an outbound MQTT/TLS link to the broker, so remote control opens no inbound port at home (A-02).
- FC-02 real-time status: the hub reports state through the IoT MQTT Broker to the Device State Service, and the broker forwards the hub's online/offline status (MQTT Last Will) the same way, so the platform knows when a hub is unreachable. The Device State Service updates the State Cache and Telemetry DB and publishes DeviceStateChanged on the Event Bus. The Realtime Gateway checks each app's JWT when its WebSocket connects and pushes a home's changes over WSS only to that home's members; every replica reads all state events and pushes to its own connections, which fits a moderate number of homes, and routing by homeId is the scale path. An app that starts or reconnects reads the current state through the API Gateway, which routes state reads to the Device State Service.
- FC-03 schedules and rules: the Automation & Scheduling Engine keeps rules in the Core DB, takes its triggers from the Event Bus and issues device commands through the Device Control Service, jittered and rate-limited, so schedules that fire at the same moment in many homes (on the hour, at sunset) do not reach the service and the Core DB as one burst. The engine runs several replicas, and each schedule is owned by one of them (leader election or sharding by homeId), so no schedule depends on one instance or fires twice.
- FC-05 notifications: the Notification Service consumes device events from the Event Bus, reads each home's recipients, their push tokens and notification preferences from the User & Home Service, and sends alerts through Push Notification Services (APNs, FCM). The apps register their push tokens through the API Gateway's route to the User & Home Service. The optional Email/SMS Gateway is not shown, as in the Context view.
- Key decisions: two brokers, a device-facing IoT MQTT Broker and an internal Event Bus (A-03, A-09); the API Gateway is the only entry for app HTTP calls (C2-03); the Core DB is one PostgreSQL with a schema per owning service (C2-05), one store to run, but a failover or an overload stops user, device, rule and command calls together, and each command is written three times; its scale path is read replicas first, then a database of its own for the Device Control Service's commands, which its schema boundary already allows; the Home network zone groups the hub and the devices on the home LAN (A-01).

![C2 Container diagram of the Smart Home Platform](../../../rendered/c4/c2-container.svg)

Legend: dark blue = person, blue = container (cylinder = database, horizontal cylinder = message broker), grey = external system. Dashed boxes are the Smart Home Platform boundary and the Home network zone. Each label reads "intent [protocol]". An arrow points the way the request or data flows; a two-headed arrow flows both ways.

## Source

The image above is the reference render (pinned `mmdc` with `scripts/puppeteer-config.json`); a live Mermaid preview of this block may lay labels out differently.

```mermaid
---
config:
  c4:
    c4ShapeMargin: 85
    width: 190
---
%% Satisfies: C2-01..C2-09, FC-01..FC-05, GEN-01..GEN-07, GEN-09
C4Container
  title Container view: Smart Home Platform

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
    System_Ext(hub, "Smart Home Hub", "Embedded Linux gateway and MQTT client.")
    System_Ext(devices, "Smart Devices (Lights, Thermostats, Switches)", "Zigbee, Z-Wave, Thread/Matter or Wi-Fi devices.")
  }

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
  Rel(automation, deviceControl, "Issues rule commands<br/>(jittered, rate-limited)<br/>", "HTTPS (internal)")
  BiRel(deviceControl, mqttBroker, "Publishes commands,<br/>receives acks<br/>", "MQTT/TLS")
  Rel(deviceControl, registry, "Looks up devices", "HTTPS (internal)")
  BiRel(mqttBroker, hub, "Commands down, state up", "MQTT/TLS 8883, mTLS (hub-initiated)")
  Rel(hub, devices, "Actuates and reads<br/>", "Zigbee / Z-Wave /<br/>Thread / Wi-Fi")
  Rel(mqttBroker, deviceState, "Forwards state reports and<br/>hub online/offline (Last Will)<br/>", "MQTT/TLS")
  Rel(deviceControl, eventBus, "Publishes<br/>command events<br/>", "Kafka/AMQP")
  Rel(deviceState, eventBus, "DeviceStateChanged", "Kafka/AMQP")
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

  %% Label offsets keep every label clear of boxes and lines in the pinned mmdc render.
  UpdateRelStyle(owner, mobile, $offsetX="6", $offsetY="18")
  UpdateRelStyle(owner, web, $offsetX="-48", $offsetY="-42")
  UpdateRelStyle(member, mobile, $offsetX="24", $offsetY="-66")
  UpdateRelStyle(member, web, $offsetX="3", $offsetY="27")
  UpdateRelStyle(mobile, idp, $offsetX="-81", $offsetY="-48")
  UpdateRelStyle(web, idp, $offsetX="-81", $offsetY="-12")
  UpdateRelStyle(realtime, mobile, $offsetX="3", $offsetY="0")
  UpdateRelStyle(realtime, web, $offsetX="-42", $offsetY="-69")
  UpdateRelStyle(mobile, apiGateway, $offsetX="42", $offsetY="18")
  UpdateRelStyle(web, apiGateway, $offsetX="6", $offsetY="0")
  UpdateRelStyle(apiGateway, registry, $offsetX="159", $offsetY="66")
  UpdateRelStyle(apiGateway, automation, $offsetX="9", $offsetY="27")
  UpdateRelStyle(apiGateway, userHome, $offsetX="-12", $offsetY="-12")
  UpdateRelStyle(apiGateway, deviceControl, $offsetX="-69", $offsetY="66")
  UpdateRelStyle(apiGateway, deviceState, $offsetX="-15", $offsetY="-96")
  UpdateRelStyle(automation, deviceControl, $offsetX="0", $offsetY="-30")
  UpdateRelStyle(deviceControl, mqttBroker, $offsetX="3", $offsetY="-3")
  UpdateRelStyle(deviceControl, registry, $offsetX="-18", $offsetY="12")
  UpdateRelStyle(mqttBroker, hub, $offsetX="30", $offsetY="39")
  UpdateRelStyle(hub, devices, $offsetX="6", $offsetY="0")
  UpdateRelStyle(mqttBroker, deviceState, $offsetX="9", $offsetY="-36")
  UpdateRelStyle(deviceControl, eventBus, $offsetX="-39", $offsetY="-33")
  UpdateRelStyle(deviceState, eventBus, $offsetX="-66", $offsetY="-33")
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
  UpdateRelStyle(deviceState, telemetryDb, $offsetX="0", $offsetY="-3")

  UpdateLayoutConfig($c4ShapeInRow="4", $c4BoundaryInRow="1")
```
