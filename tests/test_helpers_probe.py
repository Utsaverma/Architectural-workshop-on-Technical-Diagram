"""Probe tests for tests/helpers.py: parser forms and G-4/G-5 edges that tests/test_helpers.py misses.

Each case is a construct a later view (and its contract test) is likely to use:

* C4: a boundary whose '{' is on the next line, nested-boundary ancestors (C2-b, C3-b),
  *Db/*Queue and _Ext macros (C1-d, C1-g, C2-c, C2-d), $techn/$descr arguments, quoted
  commas in Rel labels and RelIndex (G-3), and warnings that never raise.
* sequence: messages inside an alt's else branch (S-g), loop/critical/option/break/rect blocks,
  bidirectional arrows, 'title:' and 'create participant' forms, notes (S-e).
* flowchart: '== text ==>', '-- text ---', '<-->|label|', ':::class' suffixes, 'A & B --> C & D'
  (G-3, D-d), subgraphs with a space before '[' and without a label (D-c), and where a node
  that appears in two subgraphs is placed (D-b).
* G-4 with the real catalogue; G-5 limits at the boundary values and implicit participants.

Run: python3 -m unittest tests.test_helpers_probe
"""
import textwrap
import unittest

from tests import helpers


def dd(text):
    return textwrap.dedent(text).lstrip("\n")


# --------------------------------------------------------------------------- C4
class C4ProbeTests(unittest.TestCase):
    def test_boundary_brace_on_the_next_line(self):
        d = helpers.parse(dd("""
            C4Container
            title T
            System_Boundary(smartHome, "Smart Home Platform")
            {
              Container(mobile, "Mobile App", "Flutter")
            }
            Person(owner, "Homeowner")
            """))
        self.assertEqual(d.warnings, [])
        self.assertEqual(d.element("mobile").boundary, "smartHome")
        self.assertIsNone(d.element("owner").boundary, "the boundary closes at '}'")

    def test_nested_boundary_ancestors(self):
        d = helpers.parse(dd("""
            C4Container
            System_Boundary(smartHome, "Smart Home Platform") {
              Container_Boundary(core, "Core") {
                Container(deviceControl, "Device Control Service", "Go")
              }
            }
            """))
        self.assertEqual(d.ancestors("deviceControl"), ["core", "smartHome"])
        self.assertEqual(d.ancestors("core"), ["smartHome"])
        self.assertEqual(d.ancestors("smartHome"), [])

    def test_macro_kinds_and_external_flags(self):
        d = helpers.parse(dd("""
            C4Context
            SystemDb_Ext(a, "A", "descr")
            SystemQueue_Ext(b, "B")
            SystemDb(c, "C")
            Person_Ext(p, "P")
            Container_Ext(e, "E", "Kotlin", "descr")
            ContainerQueue(q, "Q", "Kafka", "topics")
            ComponentDb(r, "R", "SQLite")
            """))
        got = {e.alias: (e.macro, e.kind, e.external, e.technology) for e in d.elements}
        self.assertEqual(got, {
            "a": ("SystemDb_Ext", "system", True, ""),
            "b": ("SystemQueue_Ext", "system", True, ""),
            "c": ("SystemDb", "system", False, ""),
            "p": ("Person_Ext", "person", True, ""),
            "e": ("Container_Ext", "container", True, "Kotlin"),
            "q": ("ContainerQueue", "container", False, "Kafka"),
            "r": ("ComponentDb", "component", False, "SQLite"),
        })
        self.assertEqual(d.element("a").description, "descr")

    def test_named_technology_and_description(self):
        d = helpers.parse(dd("""
            C4Container
            Container(web, "Web App", $techn="React SPA", $descr="Browser UI")
            Rel(web, api, "Calls", $techn="HTTPS/JSON", $descr="REST")
            """))
        web = d.element("web")
        self.assertEqual((web.technology, web.description), ("React SPA", "Browser UI"))
        self.assertEqual((d.rels[0].technology, d.rels[0].description), ("HTTPS/JSON", "REST"))

    def test_rel_label_with_a_comma_and_relindex(self):
        d = helpers.parse(dd("""
            C4Container
            Rel(deviceControl, coreDb, "Reads, writes commands", "SQL/TLS")
            Rel_Back(a, b, "Back", "gRPC")
            RelIndex(1, mobile, apiGateway, "Calls", "HTTPS")
            BiRel(realtime, mobile, "Pushes state", "WSS")
            """))
        got = [(r.macro, r.source, r.target, r.label, r.technology) for r in d.rels]
        self.assertEqual(got, [
            ("Rel", "deviceControl", "coreDb", "Reads, writes commands", "SQL/TLS"),
            ("Rel_Back", "a", "b", "Back", "gRPC"),
            ("RelIndex", "mobile", "apiGateway", "Calls", "HTTPS"),
            ("BiRel", "realtime", "mobile", "Pushes state", "WSS"),
        ])
        self.assertEqual(d.warnings, [])

    def test_bad_lines_warn_and_never_raise(self):
        d = helpers.parse(dd("""
            C4Context
            Frobnicate(x, "X")
            }
            Enterprise_Boundary(b, "B") {
              Person(p, "P")
            """))
        self.assertEqual(len(d.warnings), 3, d.warnings)
        self.assertEqual(d.element("p").boundary, "b")


