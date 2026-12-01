"""Check-first test for the deployment view (TASK-05, T025).

Encodes specs/001-smart-home-architecture/contracts/diagram-contracts.md section 5
(D-a..D-f and the zone placement table) for diagrams/deployment/deployment.mmd, plus the
section 0 rules the tests own for this view (G-2, G-3, G-4, G-5). D-g is review-only.
Element aliases come from data-model.md section 1 through tests/helpers.py.
"""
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


if __name__ == "__main__":
    unittest.main()
