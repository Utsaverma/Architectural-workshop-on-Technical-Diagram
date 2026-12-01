"""Unit tests for tests/helpers.py: the shared Mermaid parser and catalogue loader (T006).

Every test runs on an inline fixture snippet, so the parser is proven before any real
diagram exists. Run: python3 -m unittest tests.test_helpers
"""
import os
import tempfile
import textwrap
import unittest

from tests import helpers


def dd(text):
    return textwrap.dedent(text).lstrip("\n")


# --------------------------------------------------------------------------- fixtures
C4_CONTEXT = dd("""
    %% Satisfies: C1-01..C1-03, GEN-03
    C4Context
      title System Context of the Smart Home Platform
      %% a plain comment line
      Person(owner, "Homeowner", "Owns the home")
      Person_Ext(guest, "Guest")
      Enterprise_Boundary(home, "Home") {
        System_Ext(hub, "Smart Home Hub", "Gateway, MQTT client")
        System_Ext(devices, "Smart Devices (Lights, Thermostats, Switches)", "Zigbee, Z-Wave")
      }
      System(smartHome, "Smart Home Platform", "Cloud platform", $tags="core")
      Rel(owner, smartHome, "Controls devices with", "HTTPS")
      BiRel(hub, devices, "Controls, reads state")
      Rel(smartHome, hub, "Sends commands to", $techn="MQTT/TLS")
      UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
    """)

C4_CONTAINER = dd("""
    C4Container
    title Containers of the Smart Home Platform
    %% Satisfies: C2-01
    Person(owner, "Homeowner")
    System_Boundary(smartHome, "Smart Home Platform") {
      Container(apiGateway, "API Gateway", "Managed API gateway", "Single entry point")
      Container_Boundary(core, "Core services") {
        Container(deviceControl, "Device Control Service", "REST + MQTT publisher")
        ContainerDb(coreDb, "Core DB", "PostgreSQL")
      }
      ContainerQueue(eventBus, "Event Bus", "Kafka / RabbitMQ / NATS")
    }
    Rel(owner, apiGateway, "Calls", "HTTPS/REST")
    Rel_D(deviceControl, coreDb, "Reads and writes", "SQL/TLS")
    """)

C4_COMPONENT = dd("""
    C4Component
    title Components of the Device Control Service
    Container(apiGateway, "API Gateway", "Envoy")
    Container_Boundary(deviceControl, "Device Control Service") {
      Component(cmdApi, "Command API Controller", "REST controller", "Accepts commands")
      Component(dispatcher, "Command Dispatcher", "MQTT publisher (QoS 1)")
    }
    Rel(apiGateway, cmdApi, "Forwards command", "HTTPS")
    Rel(cmdApi, dispatcher, "Dispatches", "in-process call")
    """)

SEQUENCE = dd("""
    ---
    title: Switch ON a smart light
    ---
    %% Satisfies: SEQ-01..SEQ-03
    sequenceDiagram
      autonumber
      actor owner as Homeowner
      box Cloud
        participant apiGateway as API Gateway
        participant deviceControl as Device Control Service
      end
      participant hub as Smart Home Hub
      owner->>+apiGateway: POST /devices/{id}/commands {on}
      apiGateway->>deviceControl: Forward command (HTTPS)
      deviceControl-)hub: Publish command: QoS 1
      Note over deviceControl,hub: MQTT over TLS
      alt ack received
        hub--)deviceControl: Ack
        opt notify
          deviceControl->>push: Send push
        end
      else timeout
        deviceControl-->>apiGateway: 504 Timeout
      end
      par fan out
        deviceControl->>owner: State changed
      and
        deviceControl-xhub: Cancel
      end
      apiGateway-->>-owner: 202 Accepted
    """)

FLOWCHART = dd("""
    ---
    title: Deployment overview
    ---
    %% Satisfies: DEP-01, DEP-02
    flowchart LR
      classDef zone fill:#eee
      userPhone["User Mobile Device<br/>iOS / Android"]
      subgraph cloud["Cloud region"]
        direction TB
        lb[/"Load Balancer"/]
        subgraph k8sCluster["Kubernetes Cluster"]
          deviceControl["Device Control Service<br/>[Kubernetes Deployment]"]
          api(API Gateway)
        end
        coreDb[(Core DB)]
      end
      subgraph home[Home LAN]
        hub{{"Smart Home Hub"}}
        light((Smart Light))
      end
      userPhone -->|HTTPS| lb
      lb -- TLS 1.3 --> api --> deviceControl
      deviceControl -.->|"SQL/TLS"| coreDb
      deviceControl ==>|MQTT| hub
      hub --- light
      hub & light -->|status| k8sCluster
      note>Zone note]
      class cloud zone
      style hub fill:#fff
    """)

