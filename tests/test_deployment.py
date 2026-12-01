"""Check-first test for the deployment view (TASK-05, T025).

Encodes specs/001-smart-home-architecture/contracts/diagram-contracts.md section 5
(D-a..D-f and the zone placement table) for diagrams/deployment/deployment.mmd, plus the
section 0 rules the tests own for this view (G-2, G-3, G-4, G-5). D-g is review-only.
Element aliases come from data-model.md section 1 through tests/helpers.py.

DeploymentProbeTest (test-writer probe, TASK-05 #3) adds the DEP-01..DEP-08 acceptance
criteria of assignment.md section 5.6, US4 scenarios 1 and 2, research.md R-06, the G-5
"grouped in zones" clause, D-g for the IDs the view claims, and the T028 narrative items.
"""
import re
import unittest

from tests import helpers

VIEW = "diagrams/deployment/deployment.mmd"

# contracts section 5: zone id -> (text the label must contain, aliases it must contain)
ZONES = {
    "clientDevices": ("Client", ("userPhone", "userBrowser", "mobile", "web")),
    "homeLan": ("Home LAN", ("homeRouter", "hub", "devices")),
    "cloudEdge": ("Public", ("cdn", "webHosting", "waf", "loadBalancer", "apiGateway", "mqttBroker")),
    "appSubnet": ("Private", ("realtime", "userHome", "registry", "deviceControl", "deviceState",
                              "automation", "notification", "eventBus")),
    "dataSubnet": ("Private", ("coreDb", "telemetryDb", "stateCache")),
    "externalServices": ("External", ("idp", "push")),
}
CLOUD_ZONES = ("cloudEdge", "appSubnet", "dataSubnet")
NON_CLOUD_ZONES = ("clientDevices", "homeLan", "externalServices")
# the DEP requirements that D-a..D-f cite; the source's '%% Satisfies:' line must list them
CITED_DEP_IDS = ("DEP-01", "DEP-02", "DEP-03", "DEP-04", "DEP-05", "DEP-06")


def _zone_of(alias):
    for zone, (_, members) in ZONES.items():
        if alias in members:
            return zone
    return None