# --------------------------------------------------------------------------- sequence
class SequenceProbeTests(unittest.TestCase):
    def test_messages_in_an_else_branch(self):
        d = helpers.parse(dd("""
            sequenceDiagram
              participant mobile as Mobile App
              participant web as Web App
              participant realtime as Realtime Gateway
              alt ack within 5 s
                realtime->>mobile: SUCCEEDED (WSS)
              else no ack: TIMED_OUT
                realtime->>mobile: TIMED_OUT (WSS)
                realtime->>web: TIMED_OUT (WSS)
              end
            """))
        self.assertEqual(d.warnings, [])
        in_else = [m.target for m in d.messages
                   if any(r.kind == "alt" and r.keyword == "else" and "TIMED_OUT" in r.label for r in m.blocks)]
        self.assertEqual(in_else, ["mobile", "web"])
        self.assertEqual(d.blocks[0].branches, [("alt", "ack within 5 s"), ("else", "no ack: TIMED_OUT")])

    def test_other_block_kinds(self):
        d = helpers.parse(dd("""
            sequenceDiagram
              loop every 30 s
                hub->>mqttBroker: heartbeat
              end
              critical publish
                deviceControl->>mqttBroker: publish
              option broker down
                deviceControl->>deviceControl: retry
              end
              break validation failed
                apiGateway-->>mobile: 400
              end
              rect rgb(240, 240, 240)
                hub->>light: on
              end
            """))
        self.assertEqual(d.warnings, [])
        self.assertEqual([b.kind for b in d.blocks], ["loop", "critical", "break", "rect"])
        self.assertEqual([[(r.kind, r.keyword) for r in m.blocks] for m in d.messages], [
            [("loop", "loop")], [("critical", "critical")], [("critical", "option")], [("break", "break")],
            [("rect", "rect")],
        ])

    def test_arrows_title_colon_create_and_notes(self):
        d = helpers.parse(dd("""
            sequenceDiagram
              title: Switch on
              create participant light as Smart Light
              hub<<->>light: pair
              hub--xlight: lost
              Note left of hub: JWT checked
              note right of light: on
            """))
        self.assertEqual(d.warnings, [])
        self.assertEqual(d.title, "Switch on")
        self.assertEqual((d.participant("light").label, d.participant("light").declared), ("Smart Light", True))
        self.assertEqual([(m.source, m.arrow, m.target) for m in d.messages],
                         [("hub", "<<->>", "light"), ("hub", "--x", "light")])
        self.assertEqual([(n.position, n.participants, n.text) for n in d.notes],
                         [("left of", ["hub"], "JWT checked"), ("right of", ["light"], "on")])

    def test_unbalanced_blocks_warn(self):
        self.assertTrue(helpers.parse("sequenceDiagram\n  else x\n").warnings)
        self.assertTrue(helpers.parse("sequenceDiagram\n  end\n").warnings)
        self.assertTrue(helpers.parse("sequenceDiagram\n  alt x\n  a->>b: y\n").warnings)