GRAPH = dd("""
    graph TD
      A[Start] --> B{Is it?}
      B -->|Yes| C[OK]; C --> D
      C -. maybe .-> E
      X --> Y
      Y["Why"]
      F@{ shape: cyl, label: "Store" }
    """)

# Zone membership (FND-01-01). Each source was rendered with the pinned mmdc 12.2.0 on
# 2026-12-01, and every node was drawn inside the cluster given in the expected parents.
ZONES = {
    # an edge inside sibling zoneA names 'store', which is labelled later inside zoneB
    "edge mention in a sibling zone that closes first": (dd("""
        flowchart LR
          subgraph zoneA["Zone A"]
            gw["Gateway"] --> store
          end
          subgraph zoneB["Zone B"]
            store["Store"]
            cache["Cache"]
          end
        """), {"gw": "zoneA", "store": "zoneA", "cache": "zoneB"}),
    # 'store' is labelled at the top level, then mentioned in an edge inside zoneA
    "top-level label, then a mention inside a zone": (dd("""
        flowchart LR
          store["Store"]
          subgraph zoneA["Zone A"]
            gw["Gateway"] --> store
          end
          subgraph zoneB["Zone B"]
            cache["Cache"]
          end
        """), {"gw": "zoneA", "store": "zoneA", "cache": "zoneB"}),
    # 'store' is mentioned in the outer body and labelled in the inner zone, which closes first
    "inner zone beats its outer zone": (dd("""
        flowchart LR
          subgraph outer["Outer"]
            gw["Gateway"] --> store
            subgraph inner["Inner"]
              store["Store"]
            end
          end
          cache["Cache"] --> gw
        """), {"gw": "outer", "store": "inner", "cache": None}),
}

CATALOGUE_MD = dd("""
    # Data model

    Intro text with a | pipe that is not a table row.

    ## 1. Element catalogue

    ### 1.1 People and systems

    | Key | Alias | Canonical name | Kind | Technology (REC) | Views |
    |---|---|---|---|---|---|
    | P-OWN | `owner` | Homeowner | Person | — | C1, C2, SEQ |
    | X-MSG | `msgGateway` | Email/SMS Gateway | External system (optional) | e.g. SES / Twilio | C1, C2, DEP |

    ### 1.2 Containers

    | Key | Alias | Canonical name | Kind | Technology (REC) | Views |
    |---|---|---|---|---|---|
    | C-CMD | `deviceControl` | Device Control Service | Container (C3 target) | REST + MQTT publisher | C2, C3, SEQ, DEP |

    ## 2. Views

    | View | Source | Render | Preview | Diagram type | Requirements | Task |
    |---|---|---|---|---|---|---|
    | C1 Context | `diagrams/c4/c1-context.mmd` | x | y | `C4Context` | C1-01 | TASK-02 |
    """)

ASSIGNMENT_MD = dd("""
    ## 6. Skills

    | Key | Canonical name | Kind | Technology | Appears in |
    |---|---|---|---|---|
    | Z-ZZZ | Not in section 7 | x | x | x |

    ## 7. Reference element catalogue (canonical names)

    | Key | Canonical name | Kind | Technology (REC example) | Appears in |
    |---|---|---|---|---|
    | P-OWN | Homeowner | Person | — | C1, C2, SEQ |
    | X-MSG | Email/SMS Gateway *(optional)* | External system | e.g. SES / Twilio | C1, C2, DEP |

    **MQTT topic convention (REC):** `homes/{homeId}/devices/{deviceId}/commands`

    ## 8. Recommended repository layout

    | Key | Canonical name | Kind | Technology | Appears in |
    |---|---|---|---|---|
    | Y-YYY | Also not in section 7 | x | x | x |
    """)


def catalogue():
    return helpers.parse_catalogue(CATALOGUE_MD)


