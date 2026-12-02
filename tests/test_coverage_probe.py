"""Probe tests for TASK-06: the coverage contract (contracts section 7) and the core documents.

What tests/test_coverage.py does not check on its own:

* COV-a transcription: test_coverage.MATRIX is exactly the contracts section 7 table, item by
  item, not only cell by cell. An item dropped from the test, or added to the contract, fails.
* COV-a sensitivity: on the real sources, taking a matrix item out (removing the lines of a C4
  relationship, element or boundary, a sequence message or declared participant, or a
  flowchart edge; moving a deployment node out of its zone; renaming a zone) makes that cell
  fail, and the failure names the capability, the view, the missing item and the owning task
  (COV-c).
* COV-a notation: 'a->b' is the drawn direction (Rel_Back, BiRel), 'a<->b' takes either way, a
  bare sequence alias must be declared, 'x in zone' allows nesting and fails outside the zone,
  'internet' may be a node or a subgraph, and a wrong diagram type names the owning task.
* COV-b: a missing view, overview or README is skipped without VERIFY_COMPLETE=1 and fails
  with it. 'verify.py --complete' sets VERIFY_COMPLETE=1, and its completeness group requires
  the five core sources of data-model.md section 2 plus README.md and docs/architecture.md
  (quickstart.md Scenario 4) and names each missing one.
* COV-c premise: every asserted item is already required by its view's own contract
  (sections 1-5), so a coverage failure always means the owning task's view lost something.
* DEL-05: the Key decisions section cites exactly the D-nn of assignment.md section 9, and each
  core render sits in its own section of docs/architecture.md, next to narrative text.
* GEN-08: README.md links the AI & MCP notes. That link is an open item owned by TASK-09
  (T044), so this check runs only with VERIFY_BONUS=1 ('verify.py --complete --bonus').

Run: python3 -m unittest tests.test_coverage_probe
"""
import contextlib
import importlib.util
import io
import os
import re
import sys
import tempfile
import textwrap
import unittest
from collections import OrderedDict
from pathlib import Path
from unittest import mock

from tests import helpers
from tests import test_coverage as tc

ROOT = helpers.ROOT
CONTRACTS = helpers.FEATURE / "contracts" / "diagram-contracts.md"
OVERVIEW = "docs/architecture.md"
NOTES = "docs/ai-mcp-notes.md"
BONUS = os.environ.get("VERIFY_BONUS") == "1"
SPAN = re.compile(r"`([^`]+)`")
# contracts sections 1-5: the own contract of each view (COV-c)
OWN_SECTION = OrderedDict([(tc.C1, 1), (tc.C2, 2), (tc.C3, 3), (tc.SEQ, 4), (tc.DEP, 5)])


def dd(text):
    return textwrap.dedent(text).lstrip("\n")


def section_lines(path, number):
    """Lines of the '## <number>.' section of a Markdown file, up to the next '## '."""
    out, inside = [], False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = re.match(r"^## %d\.\s" % number, line) is not None
            continue
        if inside:
            out.append(line)
    if not inside and not out:
        raise ValueError("%s has no '## %d.' section" % (path, number))
    return out


def table_row(line):
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in s[1:-1].split("|")]


# --------------------------------------------------------------------------- section 7 reader
def contract_matrix():
    """(column view names, {(capability, view): cell text}) from the contracts section 7 table."""
    cols, cells = None, OrderedDict()
    for line in section_lines(CONTRACTS, 7):
        row = table_row(line)
        if row is None:
            continue
        if row[0] == "Capability":
            cols = row[1:]
        elif cols is not None and re.match(r"^FC-\d{2}\b", row[0]):
            if len(row) != 1 + len(cols):
                raise ValueError("contracts section 7 row needs %d cells: %s" % (1 + len(cols), line))
            for view, cell in zip(cols, row[1:]):
                cells[(row[0], view)] = cell
    if cols is None or not cells:
        raise ValueError("contracts section 7 has no coverage table")
    return cols, cells