# --------------------------------------------------------------------------- flowchart
class FlowchartProbeTests(unittest.TestCase):
    def test_more_edge_forms(self):
        d = helpers.parse(dd("""
            flowchart LR
              hub == MQTT over TLS ==> mqttBroker
              a -- plain text --- b
              hub <-->|"MQTT/TLS 8883"| mqttBroker
              realtime -.->|WSS| mobile
              x ---|lbl| y
            """))
        self.assertEqual(d.warnings, [])
        self.assertEqual([(e.source, e.target, e.label) for e in d.edges], [
            ("hub", "mqttBroker", "MQTT over TLS"),
            ("a", "b", "plain text"),
            ("hub", "mqttBroker", "MQTT/TLS 8883"),
            ("realtime", "mobile", "WSS"),
            ("x", "y", "lbl"),
        ])

    def test_class_suffix_and_fan_out(self):
        d = helpers.parse(dd("""
            flowchart TB
              hub["Smart Home Hub"]:::edge -->|MQTT| mqttBroker[(IoT MQTT Broker)]:::broker
              a & b -->|x| c & d
            """))
        self.assertEqual(d.warnings, [])
        self.assertEqual(d.nodes["hub"].label, "Smart Home Hub")
        self.assertEqual((d.nodes["mqttBroker"].shape, d.nodes["mqttBroker"].label), ("cylinder", "IoT MQTT Broker"))
        self.assertEqual([(e.source, e.target) for e in d.edges][1:],
                         [("a", "c"), ("a", "d"), ("b", "c"), ("b", "d")])

    def test_subgraph_forms(self):
        d = helpers.parse(dd("""
            flowchart LR
              subgraph cloudEdge ["Public edge [AWS]"]
                waf[WAF]
              end
              subgraph homeLan
                hub
              end
            """))
        self.assertEqual(d.warnings, [])
        self.assertEqual(d.subgraphs["cloudEdge"].label, "Public edge [AWS]")
        self.assertEqual(d.subgraphs["homeLan"].label, "homeLan", "no label: the id is shown")
        self.assertEqual((d.nodes["waf"].parent, d.nodes["hub"].parent), ("cloudEdge", "homeLan"))

    def test_node_declared_in_one_zone_and_referenced_in_another(self):
        d = helpers.parse(dd("""
            flowchart LR
              subgraph appSubnet["Private app subnet"]
                deviceControl["Device Control Service"]
              end
              subgraph cloudEdge["Public edge"]
                apiGateway["API Gateway"] -->|HTTPS| deviceControl
              end
            """))
        self.assertEqual(d.nodes["deviceControl"].parent, "appSubnet",
                         "a node stays in the zone where it is declared with its label")
        self.assertEqual(d.ancestors("apiGateway"), ["cloudEdge"])

    def test_zone_membership_follows_the_renderer(self):
        """D-b, D-f, V-c check which zone a node is in, so the parser must agree with Mermaid.

        Mermaid puts a node in the first subgraph (in closing order) whose body mentions it,
        by label or only in an edge; a top-level line never takes it out of that subgraph.
        Seen with the pinned mmdc 12.2.0 (2026-12-01): in each source below the node was drawn
        inside the expected zone's cluster rectangle.
        """
        cases = {
            # mentioned in an edge inside homeLan, labelled later inside cloudEdge
            "edge mention in an earlier zone": (dd("""
                flowchart LR
                  subgraph homeLan["Home LAN"]
                    hub["Smart Home Hub"] --> mqttBroker
                  end
                  subgraph cloudEdge["Public edge"]
                    mqttBroker["IoT MQTT Broker"]
                    waf[WAF]
                  end
                """), "mqttBroker", "homeLan"),
            # labelled at the top level first, then mentioned inside cloudEdge
            "top-level label first": (dd("""
                flowchart LR
                  apiGateway["API Gateway"]
                  subgraph cloudEdge["Public edge"]
                    waf[WAF] --> apiGateway
                  end
                  subgraph homeLan["Home LAN"]
                    hub["Smart Home Hub"]
                  end
                """), "apiGateway", "cloudEdge"),
            # mentioned inside cloudEdge first, labelled at the top level afterwards
            "top-level label after": (dd("""
                flowchart LR
                  subgraph cloudEdge["Public edge"]
                    waf[WAF] --> apiGateway
                  end
                  subgraph homeLan["Home LAN"]
                    hub["Smart Home Hub"]
                  end
                  apiGateway["API Gateway"]
                """), "apiGateway", "cloudEdge"),
        }
        for name, (text, node, zone) in cases.items():
            with self.subTest(case=name):
                d = helpers.parse(text)
                self.assertEqual(d.warnings, [])
                self.assertEqual(d.nodes[node].parent, zone,
                                 "the renderer draws %s inside %s" % (node, zone))
                self.assertEqual(d.ancestors(node), [zone])

    def test_unclosed_subgraph_and_stray_end_warn(self):
        self.assertTrue(helpers.parse("flowchart LR\n  subgraph z\n  a --> b\n").warnings)
        self.assertTrue(helpers.parse("flowchart LR\n  a --> b\n  end\n").warnings)