# --------------------------------------------------------------------------- ids and headers
class IdTests(unittest.TestCase):
    def test_expand_ids_ranges_and_lists(self):
        self.assertEqual(helpers.expand_ids("C2-01..C2-03, GEN-01"),
                         ["C2-01", "C2-02", "C2-03", "GEN-01"])
        self.assertEqual(helpers.expand_ids("C2-08..09"), ["C2-08", "C2-09"])
        self.assertEqual(helpers.expand_ids(" SEQ-07 "), ["SEQ-07"])

    def test_satisfies_header_in_first_ten_lines(self):
        self.assertEqual(helpers.satisfies_ids(C4_CONTEXT), ["C1-01", "C1-02", "C1-03", "GEN-03"])
        self.assertEqual(helpers.satisfies_ids(C4_CONTAINER), ["C2-01"])
        self.assertIsNone(helpers.satisfies_ids(C4_COMPONENT))
        late = "\n" * 10 + "%% Satisfies: C1-01\nC4Context\n"
        self.assertIsNone(helpers.satisfies_ids(late))

    def test_front_matter_is_split_off(self):
        fm, body = helpers.split_front_matter(dd("""
            ---
            title: "Quoted title"
            config:
              theme: base
            ---
            flowchart TD
            """))
        self.assertEqual(fm, {"title": "Quoted title", "config": ""})
        self.assertEqual(body.strip(), "flowchart TD")
        fm, body = helpers.split_front_matter("%% x\n---\ntitle: t\n---\nflowchart TD\n")
        self.assertEqual(fm, {}, "front matter only counts at the very start (as in Mermaid)")

    def test_first_line_of_label(self):
        self.assertEqual(helpers.first_line("Device Control Service<br/>[K8s]"), "Device Control Service")
        self.assertEqual(helpers.first_line("A<br>B"), "A")
        self.assertEqual(helpers.first_line("A <BR /> B"), "A")
        self.assertEqual(helpers.first_line("A\nB"), "A")
        self.assertEqual(helpers.first_line("  Plain  "), "Plain")


class SatisfiesPlacementTests(unittest.TestCase):
    """G-1 placement (FND-01-02): line 1, or straight after front matter that starts on line 1."""

    GOOD = {
        "line 1": C4_CONTEXT,
        "after front matter (sequence)": SEQUENCE,
        "after front matter (flowchart)": FLOWCHART,
        "front matter ending on line 9": "---\n" + "".join("k%d: v\n" % i for i in range(7)) + "---\n"
                                          "%% Satisfies: DEP-01\nflowchart LR\n",
    }
    BAD = {
        "a title line before it": C4_CONTAINER,
        "a title statement before it": "C4Context\n  title T\n%% Satisfies: C1-01\n",
        "another comment before it": "%% a comment\n%% Satisfies: C1-01\nC4Context\n",
        "a comment between front matter and it": "---\ntitle: T\n---\n%% note\n%% Satisfies: DEP-01\nflowchart LR\n",
        "a blank line after the front matter": "---\ntitle: T\n---\n\n%% Satisfies: DEP-01\nflowchart LR\n",
        "front matter after it": "%% Satisfies: DEP-01\n---\ntitle: T\n---\nflowchart LR\n",
        "front matter never closed": "---\ntitle: T\n%% Satisfies: DEP-01\nflowchart LR\n",
        "missing": C4_COMPONENT,
        "no IDs": "%% Satisfies:\nC4Context\n",
        "past line 10": "---\n" + "".join("k%d: v\n" % i for i in range(8)) + "---\n"
                        "%% Satisfies: DEP-01\nflowchart LR\n",
    }

    def test_good_placements_pass(self):
        for name, text in self.GOOD.items():
            with self.subTest(case=name):
                self.assertEqual(helpers.check_satisfies(helpers.parse(text)), [])

    def test_bad_placements_fail(self):
        for name, text in self.BAD.items():
            with self.subTest(case=name):
                p = helpers.check_satisfies(helpers.parse(text, "x.mmd"))
                self.assertEqual(len(p), 1, p)
                self.assertIn("x.mmd", p[0])
                self.assertIn("(G-1)", p[0])