def span_item(span):
    """One code span of a section 7 cell as a matrix item."""
    for arrow, make in (("→", tc.to), ("↔", tc.either)):
        if arrow in span:
            a, b = [x.strip() for x in span.split(arrow)]
            return make(a, b)
    if not helpers.ALIAS_PATTERN.fullmatch(span):
        raise ValueError("cannot read code span %r in contracts section 7" % span)
    return tc.has(span)


def cell_items(cell):
    """The items a section 7 cell asserts, or None for a '—' or '(review ...)' cell."""
    text = cell.strip()
    if text in ("", "—", "-") or text.startswith("(review"):
        return None
    items = []
    for clause in [c.strip() for c in text.split(";")]:
        if not clause or clause.startswith("(review"):
            continue
        m = re.match(r"^(.*?)\s+in\s+`(\w+)`$", clause)
        if m:  # '`a`, `b` in `zone`'
            items.extend(tc.within(a, m.group(2)) for a in SPAN.findall(m.group(1)))
            continue
        if clause.startswith("zones "):  # 'zones `a` and `b`, and an `x` node or subgraph'
            for mz in re.finditer(r"`(\w+)`(\s+node or subgraph)?", clause):
                items.append(tc.has(mz.group(1)) if mz.group(2) else tc.zone(mz.group(1)))
            continue
        for part in [p.strip() for p in clause.split(",")]:
            part = re.sub(r"^and\s+", "", part)
            spans = SPAN.findall(part)
            if not spans:
                raise ValueError("cannot read %r in contracts section 7 cell %r" % (part, cell))
            if re.search(r"`\s+or\s+`", part):
                items.append(tc.any_of(*[span_item(s) for s in spans]))
            elif "(boundary)" in part:
                items.extend(tc.boundary(s) for s in spans)
            else:
                items.extend(span_item(s) for s in spans)
    return items


def normal(items):
    """Order-free form of a list of matrix items (any_of alternatives sorted too)."""
    out = []
    for item in items or []:
        if item[0] == "any":
            item = ("any",) + tuple(sorted(item[1:], key=repr))
        out.append(item)
    return sorted(out, key=repr)


# --------------------------------------------------------------------------- COV-a transcription
class MatrixTranscriptionTests(unittest.TestCase):
    """test_coverage.MATRIX is the contracts section 7 table, item by item (COV-a)."""

    @classmethod
    def setUpClass(cls):
        cls.cols, cls.cells = contract_matrix()

    def test_columns_and_rows_match(self):
        self.assertEqual(self.cols, list(tc.VIEWS), "contracts section 7 columns vs test_coverage.VIEWS")
        caps = []
        for cap, _ in self.cells:
            if cap not in caps:
                caps.append(cap)
        self.assertEqual(caps, list(tc.MATRIX), "contracts section 7 rows vs test_coverage.MATRIX")

    def test_every_cell_asserts_the_contract_items(self):
        for (cap, view), cell in self.cells.items():
            with self.subTest(capability=cap, view=view):
                expected = cell_items(cell)
                actual = tc.MATRIX.get(cap, {}).get(view)
                if expected is None:
                    self.assertFalse(actual, "contracts section 7 has no asserted item in %s / %s, but "
                                     "test_coverage.MATRIX asserts %s" % (cap, view, actual))
                    continue
                self.assertEqual([tc.describe(x) for x in normal(actual)],
                                 [tc.describe(x) for x in normal(expected)],
                                 "test_coverage.MATRIX %s / %s must list exactly the items of contracts "
                                 "section 7 (COV-a)" % (cap, view))


# --------------------------------------------------------------------------- COV-c premise
def _word(alias):
    return re.compile(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(alias))


