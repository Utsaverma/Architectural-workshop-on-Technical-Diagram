# C1 System Context: Smart Home Platform

## Narrative

- Purpose: shows who uses the Smart Home Platform and which outside systems it depends on. The platform, its mobile and web apps and their cloud backend, is one box; its insides are in the Container view (C1-01, C1-06).
- Users: the Homeowner and the Household Member control devices and watch live status through the mobile and web apps, at home or remotely over the internet. The Homeowner also manages schedules and rules (C1-02, FC-01, FC-04).
- Home side: the Smart Home Hub sits on the home network and drives the lights, thermostats and switches over local protocols. It keeps an outbound, TLS-secured link to the platform, so the home opens no inbound ports (C1-03, A-01, A-02).
- External services: the Identity Provider signs users in (OIDC), and Push Notification Services (APNs, FCM) deliver alerts on device events (C1-04, FC-05). The optional Email/SMS Gateway is not shown.
- Every arrow says what flows (C1-05). Technology and protocols start at the Container level.

![C1 System Context diagram of the Smart Home Platform](../../../rendered/c4/c1-context.svg)

Legend: dark blue = person, blue = the system in scope, grey = external system. An arrow points the way the request or data flows; a two-headed arrow flows both ways.

## Source

The image above is the reference render (pinned `mmdc` with `scripts/puppeteer-config.json`); a live Mermaid preview of this block may lay labels out differently.

```mermaid
---
config:
  c4:
    c4ShapeMargin: 70
---
%% Satisfies: C1-01..C1-06, FC-01, FC-02, FC-04, FC-05, GEN-01..GEN-07, GEN-09
C4Context
  title System Context: Smart Home Platform

  Person(owner, "Homeowner", "Owns the home. Uses the mobile and web apps to control devices, watch status and manage schedules and rules.")
  Person(member, "Household Member", "Lives in the home. Uses the mobile and web apps to control devices and watch status.")

  System(smartHome, "Smart Home Platform", "Mobile and web apps and their cloud backend: remote device control, live status, schedules and rules, notifications.")
  System_Ext(idp, "Identity Provider", "OIDC sign-in and token issuer (e.g. Auth0, Cognito, Keycloak).")

  System_Ext(hub, "Smart Home Hub", "Gateway on the home network. Holds an outbound, TLS-secured link to the platform.")
  System_Ext(push, "Push Notification Services", "APNs and FCM deliver alerts to phones and browsers.")

  System_Ext(devices, "Smart Devices (Lights, Thermostats, Switches)", "Zigbee, Z-Wave, Thread/Matter or Wi-Fi devices in the home.")

  Rel(owner, smartHome, "Controls devices, views live status,<br/>manages schedules and rules<br/>(mobile and web apps, over the internet)")
  Rel(member, smartHome, "Controls devices and<br/>views live status<br/>(mobile and web apps, over the internet)")
  Rel(smartHome, idp, "Signs users in")
  BiRel(smartHome, hub, "Sends device commands,<br/>receives device state<br/>(over the hub's outbound link)")
  Rel(hub, devices, "Switches, dims and reads<br/>devices on the home network")
  Rel(smartHome, push, "Sends notifications<br/>on device events")

  UpdateRelStyle(owner, smartHome, $offsetX="-240")
  UpdateRelStyle(member, smartHome, $offsetX="40")
  UpdateRelStyle(smartHome, idp, $offsetX="-45", $offsetY="-20")
  UpdateRelStyle(smartHome, hub, $offsetX="-185")
  UpdateRelStyle(hub, devices, $offsetX="12")
  UpdateRelStyle(smartHome, push, $offsetX="40")
  UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```
