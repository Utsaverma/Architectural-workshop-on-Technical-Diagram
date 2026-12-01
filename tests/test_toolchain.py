"""Probe tests for the TASK-01 toolchain and skeleton (T001, T002, T004; research.md R-02; GEN-05).

* T001: the folder skeleton exists (diagrams/c4, sequence, deployment, v2, rendered/, docs/views,
  docs/evidence) and tests/ is a package.
* T002 / R-02: @mermaid-js/mermaid-cli is a devDependency pinned to an exact version; the
  committed package-lock.json locks that same version; when installed, node_modules holds it
  and `node_modules/.bin/mmdc --version` prints it (TASK-01 "Done when").
* T004 / R-02: the README records the pinned version in its Tooling section and documents the
  render and verify commands.

Run: python3 -m unittest tests.test_toolchain
"""
import json
import re
import subprocess
import unittest

from tests import helpers

ROOT = helpers.ROOT
CLI = "@mermaid-js/mermaid-cli"
MMDC = ROOT / "node_modules" / ".bin" / "mmdc"
INSTALLED = ROOT / "node_modules" / "@mermaid-js" / "mermaid-cli" / "package.json"
SKELETON = ["diagrams/c4", "diagrams/sequence", "diagrams/deployment", "diagrams/v2", "rendered",
            "docs/views", "docs/evidence"]


def _json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def _sections(markdown):
    """{'## heading text': body} for every level-2 heading."""
    out, current = {}, None
    for line in markdown.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


class SkeletonTests(unittest.TestCase):
    def test_folders_exist(self):
        for rel in SKELETON:
            with self.subTest(folder=rel):
                self.assertTrue((ROOT / rel).is_dir(), "T001 skeleton folder %s is missing" % rel)

    def test_tests_is_a_package(self):
        self.assertTrue((ROOT / "tests" / "__init__.py").is_file(),
                        "python3 -m unittest tests.<module> needs tests/__init__.py")


class PinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pkg = _json("package.json")
        cls.lock = _json("package-lock.json")
        cls.version = cls.pkg.get("devDependencies", {}).get(CLI)

    def test_renderer_is_an_exact_dev_dependency(self):
        self.assertIsNotNone(self.version, "package.json devDependencies must list %s (R-02)" % CLI)
        self.assertRegex(self.version, r"^\d+\.\d+\.\d+$",
                         "the renderer must be pinned to an exact version, not a range or tag (R-02)")
        self.assertNotIn(CLI, self.pkg.get("dependencies", {}), "the renderer is a devDependency only")

    def test_lockfile_locks_the_pinned_version(self):
        packages = self.lock.get("packages", {})
        self.assertEqual(packages.get("", {}).get("devDependencies", {}).get(CLI), self.version,
                         "package-lock.json is stale: its root devDependencies differ from package.json")
        self.assertEqual(packages.get("node_modules/" + CLI, {}).get("version"), self.version,
                         "package-lock.json must lock %s at the pinned version" % CLI)

    @unittest.skipUnless(INSTALLED.is_file(), "node_modules is not installed (run 'npm ci')")
    def test_installed_renderer_is_the_pinned_one(self):
        self.assertEqual(json.loads(INSTALLED.read_text(encoding="utf-8")).get("version"), self.version)

    @unittest.skipUnless(MMDC.is_file(), "node_modules/.bin/mmdc is not installed (run 'npm ci')")
    def test_mmdc_version_prints_the_pin(self):
        proc = subprocess.run([str(MMDC), "--version"], cwd=str(ROOT), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(proc.stdout.strip(), self.version)


class ReadmeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = _sections((ROOT / "README.md").read_text(encoding="utf-8"))
        cls.version = _json("package.json").get("devDependencies", {}).get(CLI)

    def section(self, word):
        found = [body for head, body in self.sections.items() if word.lower() in head.lower()]
        self.assertTrue(found, "README.md has no '## ...%s...' section (T004)" % word)
        return "\n".join(found)

    def test_tooling_records_the_pinned_renderer(self):
        tooling = self.section("Tooling")
        self.assertIn(CLI, tooling)
        self.assertRegex(tooling, r"`%s`" % re.escape(self.version or "<no pin>"),
                         "README Tooling must record the pinned mmdc version (R-02, T004)")
        self.assertRegex(tooling, r"`v\d+\.\d+\.\d+`", "README Tooling must record the Node.js version")

    def test_render_and_verify_commands(self):
        body = self.section("Render")
        for cmd in ("npm ci", "python3 scripts/render.py", "python3 scripts/verify.py"):
            with self.subTest(command=cmd):
                self.assertIn(cmd, body)


if __name__ == "__main__":
    unittest.main()
