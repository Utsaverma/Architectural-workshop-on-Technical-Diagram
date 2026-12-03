# C3 Component view: Device Control Service

Source: [`diagrams/c4/c3-component-device-control.mmd`](../../../diagrams/c4/c3-component-device-control.mmd). Render: [`rendered/c4/c3-component-device-control.svg`](../../../rendered/c4/c3-component-device-control.svg). Satisfies: C3-01..C3-05, GEN-01..GEN-07, GEN-09.

## Narrative

- Purpose and scope: the one Component view zooms into the Device Control Service, chosen because it carries the command path of the "switch ON a light" sequence diagram (research R-05). It shows the service's ten components and the five containers they use. The Automation & Scheduling Engine also sends rule commands to this service over HTTPS (Container view), into the same Command API Controller; it is left out here, because the catalogue keeps it to the Container and deployment views.
- Intake: the API Gateway forwards the command, with its idempotency key and correlation ID, to the Command API Controller. The controller looks up the device through the Device Registry Client, then (1) authorizes with the Authorization Checker and (2) validates with the Command Validator. A failed check answers 403 or 422 at once and stores no command.
- Record and dispatch: (3) the Command Tracker records the command as PENDING with a new commandId, idempotent per client request key, and a dispatch deadline, through the Command Repository in Core DB, and the controller answers 202 {commandId, PENDING}. (4) The tracker hands the command to the Command Dispatcher, which (5) publishes {commandId, correlation ID} to `homes/{homeId}/devices/{deviceId}/commands` (QoS 1, message expiry = ack timeout). Once it is published, the tracker marks the command SENT and saves its ack deadline.
- Acknowledge: (6) the hub's state report on `homes/{homeId}/devices/{deviceId}/state` reaches the Device Response Consumer, which matches it by commandId, and (7) the tracker marks the command ACKED, or FAILED on a device error. When no ack arrives by the ack deadline, the Timeout & Retry Handler retries with the same commandId and then marks the command TIMED_OUT. It also re-dispatches, through the Command Dispatcher and with the same commandId, a command still PENDING after its dispatch deadline (the service stopped before the publish); the hub ignores a commandId it has already applied, as QoS 1 can deliver duplicates anyway.
- Publish: (8) on every terminal state the tracker calls the Domain Event Publisher, which (9) publishes one outcome event to the Event Bus: `DeviceCommandAcknowledged` (ACKED) or `DeviceCommandFailed` (FAILED, TIMED_OUT). `DeviceStateChanged` is not published here: the Device State Service publishes it from the same state report, as the Container view and the sequence diagram show.
- State machine (data-model §4): PENDING → SENT → ACKED, FAILED or TIMED_OUT; ACKED, FAILED and TIMED_OUT are terminal. Every element outside the boundary (API Gateway, Device Registry Service, Core DB, Event Bus, IoT MQTT Broker) is the Container-view element of the same name.

## Diagram

![C3 Component view: Device Control Service](../../../rendered/c4/c3-component-device-control.svg)

## Source

