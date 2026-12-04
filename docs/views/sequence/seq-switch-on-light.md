# Sequence: switch ON a smart light

Source: [`diagrams/sequence/seq-switch-on-light.mmd`](../../../diagrams/sequence/seq-switch-on-light.mmd). Satisfies: SEQ-01..SEQ-08, GEN-01..GEN-07, GEN-09.

## Narrative

- **Acceptance (steps 1-9):** the Homeowner taps Switch ON in the Mobile App, which sends the command over HTTPS with a JWT and an idempotency key, so a resent request does not create a second command. The API Gateway validates the token and forwards the command with the key. The Device Control Service authorizes the user, validates the command, stores it in Core DB as `PENDING` and answers `202 Accepted {commandId}` straight away, so the app shows the light as *pending*, not ON.
- **Device round trip (steps 10-15):** the command is published over MQTT (QoS 1, TLS) on `homes/{homeId}/devices/{deviceId}/commands`, with an MQTT 5 message expiry equal to the ack timeout. The IoT MQTT Broker delivers it to the Smart Home Hub over the hub's outbound mTLS connection, and the hub turns the Smart Light on over Zigbee. The light's report goes back on the `.../state` topic.
- **Confirmation (steps 16-23):** the broker hands the state report to the Device Control Service as the ack. It marks the command `ACKED` and publishes `DeviceCommandAcknowledged`. Then `DeviceStateChanged` follows: the Device State Service updates the shadow and publishes it on the Event Bus, and the Realtime Gateway pushes the ON state over WSS to **both** the Mobile App and the Web App (`par`), with the same `{deviceId, state: ON, commandId}`. Only the ON state confirmed by the device changes what the apps show; the `202` only means the command was accepted.
- **Only one client connected:** the fan-out targets every connected client of the home. A client that is not connected at that moment reads the current state when it reconnects.
- **Failure branch (`alt`/`else`, steps 26-32):** if the hub is offline, the Device State Service has already marked it offline from the broker's MQTT Last Will, and no ack arrives. When the ack deadline passes, the Device Control Service republishes the command with the same `commandId` (one retry is drawn); when the ack timer expires after the retries, the command ends `TIMED_OUT`, `DeviceCommandFailed` is published, and both clients are told over WSS, with the `deviceId`. Each queued copy expires in the broker at the ack timeout, so a later reconnect cannot switch the light ON. The Mobile App clears its pending state, and both apps show the light OFF with a device-unreachable error.
- **Optional notification (`opt`, steps 24-25):** when the owner has notifications on, the Notification Service sends a push through APNs / FCM.

## Rendered

![Sequence: switch ON a smart light](../../../rendered/sequence/seq-switch-on-light.svg)

Drawing note: where a message or a `par` label crosses from one box to another (Smart Home Platform: client apps, Smart Home Platform: cloud backend, Home LAN), the box's border runs through its text, as the lifelines do: message text has no background. Reordering participants cannot clear it, because most messages cross a box border. The human accepted these crossings after the render review of 2026-12-04 (log `20261204T093802Z-human-render-review`).

## Source

