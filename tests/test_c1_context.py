"""Check-first contract test for the C4 Context view (T010).

Source: diagrams/c4/c1-context.mmd. Rules: contracts/diagram-contracts.md section 1 (C1-a..C1-g)
and the section 0 rules a parsed source shows (G-1 placement, G-2, G-3, G-4, G-5).
Requirements: C1-01..C1-06, GEN-03, GEN-04, GEN-06, GEN-09. Names and aliases come from
data-model.md section 1.1; parsing is tests/helpers.py (research.md R-04).

Direction (C1-f): a pair written 'a -> b' in the contract must be drawn from a to b; the
pair marked with '<->' may be drawn either way. A check on direction reads directed_pairs.

Probe additions (test-writer): the section 0 rules the first version left to the gate for this
view: G-1 (every Satisfies ID exists in assignment.md), G-2 (a C4 title is a 'title' statement),
G-6 (the render stamp matches the current source) and G-7 (the preview page, T015).

Review regression (FND-02-05): the preview names the committed SVG as the reference render.
The C1-to-C2 consistency regressions (FND-02-02, FND-02-03) live in tests/test_c2_container.py.
"""
from __future__ import annotations

import hashlib
import re
import unittest
from urllib.parse import unquote

from tests import helpers

SOURCE = "diagrams/c4/c1-context.mmd"
RENDER = "rendered/c4/c1-context.svg"  # path rule: diagrams/<p>.mmd -> rendered/<p>.svg
PREVIEW = "docs/views/c4/c1-context.md"  # -> docs/views/<p>.md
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


def _assignment_ids():
    """Requirement IDs of assignment.md: the key cell of every table row ('| C1-01 | ...')."""
    text = helpers.ASSIGNMENT.read_text(encoding="utf-8")
    return set(re.findall(r"^\|\s*([A-Z][A-Z0-9]{0,3}-\d{2})\s*\|", text, re.M))


