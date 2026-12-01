"""Probe tests for contract G-1, the '%% Satisfies:' line (Constitution II 1.0.2, GEN-09).

G-1: within the first 10 lines, one comment line '%% Satisfies: <IDs>' appears, on line 1, or
straight after YAML front matter, which must stay on line 1 to render. scripts/verify.py checks
the 10-line window and the IDs; it does not check the placement, so this module does, for every
diagrams/**/*.mmd (vacuous while no diagrams exist). It also checks that tests/helpers.py reads
the IDs with the same range rule as scripts/verify.py.

Run: python3 -m unittest tests.test_satisfies
"""
import importlib.util
import re
import unittest

from tests import helpers

_SATISFIES = re.compile(r"^\s*%%\s*Satisfies:\s*\S")


def _load_verify():
    spec = importlib.util.spec_from_file_location("probe_scripts_verify_g1",
                                                  str(helpers.ROOT / "scripts" / "verify.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def placement_problem(text):
    """None when the Satisfies line sits where G-1 puts it, else the reason."""
    lines = text.splitlines()
    i = 0
    if lines and lines[0].rstrip() == "---":
        close = next((k for k in range(1, len(lines)) if lines[k].rstrip() == "---"), None)
        if close is None:
            return "the front matter on line 1 is never closed with '---'"
        i = close + 1
    else:
        for line in lines:
            s = line.strip()
            if s and not s.startswith("%%"):
                if s == "---":
                    return "YAML front matter must stay on line 1 (it does not render elsewhere)"
                break
    if i >= len(lines) or not _SATISFIES.match(lines[i]):
        where = "line 1" if i == 0 else "line %d, straight after the front matter" % (i + 1)
        return "the '%%%% Satisfies:' line must be on %s (G-1)" % where
    if i >= 10:
        return "the '%%%% Satisfies:' line must be within the first 10 lines (G-1)"
    return None


class PlacementRuleTests(unittest.TestCase):
    """The placement check itself, proven on fixtures (passing and failing)."""

    GOOD = {
        "line 1": "%% Satisfies: C1-01..C1-06, GEN-03\nC4Context\n  title T\n",
        "after front matter": "---\ntitle: Deployment\n---\n%% Satisfies: DEP-01\nflowchart LR\n  a --> b\n",
    }
    BAD = {
        "after the type line": "C4Context\n%% Satisfies: C1-01\n  title T\n",
        "after another comment": "%% a comment\n%% Satisfies: C1-01\nC4Context\n",
        "blank line after front matter": "---\ntitle: T\n---\n\n%% Satisfies: DEP-01\nflowchart LR\n",
        "before front matter": "%% Satisfies: DEP-01\n---\ntitle: T\n---\nflowchart LR\n",
        "missing": "sequenceDiagram\n  a->>b: hi\n",
        "unclosed front matter": "---\ntitle: T\n%% Satisfies: DEP-01\nflowchart LR\n",
        "empty ID list": "%% Satisfies:\nC4Context\n",
    }

    def test_good_placements_pass(self):
        for name, text in self.GOOD.items():
            with self.subTest(case=name):
                self.assertIsNone(placement_problem(text))
                self.assertTrue(helpers.satisfies_ids(text), "helpers must read the same line")

    def test_bad_placements_fail(self):
        for name, text in self.BAD.items():
            with self.subTest(case=name):
                self.assertIsNotNone(placement_problem(text))


class ViewsTests(unittest.TestCase):
    def test_every_view_places_its_satisfies_line(self):
        for path in helpers.view_paths():
            rel = path.relative_to(helpers.ROOT).as_posix()
            with self.subTest(view=rel):
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(placement_problem(text), rel)
                self.assertTrue(helpers.satisfies_ids(text), "%s: no Satisfies IDs (G-1)" % rel)


class SameRuleAsTheGateTests(unittest.TestCase):
    """tests/helpers.py says it expands ranges 'as in scripts/verify.py'; prove it."""

    CASES = ["C2-01..C2-09, GEN-01", "C2-08..09", "SEQ-01 .. SEQ-03", "C2-01..C3-02", "GEN-04",
             "AI-03, DEL-03", " , ", "C1-01..C1-06,GEN-01..GEN-09"]

    @classmethod
    def setUpClass(cls):
        cls.verify = _load_verify()

    def test_expand_ids_agrees_with_the_gate(self):
        for text in self.CASES:
            with self.subTest(ids=text):
                self.assertEqual(helpers.expand_ids(text), self.verify.expand_ids(text))

    def test_bad_cross_prefix_range_is_not_expanded(self):
        self.assertEqual(helpers.expand_ids("C2-01..C3-02"), ["<bad range C2-01..C3-02>"])


if __name__ == "__main__":
    unittest.main()
