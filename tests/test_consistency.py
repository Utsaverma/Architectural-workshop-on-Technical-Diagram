"""Cross-view consistency (T008): every diagrams/**/*.mmd against the shared catalogue.

* G-4: a catalogue alias carries its canonical name (C4 label, sequence 'as' text, first line
  of a flowchart label); non-catalogue aliases do not collide with catalogue aliases or with
  themselves. See tests/helpers.py check_aliases.
* G-5: size limits (C1 <= 15 elements; C2, C3 <= 25; sequence <= 15 participants;
  deployment <= 40 nodes). See tests/helpers.py check_size.

Passes vacuously while no diagrams exist.
Run: python3 -m unittest tests.test_consistency
"""
import unittest

from tests import helpers


def _display(path):
    try:
        return path.relative_to(helpers.ROOT).as_posix()
    except ValueError:
        return str(path)


class ConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = helpers.load_catalogue()
        cls.views = [helpers.parse(p.read_text(encoding="utf-8"), _display(p)) for p in helpers.view_paths()]

    def test_aliases_follow_the_catalogue(self):
        for d in self.views:
            with self.subTest(view=d.path):
                self.assertEqual(helpers.check_aliases(d, self.catalogue), [])

    def test_size_limits(self):
        for d in self.views:
            with self.subTest(view=d.path):
                self.assertEqual(helpers.check_size(d), [])


if __name__ == "__main__":
    unittest.main()