def own_contract_requires(view, item):
    """True when the view's own contract section (1-5) already requires the item (COV-c)."""
    lines = section_lines(CONTRACTS, OWN_SECTION[view])
    spans = SPAN.findall("\n".join(lines))
    kind = item[0]
    if kind == "any":
        return all(own_contract_requires(view, x) for x in item[1:])
    if kind == "has":
        return any(_word(item[1]).search(s) for s in spans)
    if kind == "boundary":
        return any(re.search(r"Boundary\(\s*%s\s*," % re.escape(item[1]), s) for s in spans)
    if kind == "to":
        return "%s→%s" % (item[1], item[2]) in spans
    if kind == "either":
        a, b = item[1], item[2]
        if {"%s→%s" % (a, b), "%s→%s" % (b, a), "%s↔%s" % (a, b), "%s↔%s" % (b, a)} & set(spans):
            return True
        # a rule row that names both ends and allows either direction (D-d)
        return any("either direction" in ln and "`%s`" % a in ln and "`%s`" % b in ln for ln in lines)
    if kind == "zone":
        return item[1] in spans
    if kind == "in":
        for ln in lines:
            row = table_row(ln)
            if row and len(row) >= 3 and row[0] == "`%s`" % item[2]:
                return item[1] in SPAN.findall(row[2])
        return False
    raise ValueError("unknown matrix item %r" % (item,))


class OwnContractTests(unittest.TestCase):
    """COV-c: every asserted item is already required by its view's own contract (sections 1-5)."""

    def test_every_asserted_item_is_in_the_view_contract(self):
        for cap, cells in tc.MATRIX.items():
            for view, items in cells.items():
                for item in items:
                    with self.subTest(capability=cap, view=view, item=tc.describe(item)):
                        self.assertTrue(own_contract_requires(view, item),
                                        "%s / %s asserts %s, which contracts section %d (%s's own "
                                        "contract, owner %s) does not require (COV-c)"
                                        % (cap, view, tc.describe(item), OWN_SECTION[view], view,
                                           tc.OWNER[view]))


# --------------------------------------------------------------------------- COV-a sensitivity
def witness_lines(d, item):
    """Source lines that carry the item, or None when this probe cannot remove it line by line."""
    kind, t = item[0], d.type or ""
    if kind == "any":
        out = set()
        for sub in item[1:]:
            got = witness_lines(d, sub)
            if got is None:
                return None
            out |= got
        return out
    if kind in ("to", "either"):
        pairs = {(item[1], item[2])}
        if kind == "either":
            pairs.add((item[2], item[1]))
        if t.startswith("C4"):
            return {r.line for r in d.rels if pairs & set(r.directed_pairs)}
        if t == "sequenceDiagram":
            return {m.line for m in d.messages if (m.source, m.target) in pairs}
        if t in tc.FLOWCHART:
            return {e.line for e in d.edges if (e.source, e.target) in pairs}
        return None
    if kind in ("has", "boundary") and t.startswith("C4"):
        lines = {b.line for b in d.boundaries if b.alias == item[1]}
        if kind == "has":
            lines |= {e.line for e in d.elements if e.alias == item[1]}
        return lines
    if kind == "has" and t == "sequenceDiagram":
        return {x.line for x in d.declarations() if x.alias == item[1] and x.what in ("participant", "actor")}
    return None  # flowchart items: see mutant()


def mutant(view, d, item):
    """(what was changed, parsed mutant of the view's source without the item), or None.

    Lines that carry a relationship, message, edge, C4 element or boundary, or sequence
    declaration are removed. A flowchart placement 'x in zone' moves x's labelled declaration
    to the top level, after every subgraph; a flowchart zone gets another subgraph id.
    """
    source = tc.VIEWS[view][0]
    lines = (ROOT / source).read_text(encoding="utf-8").splitlines()
    drop = witness_lines(d, item)
    if drop is not None:
        if not drop:
            return "no line carries it", None
        kept = [ln for no, ln in enumerate(lines, 1) if no not in drop]
        return "removed lines %s" % sorted(drop), helpers.parse("\n".join(kept) + "\n", source)
    if (d.type or "") not in tc.FLOWCHART:
        return None
    if item[0] == "in":
        decl = {x.line for x in d.declarations() if x.alias == item[1] and x.what == "node"}
        if not decl:
            return "no labelled declaration", None
        moved = [lines[no - 1].strip() for no in sorted(decl)]
        kept = [ln for no, ln in enumerate(lines, 1) if no not in decl]
        return ("moved lines %s to the top level" % sorted(decl),
                helpers.parse("\n".join(kept + moved) + "\n", source))
    if item[0] == "zone" and item[1] in d.subgraphs:
        no = d.subgraphs[item[1]].line
        changed = list(lines)
        changed[no - 1] = re.sub(r"^(\s*subgraph\s+)%s\b" % re.escape(item[1]), r"\1%sMoved" % item[1],
                                 changed[no - 1])
        return "renamed the subgraph on line %d" % no, helpers.parse("\n".join(changed) + "\n", source)
    return None  # 'internet' (a node or a subgraph): see NotationTests