# --------------------------------------------------------------------------- G-4, real catalogue
class AliasProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = helpers.load_catalogue()

    def problems(self, text):
        return helpers.check_aliases(helpers.parse(text), self.catalogue)

    def test_canonical_views_pass(self):
        self.assertEqual(self.problems(dd("""
            C4Container
            Person(owner, "Homeowner")
            System_Boundary(smartHome, "Smart Home Platform") {
              Container(userHome, "User & Home Service", "REST")
              ContainerQueue(mqttBroker, "IoT MQTT Broker", "EMQX")
            }
            System_Ext(devices, "Smart Devices (Lights, Thermostats, Switches)")
            """)), [])
        self.assertEqual(self.problems(dd("""
            sequenceDiagram
              actor owner as Homeowner
              participant automation as Automation & Scheduling Engine
              owner->>automation: x
            """)), [])
        self.assertEqual(self.problems(dd("""
            flowchart LR
              subgraph appSubnet["Private app subnet"]
                subgraph k8sCluster["Kubernetes Cluster<br/>multi-AZ"]
                  deviceControl["Device Control Service<br/>[Deployment]"]
                end
              end
              homeRouter["Home Router / Firewall"]
            """)), [])

    def test_each_declaration_is_checked(self):
        p = self.problems('flowchart LR\n  hub["Smart Home Hub"]\n  hub["Hub"]\n')
        self.assertEqual(len(p), 1, "the second, wrong label of a catalogue alias is caught")

    def test_case_collisions_in_every_family(self):
        cases = {
            "C4 boundary": 'C4Container\nSystem_Boundary(SmartHome, "Smart Home Platform") {\n}\n',
            "sequence": "sequenceDiagram\n  participant Hub as Smart Home Hub\n",
            "flowchart subgraph": 'flowchart LR\n  subgraph EventBus["Bus zone"]\n  end\n',
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                p = self.problems(text)
                self.assertEqual(len(p), 1, p)
                self.assertIn("collide", p[0])

    def test_non_catalogue_alias_reused_with_one_name_is_fine(self):
        self.assertEqual(self.problems(dd("""
            flowchart LR
              internet((Internet))
              internet((Internet)) -->|HTTPS 443| cdn[CDN]
            """)), [])


# --------------------------------------------------------------------------- G-5
class SizeProbeTests(unittest.TestCase):
    def test_limits_hold_at_the_boundary_values(self):
        seq15 = "sequenceDiagram\n" + "".join("participant p%d\n" % i for i in range(15))
        self.assertEqual(helpers.check_size(helpers.parse(seq15)), [], "15 participants are allowed")
        comp25 = "C4Component\n" + "".join('Component(c%d, "C%d", "T")\n' % (i, i) for i in range(25))
        self.assertEqual(helpers.check_size(helpers.parse(comp25)), [], "25 C3 elements are allowed")

    def test_implicit_participants_count(self):
        seq = "sequenceDiagram\n" + "".join("participant p%d\n" % i for i in range(15)) + "p0->>extra: hi\n"
        self.assertEqual(len(helpers.check_size(helpers.parse(seq))), 1, "an undeclared participant is drawn too")

    def test_repeated_declarations_count_once(self):
        c1 = "C4Context\n" + "".join('Person(p%d, "P%d")\n' % (i, i) for i in range(15)) + 'Person(p0, "P0")\n'
        self.assertEqual(helpers.check_size(helpers.parse(c1)), [])

    def test_edges_to_new_ids_count_as_nodes(self):
        nodes = "".join("n%d[N%d]\n" % (i, i) for i in range(40))
        self.assertEqual(len(helpers.check_size(helpers.parse("flowchart TD\n" + nodes + "n0 --> ghost\n"))), 1,
                         "an id first seen in an edge is drawn as a node")
        self.assertEqual(len(helpers.check_size(helpers.parse("graph TD\n" + nodes + "extra[X]\n"))), 1)

    def test_types_without_a_limit(self):
        self.assertEqual(helpers.check_size(helpers.parse("stateDiagram-v2\n  [*] --> A\n")), [])


if __name__ == "__main__":
    unittest.main()
