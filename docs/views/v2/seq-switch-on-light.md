# Sequence v2: switch ON a smart light, with offline local fallback

The v2 sequence (AI-03). The v1 cloud path is the first branch of a new `alt` block; the second branch is the LAN path when the cloud is unreachable, and an `opt` block after it shows the resync.

Compare with the [v1 sequence](../sequence/seq-switch-on-light.md). Changed elements, affected views and prompts: [before/after summary](../../ai-mcp-notes.md#architecture-evolution).

![Sequence v2: switch ON a smart light, with offline local fallback](../../../rendered/v2/seq-switch-on-light.svg)

[Open the full-size SVG](../../../rendered/v2/seq-switch-on-light.svg)

## Narrative

- **Cloud reachable (the v1 path)**: the API Gateway validates the JWT; the Device Control Service authorizes and validates the command, records it and accepts it with `202 Accepted` and its commandId (pending). The light's state report confirms it, and the Realtime Gateway pushes the confirmed ON state to both the Mobile App and the Web App. If the hub is offline to the cloud, the command ends TIMED_OUT and both apps are told it failed.
- **Cloud unreachable (AI-03)**: the Mobile App gets no answer from the cloud, finds the hub on the home LAN by mDNS and sends the command to the Local Control API over HTTPS with its cached JWT. The hub checks the token with cached Identity Provider keys, authorizes the user for the home, switches the light through the hub radio (Zigbee) and answers `200 OK` with the confirmed state. No cloud participant takes part.
- **Resync**: when the cloud link is back, the Cloud Sync Agent reconnects and publishes the queued state on the device's state topic. The Device State Service updates the shadow, and the Web App, which needs the cloud, catches up through the Realtime Gateway. The reported state is what the device did (device-authoritative); cloud commands sent during the outage expired, as in v1.
- **One client connected**: a client that was disconnected sees the current state when it reconnects, on either path.
- **Participants**: only two hub components take part (the Local Control API and the Cloud Sync Agent, as `data-model.md` §1.5 lists for this view). A note at the top says both run on the Smart Home Hub, and that in the cloud path the Smart Home Hub lifeline stands for the whole hub: its MQTT session (the Cloud Sync Agent's), its command path (the Local Control API) and its radio. The v1 optional notification step (SEQ-08, COULD) and its two participants are left out, to stay within 15 participants.

## Source

The image above is the reference render, made by `scripts/render.py` with the pinned `mmdc`; the gate checks that it matches the source. A live Mermaid preview of the block below may lay it out differently.

Drawing note: where a message or a `par` label crosses from one box to another (Smart Home Platform: client apps, Smart Home Platform: cloud backend, Home LAN), the box's border runs through its text, as the lifelines do: message text has no background. Reordering participants cannot clear it, because most messages cross a box border. The human accepted these crossings after the render review of 2026-12-04 (log `20261204T093802Z-human-render-review`).

```mermaid
---
config:
  sequence:
    width: 215
---
%% Satisfies: AI-03, SEQ-01..SEQ-07, GEN-01..GEN-07, GEN-09
sequenceDiagram
    title v2 Switch ON a smart light: cloud path, LAN fallback when the cloud is unreachable, resync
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
        participant deviceState as Device State Service
        participant mqttBroker as IoT MQTT Broker
    end
    box Home LAN
        participant cloudSync as Cloud Sync Agent
        participant hub as Smart Home Hub
        participant localApi as Local Control API
        participant light as Smart Light
    end

    Note over mobile,realtime: Same user signed in on both apps,<br/>each with a WSS connection open
    Note over cloudSync,localApi: Cloud Sync Agent and Local Control API<br/>run on the Smart Home Hub. In the cloud path,<br/>the Smart Home Hub lifeline stands for the whole hub:<br/>its MQTT session, its command path and its radio.
    owner->>mobile: Tap Switch ON<br/>for the light

    alt Cloud reachable: the v1 cloud path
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
            deviceState-)eventBus: Shadow updated, publish<br/>DeviceStateChanged {homeId,<br/>deviceId, state: ON, commandId}<br/>(Kafka / RabbitMQ / NATS)
            eventBus-)realtime: DeviceStateChanged {homeId, deviceId,<br/>state: ON, commandId} (Kafka / RabbitMQ / NATS)
            par Fan-out to every connected client of the home
                realtime-)mobile: WSS push device.state<br/>{deviceId, state: ON, commandId}
            and
                realtime-)web: WSS push device.state<br/>{deviceId, state: ON, commandId}
            end
            Note over mobile,web: Both clients show<br/>the light as ON (confirmed)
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

    else Cloud unreachable: the Mobile App is on the home LAN
        Note over mobile,web: No answer from the cloud.<br/>Hub found by mDNS.
        mobile->>localApi: HTTPS POST command {deviceId, state: ON} on the home LAN<br/>(TLS to the hub) with the cached JWT bearer token<br/>and idempotency key
        localApi->>localApi: Validate JWT (cached IdP keys), authorize for homeId<br/>
        localApi-)light: Turn ON through the hub radio<br/>(Zigbee On/Off)
        light-)localApi: Report on/off = ON<br/>(Zigbee, hub radio)
        localApi-->>mobile: 200 OK {deviceId, state: ON}<br/>(HTTPS on the LAN)
        Note over mobile: Light shown ON,<br/>confirmed<br/>by the hub
        Note over cloudSync,localApi: Local Control API hands the new state to the Cloud<br/>Sync Agent, which queues it in the Local State Store
        Note over web: Needs the cloud:<br/>waits for<br/>the resync
    end

    opt Cloud link back after an outage: the hub reconnects and replays its queue
        cloudSync-)mqttBroker: MQTT PUBLISH homes/{homeId}/<br/>devices/{deviceId}/state<br/>{deviceId, state: ON}<br/>(QoS 1, TLS, queued state)
        Note over deviceState,cloudSync: Device-authoritative: the hub reports what the<br/>device did, cloud commands from the outage expired
        mqttBroker-)deviceState: State report {deviceId, state: ON}<br/>(MQTT subscription)
        deviceState-)eventBus: Shadow updated, publish<br/>DeviceStateChanged<br/>{homeId, deviceId, state: ON}<br/>(Kafka / RabbitMQ / NATS)
        eventBus-)realtime: DeviceStateChanged {homeId, deviceId,<br/>state: ON} (Kafka / RabbitMQ / NATS)
        par Catch-up for every connected client of the home
            realtime-)mobile: WSS push device.state<br/>{deviceId, state: ON}
        and
            realtime-)web: WSS push device.state<br/>{deviceId, state: ON}
        end
        Note over mobile,web: Web App catches up:<br/>both show the light ON
    end
```
