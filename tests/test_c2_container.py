"""Check-first contract test for the C4 Container view (T011).

Source: diagrams/c4/c2-container.mmd. Rules: contracts/diagram-contracts.md section 2 (C2-a..C2-g)
and the section 0 rules a parsed source shows (G-1 placement, G-2, G-3, G-4, G-5).
Requirements: C2-01..C2-09, FC-01..FC-05, GEN-03, GEN-04, GEN-06, GEN-09. Names and aliases
come from data-model.md sections 1.1 and 1.2; parsing is tests/helpers.py (research.md R-04).

Direction (C2-f): a pair written 'a -> b' in the contract must be drawn from a to b; a pair
marked '<->' may be drawn either way. A check on direction reads directed_pairs.

The preview check encodes the plan's "Done when": the C2 narrative maps FC-01..FC-05 to the
containers that serve them (assignment.md section 2.1, C2 column; spec.md US1 scenario 2).
"""
from __future__ import annotations

import re
import unittest

from tests import helpers

SOURCE = "diagrams/c4/c2-container.mmd"
PREVIEW = "docs/views/c4/c2-container.md"
BOUNDARY = ("smartHome", "Smart Home Platform")
CONTAINERS = ("mobile", "web", "apiGateway", "realtime", "userHome", "registry", "deviceControl",
              "deviceState", "automation", "notification")  # C2-b
QUEUES = ("mqttBroker", "eventBus")  # C2-c
DATABASES = ("coreDb", "telemetryDb", "stateCache")  # C2-d
PEOPLE = ("owner", "member")  # C2-e
EXTERNALS = ("hub", "devices", "idp", "push")  # C2-e
REQUIRED_IDS = helpers.expand_ids("C2-01..C2-09, FC-01..FC-05")
# C2-f: (from, to, either direction allowed)
REQUIRED_RELS = (
    ("mobile", "apiGateway", False),
    ("web", "apiGateway", False),
    ("realtime", "mobile", True),
    ("realtime", "web", True),
    ("apiGateway", "deviceControl", False),
    ("deviceControl", "mqttBroker", False),
    ("mqttBroker", "hub", True),
    ("hub", "devices", False),
    ("eventBus", "realtime", False),
    ("eventBus", "notification", False),
    ("notification", "push", False),
    ("automation", "deviceControl", False),
    ("deviceControl", "coreDb", False),
    ("deviceState", "stateCache", False),
    ("deviceState", "telemetryDb", False),
)
EVENT_PUBLISHERS = (("deviceControl", "eventBus"), ("deviceState", "eventBus"))  # C2-f: one of
# assignment.md section 2.1, C2 column: the containers that serve each capability
CAPABILITY_CONTAINERS = (
    ("FC-01", ("mobile", "web", "deviceControl")),
    ("FC-02", ("realtime", "deviceState", "eventBus")),
    ("FC-03", ("automation",)),
    ("FC-04", ("apiGateway",)),
    ("FC-05", ("notification",)),
)


def _section(entry: helpers.CatalogueEntry) -> str:
    return entry.section.split()[0]


def _narrative_bullets(text: str):
    """The bullet lines of the '## Narrative' section of a preview page."""
    bullets, inside = [], False
    for line in text.splitlines():
        if re.match(r"^##\s+Narrative\s*$", line):
            inside = True
            continue
        if inside and re.match(r"^#{1,2}\s", line):
            break
        if inside and re.match(r"^\s*[-*]\s+\S", line):
            bullets.append(line.strip())
    return bullets