class DeploymentViewTest(unittest.TestCase):
    """contracts section 5 (D-a..D-f, zone placement) for the deployment view."""

    @classmethod
    def setUpClass(cls):
        path = helpers.ROOT / VIEW
        cls.diagram = helpers.load_view(VIEW) if path.is_file() else None
        cls.catalogue = helpers.load_catalogue()

    def view(self):
        if self.diagram is None:
            self.fail("%s does not exist yet (contracts section 5)" % VIEW)
        return self.diagram

    def placed_in(self, d, ident, zone):
        """True when ident (a node or a subgraph) is the zone itself or sits inside it."""
        return ident == zone or zone in d.ancestors(ident)

    # ------------------------------------------------------------------ D-a, G-1, G-2
    def test_d_a_flowchart_with_front_matter_title(self):
        d = self.view()
        self.assertEqual(d.type, "flowchart", "D-a: the diagram type must be 'flowchart'")
        title = d.front_matter.get("title", "").strip()
        self.assertTrue(title, "D-a/G-2: the YAML front matter must have a non-empty 'title:'")

    def test_satisfies_line_after_front_matter_lists_cited_dep_ids(self):
        d = self.view()
        self.assertEqual(helpers.check_satisfies(d), [])
        missing = [i for i in CITED_DEP_IDS if i not in (d.satisfies or [])]
        self.assertEqual(missing, [], "G-1: '%% Satisfies:' must list the DEP IDs D-a..D-f cite")

    # ------------------------------------------------------------------ D-c
    def test_d_c_zones_exist_with_their_labels(self):
        d = self.view()
        for zone, (text, _) in ZONES.items():
            with self.subTest(zone=zone):
                self.assertIn(zone, d.subgraphs, "D-c: zone subgraph %r is missing" % zone)
                self.assertIn(text, d.subgraphs[zone].label,
                              "D-c: the label of zone %r must contain %r" % (zone, text))

    def test_d_c_internet_node_or_subgraph_exists(self):
        d = self.view()
        self.assertTrue("internet" in d.nodes or "internet" in d.subgraphs,
                        "D-c: an 'internet' node or subgraph must exist")

    def test_cloud_and_non_cloud_zones_are_separate(self):
        d = self.view()
        for inner in CLOUD_ZONES:
            for outer in NON_CLOUD_ZONES:
                with self.subTest(inner=inner, outer=outer):
                    self.assertFalse(self.placed_in(d, inner, outer) or self.placed_in(d, outer, inner),
                                     "D-c: zones %r and %r must not nest in each other" % (inner, outer))

    # ------------------------------------------------------------------ zone placement table, D-b
    def test_zone_placement_table(self):
        d = self.view()
        for zone, (_, members) in ZONES.items():
            for alias in members:
                with self.subTest(zone=zone, alias=alias):
                    self.assertTrue(alias in d.nodes or alias in d.subgraphs,
                                    "%r is not declared in the deployment view" % alias)
                    self.assertTrue(self.placed_in(d, alias, zone),
                                    "%r must sit in zone %r (directly or nested); it sits in %r"
                                    % (alias, zone, d.ancestors(alias)))

    def test_d_b_every_c2_container_is_a_node_in_its_zone(self):
        d = self.view()
        containers = [e.alias for e in self.catalogue if e.section.startswith("1.2")]
        self.assertTrue(containers, "data-model section 1.2 lists no containers")
        for alias in containers:
            with self.subTest(alias=alias):
                zone = _zone_of(alias)
                self.assertIsNotNone(zone, "spec-gap: C2 container %r has no zone in contracts section 5"
                                     % alias)
                self.assertIn(alias, d.nodes, "D-b: C2 container %r must be declared as a node" % alias)
                self.assertTrue(self.placed_in(d, alias, zone),
                                "D-b: C2 container %r must sit in zone %r; it sits in %r"
                                % (alias, zone, d.ancestors(alias)))

    # ------------------------------------------------------------------ D-d
    def test_d_d_hub_to_mqtt_broker_link_is_secured_and_outbound_only(self):
        d = self.view()
        links = [e for e in d.edges if {e.source, e.target} == {"hub", "mqttBroker"}]
        self.assertTrue(links, "D-d: an edge must connect 'hub' and 'mqttBroker'")
        problems = []
        for e in links:
            label = e.label.lower()
            missing = [t for t in ("mqtt", "tls", "8883", "outbound") if t not in label]
            if not ("mtls" in label or "x.509" in label):
                missing.append("mTLS or X.509")
            if not missing:
                return
            problems.append("line %d %r lacks %s" % (e.line, e.label, ", ".join(missing)))
        self.fail("D-d: no hub-mqttBroker edge label has MQTT, TLS, 8883, outbound and mTLS/X.509: "
                  + "; ".join(problems))

    # ------------------------------------------------------------------ D-e
    def test_d_e_client_to_cloud_edge_uses_https_443(self):
        d = self.view()
        ok = [e for e in d.edges
              if e.source in ("mobile", "userPhone") and self.placed_in(d, e.target, "cloudEdge")
              and ("443" in e.label or "HTTPS" in e.label)]
        self.assertTrue(ok, "D-e: an edge from 'mobile' or 'userPhone' into 'cloudEdge' must carry "
                            "'443' or 'HTTPS' in its label")

    def test_d_e_realtime_edge_uses_wss(self):
        d = self.view()
        ok = [e for e in d.edges if "realtime" in (e.source, e.target) and "WSS" in e.label]
        self.assertTrue(ok, "D-e: an edge involving 'realtime' must carry 'WSS' in its label")

    # ------------------------------------------------------------------ D-f
    def test_d_f_secrets_manager_is_inside_a_cloud_zone(self):
        d = self.view()
        self.assertIn("secretsManager", d.nodes, "D-f: 'secretsManager' must be declared as a node")
        ancestors = d.ancestors("secretsManager")

        def cloud_wrapper(sid):
            wraps_cloud = any(self.placed_in(d, z, sid) for z in CLOUD_ZONES if z in d.subgraphs)
            wraps_other = any(self.placed_in(d, z, sid) for z in NON_CLOUD_ZONES if z in d.subgraphs)
            return wraps_cloud and not wraps_other

        self.assertTrue(any(a in CLOUD_ZONES or cloud_wrapper(a) for a in ancestors),
                        "D-f: 'secretsManager' must sit in a cloud zone or a wrapper around them; "
                        "it sits in %r" % ancestors)

    # ------------------------------------------------------------------ G-3, G-4, G-5
    def test_g_3_every_edge_is_labelled(self):
        d = self.view()
        self.assertTrue(d.edges, "the deployment view has no edges")
        bare = ["line %d: %s %s %s" % (e.line, e.source, e.arrow, e.target)
                for e in d.edges if not e.label.strip()]
        self.assertEqual(bare, [], "G-3: every flowchart edge needs a label")

    def test_g_4_aliases_carry_canonical_names_and_parse_cleanly(self):
        d = self.view()
        self.assertEqual(d.warnings, [], "the parser must read every line of the view")
        self.assertEqual(helpers.check_aliases(d, self.catalogue), [])

    def test_g_5_size_limit(self):
        d = self.view()
        self.assertEqual(helpers.check_size(d), [])


