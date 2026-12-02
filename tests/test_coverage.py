"""Coverage contract (T029): the assignment.md section 2.1 capability matrix, checked on the views.

contracts/diagram-contracts.md section 7, cell by cell (MATRIX below):

* COV-a: for every cell that is not '-' and not '(review)', each listed alias, relationship and
  placement holds in that view's source (paths from data-model.md section 2), read with
  tests/helpers.py. A failure names the capability, the view and the missing item.
* COV-b: a view whose source does not exist is skipped, unless VERIFY_COMPLETE=1 (set by
  'verify.py --complete'); then a missing view fails.
* COV-c: every asserted cell is already required by that view's own contract (sections 1-5), so a
  failure here means a view lost something its contract requires. The coverage task never
  changes a view: it stops with a blocker that names the owning task (OWNER below).

Notation, as in section 7: a bare alias is declared in the view (C4 element or boundary,
declared sequence participant, flowchart node or subgraph); 'a->b' exists as drawn (C4
directed_pairs, a sequence message, a flowchart edge); 'a<->b' may run either way; 'x in zone'
means the zone's subgraph id is among x's ancestors (nesting allowed). The '(review)' cells
(C1 FC-02 and FC-04 label wording, the sequence FC-05 'opt' block) are left to the reviewer.

RelationshipLabelTests (T032, assignment.md section 12 Quality) re-check contracts section 0
G-2 and G-3 on the five core views: a title, a label on every relationship, and a technology
on every C2 and C3 Rel (GEN-04, C2-07). label_report() prints the counts the walk records.

OverviewIndexTests (T030, T031) check the two core documents the same way: docs/architecture.md
embeds every core render in C1 -> C2 -> C3 -> SEQ -> DEP order, links each render's full-size
SVG and every preview, carries no Mermaid copies and has a "Key decisions" section citing
D-01..D-09 (DEL-05, assignment.md section 9 D-04); README.md links every core source, render and
preview, the overview, assignment.md and the spec artifacts (GEN-08, DEL-04). A missing
document is skipped unless VERIFY_COMPLETE=1, as in COV-b. The AI & MCP notes link waits for
TASK-09 (T044).

Run: python3 -m unittest tests.test_coverage
     VERIFY_COMPLETE=1 python3 -m unittest tests.test_coverage
"""
import os
import re
import unittest
from collections import OrderedDict

from tests import helpers

ROOT = helpers.ROOT
COMPLETE = os.environ.get("VERIFY_COMPLETE") == "1"

# data-model.md section 2: view name -> (source, diagram type); render and preview follow the
# path rule diagrams/<p>.mmd -> rendered/<p>.svg -> docs/views/<p>.md.
C1, C2, C3, SEQ, DEP = "C1 Context", "C2 Container", "C3 Component", "Sequence", "Deployment"
VIEWS = OrderedDict([
    (C1, ("diagrams/c4/c1-context.mmd", "C4Context")),
    (C2, ("diagrams/c4/c2-container.mmd", "C4Container")),
    (C3, ("diagrams/c4/c3-component-device-control.mmd", "C4Component")),
    (SEQ, ("diagrams/sequence/seq-switch-on-light.mmd", "sequenceDiagram")),
    (DEP, ("diagrams/deployment/deployment.mmd", "flowchart")),
])
# data-model.md section 2, Task column: who fixes a view that lost a contracted item (COV-c)
OWNER = {C1: "TASK-02", C2: "TASK-02", C3: "TASK-04", SEQ: "TASK-03", DEP: "TASK-05"}
# contracts section 5: the fixed deployment zone ids, plus the 'internet' node or subgraph
ZONE_IDS = {"clientDevices", "homeLan", "cloudEdge", "appSubnet", "dataSubnet", "externalServices",
            "internet"}
FLOWCHART = ("flowchart", "graph", "flowchart-elk")


def render_of(source):
    return "rendered/" + source[len("diagrams/"):-len(".mmd")] + ".svg"


def preview_of(source):
    return "docs/views/" + source[len("diagrams/"):-len(".mmd")] + ".md"


# --------------------------------------------------------------------------- matrix items
def has(alias):
    """The alias is declared in the view."""
    return ("has", alias)