class C2ContainerTest(unittest.TestCase):
    diagram = None  # type: helpers.Diagram
    catalogue = []  # type: list

    @classmethod
    def setUpClass(cls) -> None:
        cls.catalogue = helpers.load_catalogue()
        if (helpers.ROOT / SOURCE).is_file():
            cls.diagram = helpers.load_view(SOURCE)

    def view(self) -> helpers.Diagram:
        if self.diagram is None:
            self.fail("%s does not exist yet (T013)" % SOURCE)
        return self.diagram

    def rels_between(self, src: str, dst: str, either: bool):
        out = []
        for rel in self.view().rels:
            pairs = rel.directed_pairs
            if (src, dst) in pairs or (either and (dst, src) in pairs):
                out.append(rel)
        return out

    def inside(self, alias: str) -> bool:
        return BOUNDARY[0] in self.view().ancestors(alias)

    def check_member(self, alias: str, macro: str) -> None:
        e = self.view().element(alias)
        self.assertIsNotNone(e, "%s is not declared" % alias)
        self.assertEqual(e.macro, macro)
        self.assertTrue(e.technology.strip(), "%s needs a technology (C2-09)" % alias)
        self.assertTrue(self.inside(alias), "%s must sit inside the %s boundary" % (alias, BOUNDARY[0]))

    # ----------------------------------------------------------------- section 0 rules
    def test_satisfies_header(self) -> None:
        """G-1: the '%% Satisfies:' line is in place and lists C2-01..C2-09 and FC-01..FC-05."""
        d = self.view()
        self.assertEqual(helpers.check_satisfies(d), [])
        missing = [i for i in REQUIRED_IDS if i not in (d.satisfies or [])]
        self.assertEqual(missing, [], "the Satisfies line must list every requirement it covers")

    def test_parser_reads_every_line(self) -> None:
        """tests/helpers.py reads every statement, so the checks below see the whole view."""
        self.assertEqual(self.view().warnings, [])

    def test_title(self) -> None:
        """G-2: the view has a title statement."""
        self.assertTrue((self.view().title or "").strip(), "the view needs a 'title ...' statement")

    def test_canonical_names(self) -> None:
        """G-4: catalogue aliases carry their canonical names; no collisions."""
        self.assertEqual(helpers.check_aliases(self.view(), self.catalogue), [])

    def test_size(self) -> None:
        """G-5: a C2 view has at most 25 elements."""
        d = self.view()
        self.assertEqual(helpers.check_size(d), [])
        self.assertLessEqual(d.element_count(), 25)

    def test_elements_come_from_the_catalogue(self) -> None:
        """Constitution IV: every element is a data-model section 1.1 or 1.2 entry."""
        allowed = {e.alias for e in self.catalogue if _section(e) in ("1.1", "1.2")}
        extra = [e.alias for e in self.view().elements if e.alias not in allowed]
        self.assertEqual(extra, [])

    def test_relationships_labelled_with_technology(self) -> None:
        """G-3, C2-07: every relationship has a label and a technology."""
        rels = self.view().rels
        self.assertTrue(rels, "the view has no relationships")
        for rel in rels:
            with self.subTest(line=rel.line):
                self.assertTrue(rel.label.strip(), "%s -> %s has no label" % (rel.source, rel.target))
                self.assertTrue(rel.technology.strip(),
                                "%s -> %s has no technology" % (rel.source, rel.target))

    def test_relationship_endpoints_are_declared(self) -> None:
        """C2-f: every relationship joins two declared elements."""
        d = self.view()
        known = {e.alias for e in d.elements} | {b.alias for b in d.boundaries}
        for rel in d.rels:
            with self.subTest(line=rel.line):
                self.assertIn(rel.source, known)
                self.assertIn(rel.target, known)

    # ----------------------------------------------------------------- section 2 rules
    def test_type_and_boundary(self) -> None:
        """C2-a: C4Container with System_Boundary(smartHome, "Smart Home Platform")."""
        d = self.view()
        self.assertEqual(d.type, "C4Container")
        b = d.boundary(BOUNDARY[0])
        self.assertIsNotNone(b, "System_Boundary(%s, ...) is missing" % BOUNDARY[0])
        self.assertEqual((b.macro, b.label), ("System_Boundary", BOUNDARY[1]))

    def test_containers(self) -> None:
        """C2-b: the ten containers sit inside the boundary, each with a technology."""
        for alias in CONTAINERS:
            with self.subTest(alias=alias):
                self.check_member(alias, "Container")

    def test_brokers(self) -> None:
        """C2-c: ContainerQueue(mqttBroker) and ContainerQueue(eventBus), each with technology."""
        for alias in QUEUES:
            with self.subTest(alias=alias):
                self.check_member(alias, "ContainerQueue")

    def test_databases(self) -> None:
        """C2-d: ContainerDb(coreDb), (telemetryDb), (stateCache), each with technology."""
        for alias in DATABASES:
            with self.subTest(alias=alias):
                self.check_member(alias, "ContainerDb")

    def test_externals_outside_boundary(self) -> None:
        """C2-e: owner and member (Person) and hub, devices, idp, push (external) sit outside."""
        d = self.view()
        for alias in PEOPLE + EXTERNALS:
            with self.subTest(alias=alias):
                e = d.element(alias)
                self.assertIsNotNone(e, "%s is not declared" % alias)
                if alias in PEOPLE:
                    self.assertEqual(e.kind, "person")
                else:
                    self.assertTrue(e.external, "%s must be an external element" % alias)
                self.assertFalse(self.inside(alias), "%s must sit outside the boundary" % alias)

    def test_required_relationships(self) -> None:
        """C2-f: the required relationships exist, each with a technology."""
        for src, dst, either in REQUIRED_RELS:
            with self.subTest(rel="%s %s %s" % (src, "<->" if either else "->", dst)):
                rels = [r for r in self.rels_between(src, dst, either) if r.technology.strip()]
                self.assertTrue(rels, "no relationship %s -> %s with a technology" % (src, dst))

    def test_domain_events_published(self) -> None:
        """C2-f: deviceControl -> eventBus or deviceState -> eventBus."""
        found = [r for src, dst in EVENT_PUBLISHERS for r in self.rels_between(src, dst, False)
                 if r.technology.strip()]
        self.assertTrue(found, "need deviceControl -> eventBus or deviceState -> eventBus")

    def test_hub_link_is_mqtt_over_tls(self) -> None:
        """C2-g: the mqttBroker <-> hub technology mentions MQTT and TLS."""
        rels = self.rels_between("mqttBroker", "hub", True)
        self.assertTrue(rels, "no mqttBroker <-> hub relationship")
        for rel in rels:
            with self.subTest(line=rel.line):
                self.assertIn("MQTT", rel.technology)
                self.assertIn("TLS", rel.technology)

    # ----------------------------------------------------------------- preview (Done when)
    def test_narrative_maps_capabilities_to_containers(self) -> None:
        """Plan 'Done when' and US1 scenario 2: the narrative maps FC-01..FC-05 to containers."""
        path = helpers.ROOT / PREVIEW
        self.assertTrue(path.is_file(), "%s does not exist yet (T016)" % PREVIEW)
        bullets = _narrative_bullets(path.read_text(encoding="utf-8"))
        self.assertTrue(bullets, "%s has no '## Narrative' bullets" % PREVIEW)
        names = {e.alias: e.name for e in self.catalogue}
        for fc, aliases in CAPABILITY_CONTAINERS:
            with self.subTest(capability=fc):
                lines = [b for b in bullets if re.search(r"\b%s\b" % fc, b)]
                self.assertTrue(lines, "no narrative bullet names %s" % fc)
                text = " ".join(lines)
                self.assertTrue(any(names[a] in text for a in aliases),
                                "the %s bullet names none of %s"
                                % (fc, ", ".join(names[a] for a in aliases)))


if __name__ == "__main__":
    unittest.main()
