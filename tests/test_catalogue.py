"""Catalogue checks (T007): data-model.md section 1 is one usable vocabulary (Constitution IV, GEN-03).

* every alias is a valid Mermaid identifier ([A-Za-z][A-Za-z0-9]*) and unique;
* every canonical name (and key) is unique;
* every key in assignment.md section 7 appears in data-model.md section 1 with the same
  canonical name (the '*(optional)*' marker is ignored).

A failure here is a spec-gap: fix the spec in a SPEC: commit, never this test.
Run: python3 -m unittest tests.test_catalogue
"""
import unittest
from collections import Counter

from tests import helpers


def _dupes(values):
    return sorted(v for v, n in Counter(values).items() if n > 1)


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = helpers.load_catalogue()
        cls.section7 = helpers.load_assignment_catalogue()

    def test_aliases_are_valid_identifiers(self):
        bad = [e.alias for e in self.entries if not helpers.ALIAS_PATTERN.fullmatch(e.alias)]
        self.assertEqual(bad, [], "data-model section 1 aliases must match [A-Za-z][A-Za-z0-9]*")

    def test_aliases_are_unique(self):
        self.assertEqual(_dupes(e.alias for e in self.entries), [],
                         "data-model section 1 aliases must be unique across the catalogue")

    def test_names_are_unique(self):
        self.assertEqual(_dupes(e.name for e in self.entries), [],
                         "data-model section 1 canonical names must be unique")

    def test_keys_are_unique(self):
        self.assertEqual(_dupes(e.key for e in self.entries), [],
                         "data-model section 1 keys must be unique (section 7 is matched by key)")

    def test_section_7_matches_the_catalogue(self):
        by_key = {e.key: e for e in self.entries}
        for row in self.section7:
            with self.subTest(key=row.key):
                self.assertIn(row.key, by_key,
                              "assignment.md section 7 key %s is missing from data-model section 1 "
                              "(spec-gap)" % row.key)
                self.assertEqual(by_key[row.key].name, row.name,
                                 "assignment.md section 7 and data-model section 1 disagree on the "
                                 "canonical name of %s (spec-gap)" % row.key)


if __name__ == "__main__":
    unittest.main()