# --------------------------------------------------------------------------- C4
class C4Tests(unittest.TestCase):
    def test_context_header_type_title(self):
        d = helpers.parse(C4_CONTEXT)
        self.assertEqual(d.type, "C4Context")
        self.assertEqual(d.title, "System Context of the Smart Home Platform")
        self.assertEqual(d.satisfies, ["C1-01", "C1-02", "C1-03", "GEN-03"])
        self.assertEqual(d.warnings, [])

    def test_context_elements(self):
        d = helpers.parse(C4_CONTEXT)
        self.assertEqual([e.alias for e in d.elements], ["owner", "guest", "hub", "devices", "smartHome"])
        owner = d.element("owner")
        self.assertEqual((owner.kind, owner.macro, owner.external, owner.boundary),
                         ("person", "Person", False, None))
        self.assertEqual(owner.description, "Owns the home")
        self.assertTrue(d.element("guest").external)
        devices = d.element("devices")
        self.assertEqual(devices.label, "Smart Devices (Lights, Thermostats, Switches)")
        self.assertEqual(devices.description, "Zigbee, Z-Wave")
        self.assertEqual(devices.technology, "")
        self.assertEqual((devices.kind, devices.external, devices.boundary), ("system", True, "home"))
        self.assertEqual(d.element("smartHome").named, {"tags": "core"})
        self.assertIsNone(d.element("nope"))
        self.assertEqual(d.element_count(), 5)

    def test_context_boundaries_and_rels(self):
        d = helpers.parse(C4_CONTEXT)
        self.assertEqual([(b.alias, b.macro, b.label, b.parent) for b in d.boundaries],
                         [("home", "Enterprise_Boundary", "Home", None)])
        self.assertEqual([(r.macro, r.source, r.target, r.label, r.technology) for r in d.rels], [
            ("Rel", "owner", "smartHome", "Controls devices with", "HTTPS"),
            ("BiRel", "hub", "devices", "Controls, reads state", ""),
            ("Rel", "smartHome", "hub", "Sends commands to", "MQTT/TLS"),
        ])

    def test_container_nested_boundaries_and_technology(self):
        d = helpers.parse(C4_CONTAINER)
        self.assertEqual(d.type, "C4Container")
        self.assertEqual(d.title, "Containers of the Smart Home Platform")
        self.assertEqual(d.satisfies, ["C2-01"])
        self.assertEqual([(b.alias, b.label, b.parent) for b in d.boundaries],
                         [("smartHome", "Smart Home Platform", None), ("core", "Core services", "smartHome")])
        api = d.element("apiGateway")
        self.assertEqual((api.kind, api.technology, api.description, api.boundary),
                         ("container", "Managed API gateway", "Single entry point", "smartHome"))
        self.assertEqual(d.element("deviceControl").boundary, "core")
        db = d.element("coreDb")
        self.assertEqual((db.kind, db.macro, db.technology), ("container", "ContainerDb", "PostgreSQL"))
        self.assertEqual(d.element("eventBus").boundary, "smartHome")
        self.assertEqual(d.rels[1].macro, "Rel_D")
        self.assertEqual(d.rels[1].technology, "SQL/TLS")
        self.assertEqual(d.element_count(), 5)
        self.assertEqual(d.warnings, [])

    def test_component(self):
        d = helpers.parse(C4_COMPONENT)
        self.assertEqual(d.type, "C4Component")
        self.assertIsNone(d.satisfies)
        cmd = d.element("cmdApi")
        self.assertEqual((cmd.kind, cmd.label, cmd.technology, cmd.description, cmd.boundary),
                         ("component", "Command API Controller", "REST controller", "Accepts commands",
                          "deviceControl"))
        self.assertEqual(d.element("dispatcher").technology, "MQTT publisher (QoS 1)")
        self.assertEqual([(r.source, r.target, r.technology) for r in d.rels],
                         [("apiGateway", "cmdApi", "HTTPS"), ("cmdApi", "dispatcher", "in-process call")])
        decl = {(x.alias, x.name) for x in d.declarations()}
        self.assertIn(("deviceControl", "Device Control Service"), decl, "boundaries are declarations")

    def test_rel_direction_follows_the_drawn_arrow(self):
        """FND-01-03. With the pinned mmdc 12.2.0, Rel_Back(a, b) draws its only arrowhead at a,
        and BiRel(a, b) draws one at each end (seen on 2026-12-01)."""
        d = helpers.parse(dd("""
            C4Container
            Container(deviceControl, "Device Control Service", "REST")
            ContainerQueue(mqttBroker, "IoT MQTT Broker", "MQTT")
            Rel(deviceControl, mqttBroker, "Publishes", "MQTT/TLS")
            Rel_Back(deviceControl, mqttBroker, "Delivers acks", "MQTT/TLS")
            BiRel(deviceControl, mqttBroker, "Syncs", "MQTT/TLS")
            Rel_D(deviceControl, mqttBroker, "Publishes", "MQTT/TLS")
            """))
        fwd, back, both, down = d.rels
        self.assertEqual((back.macro, back.source, back.target), ("Rel_Back", "deviceControl", "mqttBroker"),
                         "source and target stay as written")
        self.assertEqual(back.directed_pairs, [("mqttBroker", "deviceControl")],
                         "Rel_Back is drawn from its second argument to its first")
        self.assertEqual(fwd.directed_pairs, [("deviceControl", "mqttBroker")])
        self.assertEqual(both.directed_pairs, [("deviceControl", "mqttBroker"), ("mqttBroker", "deviceControl")])
        self.assertEqual(down.directed_pairs, [("deviceControl", "mqttBroker")])