# ====================================================================== probe tests (TASK-05 #3)
# Rules in the plan's scope that the tests above do not pin down: the DEP-01..DEP-08
# acceptance criteria (assignment.md section 5.6), US4 acceptance scenarios 1 and 2
# (spec.md), research.md R-06, the G-5 "grouped in zones" clause, D-g for the IDs the view
# claims, and plan step 4 (T028) for the preview narrative.
PREVIEW = "docs/views/deployment/deployment.md"
ZONE_IDS = tuple(ZONES)
C2_BROKERS_AND_STORES = ("mqttBroker", "eventBus", "coreDb", "telemetryDb", "stateCache")
_MULTI_AZ = re.compile(r"Multi-AZ|\bAZs?\b|Availability Zones?", re.I)
_RUNTIME = re.compile(r"\[\s*[^\]\s][^\]]*\]")


def _placed_in(d, ident, zone):
    """True when ident (a node or a subgraph) is the zone itself or sits inside it."""
    return ident == zone or zone in d.ancestors(ident)


def _cloud_scopes(d):
    """The cloud zones plus every wrapper that encloses cloud zones only (D-f's wrapper)."""
    scopes = [z for z in CLOUD_ZONES if z in d.subgraphs]
    for sid in d.subgraphs:
        if sid in scopes:
            continue
        wraps_cloud = any(_placed_in(d, z, sid) for z in CLOUD_ZONES if z in d.subgraphs)
        wraps_other = any(_placed_in(d, z, sid) for z in NON_CLOUD_ZONES if z in d.subgraphs)
        if wraps_cloud and not wraps_other:
            scopes.append(sid)
    return scopes


def _is_cloud(d, ident):
    return any(_placed_in(d, ident, s) for s in _cloud_scopes(d))


def _label_of(d, ident):
    if ident in d.subgraphs:
        return d.subgraphs[ident].label
    node = d.nodes.get(ident)
    return node.label if node is not None and node.label is not None else ident


def _connected(d, a_set, b_set):
    return [e for e in d.edges
            if (e.source in a_set and e.target in b_set) or (e.target in a_set and e.source in b_set)]


def _section(text, heading):
    """Text of the '## <heading>' section up to the next '## ' heading ('' when absent)."""
    m = re.search(r"^## %s\s*$(.*?)(?=^## |\Z)" % re.escape(heading), text, re.M | re.S)
    return m.group(1) if m else ""


