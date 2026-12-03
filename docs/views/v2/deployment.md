# Deployment view v2: offline local fallback on the Home LAN

The v2 deployment view (AI-03). The zones, nodes and connections of v1 stay; the Smart Home Hub becomes a zone of its own with the four hub components, and the Mobile App gains a LAN path to it.

Compare with the [v1 deployment view](../deployment/deployment.md). Changed elements, affected views and prompts: [before/after summary](../../ai-mcp-notes.md#architecture-evolution).

![Deployment view v2: offline local fallback on the Home LAN](../../../rendered/v2/deployment.svg)

[Open the full-size SVG](../../../rendered/v2/deployment.svg)

## Narrative

- **What changed (AI-03)**: the Smart Home Hub runs the Local Control API, the Local Automation Engine, the Cloud Sync Agent and the Local State Store (SQLite). When the cloud is unreachable, a phone on the home Wi-Fi reaches the Local Control API over HTTPS/WSS with TLS, finds the hub by mDNS, and the hub checks the app's JWT against cached Identity Provider keys. The path stays inside the Home LAN.
- **Trust boundaries**: the same zones as v1: the Home LAN behind NAT, the client devices on the untrusted Internet, the public cloud edge, the private application and data subnets, and the external services. The LAN path crosses no cloud boundary, and the Home Router still opens no inbound port. The green dotted LAN arrow starts at the Mobile App, which is drawn in the Internet zone; that zone crossing is a drawing convention only: on the offline path the same phone is joined to the home Wi-Fi, so the request starts inside the Home LAN and never passes the Home Router (the arrow's label says so).
- **Hub link**: the Cloud Sync Agent holds the hub's only cloud connection: MQTT over TLS on port 8883, outbound-only through the Home Router's NAT, mTLS with the hub's X.509 device certificate, and a topic ACL limited to its own homeId topics. While the cloud is unreachable it queues state changes in the Local State Store and replays them when it reconnects.
- **Clients (443)**: unchanged: the Web App's assets come from the CDN over HTTPS 443, and the Mobile App and the Web App reach the WAF with HTTPS 443 (REST) and WSS 443 with an OIDC JWT.
- **Secrets**: unchanged in the cloud: the services read their secrets from the Secrets Manager through a private endpoint. On the hub, the mTLS private key stays on the hub; the Identity Provider keys it caches are public keys.
- **Notation**: red dashed border: the untrusted Internet; green border: the Home LAN, and the green dotted arrow: the offline LAN path; orange border: the public cloud edge; blue borders: the private subnets, and blue arrows start or end on the Kubernetes Cluster border and stand for its services; purple dashed border: the external services. Arrows on the Smart Home Hub border stand for the hub; its Cloud Sync Agent holds the MQTT link.

## Source

The image above is the reference render, made by `scripts/render.py` with the pinned `mmdc`; the gate checks that it matches the source. A live Mermaid preview of the block below may lay it out differently.

```mermaid
---
title: Smart Home Platform - Deployment View v2 (offline local fallback on the Home LAN)
---
%% Satisfies: AI-03, DEP-01..DEP-08, GEN-01..GEN-07, GEN-09
flowchart TB
  %% Arrows point away from the side that opens the connection.
  %% Blue arrows start or end on the Kubernetes Cluster border and stand for its services.
  %% Arrows on the Smart Home Hub border stand for the hub's components.
  subgraph homeLan["Home LAN (private, behind NAT)"]
    subgraph hub["Smart Home Hub<br/>[Embedded Linux gateway]"]
      cloudSync["Cloud Sync Agent<br/>[MQTT client, queue + reconnect sync]"]
      localStore[("Local State Store<br/>[Embedded DB, SQLite]")]
      localAutomation["Local Automation Engine<br/>[Cached schedules and rules]"]
      localApi["Local Control API<br/>[HTTPS/WSS<br/>on the LAN,<br/>mDNS<br/>discovery]"]
    end
    devices["Smart Devices (Lights, Thermostats, Switches)<br/>[Zigbee / Z-Wave / Thread-Matter / Wi-Fi]"]
    homeRouter["Home Router / Firewall<br/>[NAT, no inbound ports]"]
  end

  subgraph internet["Internet (untrusted)"]
    subgraph clientDevices["Client devices"]
      subgraph userPhone["User Mobile Device<br/>[iOS / Android]"]
        mobile["Mobile App<br/>[iOS / Android app]"]
      end
      subgraph userBrowser["Web Browser<br/>[Evergreen browser]"]
        web["Web App<br/>[React SPA]"]
      end
    end
  end

  subgraph cloudRegion["Cloud region (illustrative: AWS eu-west-1)"]
    subgraph vpc["VPC (3 Availability Zones)"]
      subgraph cloudEdge["Cloud edge / Public subnet"]
        cdn["CDN<br/>[Edge service]"]
        webHosting["Static Web Hosting<br/>[Object storage, CDN origin only]"]
        waf["WAF<br/>[Managed<br/>WAF]"]
        loadBalancer["Load Balancer<br/>[L7, TLS termination, Multi-AZ]"]
        apiGateway["API Gateway<br/>[Managed gateway, JWT validation, Multi-AZ]"]
        mqttBroker["IoT MQTT Broker<br/>[Managed MQTT, 8883, Multi-AZ]"]
      end
      subgraph appSubnet["Private application subnet"]
        subgraph k8sCluster["Kubernetes Cluster<br/>[Managed Kubernetes, Multi-AZ node groups, 2+ replicas per service]"]
          realtime["Realtime Gateway<br/>[Kubernetes Deployment]"]
          userHome["User & Home Service<br/>[Kubernetes Deployment]"]
          registry["Device Registry Service<br/>[Kubernetes Deployment]"]
          deviceControl["Device Control Service<br/>[Kubernetes Deployment]"]
          deviceState["Device State Service<br/>[Kubernetes Deployment]"]
          automation["Automation & Scheduling Engine<br/>[Kubernetes Deployment]"]
          notification["Notification Service<br/>[Kubernetes Deployment]"]
        end
        eventBus["Event Bus<br/>[Managed Kafka, 3 AZs]"]
      end
      subgraph dataSubnet["Private data subnet"]
        coreDb[("Core DB<br/>[PostgreSQL, Multi-AZ]")]
        telemetryDb[("Telemetry DB<br/>[TimescaleDB, Multi-AZ]")]
        stateCache[("State Cache<br/>[Redis, Multi-AZ]")]
      end
    end
    secretsManager["Secrets Manager<br/>[Managed secrets store]"]
    observability["Observability Stack<br/>[OpenTelemetry backend]"]
  end

  subgraph externalServices["External services"]
    idp["Identity Provider<br/>[OIDC]"]
    push["Push Notification Services<br/>[APNs, FCM]"]
    msgGateway["Email/SMS Gateway<br/>[optional]"]
  end

  hub -->|"Zigbee / Z-Wave / Thread / Wi-Fi<br/>(local radio, stays in the LAN)"| devices
  hub -->|"Ethernet / Wi-Fi LAN uplink"| homeRouter
  homeRouter -->|"NAT egress only, no inbound ports<br/>(carries the hub's TCP 8883 session)"| internet
  hub ==>|"Cloud Sync Agent: MQTT over TLS, port 8883, outbound-only<br/>via Home Router NAT, over the public Internet<br/>mTLS with X.509 device certificate<br/>topic ACL: its own homeId topics only"| mqttBroker

  web -->|"HTTPS 443 (SPA assets)"| cdn
  cdn -->|"HTTPS (origin access only)"| webHosting
  mobile & web -->|"HTTPS 443 (REST) and WSS 443<br/>with OIDC JWT"| waf
  waf -->|"HTTPS 443 (filtered)"| loadBalancer
  loadBalancer -->|"HTTPS /api (TLS)"| apiGateway
  loadBalancer -->|"WSS /ws (TLS),<br/>JWT checked on connect"| realtime

  apiGateway -->|"to the services: REST over internal TLS"| k8sCluster
  apiGateway -->|"HTTPS 443 (JWKS for JWT validation, cached)"| idp
  k8sCluster -->|"services: MQTT over TLS 8883<br/>(private endpoint)"| mqttBroker
  k8sCluster -->|"services: Kafka over TLS 9093"| eventBus
  k8sCluster -->|"services: PostgreSQL 5432 / Redis 6379<br/>over TLS, only from the app subnet"| dataSubnet
  k8sCluster -->|"services: HTTPS 443 via private endpoint<br/>(workload identity)"| secretsManager
  k8sCluster -.->|"services: OTLP over TLS<br/>(metrics, logs, traces)"| observability
  notification -->|"HTTPS 443 via NAT egress<br/>(APNs / FCM)"| push
  notification -.->|"HTTPS 443 (optional)"| msgGateway
  mobile -.->|"Offline fallback, same phone joined to the home Wi-Fi:<br/>starts inside the Home LAN, never passes the Home Router;<br/>HTTPS / WSS with TLS to the hub, found by mDNS,<br/>JWT checked against cached Identity Provider keys"| localApi


  localApi <-->|"Local IPC: commands and rule updates<br/>from the cloud, state changes to it"| cloudSync

  style internet stroke:#c62828,stroke-width:2px,stroke-dasharray:6 4
  style homeLan stroke:#2e7d32,stroke-width:2px
  style cloudEdge stroke:#ef6c00,stroke-width:2px
  style appSubnet stroke:#1565c0,stroke-width:2px
  style dataSubnet stroke:#1565c0,stroke-width:2px
  style externalServices stroke:#6a1b9a,stroke-width:2px,stroke-dasharray:6 4
  linkStyle 11,13,14,15,16,17 stroke:#1565c0,stroke-width:2px
  linkStyle 20 stroke:#2e7d32,stroke-width:2px
```