class SensitivityTests(unittest.TestCase):
    """COV-a on the real sources: a view that loses a matrix item fails that cell, by name."""

    def test_removing_an_item_fails_its_cell(self):
        checked = 0
        for cap, cells in tc.MATRIX.items():
            for view, items in cells.items():
                d = tc.load(view)
                if d is None:
                    continue  # COV-b: the matrix tests skip or fail a missing view
                for item in items:
                    got = mutant(view, d, item)
                    if got is None:
                        continue
                    checked += 1
                    change, broken = got
                    with self.subTest(capability=cap, view=view, item=tc.describe(item)):
                        self.assertTrue(tc.holds(d, item), "precondition: the item holds on %s" % view)
                        self.assertIsNotNone(broken, "%s: %s" % (tc.describe(item), change))
                        with mock.patch.object(tc, "load", lambda _view, m=broken: m):
                            problems = tc.missing_items(cap, view)
                        hit = [p for p in problems if tc.describe(item) in p]
                        self.assertTrue(hit, "%s of %s did not fail %s / %s: %s"
                                        % (change, tc.VIEWS[view][0], cap, view, problems))
                        for name in (cap, view, tc.VIEWS[view][0], tc.OWNER[view]):
                            self.assertIn(name, hit[0], "a COV-a failure names the capability, the "
                                          "view, the missing item and the owning task (COV-c)")
        if not checked:
            self.skipTest("no core view exists yet")