def boundary(alias):
    """The alias is a C4 boundary."""
    return ("boundary", alias)


def to(a, b):
    """a -> b exists as drawn."""
    return ("to", a, b)


def either(a, b):
    """a -> b or b -> a exists."""
    return ("either", a, b)


def any_of(*items):
    """At least one of the items holds."""
    return ("any",) + tuple(items)


def within(alias, zone_id):
    """The zone's subgraph id is among the alias's ancestors."""
    return ("in", alias, zone_id)


def zone(zone_id):
    """The zone subgraph exists."""
    return ("zone", zone_id)


def describe(item):
    kind = item[0]
    if kind == "has":
        return "`%s` (declared)" % item[1]
    if kind == "boundary":
        return "`%s` (boundary)" % item[1]
    if kind == "to":
        return "`%s->%s`" % (item[1], item[2])
    if kind == "either":
        return "`%s<->%s`" % (item[1], item[2])
    if kind == "any":
        return "one of " + " / ".join(describe(x) for x in item[1:])
    if kind == "in":
        return "`%s` in `%s`" % (item[1], item[2])
    if kind == "zone":
        return "zone `%s`" % item[1]
    raise ValueError("unknown matrix item %r" % (item,))


def aliases_of(item):
    kind = item[0]
    if kind == "any":
        out = []
        for x in item[1:]:
            out.extend(aliases_of(x))
        return out
    return list(item[1:])


# contracts/diagram-contracts.md section 7, one entry per cell that is not '-' and not only
# '(review)'. FC-05 x Sequence is '(review, COULD)' there, so it has no entry.
MATRIX = OrderedDict([
    ("FC-01 Control devices", OrderedDict([
        (C1, [has("owner"), has("member"), has("smartHome"), has("hub"), has("devices"),
              either("owner", "smartHome"), either("smartHome", "hub"), either("hub", "devices")]),
        (C2, [has("mobile"), has("web"), has("deviceControl"),
              to("mobile", "apiGateway"), to("web", "apiGateway"), to("apiGateway", "deviceControl"),
              to("deviceControl", "mqttBroker"), either("mqttBroker", "hub")]),
        (C3, [boundary("deviceControl"), has("cmdApi"), has("dispatcher"),
              to("apiGateway", "cmdApi"), to("dispatcher", "mqttBroker")]),
        (SEQ, [has("owner"), has("mobile"), has("deviceControl"), has("hub"), has("light"),
               to("owner", "mobile"), to("deviceControl", "mqttBroker"), to("hub", "light")]),
        (DEP, [within("mobile", "clientDevices"), within("web", "clientDevices"),
               within("deviceControl", "appSubnet"), within("hub", "homeLan"),
               within("devices", "homeLan")]),
    ])),
    ("FC-02 Real-time status", OrderedDict([
        (C1, [either("smartHome", "hub")]),
        (C2, [has("realtime"), has("deviceState"), has("eventBus"),
              to("eventBus", "realtime"), either("realtime", "mobile"), either("realtime", "web"),
              any_of(to("deviceControl", "eventBus"), to("deviceState", "eventBus"))]),
        (C3, [has("eventPublisher"), to("eventPublisher", "eventBus")]),
        (SEQ, [has("realtime"), has("deviceState"), has("eventBus"),
               to("realtime", "mobile"), to("realtime", "web")]),
        (DEP, [within("realtime", "appSubnet"), within("deviceState", "appSubnet"),
               within("eventBus", "appSubnet")]),
    ])),
    ("FC-03 Schedules & rules", OrderedDict([
        (C2, [has("automation"), to("automation", "deviceControl")]),
        (DEP, [within("automation", "appSubnet")]),
    ])),
    ("FC-04 Remote control", OrderedDict([
        (C1, [either("owner", "smartHome")]),
        (C2, [has("apiGateway"), to("mobile", "apiGateway"), to("web", "apiGateway")]),
        (SEQ, [has("apiGateway"), has("mqttBroker"), to("mobile", "apiGateway"),
               to("mqttBroker", "hub")]),
        (DEP, [zone("homeLan"), zone("cloudEdge"), has("internet"),
               within("apiGateway", "cloudEdge"), within("mqttBroker", "cloudEdge"),
               either("hub", "mqttBroker")]),
    ])),
    ("FC-05 Notifications", OrderedDict([
        (C1, [has("push"), either("smartHome", "push")]),
        (C2, [has("notification"), has("push"), to("eventBus", "notification"),
              to("notification", "push")]),
        (DEP, [within("notification", "appSubnet"), within("push", "externalServices")]),
    ])),
])


