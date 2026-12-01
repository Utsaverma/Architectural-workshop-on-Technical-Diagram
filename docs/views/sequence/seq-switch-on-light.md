# Sequence: switch ON a smart light

Source: [`diagrams/sequence/seq-switch-on-light.mmd`](../../../diagrams/sequence/seq-switch-on-light.mmd). Satisfies: SEQ-01..SEQ-08, GEN-01..GEN-09.

## Narrative

- **Acceptance (steps 1-9):** the Homeowner taps Switch ON in the Mobile App, which sends the command over HTTPS with a JWT. The API Gateway validates the token. The Device Control Service authorizes the user, validates the command, stores it in Core DB as `PENDING` and answers `202 Accepted {commandId}` straight away, so the app shows the light as *pending*, not ON.
- **Device round trip (steps 10-15):** the command is published over MQTT (QoS 1, TLS) on `homes/{homeId}/devices/{deviceId}/commands`. The IoT MQTT Broker delivers it to the Smart Home Hub over the hub's outbound mTLS connection, and the hub turns the Smart Light on over Zigbee. The light's report goes back on the `.../state` topic.
- **Confirmation (steps 16-22):** the Device State Service updates the shadow and publishes `DeviceStateChanged` on the Event Bus. The Device Control Service marks the command `ACKED`, and the Realtime Gateway pushes the ON state over WSS to **both** the Mobile App and the Web App (`par`). Only the ON state confirmed by the device changes what the apps show; the `202` only means the command was accepted.
- **Only one client connected:** the fan-out targets every connected client of the home. A client that is not connected at that moment reads the current state when it reconnects.
- **Failure branch (`alt`/`else`, steps 25-30):** if the hub is offline or the light does not acknowledge before the timeout, the command ends `TIMED_OUT` (`FAILED` on a device error), `DeviceCommandFailed` is published and both clients are told over WSS. The pending state is cleared and the light is still shown OFF.
- **Optional notification (`opt`, steps 23-24):** when the owner has notifications on, the Notification Service sends a push through APNs / FCM.

## Rendered

![Sequence: switch ON a smart light](../../../rendered/sequence/seq-switch-on-light.svg)

## Source

```mermaid
%% Satisfies: SEQ-01..SEQ-08, GEN-01..GEN-09
sequenceDiagram
    title Switch ON a smart light: async command, device round trip, real-time confirmation
    autonumber
    actor owner as Homeowner
    box Clients
        participant mobile as Mobile App
        participant web as Web App
    end
    box Smart Home Platform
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
    mobile->>apiGateway: HTTPS POST command {deviceId, state: ON}<br/>with JWT bearer token
    apiGateway->>apiGateway: Validate JWT access token<br/>(signature, expiry, audience)
    apiGateway->>deviceControl: Forward command {userId, homeId,<br/>deviceId, state: ON} (HTTPS/REST)
    deviceControl->>deviceControl: Authorize: user may control<br/>deviceId in homeId
    deviceControl->>deviceControl: Validate command: on/off<br/>supported, state: ON
    deviceControl->>coreDb: Insert command {commandId, deviceId,<br/>state: ON, status: PENDING} (SQL)
    deviceControl-->>apiGateway: 202 Accepted<br/>{commandId, status: PENDING}
    apiGateway-->>mobile: 202 Accepted {commandId, status: PENDING} (HTTPS)
    Note over mobile: Light shown as pending,<br/>not yet ON
    deviceControl-)mqttBroker: MQTT PUBLISH homes/{homeId}/devices/{deviceId}/commands<br/>{commandId, state: ON} (QoS 1, TLS)
    deviceControl->>coreDb: Update status: SENT,<br/>ack timer started (SQL)

    alt Hub online and the light acknowledges in time
        mqttBroker-)hub: MQTT deliver {commandId, state: ON}<br/>over the hub's outbound mTLS link
        hub-)light: Turn ON<br/>(Zigbee On/Off)
        light-)hub: Report on/off = ON<br/>(Zigbee)
        hub-)mqttBroker: MQTT PUBLISH homes/{homeId}/<br/>devices/{deviceId}/state<br/>{commandId, state: ON} (QoS 1)
        mqttBroker-)deviceState: State report {deviceId, state: ON,<br/>commandId} (MQTT subscription)
        deviceState-)eventBus: Shadow updated, publish DeviceStateChanged<br/>{homeId, deviceId, state: ON, commandId}
        eventBus-)deviceControl: DeviceStateChanged<br/>matches commandId
        deviceControl->>coreDb: Update status:<br/>ACKED (SQL)
        eventBus-)realtime: DeviceStateChanged {homeId, deviceId, state: ON}
        par Fan-out to every connected client of the home
            realtime-)mobile: WSS push device.state<br/>{deviceId, state: ON, commandId}
        and
            realtime-)web: WSS push device.state<br/>{deviceId, state: ON}
        end
        Note over mobile,web: Both clients show<br/>the light as ON (confirmed)
        opt Owner enabled notifications for this device
            eventBus-)notification: DeviceStateChanged<br/>{deviceId, state: ON}
            notification-)push: Send push Light switched ON (HTTPS to APNs / FCM)
        end
    else Hub offline or no ack before the timeout: TIMED_OUT (FAILED on a device error)
        Note over mqttBroker,light: Hub offline, so the QoS 1 command waits in the broker,<br/>or the light does not answer the hub. No state report arrives.
        deviceControl->>deviceControl: Ack timer expires,<br/>retries exhausted
        deviceControl->>coreDb: Update status:<br/>TIMED_OUT (SQL)
        deviceControl-)eventBus: Publish DeviceCommandFailed<br/>{commandId, deviceId, status: TIMED_OUT}
        eventBus-)realtime: DeviceCommandFailed {homeId, commandId, status: TIMED_OUT}
        par Tell every connected client of the home
            realtime-)mobile: WSS push command.failed<br/>{commandId, status: TIMED_OUT}
        and
            realtime-)web: WSS push command.failed<br/>{commandId, status: TIMED_OUT}
        end
        Note over mobile,web: Pending cleared: light still shown OFF,<br/>device unreachable error shown
    end
```