# --------------------------------------------------------------------------- COV-a notation
class NotationTests(unittest.TestCase):
    """contracts section 7 notation, on small sources."""

    def test_c4_arrow_is_the_drawn_direction(self):
        d = helpers.parse(dd("""
            C4Container
            Rel(b, a, "label", "tech")
            Rel_Back(c, a, "label", "tech")
            BiRel(a, e, "label", "tech")
            """))
        self.assertFalse(tc.holds(d, tc.to("a", "b")), "Rel(b, a) draws b -> a only")
        self.assertTrue(tc.holds(d, tc.either("a", "b")))
        self.assertTrue(tc.holds(d, tc.to("a", "c")), "Rel_Back(c, a) draws a -> c")
        self.assertFalse(tc.holds(d, tc.to("c", "a")))
        self.assertTrue(tc.holds(d, tc.to("e", "a")), "BiRel draws both ways")
        self.assertFalse(tc.holds(d, tc.either("a", "x")))

    def test_c4_declared_and_boundary(self):
        d = helpers.parse(dd("""
            C4Component
            Container(apiGateway, "API Gateway", "Envoy")
            Container_Boundary(deviceControl, "Device Control Service") {
              Component(cmdApi, "Command API Controller", "REST controller")
            }
            Rel(apiGateway, cmdApi, "Forwards", "HTTPS")
            """))
        self.assertTrue(tc.holds(d, tc.boundary("deviceControl")))
        self.assertFalse(tc.holds(d, tc.boundary("cmdApi")), "a component is not a boundary")
        self.assertTrue(tc.holds(d, tc.has("deviceControl")), "a boundary counts as declared")
        self.assertTrue(tc.holds(d, tc.has("cmdApi")))
        self.assertFalse(tc.holds(d, tc.has("dispatcher")))

    def test_sequence_alias_must_be_declared(self):
        d = helpers.parse(dd("""
            sequenceDiagram
            participant mobile as Mobile App
            mobile->>realtime: subscribe
            realtime->>web: push
            """))
        self.assertTrue(tc.holds(d, tc.has("mobile")))
        self.assertFalse(tc.holds(d, tc.has("realtime")), "an implicit participant is not declared")
        self.assertTrue(tc.holds(d, tc.to("mobile", "realtime")))
        self.assertFalse(tc.holds(d, tc.to("realtime", "mobile")))
        self.assertTrue(tc.holds(d, tc.either("realtime", "mobile")))
        self.assertTrue(tc.holds(d, tc.any_of(tc.to("web", "realtime"), tc.to("realtime", "web"))))
        self.assertFalse(tc.holds(d, tc.any_of(tc.to("web", "realtime"), tc.to("web", "mobile"))))

    def test_flowchart_placement_allows_nesting_only_inside_the_zone(self):
        d = helpers.parse(dd("""
            flowchart TB
            subgraph appSubnet["Private application subnet"]
              subgraph k8sCluster["Kubernetes Cluster"]
                deviceControl["Device Control Service"]
              end
              eventBus["Event Bus"]
            end
            subgraph internet["Internet"]
              mobile["Mobile App"]
            end
            automation["Automation & Scheduling Engine"]
            automation -->|"commands"| deviceControl
            """))
        self.assertTrue(tc.holds(d, tc.within("deviceControl", "appSubnet")), "nesting is allowed")
        self.assertTrue(tc.holds(d, tc.within("eventBus", "appSubnet")))
        self.assertFalse(tc.holds(d, tc.within("automation", "appSubnet")), "outside the zone")
        self.assertFalse(tc.holds(d, tc.within("mobile", "appSubnet")), "inside another zone")
        self.assertFalse(tc.holds(d, tc.within("ghost", "appSubnet")), "never declared")
        self.assertTrue(tc.holds(d, tc.zone("appSubnet")))
        self.assertFalse(tc.holds(d, tc.zone("cloudEdge")))
        self.assertFalse(tc.holds(d, tc.zone("deviceControl")), "a node is not a zone")
        self.assertTrue(tc.holds(d, tc.has("internet")), "'internet' as a subgraph")
        self.assertTrue(tc.holds(d, tc.to("automation", "deviceControl")))
        self.assertFalse(tc.holds(d, tc.to("deviceControl", "automation")))

    def test_flowchart_internet_may_be_a_node(self):
        d = helpers.parse(dd("""
            flowchart LR
            internet(("Internet"))
            hub["Smart Home Hub"] -->|"MQTT"| internet
            """))
        self.assertTrue(tc.holds(d, tc.has("internet")))
        self.assertFalse(tc.holds(d, tc.zone("internet")), "a node is not a zone subgraph")

    def test_wrong_diagram_type_names_the_owning_task(self):
        d = helpers.parse("C4Container\nPerson(owner, \"Homeowner\")\n")
        with mock.patch.object(tc, "load", lambda _view: d):
            problems = tc.missing_items("FC-01 Control devices", tc.C1)
        self.assertEqual(len(problems), 1, problems)
        for part in ("FC-01 Control devices", tc.C1, "'C4Container'", "'C4Context'", "TASK-02"):
            self.assertIn(part, problems[0])


# --------------------------------------------------------------------------- COV-b
def run_case(case, name):
    result = unittest.TestResult()
    case(name).run(result)
    return result