# --------------------------------------------------------------------------- sequence
class SequenceTests(unittest.TestCase):
    def setUp(self):
        self.d = helpers.parse(SEQUENCE)

    def test_header(self):
        d = self.d
        self.assertEqual(d.type, "sequenceDiagram")
        self.assertEqual(d.title, "Switch ON a smart light")
        self.assertEqual(d.front_matter, {"title": "Switch ON a smart light"})
        self.assertEqual(d.satisfies, ["SEQ-01", "SEQ-02", "SEQ-03"])
        self.assertEqual(d.warnings, [])

    def test_title_statement(self):
        d = helpers.parse("sequenceDiagram\n  title Plain title\n  a->>b: hi\n")
        self.assertEqual(d.title, "Plain title")

    def test_participants(self):
        ps = self.d.participants
        self.assertEqual([p.alias for p in ps], ["owner", "apiGateway", "deviceControl", "hub", "push"])
        self.assertEqual((ps[0].kind, ps[0].label, ps[0].declared), ("actor", "Homeowner", True))
        self.assertEqual((ps[1].label, ps[1].box), ("API Gateway", "Cloud"))
        self.assertIsNone(ps[3].box)
        self.assertEqual((ps[4].label, ps[4].declared), ("push", False))
        self.assertEqual(self.d.element_count(), 5)

    def test_messages_in_order(self):
        got = [(m.index, m.source, m.arrow, m.target, m.text) for m in self.d.messages]
        self.assertEqual(got, [
            (0, "owner", "->>", "apiGateway", "POST /devices/{id}/commands {on}"),
            (1, "apiGateway", "->>", "deviceControl", "Forward command (HTTPS)"),
            (2, "deviceControl", "-)", "hub", "Publish command: QoS 1"),
            (3, "hub", "--)", "deviceControl", "Ack"),
            (4, "deviceControl", "->>", "push", "Send push"),
            (5, "deviceControl", "-->>", "apiGateway", "504 Timeout"),
            (6, "deviceControl", "->>", "owner", "State changed"),
            (7, "deviceControl", "-x", "hub", "Cancel"),
            (8, "apiGateway", "-->>", "owner", "202 Accepted"),
        ])
        self.assertEqual(self.d.messages[0].activation, "+")
        self.assertEqual(self.d.messages[8].activation, "-")

    def test_blocks(self):
        d = self.d
        self.assertEqual([b.kind for b in d.blocks], ["alt", "opt", "par"])
        self.assertEqual(d.blocks[0].branches, [("alt", "ack received"), ("else", "timeout")])
        self.assertEqual((d.blocks[1].parent, d.blocks[2].parent), (0, None))
        self.assertEqual(d.blocks[2].branches, [("par", "fan out"), ("and", "")])

        def path(i):
            return [(r.kind, r.keyword, r.label) for r in d.messages[i].blocks]

        self.assertEqual(path(0), [])
        self.assertEqual(path(3), [("alt", "alt", "ack received")])
        self.assertEqual(path(4), [("alt", "alt", "ack received"), ("opt", "opt", "notify")])
        self.assertEqual(path(5), [("alt", "else", "timeout")])
        self.assertEqual(path(7), [("par", "and", "")])
        self.assertEqual(d.messages[4].blocks[1].block, 1)

    def test_notes(self):
        self.assertEqual([(n.position, n.participants, n.text) for n in self.d.notes],
                         [("over", ["deviceControl", "hub"], "MQTT over TLS")])