```mermaid
---
config:
  sequence:
    width: 215
---
%% Satisfies: SEQ-01..SEQ-08, GEN-01..GEN-07, GEN-09
sequenceDiagram
    title Switch ON a smart light: async command, device round trip, real-time confirmation
    autonumber
    actor owner as Homeowner
    box Smart Home Platform: client apps
        participant mobile as Mobile App
        participant web as Web App
    end
    box Smart Home Platform: cloud backend
        participant realtime as Realtime Gateway
        participant apiGateway as API Gateway
        participant deviceControl as Device Control Service
        participant coreDb as Core DB
        participant eventBus as Event Bus
        participant notification as Notification Service
        participant deviceState as Device State Service
        participant mqttBroker as IoT MQTT Broker
    end
    box Home LAN
        participant hub as Smart Home Hub
        participant light as Smart Light
    end
    participant push as Push Notification Services

    Note over mobile,realtime: Same user signed in on both apps,<br/>each with a WSS connection open
    owner->>mobile: Tap Switch ON<br/>for the light
    mobile->>apiGateway: HTTPS POST command {deviceId, state: ON}<br/>with JWT bearer token and idempotency key
    apiGateway->>apiGateway: Validate JWT (signature, expiry, audience)<br/>
    apiGateway->>deviceControl: Forward command {userId, homeId,<br/>deviceId, state: ON,<br/>idempotency key} (HTTPS/REST)
    deviceControl->>deviceControl: Authorize: user may control deviceId in homeId<br/>
    deviceControl->>deviceControl: Validate command: on/off supported, state: ON<br/>
    deviceControl->>coreDb: Insert command {commandId, deviceId,<br/>state: ON, status: PENDING} (SQL)
    deviceControl-->>apiGateway: 202 Accepted {commandId,<br/>status: PENDING} (HTTPS)
    apiGateway-->>mobile: 202 Accepted {commandId, status: PENDING} (HTTPS)
    Note over mobile: Light shown as pending,<br/>not yet ON
    deviceControl-)mqttBroker: MQTT PUBLISH homes/{homeId}/devices/{deviceId}/commands<br/>{commandId, state: ON} (QoS 1, TLS,<br/>MQTT 5 message expiry = ack timeout)
    deviceControl->>coreDb: Update status: SENT,<br/>ack timer started (SQL)

    alt Hub online and the light acknowledges in time
        mqttBroker-)hub: MQTT deliver {commandId, state: ON}<br/>over the hub's outbound mTLS link
        hub-)light: Turn ON<br/>(Zigbee On/Off)
        light-)hub: Report on/off = ON<br/>(Zigbee)
        hub-)mqttBroker: MQTT PUBLISH homes/{homeId}/<br/>devices/{deviceId}/state<br/>{commandId, state: ON} (QoS 1)
        mqttBroker-)deviceControl: Ack: state report {commandId,<br/>state: ON} (MQTT subscription)
        deviceControl->>coreDb: Update status:<br/>ACKED (SQL)
        deviceControl-)eventBus: Publish DeviceCommandAcknowledged<br/>{commandId, homeId, deviceId}<br/>(Kafka / RabbitMQ / NATS)
        mqttBroker-)deviceState: State report {deviceId, state: ON,<br/>commandId} (MQTT subscription)
        deviceState-)eventBus: Shadow updated, publish DeviceStateChanged<br/>{homeId, deviceId, state: ON, commandId}<br/>(Kafka / RabbitMQ / NATS)
        eventBus-)realtime: DeviceStateChanged {homeId, deviceId,<br/>state: ON, commandId} (Kafka / RabbitMQ / NATS)
        par Fan-out to every connected client of the home
            realtime-)mobile: WSS push device.state<br/>{deviceId, state: ON, commandId}
        and
            realtime-)web: WSS push device.state<br/>{deviceId, state: ON, commandId}
        end
        Note over mobile,web: Both clients show<br/>the light as ON (confirmed)
        opt Owner enabled notifications for this device
            eventBus-)notification: DeviceStateChanged<br/>{deviceId, state: ON}<br/>(Kafka / RabbitMQ / NATS)
            notification-)push: Send push Light switched ON (HTTPS to APNs / FCM)
        end
    else Hub offline, so no ack before the timeout: TIMED_OUT
        Note over mqttBroker,light: Hub offline: the Device State Service has marked it<br/>offline (MQTT Last Will). Each queued copy expires<br/>in the broker at the ack timeout, so a later reconnect<br/>cannot switch the light ON. No state report arrives.
        deviceControl-)mqttBroker: Ack deadline passed: retry MQTT PUBLISH {commandId, state: ON}<br/>(same commandId and topic, QoS 1, TLS,<br/>message expiry = ack timeout)
        deviceControl->>deviceControl: Ack timer expires after retries, no state report for commandId<br/>
        deviceControl->>coreDb: Update status:<br/>TIMED_OUT (SQL)
        deviceControl-)eventBus: Publish DeviceCommandFailed<br/>{commandId, homeId, deviceId, status: TIMED_OUT}<br/>(Kafka / RabbitMQ / NATS)
        eventBus-)realtime: DeviceCommandFailed {commandId, homeId,<br/>deviceId, status: TIMED_OUT} (Kafka / RabbitMQ / NATS)
        par Tell every connected client of the home
            realtime-)mobile: WSS push command.failed<br/>{commandId, deviceId, status: TIMED_OUT}
        and
            realtime-)web: WSS push command.failed<br/>{commandId, deviceId, status: TIMED_OUT}
        end
        Note over mobile,realtime: Mobile App clears its pending state.<br/>Both apps show the light OFF<br/>with a device-unreachable error.
    end
```
