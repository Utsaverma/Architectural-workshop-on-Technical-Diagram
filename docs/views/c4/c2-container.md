# C2 Container view: Smart Home Platform

## Narrative

- Purpose: opens the Smart Home Platform box of the Context view into 15 containers: two client apps, the API Gateway, seven services, two message brokers and three data stores. Every container shows its technology and every arrow its protocol (C2-01..C2-09).
- FC-01 control and FC-04 remote control: the Mobile App and Web App sign in at the Identity Provider (OIDC) and call the API Gateway over HTTPS/REST with a JWT. The gateway routes commands to the Device Control Service, which looks the device up in the Device Registry Service, records the command in the Core DB and publishes it to the IoT MQTT Broker; the hub's ack comes back the same way. The Smart Home Hub keeps an outbound MQTT/TLS link to the broker, so remote control opens no inbound port at home (A-02).
- FC-02 real-time status: the hub reports state through the IoT MQTT Broker to the Device State Service, which updates the State Cache and Telemetry DB and publishes DeviceStateChanged on the Event Bus. The Realtime Gateway pushes the change to both apps over WSS.
- FC-03 schedules and rules: the Automation & Scheduling Engine keeps rules in the Core DB, takes its triggers from the Event Bus and issues device commands through the Device Control Service.
- FC-05 notifications: the Notification Service consumes device events from the Event Bus and sends alerts through Push Notification Services (APNs, FCM). The optional Email/SMS Gateway is not shown, as in the Context view.
- Key decisions: two brokers, a device-facing IoT MQTT Broker and an internal Event Bus (A-03, A-09); the API Gateway is the only entry for app HTTP calls (C2-03); the Core DB is one PostgreSQL with a schema per owning service (C2-05); the Home network zone groups the hub and the devices on the home LAN (A-01).

![C2 Container diagram of the Smart Home Platform](../../../rendered/c4/c2-container.svg)

Legend: dark blue = person, blue = container (cylinder = database, horizontal cylinder = message broker), grey = external system. Dashed boxes are the Smart Home Platform boundary and the Home network zone. Each label reads "intent [protocol]". An arrow points the way the request or data flows; a two-headed arrow flows both ways.

## Source

The image above is the reference render (pinned `mmdc` with `scripts/puppeteer-config.json`); a live Mermaid preview of this block may lay labels out differently.