class MissingDeliverableTests(unittest.TestCase):
    """COV-b: skipped without VERIFY_COMPLETE=1, failed with it, by name."""

    def test_missing_view_is_skipped_unless_complete(self):
        for cap, cells in tc.MATRIX.items():
            for view in cells:
                name = "test_%s__%s" % (tc._slug(cap.split()[0]), tc._slug(view))
                for complete in (False, True):
                    with self.subTest(test=name, complete=complete), \
                            mock.patch.object(tc, "load", lambda _view: None), \
                            mock.patch.object(tc, "COMPLETE", complete):
                        result = run_case(tc.CoverageMatrixTests, name)
                        if not complete:
                            self.assertEqual((len(result.skipped), len(result.failures)), (1, 0))
                            continue
                        self.assertEqual((len(result.skipped), len(result.failures)), (0, 1))
                        message = result.failures[0][1]
                        for part in (cap, view, tc.VIEWS[view][0], tc.OWNER[view], "COV-b"):
                            self.assertIn(part, message)

    def test_missing_overview_or_readme_is_skipped_unless_complete(self):
        names = [n for n in unittest.TestLoader().getTestCaseNames(tc.OverviewIndexTests)
                 if n.startswith(("test_overview_", "test_readme_"))]
        self.assertTrue(names)
        with tempfile.TemporaryDirectory() as tmp:
            for complete in (False, True):
                with mock.patch.object(tc, "ROOT", Path(tmp)), mock.patch.object(tc, "COMPLETE", complete):
                    for name in names:
                        with self.subTest(test=name, complete=complete):
                            result = run_case(tc.OverviewIndexTests, name)
                            if not complete:
                                self.assertEqual((len(result.skipped), len(result.failures)), (1, 0))
                                continue
                            self.assertEqual((len(result.skipped), len(result.failures)), (0, 1))
                            self.assertIn("missing deliverable", result.failures[0][1])