# --------------------------------------------------------------------------- evaluation
_CACHE = {}


def load(view):
    """The parsed source of a view, or None when the file does not exist."""
    source = VIEWS[view][0]
    if source not in _CACHE:
        path = ROOT / source
        _CACHE[source] = helpers.load_view(source) if path.is_file() else None
    return _CACHE[source]


def _declared(d, alias):
    t = d.type or ""
    if t.startswith("C4"):
        return d.element(alias) is not None or d.boundary(alias) is not None
    if t == "sequenceDiagram":
        p = d.participant(alias)
        return p is not None and p.declared
    if t in FLOWCHART:
        return alias in d.nodes or alias in d.subgraphs
    return False


def _pairs(d):
    t = d.type or ""
    if t.startswith("C4"):
        return {pair for r in d.rels for pair in r.directed_pairs}
    if t == "sequenceDiagram":
        return {(m.source, m.target) for m in d.messages}
    if t in FLOWCHART:
        return {(e.source, e.target) for e in d.edges}
    return set()


def holds(d, item):
    kind = item[0]
    if kind == "has":
        return _declared(d, item[1])
    if kind == "boundary":
        return d.boundary(item[1]) is not None
    if kind == "to":
        return (item[1], item[2]) in _pairs(d)
    if kind == "either":
        pairs = _pairs(d)
        return (item[1], item[2]) in pairs or (item[2], item[1]) in pairs
    if kind == "any":
        return any(holds(d, x) for x in item[1:])
    if kind == "in":
        return _declared(d, item[1]) and item[2] in d.ancestors(item[1])
    if kind == "zone":
        return item[1] in d.subgraphs
    raise ValueError("unknown matrix item %r" % (item,))


def missing_items(capability, view):
    """COV-a failure lines for one cell: capability, view, missing item and owning task."""
    d = load(view)
    source, dtype = VIEWS[view]
    where = "%s / %s (%s)" % (capability, view, source)
    if d.type != dtype:
        return ["%s: the diagram type is %r, not %r; owning task %s (COV-c)"
                % (where, d.type, dtype, OWNER[view])]
    return ["%s: missing %s; owning task %s (COV-a, COV-c)" % (where, describe(item), OWNER[view])
            for item in MATRIX[capability][view] if not holds(d, item)]


class CoverageMatrixTests(unittest.TestCase):
    """COV-a and COV-b: one test per asserted cell (methods added below)."""

    def check_cell(self, capability, view):
        if load(view) is None:
            source = VIEWS[view][0]
            if COMPLETE:
                self.fail("%s / %s: the view source %s does not exist; owning task %s (COV-b, DEL-01)"
                          % (capability, view, source, OWNER[view]))
            self.skipTest("%s does not exist yet (COV-b; VERIFY_COMPLETE=1 makes this a failure)"
                          % source)
        problems = missing_items(capability, view)
        self.assertFalse(problems, "\n".join(problems))


def _cell_test(capability, view):
    def test(self):
        self.check_cell(capability, view)
    test.__doc__ = "%s x %s (contracts section 7)" % (capability, view)
    return test


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


for _cap, _cells in MATRIX.items():
    for _view in _cells:
        setattr(CoverageMatrixTests, "test_%s__%s" % (_slug(_cap.split()[0]), _slug(_view)),
                _cell_test(_cap, _view))


# --------------------------------------------------------------------------- labels (G-2, G-3)
# assignment.md section 12 Quality, "Relationships are labelled, with protocols from C2 down"
# (GEN-04, C2-07), re-checked across the five core views with contracts section 0 G-2 and G-3
# (FND-06-03: the section 12 walk cites this class and label_report() as its command).
TECHNOLOGY_VIEWS = (C2, C3)  # G-3: from C2 down, every C4 Rel has a technology argument