```mermaid
---
config:
  c4:
    c4ShapeMargin: 55
    width: 170
---
%% Satisfies: C3-01..C3-05, GEN-01..GEN-07, GEN-09
C4Component
  title Component view: Device Control Service

  Container(registry, "Device Registry Service", "REST service (inventory, provisioning, capabilities)", "Which devices each home has and what they can do.")
  Container(apiGateway, "API Gateway", "Managed API gateway / Kong / Envoy", "Validates the JWT and routes command calls.")
  ContainerDb(coreDb, "Core DB", "PostgreSQL", "Device Control Service schema: commands, status, dispatch and ack deadlines.")
  ContainerQueue(eventBus, "Event Bus", "Kafka / RabbitMQ / NATS", "Internal domain events for other services.")
  ContainerQueue(mqttBroker, "IoT MQTT Broker", "Managed MQTT (e.g. AWS IoT Core / EMQX / HiveMQ)", "Device-facing publish/subscribe; hubs connect outbound; each hub certificate may use only its own homes/{homeId}/ topics.")

  Container_Boundary(deviceControl, "Device Control Service") {
    Component(registryClient, "Device Registry Client", "HTTP client", "Reads a device's home and capabilities.")
    Component(cmdApi, "Command API Controller", "REST controller", "Takes a command request, runs the checks, answers 202 {commandId, PENDING}.")
    Component(cmdRepo, "Command Repository", "SQL repository", "Stores each command, its status, idempotency key, dispatch and ack deadlines.")
    Component(eventPublisher, "Domain Event Publisher", "Event bus producer", "Publishes one command outcome event per finished command.")
    Component(dispatcher, "Command Dispatcher", "MQTT publisher (QoS 1)", "Sends a command to the hub on its command topic.")
    Component(responseConsumer, "Device Response Consumer", "MQTT subscriber (ack/state)", "Reads hub state reports and matches them to commands by commandId.")
    Component(authz, "Authorization Checker", "Policy check (user ↔ home ↔ device)", "Checks the user may control this device in this home, using the userId and homeId the API Gateway forwards from the validated JWT.")
    Component(cmdValidator, "Command Validator", "Capability + schema validation", "Checks the device supports the command and the payload is valid.")
    Component(timeoutHandler, "Timeout & Retry Handler", "Scheduler", "Re-dispatches PENDING commands past their dispatch deadline and SENT ones past their ack deadline (same commandId), then times them out.")
    Component(tracker, "Command Tracker", "State machine", "Owns each command's state: PENDING, SENT, ACKED, FAILED, TIMED_OUT.")
  }

  %% The pinned renderer draws only the first Rel as a straight line, so the one long link comes first.
  %% It centres label lines on the label point and puts the technology 17px below it, so a two-line label ends with an empty <br/> line.
  Rel(cmdApi, tracker, "3. Record PENDING, new commandId", "in-process call")
  Rel(apiGateway, cmdApi, "Intake: POST command with<br/>idempotency key + correlation ID<br/>", "HTTPS (internal)")
  Rel(cmdApi, registryClient, "Device lookup", "in-process call")
  Rel(registryClient, registry, "Gets the device record", "HTTPS (internal)")
  Rel(cmdApi, authz, "1. Authorize; on deny<br/>403, nothing stored<br/>", "in-process call")
  Rel(cmdApi, cmdValidator, "2. Validate; if invalid<br/>422, nothing stored<br/>", "in-process call")
  Rel(tracker, cmdRepo, "Saves state; SENT<br/>once published<br/>", "in-process call")
  Rel(cmdRepo, coreDb, "Reads and writes commands", "SQL/TCP")
  Rel(tracker, dispatcher, "4. Dispatch", "in-process call")
  Rel(dispatcher, mqttBroker, "5. Publish {commandId, correlation ID} to<br/>homes/{homeId}/devices/{deviceId}/commands<br/>", "MQTT/TLS, QoS 1, expiry = ack timeout")
  Rel(mqttBroker, responseConsumer, "6. State report {commandId} on<br/>homes/{homeId}/devices/{deviceId}/state<br/>", "MQTT/TLS subscription")
  Rel(responseConsumer, tracker, "7. Ack: ACKED, or<br/>FAILED on device error<br/>", "in-process call")
  Rel(timeoutHandler, tracker, "Unsent: re-send;<br/>no ack: retry,<br/>then TIMED_OUT<br/><br/>", "scheduled call")
  Rel(tracker, eventPublisher, "8. Terminal state", "in-process call")
  Rel(eventPublisher, eventBus, "9. DeviceCommandAcknowledged<br/>or DeviceCommandFailed<br/>{commandId}<br/><br/>", "Kafka/AMQP")

  %% Label offsets keep every label clear of boxes and lines in the pinned mmdc render.
  UpdateRelStyle(cmdApi, tracker, $offsetX="-178", $offsetY="27")
  UpdateRelStyle(apiGateway, cmdApi, $offsetX="0", $offsetY="-21")
  UpdateRelStyle(cmdApi, registryClient, $offsetX="-34", $offsetY="15")
  UpdateRelStyle(registryClient, registry, $offsetX="-132", $offsetY="-29")
  UpdateRelStyle(cmdApi, authz, $offsetX="-95", $offsetY="-26")
  UpdateRelStyle(cmdApi, cmdValidator, $offsetX="6", $offsetY="-20")
  UpdateRelStyle(tracker, cmdRepo, $offsetX="14", $offsetY="-30")
  UpdateRelStyle(cmdRepo, coreDb, $offsetX="5", $offsetY="-38")
  UpdateRelStyle(tracker, dispatcher, $offsetX="-17", $offsetY="15")
  UpdateRelStyle(dispatcher, mqttBroker, $offsetX="-273", $offsetY="-90")
  UpdateRelStyle(mqttBroker, responseConsumer, $offsetX="-46", $offsetY="-58")
  UpdateRelStyle(responseConsumer, tracker, $offsetX="-78", $offsetY="-23")
  UpdateRelStyle(timeoutHandler, tracker, $offsetX="-50", $offsetY="37")
  UpdateRelStyle(tracker, eventPublisher, $offsetX="6", $offsetY="-27")
  UpdateRelStyle(eventPublisher, eventBus, $offsetX="12", $offsetY="98")

  UpdateLayoutConfig($c4ShapeInRow="6", $c4BoundaryInRow="1")
```