# --------------------------------------------------------------------------- flowchart
class FlowchartTests(unittest.TestCase):
    def setUp(self):
        self.d = helpers.parse(FLOWCHART)

    def test_header(self):
        d = self.d
        self.assertEqual((d.type, d.direction, d.title), ("flowchart", "LR", "Deployment overview"))
        self.assertEqual(d.satisfies, ["DEP-01", "DEP-02"])
        self.assertEqual(d.warnings, [])

    def test_nodes(self):
        d = self.d
        self.assertEqual(list(d.nodes), ["userPhone", "lb", "deviceControl", "api", "coreDb", "hub", "light",
                                         "note"])
        n = d.nodes
        self.assertEqual(n["userPhone"].label, "User Mobile Device<br/>iOS / Android")
        self.assertEqual(n["userPhone"].name, "User Mobile Device")
        self.assertEqual(n["deviceControl"].name, "Device Control Service")
        self.assertEqual((n["lb"].shape, n["lb"].label), ("parallelogram", "Load Balancer"))
        self.assertEqual((n["api"].shape, n["api"].label), ("round", "API Gateway"))
        self.assertEqual((n["coreDb"].shape, n["coreDb"].label), ("cylinder", "Core DB"))
        self.assertEqual((n["hub"].shape, n["hub"].label), ("hexagon", "Smart Home Hub"))
        self.assertEqual((n["light"].shape, n["light"].label), ("circle", "Smart Light"))
        self.assertEqual((n["note"].shape, n["note"].label), ("asymmetric", "Zone note"))
        self.assertEqual(d.element_count(), 8, "subgraphs are not counted as nodes")

    def test_nested_subgraphs(self):
        d = self.d
        self.assertEqual([(s.id, s.label, s.parent) for s in d.subgraphs.values()], [
            ("cloud", "Cloud region", None),
            ("k8sCluster", "Kubernetes Cluster", "cloud"),
            ("home", "Home LAN", None),
        ])
        parents = {k: v.parent for k, v in d.nodes.items()}
        self.assertEqual(parents, {"userPhone": None, "lb": "cloud", "deviceControl": "k8sCluster",
                                   "api": "k8sCluster", "coreDb": "cloud", "hub": "home", "light": "home",
                                   "note": None})
        self.assertEqual(d.ancestors("deviceControl"), ["k8sCluster", "cloud"])
        self.assertEqual(d.ancestors("k8sCluster"), ["cloud"])
        self.assertEqual(d.ancestors("userPhone"), [])

    def test_edges(self):
        got = [(e.source, e.target, e.label) for e in self.d.edges]
        self.assertEqual(got, [
            ("userPhone", "lb", "HTTPS"),
            ("lb", "api", "TLS 1.3"),
            ("api", "deviceControl", ""),
            ("deviceControl", "coreDb", "SQL/TLS"),
            ("deviceControl", "hub", "MQTT"),
            ("hub", "light", ""),
            ("hub", "k8sCluster", "status"),
            ("light", "k8sCluster", "status"),
        ])
        self.assertEqual([e.arrow for e in self.d.edges][:6], ["-->", "-->", "-->", "-.->", "==>", "---"])

    def test_graph_keyword_semicolons_and_late_labels(self):
        d = helpers.parse(GRAPH)
        self.assertEqual((d.type, d.direction, d.title), ("graph", "TD", None))
        self.assertEqual(d.warnings, [])
        self.assertEqual(list(d.nodes), ["A", "B", "C", "D", "E", "X", "Y", "F"])
        self.assertEqual(d.nodes["B"].shape, "rhombus")
        self.assertEqual(d.nodes["Y"].label, "Why")
        self.assertIsNone(d.nodes["D"].label)
        self.assertEqual(d.nodes["D"].name, "D", "an unlabelled node shows its id")
        self.assertEqual(d.nodes["F"].label, "Store")
        self.assertEqual([(e.source, e.target, e.label) for e in d.edges], [
            ("A", "B", ""), ("B", "C", "Yes"), ("C", "D", ""), ("C", "E", "maybe"), ("X", "Y", ""),
        ])

    def test_unparsed_line_is_reported(self):
        d = helpers.parse("flowchart TD\n  A --> B\n  ??? what\n")
        self.assertEqual(len(d.warnings), 1)
        self.assertIn("???", d.warnings[0])
        self.assertEqual(d.unparsed, [(3, "??? what")])


class ZoneMembershipTests(unittest.TestCase):
    """Node.parent follows the pinned renderer (FND-01-01): the first subgraph to close whose own
    body mentions the node, by label or only in an edge; a top-level line never moves it."""

    def test_parents_match_the_renderer(self):
        for name, (text, expected) in ZONES.items():
            with self.subTest(case=name):
                d = helpers.parse(text)
                self.assertEqual(d.warnings, [])
                self.assertEqual({k: v.parent for k, v in d.nodes.items()}, expected)

    def test_nested_ancestors(self):
        d = helpers.parse(ZONES["inner zone beats its outer zone"][0])
        self.assertEqual(d.ancestors("store"), ["inner", "outer"])
        self.assertEqual(d.ancestors("gw"), ["outer"])
        self.assertEqual(d.ancestors("cache"), [])