class DeploymentProbeTest(unittest.TestCase):
    """Probe tests: DEP acceptance criteria, US4 scenarios, R-06, G-5 grouping, D-g, T028."""

    @classmethod
    def setUpClass(cls):
        path = helpers.ROOT / VIEW
        cls.diagram = helpers.load_view(VIEW) if path.is_file() else None
        cls.catalogue = helpers.load_catalogue()

    def view(self):
        if self.diagram is None:
            self.fail("%s does not exist yet (contracts section 5)" % VIEW)
        return self.diagram

    # ------------------------------------------------------------------ R-06, US4 scenario 2
    def test_r_06_flowchart_runs_top_to_bottom(self):
        d = self.view()
        # plan step 2 and research.md R-06: 'flowchart TB' (Mermaid reads TD as the same)
        self.assertIn(d.direction, ("TB", "TD"), "R-06: the view must be a 'flowchart TB'")

    def test_r_06_every_c2_container_names_its_runtime(self):
        d = self.view()
        containers = [e.alias for e in self.catalogue if e.section.startswith("1.2")]
        for alias in containers:
            with self.subTest(alias=alias):
                self.assertIn(alias, d.nodes, "D-b: C2 container %r must be declared as a node" % alias)
                label = d.nodes[alias].label or ""
                rest = " ".join(re.split(r"<br\s*/?>|\n", label, flags=re.I)[1:])
                self.assertRegex(rest, _RUNTIME,
                                 "R-06/DEP-01/US4 scenario 2: %r must be labelled '<Canonical name> "
                                 "[runtime]', naming the runtime or managed service it runs on; label "
                                 "is %r" % (alias, label))

    # ------------------------------------------------------------------ DEP-01
    def test_dep_01_static_web_hosting_serves_the_web_app(self):
        d = self.view()
        self.assertTrue(_connected(d, {"web", "userBrowser"}, {"cdn"}),
                        "DEP-01: an edge must connect 'web' or 'userBrowser' with 'cdn' "
                        "(static web hosting for the Web App)")
        self.assertTrue(_connected(d, {"cdn"}, {"webHosting"}),
                        "DEP-01: an edge must connect 'cdn' with its origin 'webHosting'")

    # ------------------------------------------------------------------ DEP-03, DEP-05, DEP-06
    def test_dep_03_fixed_zones_do_not_nest_in_each_other(self):
        d = self.view()
        for inner in ZONE_IDS:
            for outer in ZONE_IDS:
                if inner == outer or inner not in d.subgraphs or outer not in d.subgraphs:
                    continue
                with self.subTest(inner=inner, outer=outer):
                    self.assertFalse(_placed_in(d, inner, outer),
                                     "DEP-03/D-b: zone %r sits inside zone %r; each element belongs "
                                     "to one zone (public edge, private app, private data, home, "
                                     "client and external zones are separate)" % (inner, outer))

    def test_dep_05_06_non_cloud_zones_are_outside_every_cloud_wrapper(self):
        d = self.view()
        enclosing = set()  # every subgraph that is or encloses a cloud zone
        for z in CLOUD_ZONES:
            if z in d.subgraphs:
                enclosing.add(z)
                enclosing.update(d.ancestors(z))
        for zone in NON_CLOUD_ZONES:
            if zone not in d.subgraphs:
                continue
            with self.subTest(zone=zone):
                shared = sorted(s for s in enclosing if _placed_in(d, zone, s))
                self.assertEqual(shared, [],
                                 "DEP-03/DEP-05/DEP-06, US4 scenario 1: zone %r must sit outside the "
                                 "cloud boundary; it shares %r with the cloud zones" % (zone, shared))

    def test_dep_03_internet_is_labelled(self):
        d = self.view()
        self.assertTrue("internet" in d.nodes or "internet" in d.subgraphs,
                        "D-c: an 'internet' node or subgraph must exist")
        self.assertIn("internet", _label_of(d, "internet").lower(),
                      "DEP-03: the 'internet' zone must be labelled 'Internet'")

    def test_dep_06_optional_msg_gateway_is_external(self):
        d = self.view()
        if "msgGateway" not in d.nodes and "msgGateway" not in d.subgraphs:
            self.skipTest("msgGateway is optional (DEP-06) and not drawn")
        self.assertTrue(_placed_in(d, "msgGateway", "externalServices"),
                        "DEP-06: 'msgGateway' must sit in 'externalServices'; it sits in %r"
                        % d.ancestors("msgGateway"))

    # ------------------------------------------------------------------ DEP-04
    def test_dep_04_every_home_to_cloud_edge_is_the_secured_hub_link(self):
        d = self.view()
        crossing = [e for e in d.edges
                    if (_placed_in(d, e.source, "homeLan") and _is_cloud(d, e.target))
                    or (_placed_in(d, e.target, "homeLan") and _is_cloud(d, e.source))]
        self.assertTrue(crossing, "D-d: an edge must connect the Home LAN with the cloud")
        for e in crossing:
            with self.subTest(edge="%s %s %s" % (e.source, e.arrow, e.target)):
                label = e.label.lower()
                missing = [t for t in ("mqtt", "tls", "8883", "outbound") if t not in label]
                if not ("mtls" in label or "x.509" in label):
                    missing.append("mTLS or X.509")
                self.assertEqual(missing, [],
                                 "DEP-04/A-02: line %d %r crosses the home/cloud boundary; hub to "
                                 "cloud is only outbound MQTT over TLS 8883 with mTLS" % (e.line, e.label))

    def test_dep_04_every_client_to_cloud_edge_is_https_or_wss_on_443(self):
        d = self.view()
        crossing = [e for e in d.edges
                    if (_placed_in(d, e.source, "clientDevices") and _is_cloud(d, e.target))
                    or (_placed_in(d, e.target, "clientDevices") and _is_cloud(d, e.source))]
        self.assertTrue(crossing, "DEP-05: an edge must connect the client devices with the cloud")
        for e in crossing:
            with self.subTest(edge="%s %s %s" % (e.source, e.arrow, e.target)):
                label = e.label.upper()
                self.assertTrue("443" in label and ("HTTPS" in label or "WSS" in label),
                                "DEP-04: clients reach the cloud over HTTPS/WSS on 443; line %d is %r"
                                % (e.line, e.label))

    def test_dep_04_internal_cloud_traffic_is_tls(self):
        d = self.view()
        internal = [e for e in d.edges if _is_cloud(d, e.source) and _is_cloud(d, e.target)]
        self.assertTrue(internal, "DEP-01: the cloud zones must be connected")
        for e in internal:
            with self.subTest(edge="%s %s %s" % (e.source, e.arrow, e.target)):
                label = e.label.lower()
                self.assertTrue(any(t in label for t in ("tls", "https", "wss")),
                                "DEP-04: internal traffic is TLS; line %d %r names no TLS, HTTPS "
                                "or WSS" % (e.line, e.label))

    def test_dep_04_secrets_come_from_the_secrets_manager(self):
        d = self.view()
        self.assertIn("secretsManager", d.nodes, "D-f: 'secretsManager' must be declared as a node")
        users = [e for e in d.edges if "secretsManager" in (e.source, e.target)
                 and _is_cloud(d, e.target if e.source == "secretsManager" else e.source)]
        self.assertTrue(users, "DEP-04: secrets come from a secrets manager; an edge must connect "
                               "'secretsManager' with the cloud workloads")

    # ------------------------------------------------------------------ G-5 grouping
    def test_g_5_every_node_is_grouped_in_a_zone(self):
        d = self.view()
        loose = [n.id for n in d.nodes.values() if n.parent is None]
        self.assertEqual(loose, [], "G-5: deployment nodes are grouped in zones; these sit outside "
                                    "every subgraph")

    def test_g_5_limit_counts_catalogue_elements_drawn_as_subgraphs(self):
        d = self.view()
        aliases = {e.alias for e in self.catalogue}
        drawn = set(d.nodes) | {s for s in d.subgraphs if s in aliases}
        self.assertLessEqual(len(drawn), 40,
                             "G-5: %d deployment nodes (nodes plus catalogue elements drawn as "
                             "subgraphs), more than 40" % len(drawn))

    # ------------------------------------------------------------------ D-g for claimed IDs
    def test_d_g_claimed_resilience_and_observability_are_drawn(self):
        d = self.view()
        ids = d.satisfies or []
        if "DEP-07" not in ids and "DEP-08" not in ids:
            self.skipTest("the view claims neither DEP-07 nor DEP-08 (COULD)")
        if "DEP-07" in ids:
            for alias in C2_BROKERS_AND_STORES:
                with self.subTest(alias=alias):
                    self.assertIn(alias, d.nodes)
                    own = _label_of(d, alias)
                    self.assertRegex(own, _MULTI_AZ,
                                     "D-g/DEP-07 (claimed in '%%%% Satisfies:'): Multi-AZ must be "
                                     "indicated on %r, a data store or broker" % alias)
        if "DEP-08" in ids:
            self.assertIn("observability", d.nodes,
                          "D-g/DEP-08 (claimed in '%% Satisfies:'): 'observability' must be drawn")

    # ------------------------------------------------------------------ T028 preview narrative
    def test_t028_narrative_covers_boundaries_hub_link_and_secrets(self):
        path = helpers.ROOT / PREVIEW
        self.assertTrue(path.is_file(), "G-7: %s is missing" % PREVIEW)
        narrative = _section(path.read_text(encoding="utf-8"), "Narrative").lower()
        self.assertTrue(narrative.strip(), "G-7: %s needs a '## Narrative' section" % PREVIEW)
        for what, terms in (("the trust boundaries", ("boundar",)),
                            ("the hub's outbound-only link", ("outbound",)),
                            ("the hub link's mTLS", ("mtls", "x.509")),
                            ("where secrets live", ("secret",))):
            with self.subTest(item=what):
                self.assertTrue(any(t in narrative for t in terms),
                                "plan step 4 (T028): the narrative must cover %s" % what)


if __name__ == "__main__":
    unittest.main()