```mermaid
---
config:
  c4:
    c4ShapeMargin: 68
    width: 190
---
%% Satisfies: C2-01..C2-09, FC-01..FC-05, GEN-01..GEN-07, GEN-09
C4Container
  title Container view: Smart Home Platform

  Person(owner, "Homeowner", "Controls devices, watches status, manages schedules and rules.")
  System_Ext(idp, "Identity Provider", "OIDC sign-in and token issuer (e.g. Auth0, Cognito, Keycloak).")
  System_Ext(push, "Push Notification Services", "APNs and FCM deliver alerts to phones and browsers.")
  Person(member, "Household Member", "Controls devices and watches status.")

  System_Boundary(smartHome, "Smart Home Platform") {
    Container(mobile, "Mobile App", "iOS/Android (React Native or Flutter)", "Device control, live status, schedules and rules, alerts.")
    Container(realtime, "Realtime Gateway", "WebSocket service (Node.js/Go)", "Pushes live device state to every connected app.")
    Container(web, "Web App", "React SPA via CDN", "Device control, live status, schedules and rules.")
    Container(notification, "Notification Service", "Event consumer to APNs/FCM", "Turns device events into user notifications.")
    ContainerDb(telemetryDb, "Telemetry DB", "TimescaleDB / InfluxDB", "Device state history, owned by the Device State Service.")

    Container(registry, "Device Registry Service", "REST service (inventory, provisioning, capabilities)", "Which devices each home has and what they can do.")
    Container(apiGateway, "API Gateway", "Managed API gateway / Kong / Envoy", "Entry point for every app call: JWT validation, routing, rate limiting.")
    Container(automation, "Automation & Scheduling Engine", "Rule engine + scheduler", "Runs schedules and event rules; issues device commands.")
    ContainerQueue(eventBus, "Event Bus", "Kafka / RabbitMQ / NATS", "Internal domain events, e.g. DeviceStateChanged.")
    Container(deviceState, "Device State Service", "Event consumer; device shadow + history", "Keeps current state and history; announces state changes.")

    Container(userHome, "User & Home Service", "REST service", "Users, homes and household members.")
    ContainerDb(coreDb, "Core DB", "PostgreSQL", "One schema per owning service: User & Home Service, Device Registry Service, Automation & Scheduling Engine, Device Control Service.")
    Container(deviceControl, "Device Control Service", "REST + MQTT publisher", "Accepts device commands, sends them to the hub, tracks each outcome.")
    ContainerQueue(mqttBroker, "IoT MQTT Broker", "Managed MQTT (e.g. AWS IoT Core / EMQX / HiveMQ)", "Device-facing publish/subscribe; hubs connect outbound.")
    ContainerDb(stateCache, "State Cache", "Redis", "Current state of every device, owned by the Device State Service.")
  }

  Boundary(homeNet, "Home network", "home LAN") {
    System_Ext(devices, "Smart Devices (Lights, Thermostats, Switches)", "Zigbee, Z-Wave, Thread/Matter or Wi-Fi devices.")
    System_Ext(hub, "Smart Home Hub", "Embedded Linux gateway and MQTT client.")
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
  Rel(apiGateway, automation, "Routes rule calls", "HTTPS (internal)")
  Rel(apiGateway, userHome, "Routes user calls", "HTTPS (internal)")
  Rel(apiGateway, deviceControl, "Routes commands", "HTTPS (internal)")
  Rel(automation, deviceControl, "Issues rule commands", "HTTPS (internal)")
  BiRel(deviceControl, mqttBroker, "Publishes commands,<br/>receives acks", "MQTT/TLS")
  Rel(deviceControl, registry, "Looks up devices", "HTTPS (internal)")
  BiRel(mqttBroker, hub, "Commands down, state up", "MQTT/TLS 8883, mTLS (hub-initiated)")
  Rel(hub, devices, "Actuates and reads", "Zigbee / Z-Wave /<br/>Thread / Wi-Fi")
  Rel(mqttBroker, deviceState, "Forwards state reports", "MQTT/TLS")
  Rel(deviceControl, eventBus, "Publishes command events", "Kafka/AMQP")
  Rel(deviceState, eventBus, "DeviceStateChanged", "Kafka/AMQP")
  Rel(eventBus, realtime, "State changes", "Kafka/AMQP")
  Rel(eventBus, notification, "Device events", "Kafka/AMQP")
  Rel(eventBus, automation, "Rule triggers", "Kafka/AMQP")
  Rel(notification, push, "Sends notifications", "HTTPS")
  Rel(userHome, coreDb, "Users, homes", "SQL/TCP")
  Rel(registry, coreDb, "Devices", "SQL/TCP")
  Rel(automation, coreDb, "Rules", "SQL/TCP")
  Rel(deviceControl, coreDb, "Commands", "SQL/TCP")
  Rel(deviceState, stateCache, "Current state", "Redis protocol")
  Rel(deviceState, telemetryDb, "State history", "SQL/TCP")

  %% Label offsets keep every label clear of boxes and lines in the pinned mmdc render.
  UpdateRelStyle(owner, mobile, $offsetX="1", $offsetY="-76")
  UpdateRelStyle(owner, web, $offsetX="-187", $offsetY="-124")
  UpdateRelStyle(member, mobile, $offsetX="271", $offsetY="-151")
  UpdateRelStyle(member, web, $offsetX="62", $offsetY="-42")
  UpdateRelStyle(mobile, idp, $offsetX="44", $offsetY="-72")
  UpdateRelStyle(web, idp, $offsetX="-32", $offsetY="-117")
  UpdateRelStyle(realtime, mobile, $offsetX="-46", $offsetY="-35")
  UpdateRelStyle(realtime, web, $offsetX="-47", $offsetY="-35")
  UpdateRelStyle(mobile, apiGateway, $offsetX="15", $offsetY="-31")
  UpdateRelStyle(web, apiGateway, $offsetX="62", $offsetY="14")
  UpdateRelStyle(apiGateway, registry, $offsetX="-52", $offsetY="-35")
  UpdateRelStyle(apiGateway, automation, $offsetX="-46", $offsetY="-35")
  UpdateRelStyle(apiGateway, userHome, $offsetX="-169", $offsetY="27")
  UpdateRelStyle(apiGateway, deviceControl, $offsetX="47", $offsetY="17")
  UpdateRelStyle(automation, deviceControl, $offsetX="12", $offsetY="-49")
  UpdateRelStyle(deviceControl, mqttBroker, $offsetX="-60", $offsetY="-35")
  UpdateRelStyle(deviceControl, registry, $offsetX="-52", $offsetY="5")
  UpdateRelStyle(mqttBroker, hub, $offsetX="111", $offsetY="-8")
  UpdateRelStyle(hub, devices, $offsetX="-53", $offsetY="-42")
  UpdateRelStyle(mqttBroker, deviceState, $offsetX="-9", $offsetY="14")
  UpdateRelStyle(deviceControl, eventBus, $offsetX="-19", $offsetY="14")
  UpdateRelStyle(deviceState, eventBus, $offsetX="-57", $offsetY="-36")
  UpdateRelStyle(eventBus, realtime, $offsetX="156", $offsetY="8")
  UpdateRelStyle(eventBus, notification, $offsetX="14", $offsetY="-8")
  UpdateRelStyle(eventBus, automation, $offsetX="-35", $offsetY="-34")
  UpdateRelStyle(notification, push, $offsetX="109", $offsetY="51")
  UpdateRelStyle(userHome, coreDb, $offsetX="-33", $offsetY="-34")
  UpdateRelStyle(registry, coreDb, $offsetX="-116", $offsetY="-26")
  UpdateRelStyle(automation, coreDb, $offsetX="-19", $offsetY="-47")
  UpdateRelStyle(deviceControl, coreDb, $offsetX="-32", $offsetY="-35")
  UpdateRelStyle(deviceState, stateCache, $offsetX="21", $offsetY="-8")
  UpdateRelStyle(deviceState, telemetryDb, $offsetX="18", $offsetY="-9")

  UpdateLayoutConfig($c4ShapeInRow="5", $c4BoundaryInRow="1")
```
