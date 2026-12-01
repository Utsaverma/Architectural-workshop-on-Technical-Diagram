# Deployment View: Smart Home Platform

Where every container runs, where the trust boundaries are, and how each connection is secured. Source: [`diagrams/deployment/deployment.mmd`](../../../diagrams/deployment/deployment.mmd).

## Narrative

- **Placement**: the Mobile App and the Web App run on the user's phone and browser; the Web App's assets come from the CDN backed by Static Web Hosting. All seven services run as Kubernetes Deployments in the private application subnet of one cloud region and VPC across three Availability Zones, beside the managed Event Bus; the data stores sit in the private data subnet.
- **Trust boundaries**: the Home LAN sits behind NAT with no inbound ports, and client devices are on the untrusted Internet. Only the cloud edge / public subnet (CDN, WAF, Load Balancer, API Gateway, MQTT endpoint) faces the Internet; services and the Event Bus are private, the databases accept traffic only from the application subnet, and the Identity Provider, APNs/FCM and Email/SMS stay outside the cloud boundary.
- **Hub link**: the Smart Home Hub dials out to the IoT MQTT Broker over MQTT on TLS, port 8883, authenticated both ways with mTLS and the hub's X.509 device certificate. The link is outbound-only, so the home router opens no port, and remote commands come back down this same connection.
- **Clients and internal traffic**: apps reach the cloud only over HTTPS and WSS on 443 through the WAF and Load Balancer, carrying OIDC JWTs that the API Gateway validates against the Identity Provider's keys. Every internal hop (REST, MQTT, Kafka, PostgreSQL, Redis, OTLP) uses TLS.
- **Secrets**: no credentials live in images or configuration. Services fetch database credentials and third-party API keys at runtime from the managed Secrets Manager, through a private endpoint, using their workload identity.
- **Notation**: an arrow points away from the side that opens the connection; the thick arrow is the hub link, dotted arrows are telemetry or optional paths, and Multi-AZ marks the redundant brokers, stores and node groups. Vendor names are illustrative only.

## Rendered diagram

![Deployment view: trust zones, placement and connection security](../../../rendered/deployment/deployment.svg)

## Source

```mermaid
---
title: Smart Home Platform - Deployment View (trust zones and connection security)
---
%% Satisfies: DEP-01..DEP-08, GEN-01..GEN-07, GEN-09
flowchart TB
  %% Arrows point away from the side that opens the connection.
  subgraph homeLan["Home LAN (private, behind NAT)"]
    devices["Smart Devices (Lights, Thermostats, Switches)<br/>[Zigbee / Z-Wave / Thread-Matter / Wi-Fi]"]
    hub["Smart Home Hub<br/>[Embedded Linux gateway, MQTT client]"]
    homeRouter["Home Router / Firewall<br/>[NAT, no inbound ports]"]
  end

  subgraph internet["Internet (untrusted)"]
    subgraph clientDevices["Client devices"]
      subgraph userPhone["User Mobile Device<br/>[iOS / Android]"]
        mobile["Mobile App<br/>[iOS / Android app]"]
      end
      subgraph userBrowser["Web Browser<br/>[Evergreen browser]"]
        web["Web App<br/>[React SPA, served by the CDN]"]
      end
    end
  end

  subgraph cloudRegion["Cloud region (illustrative: AWS eu-west-1)"]
    subgraph vpc["VPC (3 Availability Zones)"]
      subgraph cloudEdge["Cloud edge / Public subnet"]
        cdn["CDN<br/>[Edge service, e.g. CloudFront]"]
        webHosting["Static Web Hosting<br/>[Object storage bucket, CDN origin only]"]
        waf["WAF<br/>[Managed WAF]"]
        loadBalancer["Load Balancer<br/>[L7, TLS termination, Multi-AZ]"]
        apiGateway["API Gateway<br/>[Managed API gateway, JWT validation]"]
        mqttBroker["IoT MQTT Broker<br/>[Managed MQTT endpoint, port 8883, Multi-AZ]"]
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
        eventBus["Event Bus<br/>[Managed Kafka, brokers in 3 AZs]"]
      end
      subgraph dataSubnet["Private data subnet"]
        coreDb[("Core DB<br/>[Managed PostgreSQL, Multi-AZ]")]
        telemetryDb[("Telemetry DB<br/>[TimescaleDB, Multi-AZ]")]
        stateCache[("State Cache<br/>[Managed Redis, Multi-AZ replica]")]
      end
    end
    secretsManager["Secrets Manager<br/>[Managed service, e.g. AWS Secrets Manager / Vault]"]
    observability["Observability Stack<br/>[OpenTelemetry to metrics, logs, traces]"]
  end

  subgraph externalServices["External services (outside the cloud boundary)"]
    idp["Identity Provider<br/>[OIDC, e.g. Auth0 / Cognito / Keycloak]"]
    push["Push Notification Services<br/>[APNs, FCM]"]
    msgGateway["Email/SMS Gateway<br/>[optional, e.g. SES / Twilio]"]
  end

  hub -->|"Zigbee / Z-Wave / Thread / Wi-Fi<br/>(local radio, stays in the LAN)"| devices
  hub -->|"LAN uplink<br/>(NAT egress only, no port forwarding)"| homeRouter
  hub ==>|"MQTT over TLS, port 8883<br/>outbound-only: the hub dials out<br/>mTLS with X.509 device certificate"| mqttBroker

  web -->|"HTTPS 443 (SPA assets)"| cdn
  cdn -->|"HTTPS (origin access only)"| webHosting
  mobile & web -->|"HTTPS 443 (REST) and WSS 443<br/>(OIDC JWT from the Identity Provider)"| waf
  waf -->|"HTTPS 443 (filtered)"| loadBalancer
  loadBalancer -->|"HTTPS /api (TLS)"| apiGateway
  loadBalancer -->|"WSS /ws (TLS)"| realtime

  apiGateway -->|"REST over internal TLS"| k8sCluster
  apiGateway -->|"HTTPS 443 (JWKS for JWT validation)"| idp
  k8sCluster -->|"MQTT over TLS 8883<br/>(private endpoint)"| mqttBroker
  k8sCluster -->|"Kafka over TLS 9093"| eventBus
  k8sCluster -->|"PostgreSQL 5432 / Redis 6379 over TLS<br/>(only from the app subnet)"| dataSubnet
  k8sCluster -->|"HTTPS 443 via private endpoint<br/>(workload identity)"| secretsManager
  k8sCluster -.->|"OTLP over TLS<br/>(metrics, logs, traces)"| observability
  notification -->|"HTTPS 443 via NAT egress<br/>(APNs / FCM APIs)"| push
  notification -.->|"HTTPS 443 (optional)"| msgGateway

  style internet stroke:#c62828,stroke-width:2px,stroke-dasharray:6 4
  style homeLan stroke:#2e7d32,stroke-width:2px
  style cloudEdge stroke:#ef6c00,stroke-width:2px
  style appSubnet stroke:#1565c0,stroke-width:2px
  style dataSubnet stroke:#1565c0,stroke-width:2px
  style externalServices stroke:#6a1b9a,stroke-width:2px,stroke-dasharray:6 4
```