def relationships(d, g3_only=True):
    """[(line, what, label, technology)] for the relationships of a parsed view: C4 Rel macros,
    sequence messages and flowchart edges. technology is None outside C4. With g3_only, a
    flowchart keeps only the edges G-3 covers, those between two nodes (an edge that ends on a
    subgraph is not between two nodes)."""
    t = d.type or ""
    if t.startswith("C4"):
        return [(r.line, "%s(%s, %s)" % (r.macro, r.source, r.target), r.label, r.technology)
                for r in d.rels]
    if t == "sequenceDiagram":
        return [(m.line, "%s%s%s" % (m.source, m.arrow, m.target), m.text, None) for m in d.messages]
    if t in FLOWCHART:
        return [(e.line, "%s %s %s" % (e.source, e.arrow, e.target), e.label, None) for e in d.edges
                if not g3_only or (e.source not in d.subgraphs and e.target not in d.subgraphs)]
    return []


def label_problems(view):
    """G-2 and G-3 failure lines for one view: a missing title, an unlabelled relationship, or
    (C2, C3) a C4 Rel without technology. A view with no relationship at all also fails, so a
    source the parser cannot read never passes by having nothing to check."""
    d = load(view)
    source, dtype = VIEWS[view]
    if d.type != dtype:
        return ["%s (%s): the diagram type is %r, not %r; owning task %s"
                % (view, source, d.type, dtype, OWNER[view])]
    out = []
    if not (d.title or "").strip():
        out.append("%s (%s): the view has no title (G-2, GEN-04); owning task %s"
                   % (view, source, OWNER[view]))
    rels = relationships(d)
    if not rels:
        out.append("%s (%s): no relationship was parsed (G-3); owning task %s" % (view, source, OWNER[view]))
    for line, what, label, technology in rels:
        if not (label or "").strip():
            out.append("%s line %d: %s has no label (G-3, GEN-04); owning task %s"
                       % (source, line, what, OWNER[view]))
        if view in TECHNOLOGY_VIEWS and not (technology or "").strip():
            out.append("%s line %d: %s has no technology (G-3, C2-07); owning task %s"
                       % (source, line, what, OWNER[view]))
    return out


def label_report():
    """One line per core view: title, every relationship and the unlabelled ones, the G-3 scope
    when it is narrower (flowchart edges between two nodes), and (C2, C3) the Rels without
    technology. The section 12 Quality record runs it as
    python3 -c "from tests import test_coverage as t; print('\\n'.join(t.label_report()))"
    """
    def unlabelled(rels):
        return sum(1 for r in rels if not (r[2] or "").strip())

    out = []
    for view, (source, _) in VIEWS.items():
        d = load(view)
        if d is None:
            out.append("%s: %s does not exist" % (view, source))
            continue
        every, g3 = relationships(d, g3_only=False), relationships(d)
        line = "%s: title %s; %d relationships, %d unlabelled" % (
            view, "yes" if (d.title or "").strip() else "no", len(every), unlabelled(every))
        if len(g3) != len(every):
            line += " (G-3 scope, edges between two nodes: %d, %d unlabelled)" % (len(g3), unlabelled(g3))
        if view in TECHNOLOGY_VIEWS:
            line += ", %d without technology" % sum(1 for r in every if not (r[3] or "").strip())
        out.append(line)
    return out


class RelationshipLabelTests(unittest.TestCase):
    """G-2 and G-3 on every core view (assignment.md section 12 Quality; methods added below)."""

    def check_view(self, view):
        if load(view) is None:
            source = VIEWS[view][0]
            if COMPLETE:
                self.fail("%s: the view source %s does not exist; owning task %s (DEL-01)"
                          % (view, source, OWNER[view]))
            self.skipTest("%s does not exist yet (VERIFY_COMPLETE=1 makes this a failure)" % source)
        problems = label_problems(view)
        self.assertFalse(problems, "\n".join(problems))


def _label_test(view):
    def test(self):
        self.check_view(view)
    test.__doc__ = "%s: a title and labelled relationships (contracts G-2, G-3)" % view
    return test