_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*(\S*)")
_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?([^\s)>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")


def _preview_parts(text: str):
    """(H1 texts, top-level '## Narrative' bullets, image targets, mermaid block bodies) of a
    preview page (contract G-7). Headings, bullets and images count only outside fenced code
    blocks; an unclosed fence yields no block."""
    h1, bullets, images, blocks = [], [], [], []
    section, fence, lang, body = None, None, "", []
    for line in text.splitlines():
        if fence is not None:
            closing = re.match(r"^ {0,3}%s+\s*$" % re.escape(fence[0]), line)
            if closing and len(line.strip()) >= len(fence):
                if lang == "mermaid":
                    blocks.append("\n".join(body))
                fence = None
            else:
                body.append(line)
            continue
        m = _FENCE_OPEN.match(line)
        if m:
            fence, lang, body = m.group(1), m.group(2).lower(), []
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            level = len(m.group(1))
            if level == 1:
                h1.append(m.group(2))
            if level <= 2:
                section = m.group(2) if level == 2 else None
            continue
        if section == "Narrative" and re.match(r"^[-*+]\s+\S", line):
            bullets.append(line)
        images.extend(_IMAGE.findall(line))
    return h1, bullets, images, blocks


def _section_prose(text: str, heading: str) -> str:
    """The text of a '## <heading>' section of a preview page, outside fenced code blocks."""
    out, inside, fence = [], False, None
    for line in text.splitlines():
        if fence is not None:
            if re.match(r"^ {0,3}%s+\s*$" % re.escape(fence[0]), line) and \
                    len(line.strip()) >= len(fence):
                fence = None
            continue
        m = _FENCE_OPEN.match(line)
        if m:
            fence = m.group(1)
            continue
        if re.match(r"^#{1,2}\s", line):
            inside = re.match(r"^##\s+%s\s*$" % re.escape(heading), line) is not None
            continue
        if inside:
            out.append(line)
    return "\n".join(out)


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

    # ----------------------------------------------------------------- probe additions (section 0)
    def test_satisfies_ids_exist_in_assignment(self) -> None:
        """G-1, GEN-09: every ID on the Satisfies line exists in assignment.md."""
        d = self.view()
        self.assertTrue(d.satisfies, "the view has no '%% Satisfies:' IDs")
        known = _assignment_ids()
        self.assertEqual([i for i in d.satisfies if i not in known], [],
                         "these Satisfies IDs are not requirement IDs of assignment.md")

    def test_title_is_a_statement(self) -> None:
        """G-2: a C4 view carries its title as a 'title ...' statement (front matter is for
        flowcharts)."""
        _, body = helpers.split_front_matter(self.view().text)
        self.assertRegex(body, r"(?m)^[ \t]*title[ \t]+\S",
                         "the C4 view needs a 'title ...' statement after the front matter")

    def test_render_is_stamped_from_the_current_source(self) -> None:
        """G-6, GEN-02, GEN-05: the render's first line stamps the sha256 of the current source."""
        self.view()
        render = helpers.ROOT / RENDER
        self.assertTrue(render.is_file(), "%s does not exist yet (T014)" % RENDER)
        digest = hashlib.sha256((helpers.ROOT / SOURCE).read_bytes()).hexdigest()
        with render.open(encoding="utf-8") as fh:
            first = fh.readline().rstrip("\r\n")
        self.assertEqual(first, "<!-- source: %s sha256:%s -->" % (SOURCE, digest),
                         "the render is stale or unstamped: run python3 scripts/render.py %s"
                         % SOURCE)

    # ------------------------------------------------------------ probe additions (G-7 preview)
    def preview(self):
        path = helpers.ROOT / PREVIEW
        if not path.is_file():
            self.fail("%s does not exist yet (T015)" % PREVIEW)
        return path, _preview_parts(path.read_text(encoding="utf-8"))

    def test_preview_title_and_narrative(self) -> None:
        """G-7, GEN-07: the preview has an H1 title and a '## Narrative' of 3-6 bullets."""
        _, (h1, bullets, _, _) = self.preview()
        self.assertTrue(h1, "%s needs an H1 title" % PREVIEW)
        self.assertTrue(3 <= len(bullets) <= 6,
                        "the '## Narrative' section has %d bullets; it needs 3-6" % len(bullets))

    def test_preview_image_links_the_render(self) -> None:
        """G-7, GEN-02: an image link whose relative path resolves to the existing render."""
        path, (_, _, images, _) = self.preview()
        render = (helpers.ROOT / RENDER).resolve()
        targets = [(path.parent / unquote(t.split("#", 1)[0])).resolve() for t in images
                   if not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", t)]
        self.assertIn(render, targets, "no image link in %s resolves to %s" % (PREVIEW, RENDER))
        self.assertTrue(render.is_file(), "%s does not exist yet (T014)" % RENDER)

    def test_preview_mermaid_block_equals_the_source(self) -> None:
        """G-7, R-07: exactly one mermaid block, whose content equals the source file exactly."""
        _, (_, _, _, blocks) = self.preview()
        self.assertEqual(len(blocks), 1, "%s needs exactly one ```mermaid block" % PREVIEW)
        source = (helpers.ROOT / SOURCE).read_text(encoding="utf-8")
        self.assertEqual(blocks[0], source[:-1] if source.endswith("\n") else source,
                         "the ```mermaid block in %s differs from %s" % (PREVIEW, SOURCE))

    # ------------------------------------------------------------ review regressions (FND-02)
    def test_preview_names_the_reference_render(self) -> None:
        """FND-02-05: the '## Source' section says the image is the reference render and that a
        live Mermaid preview of the block may lay labels out differently."""
        path, _ = self.preview()
        prose = _section_prose(path.read_text(encoding="utf-8"), "Source")
        self.assertRegex(prose, r"(?i)reference render",
                         "'## Source' must say the committed SVG is the reference render")
        self.assertRegex(prose, r"(?i)live\b.*\bpreview",
                         "'## Source' must say a live Mermaid preview may differ")


if __name__ == "__main__":
    unittest.main()