class AccessibilityTextTests(unittest.TestCase):
    """A multi-line 'accDescr { ... }' is description text, never statements (it renders with
    the pinned mmdc 12.2.0 in all three families, seen on 2026-12-01)."""

    CASES = {
        "flowchart": dd("""
            flowchart LR
              accTitle: Probe
              accDescr {
                The hub talks to the broker
                over MQTT
              }
              hub["Smart Home Hub"] -->|MQTT| mqttBroker["IoT MQTT Broker"]
            """),
        "sequence": dd("""
            sequenceDiagram
              accDescr {
                The hub talks to the broker
              }
              hub->>mqttBroker: Publish
            """),
        "C4": dd("""
            C4Container
            title Probe
            System_Boundary(smartHome, "Smart Home Platform") {
              accDescr {
                The hub talks to the broker
              }
              ContainerQueue(mqttBroker, "IoT MQTT Broker", "MQTT")
            }
            """),
    }

    def test_description_lines_are_skipped(self):
        for name, text in self.CASES.items():
            with self.subTest(family=name):
                d = helpers.parse(text)
                self.assertEqual(d.warnings, [])
                self.assertEqual(d.unparsed, [])

    def test_c4_description_brace_keeps_the_boundary_open(self):
        d = helpers.parse(self.CASES["C4"])
        self.assertEqual(d.element("mqttBroker").boundary, "smartHome")

    def test_single_line_forms(self):
        d = helpers.parse('flowchart LR\n  accTitle: T\n  accDescr: one line\n  accDescr { inline }\n  a --> b\n')
        self.assertEqual(d.warnings, [])
        self.assertEqual([(e.source, e.target) for e in d.edges], [("a", "b")])


# --------------------------------------------------------------------------- files
class FileTests(unittest.TestCase):
    def test_load_view_reads_a_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "x.mmd")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(C4_CONTAINER)
            d = helpers.load_view(p)
        self.assertEqual(d.type, "C4Container")
        self.assertEqual(d.path, p)

    def test_view_paths_are_mmd_under_diagrams(self):
        for p in helpers.view_paths():
            self.assertEqual(p.suffix, ".mmd")
            self.assertIn(helpers.DIAGRAMS, p.parents)


# --------------------------------------------------------------------------- catalogue
class CatalogueParserTests(unittest.TestCase):
    def test_parse_catalogue_tables(self):
        cat = catalogue()
        self.assertEqual([(c.key, c.alias, c.name) for c in cat], [
            ("P-OWN", "owner", "Homeowner"),
            ("X-MSG", "msgGateway", "Email/SMS Gateway"),
            ("C-CMD", "deviceControl", "Device Control Service"),
        ])
        self.assertEqual(cat[0].section, "1.1 People and systems")
        self.assertEqual(cat[2].section, "1.2 Containers")
        self.assertEqual(cat[2].kind, "Container (C3 target)")
        self.assertEqual(cat[2].technology, "REST + MQTT publisher")
        self.assertEqual(cat[2].views, "C2, C3, SEQ, DEP")
        self.assertEqual(sorted(helpers.catalogue_index(cat)), ["deviceControl", "msgGateway", "owner"])

    def test_malformed_rows_raise(self):
        bad_alias = CATALOGUE_MD.replace("`owner`", "owner")
        with self.assertRaises(ValueError):
            helpers.parse_catalogue(bad_alias)
        bad_cells = CATALOGUE_MD.replace("| Homeowner | Person |", "| Homeowner |")
        with self.assertRaises(ValueError):
            helpers.parse_catalogue(bad_cells)
        with self.assertRaises(ValueError):
            helpers.parse_catalogue("# no catalogue section here\n")

    def test_parse_assignment_section_7(self):
        rows = helpers.parse_assignment_catalogue(ASSIGNMENT_MD)
        self.assertEqual([(r.key, r.name) for r in rows],
                         [("P-OWN", "Homeowner"), ("X-MSG", "Email/SMS Gateway")])
        with self.assertRaises(ValueError):
            helpers.parse_assignment_catalogue("## 6. Other\n")

    def test_real_files_load(self):
        idx = helpers.catalogue_index(helpers.load_catalogue())
        self.assertEqual(idx["deviceControl"].name, "Device Control Service")
        self.assertTrue(helpers.load_assignment_catalogue())