def load_verify():
    spec = importlib.util.spec_from_file_location("probe_scripts_verify_cov",
                                                  str(ROOT / "scripts" / "verify.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CompletenessGateTests(unittest.TestCase):
    """T032: what 'verify.py --complete' requires and how it reaches the coverage test (COV-b)."""

    @classmethod
    def setUpClass(cls):
        cls.verify = load_verify()

    def test_core_sources_are_the_core_views(self):
        self.assertEqual(list(self.verify.CORE_SOURCES), [src for src, _ in tc.VIEWS.values()],
                         "verify.py --complete must require the five core sources of data-model.md "
                         "section 2 (DEL-01)")

    def test_core_docs_are_readme_and_overview(self):
        self.assertEqual(sorted(self.verify.CORE_DOCS), ["README.md", OVERVIEW],
                         "verify.py --complete must require README.md and docs/architecture.md "
                         "(quickstart.md Scenario 4, DEL-04, DEL-05)")

    def test_check_complete_names_each_missing_deliverable(self):
        needed = list(self.verify.CORE_SOURCES) + list(self.verify.CORE_DOCS)
        for missing in [None] + needed:
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as tmp:
                for f in needed:
                    if f != missing:
                        (Path(tmp) / f).parent.mkdir(parents=True, exist_ok=True)
                        (Path(tmp) / f).write_text("x\n", encoding="utf-8")
                with mock.patch.object(self.verify, "ROOT", Path(tmp)):
                    errors = self.verify.check_complete(False).errors
                self.assertEqual(errors, [] if missing is None else ["missing deliverable: " + missing])

    def test_complete_flag_sets_verify_complete_for_the_tests(self):
        v = self.verify
        seen = {}

        def fake_tests(env):
            seen["env"] = dict(env)
            return v.Group("tests")

        def fake_complete(bonus):
            seen["complete"] = bonus
            return v.Group("complete")

        for argv, expected in ((["verify.py", "--complete", "--no-render"], "1"),
                               (["verify.py", "--no-render"], None)):
            seen.clear()
            with self.subTest(argv=argv), mock.patch.dict(os.environ), \
                    mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(v, "check_structure", lambda: v.Group("structure")), \
                    mock.patch.object(v, "check_diagrams", lambda: v.Group("diagrams")), \
                    mock.patch.object(v, "check_scope", lambda: v.Group("scope")), \
                    mock.patch.object(v, "check_tests", fake_tests), \
                    mock.patch.object(v, "check_render", lambda no_render: v.Group("render")), \
                    mock.patch.object(v, "check_complete", fake_complete), \
                    contextlib.redirect_stdout(io.StringIO()):
                os.environ.pop("VERIFY_COMPLETE", None)
                self.assertEqual(v.main(), 0)
                self.assertEqual(seen["env"].get("VERIFY_COMPLETE"), expected, "COV-b")
                self.assertEqual("complete" in seen, expected is not None,
                                 "--complete runs the completeness group")


# --------------------------------------------------------------------------- DEL-05, GEN-08
def assignment_decisions():
    ids = []
    for line in section_lines(helpers.ASSIGNMENT, 9):
        row = table_row(line)
        if row and re.fullmatch(r"D-\d{2}", row[0]):
            ids.append(row[0])
    if not ids:
        raise ValueError("assignment.md section 9 has no D-nn rows")
    return ids


_LINK = re.compile(r"(!?)\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def h2_sections(text):
    """[[heading, line, ...]] for every '## ' section."""
    out = []
    for line in text.splitlines():
        if line.startswith("## "):
            out.append([line])
        elif out:
            out[-1].append(line)
    return out


def images_in(lines, doc_rel):
    """Repository-relative targets of the image links in these lines of doc_rel."""
    base = os.path.dirname(doc_rel)
    return [os.path.normpath(os.path.join(base, m.group(2).split("#", 1)[0])).replace(os.sep, "/")
            for ln in lines for m in _LINK.finditer(ln) if m.group(1)]


class OverviewProbeTests(unittest.TestCase):
    """DEL-05 and GEN-08 rules that tests/test_coverage.py OverviewIndexTests leaves out."""

    def require(self, doc_rel):
        if not (ROOT / doc_rel).is_file():
            if tc.COMPLETE:
                self.fail("missing deliverable %s (DEL-04, DEL-05)" % doc_rel)
            self.skipTest("%s does not exist yet (VERIFY_COMPLETE=1 makes this a failure)" % doc_rel)
        return (ROOT / doc_rel).read_text(encoding="utf-8")

    def test_key_decisions_are_exactly_section_9(self):
        text = self.require(OVERVIEW)
        m = re.search(r"(?mi)^#{2,3} [^\n]*key decisions[^\n]*$(.*?)(?=^#{1,2} |\Z)", text, re.S)
        self.assertIsNotNone(m, "docs/architecture.md needs a 'Key decisions' section (DEL-05)")
        cited = sorted(set(re.findall(r"\bD-\d{2}\b", m.group(1))))
        self.assertEqual(cited, sorted(assignment_decisions()),
                         "the Key decisions section must cite exactly the decisions of assignment.md "
                         "section 9, no more and no fewer (DEL-05, Constitution II)")

    def test_each_view_has_its_own_section_with_a_narrative(self):
        text = self.require(OVERVIEW)
        owner_of = {}
        for section in h2_sections(text):
            for target in images_in(section, OVERVIEW):
                owner_of.setdefault(target, []).append(section)
        seen = []
        for view, (source, _) in tc.VIEWS.items():
            render = tc.render_of(source)
            with self.subTest(view=view):
                sections = owner_of.get(render, [])
                self.assertEqual(len(sections), 1, "docs/architecture.md must embed %s in exactly one "
                                 "section (DEL-05)" % render)
                section = sections[0]
                self.assertNotIn(section[0], seen, "each view gets its own section (DEL-05)")
                seen.append(section[0])
                # narrative: a line of ten or more words once images and links are taken out
                words = [len(re.findall(r"[A-Za-z0-9]+(?:['./-][A-Za-z0-9]+)*", _LINK.sub(" ", ln)))
                         for ln in section[1:]]
                self.assertGreaterEqual(max(words or [0]), 10, "the %s section of docs/architecture.md "
                                        "needs a narrative next to its render (DEL-05)" % view)

    @unittest.skipUnless(BONUS, "the AI & MCP notes link is an open GEN-08 item owned by TASK-09 (T044); "
                         "VERIFY_BONUS=1 ('verify.py --complete --bonus') enables this check")
    def test_readme_links_ai_mcp_notes(self):
        self.require("README.md")
        targets = {t for _, t in tc.links("README.md")}
        self.assertIn(NOTES, targets, "README.md must link the AI & MCP notes %s (GEN-08, DEL-04)" % NOTES)


if __name__ == "__main__":
    unittest.main()
