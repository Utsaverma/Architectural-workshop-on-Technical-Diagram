"""Check-first tests for the C3 Component view of the Device Control Service (TASK-04, T021).

Encodes contracts/diagram-contracts.md section 3 (C3-a .. C3-f) for
diagrams/c4/c3-component-device-control.mmd, the section 0 rules that apply to it
(G-1 placement, G-2, G-3, G-4, G-5), and two rules the TASK-04 plan states for the source
(step T022): the command outcome events of data-model.md section 4 and the MQTT topics of
data-model.md section 5. C3-g (commandId / idempotency, retry/timeout in the labels) is a
review-only rule and is not automated here.
"""
import unittest
from collections import deque

from tests.helpers import (ROOT, check_aliases, check_satisfies, check_size, load_catalogue,
                           load_view)

VIEW = "diagrams/c4/c3-component-device-control.mmd"
C2_VIEW = "diagrams/c4/c2-container.mmd"
BOUNDARY = "deviceControl"
BOUNDARY_NAME = "Device Control Service"

# contracts C3-c
REQUIRED_COMPONENTS = ("cmdApi", "authz", "cmdValidator", "dispatcher", "responseConsumer",
                       "tracker", "eventPublisher")
EXPECTED_COMPONENTS = ("registryClient", "timeoutHandler", "cmdRepo")
MIN_COMPONENTS = 5
# contracts C3-d
REQUIRED_EXTERNALS = ("apiGateway", "mqttBroker", "eventBus", "coreDb")
EXPECTED_EXTERNALS = ("registry",)
# contracts C3-e
REQUIRED_RELS = (("apiGateway", "cmdApi"), ("dispatcher", "mqttBroker"),
                 ("mqttBroker", "responseConsumer"), ("eventPublisher", "eventBus"))
# contracts C3-f
REQUIRED_PATHS = (("cmdApi", "dispatcher"), ("responseConsumer", "eventPublisher"))
# data-model.md section 4 (command outcome events) and section 5 (MQTT topics)
OUTCOME_EVENTS = ("DeviceCommandAcknowledged", "DeviceCommandFailed")
STATE_EVENT = "DeviceStateChanged"
COMMANDS_TOPIC = "homes/{homeId}/devices/{deviceId}/commands"
STATE_TOPIC = "homes/{homeId}/devices/{deviceId}/state"


def _rel_text(rel):
    return " ".join((rel.label, rel.technology, rel.description))