# --------------------------------------------------------------------------- G-4 alias check
class AliasCheckTests(unittest.TestCase):
    def problems(self, text):
        return helpers.check_aliases(helpers.parse(text), catalogue())

    def test_c4_canonical_names(self):
        self.assertEqual(self.problems(
            'C4Container\nContainer(deviceControl, "Device Control Service", "REST")\n'), [])
        p = self.problems('C4Container\nContainer(deviceControl, "Device Control", "REST")\n')
        self.assertEqual(len(p), 1)
        self.assertIn("deviceControl", p[0])
        self.assertIn("Device Control Service", p[0])
        self.assertEqual(len(self.problems('C4Container\nSystem_Boundary(deviceControl, "Wrong") {\n}\n')), 1)

    def test_sequence_as_text(self):
        self.assertEqual(self.problems("sequenceDiagram\nactor owner as Homeowner\nowner->>x: hi\n"), [])
        self.assertEqual(len(self.problems("sequenceDiagram\nparticipant owner as Home Owner\n")), 1)
        self.assertEqual(len(self.problems("sequenceDiagram\nowner->>x: hi\n")), 1,
                         "an undeclared catalogue participant shows its alias, not its name")

    def test_flowchart_first_line(self):
        self.assertEqual(self.problems(
            'flowchart TD\ndeviceControl["Device Control Service<br/>[K8s]"]\nhomeLan[Home LAN]\n'), [])
        self.assertEqual(len(self.problems('flowchart TD\ndeviceControl["Device Control<br/>Service"]\n')), 1)
        self.assertEqual(len(self.problems("flowchart TD\nsubgraph deviceControl[Other]\nend\n")), 1)
        self.assertEqual(len(self.problems("flowchart TD\nowner --> x\n")), 1)

    def test_collisions(self):
        p = self.problems("flowchart TD\nOwner[Owner]\n")
        self.assertEqual(len(p), 1, "differs from catalogue alias 'owner' only by case")
        self.assertIn("collide", p[0])
        p = self.problems("flowchart TD\nzone1[A]\nzone1[B]\n")
        self.assertEqual(len(p), 1, "one alias, two labels in one view")
        self.assertIn("zone1", p[0])

    def test_unparsed_lines_that_name_a_catalogue_alias_fail(self):
        """FND-01-06. An edge id ('e1@-->') renders with the pinned mmdc 12.2.0, but the parser
        cannot read the line, so the label on it would go unchecked."""
        p = self.problems('flowchart LR\n  deviceControl["Wrong Name"] e1@--> owner\n')
        self.assertEqual(len(p), 1, p)
        self.assertIn("line 2", p[0])
        self.assertIn("'deviceControl'", p[0])
        self.assertIn("'owner'", p[0])
        self.assertIn("(G-4)", p[0])
        self.assertEqual(len(self.problems('C4Container\nLay_R(owner, deviceControl)\n')), 1,
                         "an unknown C4 macro line")
        self.assertEqual(len(self.problems("sequenceDiagram\n  owner->>deviceControl\n")), 1,
                         "a sequence line the parser cannot read")

    def test_unparsed_lines_without_a_catalogue_alias_only_warn(self):
        for text in ('flowchart LR\n  zone1["Zone"] e1@--> zone2\n',
                     "flowchart LR\n  ownerX e1@--> deviceControls\n"):  # whole identifiers only
            with self.subTest(text=text):
                d = helpers.parse(text)
                self.assertTrue(d.warnings)
                self.assertEqual(helpers.check_aliases(d, catalogue()), [])


# --------------------------------------------------------------------------- G-5 size check
class SizeCheckTests(unittest.TestCase):
    @staticmethod
    def c4(kind, n, extra=""):
        return kind + "\n" + extra + "".join('Person(p%d, "P%d")\n' % (i, i) for i in range(n))

    def test_c4_limits(self):
        self.assertEqual(helpers.check_size(helpers.parse(self.c4("C4Context", 15))), [])
        self.assertEqual(len(helpers.check_size(helpers.parse(self.c4("C4Context", 16)))), 1)
        self.assertEqual(helpers.check_size(helpers.parse(
            self.c4("C4Context", 15, 'Enterprise_Boundary(b, "B") {\n}\n'))), [], "boundaries do not count")
        self.assertEqual(helpers.check_size(helpers.parse(self.c4("C4Container", 25))), [])
        self.assertEqual(len(helpers.check_size(helpers.parse(self.c4("C4Container", 26)))), 1)
        self.assertEqual(len(helpers.check_size(helpers.parse(self.c4("C4Component", 26)))), 1)

    def test_sequence_limit(self):
        seq = "sequenceDiagram\n" + "".join("participant p%d\n" % i for i in range(16))
        self.assertEqual(len(helpers.check_size(helpers.parse(seq))), 1)

    def test_flowchart_limit(self):
        nodes = "".join("n%d[N%d]\n" % (i, i) for i in range(40))
        self.assertEqual(helpers.check_size(helpers.parse("flowchart TD\nsubgraph z[Zone]\n" + nodes + "end\n")),
                         [], "subgraphs do not count")
        self.assertEqual(len(helpers.check_size(helpers.parse("flowchart TD\n" + nodes + "extra[X]\n"))), 1)

    def test_limits_table(self):
        self.assertEqual(helpers.SIZE_LIMITS["C4Context"], 15)
        self.assertEqual(helpers.SIZE_LIMITS["C4Container"], 25)
        self.assertEqual(helpers.SIZE_LIMITS["C4Component"], 25)
        self.assertEqual(helpers.SIZE_LIMITS["sequenceDiagram"], 15)
        self.assertEqual(helpers.SIZE_LIMITS["flowchart"], 40)


if __name__ == "__main__":
    unittest.main()
