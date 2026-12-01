"""Check-first contract test for the C4 Context view (T010).

Source: diagrams/c4/c1-context.mmd. Rules: contracts/diagram-contracts.md section 1 (C1-a..C1-g)
and the section 0 rules a parsed source shows (G-1 placement, G-2, G-3, G-4, G-5).
Requirements: C1-01..C1-06, GEN-03, GEN-04, GEN-06, GEN-09. Names and aliases come from
data-model.md section 1.1; parsing is tests/helpers.py (research.md R-04).

Direction (C1-f): a pair written 'a -> b' in the contract must be drawn from a to b; the
pair marked with '<->' may be drawn either way. A check on direction reads directed_pairs.
"""
from __future__ import annotations

import unittest

from tests import helpers

SOURCE = "diagrams/c4/c1-context.mmd"
SYSTEM = ("smartHome", "Smart Home Platform")
PEOPLE = ("owner", "member")
EXTERNAL_REQUIRED = ("hub", "devices", "idp", "push")  # C1-d, C1-e
EXTERNAL_OPTIONAL = ("msgGateway",)  # C1-e
EXTERNAL_MACROS = ("System_Ext", "SystemDb_Ext", "SystemQueue_Ext")
REQUIRED_IDS = helpers.expand_ids("C1-01..C1-06")
# C1-f: (from, to, either direction allowed)
REQUIRED_RELS = (
    ("owner", "smartHome", False),
    ("member", "smartHome", False),
    ("smartHome", "hub", True),
    ("hub", "devices", False),
    ("smartHome", "push", False),
)
IDP_RELS = (("smartHome", "idp"), ("owner", "idp"))  # C1-f: one of these


def _section(entry: helpers.CatalogueEntry) -> str:
    return entry.section.split()[0]


class C1ContextTest(unittest.TestCase):
    diagram = None  # type: helpers.Diagram
    catalogue = []  # type: list

    @classmethod
    def setUpClass(cls) -> None:
        cls.catalogue = helpers.load_catalogue()
        if (helpers.ROOT / SOURCE).is_file():
            cls.diagram = helpers.load_view(SOURCE)

    def view(self) -> helpers.Diagram:
        if self.diagram is None:
            self.fail("%s does not exist yet (T012)" % SOURCE)
        return self.diagram

    def arrows(self):
        return [pair for rel in self.view().rels for pair in rel.directed_pairs]

    # ----------------------------------------------------------------- section 0 rules
    def test_satisfies_header(self) -> None:
        """G-1: the '%% Satisfies:' line is in place and lists C1-01..C1-06."""
        d = self.view()
        self.assertEqual(helpers.check_satisfies(d), [])
        missing = [i for i in REQUIRED_IDS if i not in (d.satisfies or [])]
        self.assertEqual(missing, [], "the Satisfies line must list every C1 requirement it covers")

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
        """G-5: a C1 view has at most 15 elements."""
        d = self.view()
        self.assertEqual(helpers.check_size(d), [])
        self.assertLessEqual(d.element_count(), 15)

    def test_elements_come_from_the_catalogue(self) -> None:
        """Constitution IV: every element is a data-model section 1.1 entry (no invented ones)."""
        allowed = {e.alias for e in self.catalogue if _section(e) == "1.1"}
        extra = [e.alias for e in self.view().elements if e.alias not in allowed]
        self.assertEqual(extra, [])

    # ----------------------------------------------------------------- section 1 rules
    def test_type_is_c4context(self) -> None:
        """C1-a."""
        self.assertEqual(self.view().type, "C4Context")

    def test_exactly_one_in_scope_system(self) -> None:
        """C1-b: one in-scope System(smartHome, "Smart Home Platform", ...)."""
        in_scope = [(e.alias, e.macro, e.label) for e in self.view().elements
                    if e.kind == "system" and not e.external]
        self.assertEqual(in_scope, [(SYSTEM[0], "System", SYSTEM[1])])

    def test_people(self) -> None:
        """C1-c: Person(owner, ...) and Person(member, ...)."""
        d = self.view()
        for alias in PEOPLE:
            with self.subTest(alias=alias):
                e = d.element(alias)
                self.assertIsNotNone(e, "%s is not declared" % alias)
                self.assertEqual(e.macro, "Person")

    def test_external_systems(self) -> None:
        """C1-d, C1-e: hub, devices, idp, push are external systems; msgGateway optional."""
        d = self.view()
        for alias in EXTERNAL_REQUIRED + EXTERNAL_OPTIONAL:
            with self.subTest(alias=alias):
                e = d.element(alias)
                if e is None and alias in EXTERNAL_OPTIONAL:
                    continue
                self.assertIsNotNone(e, "%s is not declared" % alias)
                self.assertIn(e.macro, EXTERNAL_MACROS)

    def test_required_relationships(self) -> None:
        """C1-f: the required relationships are drawn."""
        arrows = self.arrows()
        for src, dst, either in REQUIRED_RELS:
            with self.subTest(rel="%s %s %s" % (src, "<->" if either else "->", dst)):
                found = (src, dst) in arrows or (either and (dst, src) in arrows)
                self.assertTrue(found, "no relationship %s -> %s" % (src, dst))

    def test_identity_relationship(self) -> None:
        """C1-f: smartHome -> idp or owner -> idp."""
        arrows = self.arrows()
        self.assertTrue(any(pair in arrows for pair in IDP_RELS),
                        "need smartHome -> idp or owner -> idp")

    def test_relationships_labelled(self) -> None:
        """C1-f, G-3, C1-05: every relationship says what flows."""
        rels = self.view().rels
        self.assertTrue(rels, "the view has no relationships")
        for rel in rels:
            with self.subTest(line=rel.line):
                self.assertTrue(rel.label.strip(), "%s -> %s has no label" % (rel.source, rel.target))

    def test_relationship_endpoints_are_declared(self) -> None:
        """C1-f: every relationship joins two declared elements."""
        d = self.view()
        known = {e.alias for e in d.elements} | {b.alias for b in d.boundaries}
        for rel in d.rels:
            with self.subTest(line=rel.line):
                self.assertIn(rel.source, known)
                self.assertIn(rel.target, known)

    def test_no_internals(self) -> None:
        """C1-g: no Container*, Component* or non-external *Db/*Queue declarations, and no
        alias from data-model sections 1.2-1.5."""
        d = self.view()
        for item in list(d.elements) + list(d.boundaries):
            with self.subTest(alias=item.alias, macro=item.macro):
                self.assertFalse(item.macro.startswith(("Container", "Component")))
                self.assertFalse(item.macro.endswith(("Db", "Queue")),
                                 "only *_Ext databases or queues may appear in C1")
        inner = {e.alias for e in self.catalogue if _section(e) in ("1.2", "1.3", "1.4", "1.5")}
        used = ({e.alias for e in d.elements} | {b.alias for b in d.boundaries}
                | {r.source for r in d.rels} | {r.target for r in d.rels})
        self.assertEqual(sorted(used & inner), [])


if __name__ == "__main__":
    unittest.main()