class C3ComponentViewTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        path = ROOT / VIEW
        cls.exists = path.is_file()
        cls.d = load_view(VIEW) if cls.exists else None
        c2 = ROOT / C2_VIEW
        cls.c2 = load_view(C2_VIEW) if c2.is_file() else None
        cls.catalogue = load_catalogue()

    def setUp(self):
        self.assertTrue(self.exists, "%s does not exist yet" % VIEW)

    # ----------------------------------------------------------------- helpers
    def _components(self):
        return [e for e in self.d.elements if e.boundary == BOUNDARY]

    def _outside(self):
        return [e for e in self.d.elements if e.boundary != BOUNDARY]

    def _rels_between(self, tail, head):
        return [r for r in self.d.rels if (tail, head) in r.directed_pairs]

    def _graph(self):
        g = {}
        for r in self.d.rels:
            for tail, head in r.directed_pairs:
                g.setdefault(tail, set()).add(head)
        return g

    def _reaches(self, start, goal):
        g, seen, todo = self._graph(), {start}, deque([start])
        while todo:
            node = todo.popleft()
            if node == goal:
                return True
            for nxt in g.get(node, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        return False

    # ----------------------------------------------------------------- section 0
    def test_parses_cleanly(self):
        self.assertEqual(self.d.warnings, [], "the parser could not read every line")

    def test_satisfies_placement_and_ids(self):  # G-1, GEN-09
        self.assertEqual(check_satisfies(self.d), [])
        for rid in ("C3-01", "C3-02", "C3-03", "C3-04", "C3-05"):
            self.assertIn(rid, self.d.satisfies or [], "%% Satisfies: must list %s" % rid)

    def test_relationships_have_label_and_technology(self):  # G-3
        self.assertTrue(self.d.rels, "the view has no relationships")
        for r in self.d.rels:
            self.assertTrue(r.label.strip(), "line %d: relationship without a label" % r.line)
            self.assertTrue(r.technology.strip(),
                            "line %d: relationship without a technology" % r.line)

    def test_aliases_carry_canonical_names(self):  # G-4
        self.assertEqual(check_aliases(self.d, self.catalogue), [])

    def test_size_limit(self):  # G-5
        self.assertEqual(check_size(self.d), [])

    def test_every_element_is_a_c3_catalogue_entry(self):  # data-model section 1, Views column
        idx = {e.alias: e for e in self.catalogue}
        for el in self.d.elements:
            entry = idx.get(el.alias)
            self.assertIsNotNone(entry, "line %d: %r is not in the element catalogue"
                                 % (el.line, el.alias))
            self.assertIn("C3", [v.strip() for v in entry.views.split(",")],
                          "line %d: the catalogue does not list %r for the C3 view"
                          % (el.line, el.alias))

    # ----------------------------------------------------------------- C3-a, C3-b
    def test_c3a_type_and_title(self):
        self.assertEqual(self.d.type, "C4Component")
        self.assertIsNotNone(self.d.title, "the view has no title (G-2)")
        self.assertIn(BOUNDARY_NAME, self.d.title)

    def test_c3b_single_container_boundary(self):
        self.assertEqual(len(self.d.boundaries), 1,
                         "exactly one boundary, found %s" % [b.alias for b in self.d.boundaries])
        b = self.d.boundaries[0]
        self.assertEqual((b.macro, b.alias, b.label),
                         ("Container_Boundary", BOUNDARY, BOUNDARY_NAME))
        self.assertIsNone(self.d.element(BOUNDARY),
                          "%r is the boundary; it must not also be an element" % BOUNDARY)

    # ----------------------------------------------------------------- C3-c
    def _assert_component(self, alias):
        el = self.d.element(alias)
        self.assertIsNotNone(el, "component %r is missing" % alias)
        self.assertEqual(el.macro, "Component", "%r must be declared with Component(...)" % alias)
        self.assertEqual(el.boundary, BOUNDARY, "%r must sit inside the %r boundary"
                         % (alias, BOUNDARY))
        self.assertTrue(el.technology.strip(), "%r needs a technology" % alias)
        self.assertTrue(el.description.strip(), "%r needs a responsibility" % alias)

    def test_c3c_required_components(self):
        for alias in REQUIRED_COMPONENTS:
            with self.subTest(component=alias):
                self._assert_component(alias)

    def test_c3c_expected_components_when_present(self):
        for alias in EXPECTED_COMPONENTS:
            if self.d.element(alias) is not None:
                with self.subTest(component=alias):
                    self._assert_component(alias)

    def test_c3c_at_least_five_components_inside(self):
        comps = self._components()
        self.assertGreaterEqual(len(comps), MIN_COMPONENTS)
        for el in comps:
            self.assertEqual(el.kind, "component",
                             "line %d: only components sit inside the boundary" % el.line)

    # ----------------------------------------------------------------- C3-d
    def _assert_external(self, alias):
        el = self.d.element(alias)
        self.assertIsNotNone(el, "external element %r is missing" % alias)
        self.assertIsNone(el.boundary, "%r must sit outside the boundary" % alias)
        if self.c2 is not None:
            other = self.c2.element(alias)
            self.assertIsNotNone(other, "%r is not declared in %s" % (alias, C2_VIEW))
            self.assertEqual(el.label, other.label, "%r must carry its C2 name" % alias)

    def test_c3d_required_externals(self):
        for alias in REQUIRED_EXTERNALS:
            with self.subTest(external=alias):
                self._assert_external(alias)

    def test_c3d_expected_externals_when_present(self):
        for alias in EXPECTED_EXTERNALS:
            if self.d.element(alias) is not None:
                with self.subTest(external=alias):
                    self._assert_external(alias)

    def test_c3d_every_outside_element_matches_c2_by_name(self):  # C3-03 acceptance
        self.assertIsNotNone(self.c2, "%s is needed for the C3-03 cross-check" % C2_VIEW)
        for el in self._outside():
            with self.subTest(external=el.alias):
                other = self.c2.element(el.alias)
                self.assertIsNotNone(other, "line %d: %r is not declared in %s"
                                     % (el.line, el.alias, C2_VIEW))
                self.assertEqual(el.label, other.label)

    # ----------------------------------------------------------------- C3-e
    def test_c3e_required_relationships(self):
        for tail, head in REQUIRED_RELS:
            with self.subTest(rel="%s->%s" % (tail, head)):
                rels = self._rels_between(tail, head)
                self.assertTrue(rels, "no relationship %s -> %s" % (tail, head))
                self.assertTrue(any(r.technology.strip() for r in rels),
                                "%s -> %s needs a technology" % (tail, head))

    def test_c3e_path_to_core_db(self):
        inside = {e.alias for e in self._components()}
        writers = [(tail, r) for r in self.d.rels for tail, head in r.directed_pairs
                   if head == "coreDb" and tail in inside]
        self.assertTrue(writers, "no component reaches coreDb (directly or through cmdRepo)")
        for tail, r in writers:
            self.assertTrue(r.technology.strip(), "line %d: %s -> coreDb needs a technology"
                            % (r.line, tail))
            if tail == "cmdRepo":
                self.assertTrue(any(self._reaches(c, "cmdRepo") for c in inside if c != "cmdRepo"),
                                "cmdRepo writes coreDb but no component uses cmdRepo")

    # ----------------------------------------------------------------- C3-f
    def test_c3f_command_path_is_readable(self):
        for start, goal in REQUIRED_PATHS:
            with self.subTest(path="%s ~> %s" % (start, goal)):
                self.assertTrue(self._reaches(start, goal),
                                "following relationships from %s does not reach %s" % (start, goal))

    # ----------------------------------------------------------------- plan T022 (data-model 4, 5)
    def test_outcome_events_only_on_event_bus(self):
        rels = self._rels_between("eventPublisher", "eventBus")
        self.assertTrue(rels, "no relationship eventPublisher -> eventBus")
        text = " ".join(_rel_text(r) for r in rels)
        for event in OUTCOME_EVENTS:
            self.assertIn(event, text, "eventPublisher -> eventBus must name %s" % event)
        for r in self.d.rels:
            self.assertNotIn(STATE_EVENT, _rel_text(r),
                             "line %d: %s is published by the Device State Service, not here"
                             % (r.line, STATE_EVENT))

    def test_mqtt_topics_follow_conventions(self):
        out = " ".join(_rel_text(r) for r in self._rels_between("dispatcher", "mqttBroker"))
        self.assertIn(COMMANDS_TOPIC, out)
        back = " ".join(_rel_text(r) for r in self._rels_between("mqttBroker", "responseConsumer"))
        self.assertIn(STATE_TOPIC, back)


if __name__ == "__main__":
    unittest.main()