for _view in VIEWS:
    setattr(RelationshipLabelTests, "test_%s" % _slug(_view), _label_test(_view))


# --------------------------------------------------------------------------- matrix sanity
def _assignment_matrix():
    """{(FC-nn, view): has a tick} from the assignment.md section 2.1 table."""
    text = helpers.ASSIGNMENT.read_text(encoding="utf-8")
    m = re.search(r"^### 2\.1 .*?$(.*?)^(?:## |### |---)", text, re.M | re.S)
    if not m:
        raise ValueError("assignment.md section 2.1 not found")
    cells = {}
    for line in m.group(1).splitlines():
        row = [c.strip() for c in line.strip().strip("|").split("|")]
        if not re.match(r"^FC-\d{2}\b", row[0]):
            continue
        if len(row) != 1 + len(VIEWS):
            raise ValueError("assignment.md section 2.1 row needs %d cells: %s" % (1 + len(VIEWS), line))
        fc = row[0].split()[0]
        for view, cell in zip(VIEWS, row[1:]):
            cells[(fc, view)] = "✔" in cell
    return cells


def _data_model_views():
    """{view name: row cells} from the data-model.md section 2 table."""
    text = helpers.DATA_MODEL.read_text(encoding="utf-8")
    m = re.search(r"^## 2\. Views\s*$(.*?)^## ", text, re.M | re.S)
    if not m:
        raise ValueError("data-model.md section 2 not found")
    rows = {}
    for line in m.group(1).splitlines():
        if line.startswith("|"):
            row = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            rows[row[0]] = row
    return rows


class MatrixSanityTests(unittest.TestCase):
    """The asserted matrix is the assignment's matrix, in the shared vocabulary."""

    def test_asserted_cells_are_the_ticked_cells(self):
        ticked = {k for k, v in _assignment_matrix().items() if v}
        asserted = {(cap.split()[0], view) for cap, cells in MATRIX.items() for view, items in cells.items()
                    if items}
        self.assertEqual(sorted(asserted), sorted(ticked),
                         "the asserted cells must be exactly the ticked cells of assignment.md "
                         "section 2.1 (contracts section 7)")

    def test_every_capability_is_covered(self):
        self.assertEqual([cap.split()[0] for cap in MATRIX], ["FC-%02d" % n for n in range(1, 6)])

    def test_aliases_are_catalogue_aliases_or_zone_ids(self):
        known = {e.alias for e in helpers.load_catalogue()} | ZONE_IDS
        for cap, cells in MATRIX.items():
            for view, items in cells.items():
                for item in items:
                    for alias in aliases_of(item):
                        with self.subTest(capability=cap, view=view, alias=alias):
                            self.assertIn(alias, known, "data-model.md section 1 has no alias %r "
                                          "(Constitution IV)" % alias)

    def test_view_paths_follow_data_model_section_2(self):
        rows = _data_model_views()
        for view, (source, dtype) in VIEWS.items():
            with self.subTest(view=view):
                self.assertIn(view, rows, "data-model.md section 2 has no %r row" % view)
                row = rows[view]
                self.assertEqual(row[1:5], [source, render_of(source), preview_of(source), dtype])
                self.assertEqual(row[-1], OWNER[view])


# --------------------------------------------------------------------------- overview and index
_LINK = re.compile(r"(!?)\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SPEC_ARTIFACTS = ["spec.md", "plan.md", "research.md", "data-model.md", "contracts/diagram-contracts.md",
                  "quickstart.md", "tasks.md"]


def links(doc_rel):
    """[(is_image, repository-relative target)] for every local Markdown link in the document."""
    doc = ROOT / doc_rel
    out = []
    for m in _LINK.finditer(doc.read_text(encoding="utf-8")):
        target = m.group(2).split("#", 1)[0]
        if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        resolved = os.path.normpath(os.path.join(str(doc.parent), target))
        try:
            rel = os.path.relpath(resolved, str(ROOT)).replace(os.sep, "/")
        except ValueError:
            continue
        out.append((m.group(1) == "!", rel))
    return out


