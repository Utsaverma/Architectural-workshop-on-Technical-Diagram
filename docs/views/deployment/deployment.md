# Deployment View: Smart Home Platform

Where every container runs, where the trust boundaries are, and how each connection is secured. Source: [`diagrams/deployment/deployment.mmd`](../../../diagrams/deployment/deployment.mmd).

## Narrative

- **Placement**: the Mobile App and the Web App run on the user's phone and browser; the Web App's assets come from the CDN backed by Static Web Hosting. All seven services run as Kubernetes Deployments in the private application subnet of one cloud region and VPC across three Availability Zones, beside the managed Event Bus; the data stores sit in the private data subnet.
- **Trust boundaries**: the Home LAN sits behind the Home Router's NAT with no inbound ports, and client devices are on the untrusted Internet. Only the cloud edge / public subnet (CDN, WAF, Load Balancer, API Gateway, MQTT endpoint) faces the Internet; services and the Event Bus are private, the databases accept traffic only from the application subnet, and the Identity Provider, APNs/FCM and Email/SMS stay outside the cloud boundary.
- **Hub link**: the Smart Home Hub dials out to the IoT MQTT Broker over MQTT on TLS, port 8883, authenticated both ways with mTLS and the hub's X.509 device certificate. The session leaves the Home LAN through the Home Router's NAT and crosses the public Internet; it is outbound-only, so the router opens no port, and remote commands come back down this same connection.
- **Clients and internal traffic**: API calls (HTTPS 443) and WebSocket updates (WSS 443) go through the WAF and Load Balancer, carrying OIDC JWTs that the API Gateway validates against the Identity Provider's keys; the Web App's SPA assets come from the CDN over HTTPS 443. Every internal hop (REST, MQTT, Kafka, PostgreSQL, Redis, OTLP) uses TLS.
- **Secrets**: no credentials live in images or configuration. Services fetch database credentials and third-party API keys at runtime from the managed Secrets Manager, through a private endpoint, using their workload identity.
- **Notation**: an arrow points away from the side that opens the connection; the thick arrow is the hub link, dotted arrows are telemetry or optional paths, and blue arrows start or end on the Kubernetes Cluster border and stand for its services (labelled "services:"), not for the service drawn next to them. Zone borders: dashed means outside the trust boundary (red Internet, purple external services), green is the Home LAN, orange the public cloud edge, blue the private subnets. Multi-AZ marks the redundant brokers, stores and node groups. Vendor names are illustrative only.

## Rendered diagram

![Deployment view: trust zones, placement and connection security](../../../rendered/deployment/deployment.svg)

The image is scaled to the page width. [Open the full-size SVG](../../../rendered/deployment/deployment.svg) to read the labels at 100%.

## Source

```mermaid
---
title: Smart Home Platform - Deployment View (trust zones and connection security)
---
%% Satisfies: DEP-01..DEP-08, GEN-01..GEN-07, GEN-09
flowchart TB
  %% Arrows point away from the side that opens the connection.
  %% Blue arrows start or end on the Kubernetes Cluster border and stand for its services.
  subgraph homeLan["Home LAN (private, behind NAT)"]
    hub["Smart Home Hub<br/>[Embedded Linux, MQTT client]"]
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
        waf["WAF<br/>[Managed WAF]"]
        loadBalancer["Load Balancer<br/>[L7, TLS termination, Multi-AZ]"]
        apiGateway["API Gateway<br/>[Managed gateway, JWT validation]"]
        mqttBroker["IoT MQTT Broker<br/>[Managed MQTT, 8883, Multi-AZ]"]
      end
      subgraph appSubnet["Private application subnet"]
        subgraph k8sCluster["Kubernetes Cluster<br/>[Managed Kubernetes, Multi-AZ node groups]"]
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
  hub ==>|"MQTT over TLS, port 8883, outbound-only<br/>via Home Router NAT, over the public Internet<br/>mTLS with X.509 device certificate"| mqttBroker

  web -->|"HTTPS 443 (SPA assets)"| cdn
  cdn -->|"HTTPS (origin access only)"| webHosting
  mobile & web -->|"HTTPS 443 (REST) and WSS 443<br/>with OIDC JWT"| waf
  waf -->|"HTTPS 443 (filtered)"| loadBalancer
  loadBalancer -->|"HTTPS /api (TLS)"| apiGateway
  loadBalancer -->|"WSS /ws (TLS)"| realtime

  apiGateway -->|"to the services: REST over internal TLS"| k8sCluster
  apiGateway -->|"HTTPS 443 (JWKS for JWT validation)"| idp
  k8sCluster -->|"services: MQTT over TLS 8883<br/>(private endpoint)"| mqttBroker
  k8sCluster -->|"services: Kafka over TLS 9093"| eventBus
  k8sCluster -->|"services: PostgreSQL 5432 / Redis 6379<br/>over TLS, only from the app subnet"| dataSubnet
  k8sCluster -->|"services: HTTPS 443 via private endpoint<br/>(workload identity)"| secretsManager
  k8sCluster -.->|"services: OTLP over TLS<br/>(metrics, logs, traces)"| observability
  notification -->|"HTTPS 443 via NAT egress<br/>(APNs / FCM)"| push
  notification -.->|"HTTPS 443 (optional)"| msgGateway

  style internet stroke:#c62828,stroke-width:2px,stroke-dasharray:6 4
  style homeLan stroke:#2e7d32,stroke-width:2px
  style cloudEdge stroke:#ef6c00,stroke-width:2px
  style appSubnet stroke:#1565c0,stroke-width:2px
  style dataSubnet stroke:#1565c0,stroke-width:2px
  style externalServices stroke:#6a1b9a,stroke-width:2px,stroke-dasharray:6 4
  linkStyle 11,13,14,15,16,17 stroke:#1565c0,stroke-width:2px
```
