"""Probe test for contract G-3 as the render shows it (test-writer, TASK-07 #5).

G-3 (contracts/diagram-contracts.md section 0; GEN-04, C2-07): every relationship or message has
a non-empty label; from C2 down every C4 ``Rel`` has a non-empty technology argument; every
flowchart edge between two nodes has a label.

The per-view tests read "non-empty" on the raw argument (``label.strip()``), so a label made only
of line breaks, such as ``"<br/>"`` or ``"<br/><br/>"``, passes them although the render shows
no text at all. TASK-07 wrapped and padded several C2 labels with ``<br/>`` to fit the new layout
(AIR-04, AIR-06, AIR-07, AIR-10 and AIR-12 in docs/ai-mcp-notes.md), which is where such a label
would slip in. This module asks for visible text: the label with its HTML tags (``<br/>`` and
the like), blank entity codes (``#nbsp;``) and whitespace removed is not empty.

G-3 is a section 0 rule, so the module reads every diagrams/**/*.mmd with tests/helpers.py
(vacuous while none exist). The reading itself is first proven on fixtures.
"""
import re
import unittest

from tests import helpers

_TAG = re.compile(r"<[^>]*>")
_BLANK_ENTITY = re.compile(r"[&#](?:nbsp|#?160|#?32|ensp|emsp|thinsp);", re.I)
# G-3 "From C2 down": the C4 types below the Context level
C4_FROM_C2_DOWN = ("C4Container", "C4Component", "C4Dynamic", "C4Deployment")


def visible(text):
    """The text a reader sees: tags and blank entities removed, whitespace stripped."""
    return _BLANK_ENTITY.sub(" ", _TAG.sub(" ", text or "")).strip()


def g3_problems(d):
    """One message per relationship, message or edge whose label or technology shows no text."""
    where = str(d.path) if d.path is not None else "<source>"
    out = []
    t = d.type or ""
    if t.startswith("C4"):
        for rel in d.rels:
            arrow = "%s -> %s" % (rel.source, rel.target)
            if not visible(rel.label):
                out.append("%s line %d: %s %s shows no label %r" % (where, rel.line, rel.macro, arrow, rel.label))
            if t in C4_FROM_C2_DOWN and not visible(rel.technology):
                out.append("%s line %d: %s %s shows no technology %r"
                           % (where, rel.line, rel.macro, arrow, rel.technology))
    elif t == "sequenceDiagram":
        for m in d.messages:
            if not visible(m.text):
                out.append("%s line %d: message %s->%s shows no label %r" % (where, m.line, m.source, m.target, m.text))
    elif t in ("flowchart", "graph", "flowchart-elk"):
        for e in d.edges:
            if e.source in d.nodes and e.target in d.nodes and not visible(e.label):
                out.append("%s line %d: edge %s %s %s shows no label %r"
                           % (where, e.line, e.source, e.arrow, e.target, e.label))
    return out


class VisibleTextFixtureTest(unittest.TestCase):
    """The reading, on fixtures: line breaks alone are no label; wrapped words are."""

    def test_visible_text(self):
        for text in ("", "  ", "<br/>", "<br><br />", "<br/>#nbsp;<br/>", "&nbsp;"):
            with self.subTest(text=text):
                self.assertEqual(visible(text), "")
        for text in ("Routes<br/>rule calls<br/><br/>", "HTTPS<br/>(internal)", "#9829; love"):
            with self.subTest(text=text):
                self.assertTrue(visible(text))

    def test_raw_check_misses_what_the_render_hides(self):
        """The gap this module closes: the raw strip() check passes a '<br/>' label."""
        d = helpers.parse('C4Container\n  title T\n  Container(a, "A", "t", "d")\n  Container(b, "B", "t", "d")\n'
                          '  Rel(a, b, "<br/>", "<br/><br/>")\n')
        rel = d.rels[0]
        self.assertTrue(rel.label.strip() and rel.technology.strip(), "the raw check passes this label")
        self.assertEqual(len(g3_problems(d)), 2)

    def test_each_family(self):
        seq = helpers.parse("sequenceDiagram\n  title T\n  a->>b: <br/>\n  a->>b: ok\n")
        self.assertEqual(len(g3_problems(seq)), 1)
        flow = helpers.parse('---\ntitle: T\n---\nflowchart TB\n  a["A"] -->|"<br/>"| b["B"]\n'
                             '  subgraph z["Z"]\n    c["C"]\n  end\n  a -->|"x"| z\n')
        self.assertEqual(len(g3_problems(flow)), 1)
        context = helpers.parse('C4Context\n  title T\n  Person(a, "A", "d")\n  System(b, "B", "d")\n'
                                '  Rel(a, b, "Uses")\n')
        self.assertEqual(g3_problems(context), [], "C1 relationships need no technology (G-3: from C2 down)")


class VisibleLabelsTest(unittest.TestCase):
    """G-3 on every committed view."""

    def test_g_3_every_label_and_technology_shows_text(self):
        problems = []
        for path in helpers.view_paths():
            problems.extend(g3_problems(helpers.load_view(path.relative_to(helpers.ROOT))))
        self.assertEqual(problems, [], "G-3: labels that render as nothing:\n" + "\n".join(problems))


if __name__ == "__main__":
    unittest.main()