class OverviewIndexTests(unittest.TestCase):
    """DEL-05 and GEN-08 / DEL-04 on docs/architecture.md and README.md (T030, T031)."""

    def require(self, doc_rel):
        if not (ROOT / doc_rel).is_file():
            if COMPLETE:
                self.fail("missing deliverable %s (DEL-04, DEL-05)" % doc_rel)
            self.skipTest("%s does not exist yet (VERIFY_COMPLETE=1 makes this a failure)" % doc_rel)
        return (ROOT / doc_rel).read_text(encoding="utf-8")

    def test_overview_embeds_every_render_in_view_order(self):
        self.require("docs/architecture.md")
        images = [t for is_image, t in links("docs/architecture.md") if is_image]
        positions = []
        for view, (source, _) in VIEWS.items():
            with self.subTest(view=view):
                self.assertIn(render_of(source), images,
                              "docs/architecture.md must embed %s (DEL-05, D-04)" % render_of(source))
                positions.append(images.index(render_of(source)))
        self.assertEqual(positions, sorted(positions),
                         "docs/architecture.md must walk the views in C1 -> C2 -> C3 -> SEQ -> DEP order (DEL-05)")

    def test_overview_links_every_preview(self):
        self.require("docs/architecture.md")
        targets = [t for is_image, t in links("docs/architecture.md") if not is_image]
        for view, (source, _) in VIEWS.items():
            with self.subTest(view=view):
                self.assertIn(preview_of(source), targets,
                              "docs/architecture.md must link the preview page %s (D-04)" % preview_of(source))

    def test_overview_links_every_full_size_render(self):
        # FND-06-01: the page column scales a large render down until its labels are
        # unreadable, so every embedded render also gets a plain link to the full-size SVG.
        self.require("docs/architecture.md")
        targets = [t for is_image, t in links("docs/architecture.md") if not is_image]
        for view, (source, _) in VIEWS.items():
            with self.subTest(view=view):
                self.assertTrue(render_of(source) in targets,
                                "docs/architecture.md must link the full-size render %s next to its "
                                "embedded copy, so its labels can be read (DEL-05, FND-06-01)"
                                % render_of(source))

    def test_overview_has_no_mermaid_copies(self):
        text = self.require("docs/architecture.md")
        self.assertNotRegex(text, r"(?m)^\s*```+\s*mermaid",
                            "Mermaid copies live only in the preview pages, where G-7 checks them (D-04)")

    def test_overview_cites_every_key_decision(self):
        text = self.require("docs/architecture.md")
        m = re.search(r"(?mi)^#{2,3} [^\n]*key decisions[^\n]*$(.*?)(?=^#{1,2} |\Z)", text, re.S)
        self.assertIsNotNone(m, "docs/architecture.md needs a 'Key decisions' section (DEL-05)")
        for n in range(1, 10):
            with self.subTest(decision="D-%02d" % n):
                self.assertRegex(m.group(1), r"\bD-%02d\b" % n,
                                 "the Key decisions section must cite assignment.md section 9 D-%02d" % n)

    def test_readme_links_every_core_view(self):
        self.require("README.md")
        targets = {t for _, t in links("README.md")}
        for view, (source, _) in VIEWS.items():
            for target in (source, render_of(source), preview_of(source)):
                with self.subTest(view=view, target=target):
                    self.assertIn(target, targets, "README.md must link %s (GEN-08, DEL-04)" % target)

    def test_readme_links_overview_assignment_and_spec(self):
        self.require("README.md")
        targets = {t for _, t in links("README.md")}
        needed = ["docs/architecture.md", "assignment.md"] + [
            "specs/001-smart-home-architecture/" + a for a in SPEC_ARTIFACTS]
        for target in needed:
            with self.subTest(target=target):
                self.assertIn(target, targets, "README.md must link %s (GEN-08, DEL-04)" % target)

    def test_index_links_resolve(self):
        for doc_rel in ("README.md", "docs/architecture.md"):
            if not (ROOT / doc_rel).is_file():
                continue
            for _, target in links(doc_rel):
                with self.subTest(document=doc_rel, target=target):
                    self.assertTrue((ROOT / target).exists(),
                                    "%s links %s, which does not exist" % (doc_rel, target))


if __name__ == "__main__":
    unittest.main()
