"""Probe tests: the catalogue (data-model.md section 1) holds every alias the contracts name.

The per-view contracts (contracts/diagram-contracts.md sections 1-6) name element aliases and
fixed zone ids. G-4 can only hold for them if:

* every element alias a contract requires is in the catalogue, in the section the contract
  relies on (D-b: "every C2 container alias (data-model section 1.2)"; C1-g and V-d use
  sections 1.2-1.5);
* the fixed non-catalogue ids (deployment zones, `internet`) never collide with a catalogue
  alias, ignoring case (G-4).

A failure here is a spec-gap between the contracts and the catalogue: fix the spec in a SPEC:
commit, never this test.
Run: python3 -m unittest tests.test_catalogue_contracts
"""
import unittest

from tests import helpers

# contracts section 1, C1-b..C1-e
C1 = {"smartHome", "owner", "member", "hub", "devices", "idp", "push", "msgGateway"}
# contracts section 2, C2-b..C2-d: exactly the containers of data-model section 1.2 (D-b)
C2 = {"mobile", "web", "apiGateway", "realtime", "userHome", "registry", "deviceControl", "deviceState",
      "automation", "notification", "mqttBroker", "eventBus", "coreDb", "telemetryDb", "stateCache"}
# contracts section 3, C3-c
C3 = {"cmdApi", "authz", "cmdValidator", "dispatcher", "responseConsumer", "tracker", "eventPublisher",
      "registryClient", "timeoutHandler", "cmdRepo"}
# contracts section 4, S-b
SEQ = {"owner", "mobile", "web", "apiGateway", "deviceControl", "mqttBroker", "hub", "light", "deviceState",
       "eventBus", "realtime"}
# contracts section 5 zone table, D-f and D-g
DEP = {"userPhone", "userBrowser", "homeRouter", "cdn", "webHosting", "waf", "loadBalancer", "k8sCluster",
       "secretsManager", "observability"}
# contracts section 6, V-a..V-c: exactly data-model section 1.5 (V-d)
V2 = {"localApi", "localAutomation", "cloudSync", "localStore"}
# contracts section 5: fixed ids that are not catalogue elements
ZONES = {"clientDevices", "homeLan", "cloudEdge", "appSubnet", "dataSubnet", "externalServices", "internet"}


class CatalogueCoversTheContractsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = helpers.load_catalogue()
        cls.by_section = {}
        for e in cls.entries:
            cls.by_section.setdefault(e.section.split()[0], set()).add(e.alias)

    def test_sections_1_1_to_1_5_are_read(self):
        self.assertEqual(sorted(self.by_section), ["1.1", "1.2", "1.3", "1.4", "1.5"])

    def test_c1_aliases_are_people_and_systems(self):
        self.assertEqual(sorted(C1 - self.by_section["1.1"]), [], "C1 aliases missing from section 1.1")

    def test_c2_aliases_are_exactly_section_1_2(self):
        self.assertEqual(self.by_section["1.2"], C2, "D-b treats section 1.2 as the C2 containers")

    def test_c3_aliases_are_components(self):
        self.assertEqual(sorted(C3 - self.by_section["1.3"]), [], "C3-c aliases missing from section 1.3")

    def test_sequence_aliases_are_catalogued(self):
        known = {e.alias for e in self.entries}
        self.assertEqual(sorted(SEQ - known), [], "S-b aliases missing from the catalogue")

    def test_deployment_aliases_are_infrastructure(self):
        self.assertEqual(sorted(DEP - self.by_section["1.4"]), [], "deployment aliases missing from section 1.4")

    def test_v2_aliases_are_exactly_section_1_5(self):
        self.assertEqual(self.by_section["1.5"], V2, "V-d treats section 1.5 as the v2-only elements")

    def test_fixed_zone_ids_do_not_collide(self):
        lower = {e.alias.lower() for e in self.entries}
        self.assertEqual(sorted(z for z in ZONES if z.lower() in lower), [],
                         "a contract zone id collides with a catalogue alias (G-4)")


if __name__ == "__main__":
    unittest.main()
