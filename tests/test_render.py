"""Probe tests for scripts/render.py (T003, research.md R-03, contracts G-6 and G-8).

* The stamp line render.py writes is the one scripts/verify.py reads (G-6): same pattern, the
  repository-relative source path and the SHA-256 of the source bytes.
* rendered/<p>.svg mirrors diagrams/<p>.mmd; the stamp is line 1 and the SVG starts on line 2,
  and the stamped file is still well-formed XML.
* `mmdc -i <src> -o <out>`, plus `-p scripts/puppeteer-config.json` only when that file exists.
* A failed render raises, keeps the old SVG untouched, and makes main() exit 1; usage errors
  and a missing renderer exit 2; no sources exit 0.

Most tests replace subprocess.run with a fake renderer and work in a throwaway repository
root, so they need no Chromium. One end-to-end test runs the pinned node_modules/.bin/mmdc
when it is installed (skipped otherwise).
Run: python3 -m unittest tests.test_render
"""
import contextlib
import hashlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from tests import helpers

SCRIPTS = helpers.ROOT / "scripts"


def _load(name):
    spec = importlib.util.spec_from_file_location("probe_scripts_" + name, str(SCRIPTS / (name + ".py")))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


render = _load("render")
verify = _load("verify")

REAL_MMDC = render.MMDC
REAL_PUPPETEER_CONFIG = render.PUPPETEER_CONFIG
FAKE_SVG = '<svg xmlns="http://www.w3.org/2000/svg" id="my-svg"><text>ok</text></svg>'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fake_mmdc(calls, svg=FAKE_SVG, code=0, fail_for=()):
    """A stand-in for subprocess.run(mmdc ...): writes `svg` to the -o path unless it fails."""
    def run(cmd, **kwargs):
        calls.append((list(cmd), kwargs))
        src = cmd[cmd.index("-i") + 1]
        rc = 1 if any(src.endswith(name) for name in fail_for) else code
        if rc == 0 and svg is not None:
            Path(cmd[cmd.index("-o") + 1]).write_text(svg, encoding="utf-8")
        return subprocess.CompletedProcess(cmd, rc, stdout="fake mmdc output\n", stderr=None)
    return run


class Sandbox(unittest.TestCase):
    """Each test gets a throwaway repository root that render.py's path constants point at."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()  # resolved: macOS /var is a symlink to /private/var
        self.diagrams = self.root / "diagrams"
        self.rendered = self.root / "rendered"
        self.mmdc = self.root / "node_modules" / ".bin" / "mmdc"
        self.config = self.root / "scripts" / "puppeteer-config.json"
        self.diagrams.mkdir()
        self.mmdc.parent.mkdir(parents=True)
        self.mmdc.write_text("stub; subprocess.run is faked\n", encoding="utf-8")
        patcher = mock.patch.multiple(render, ROOT=self.root, DIAGRAMS=self.diagrams, RENDERED=self.rendered,
                                      MMDC=self.mmdc, PUPPETEER_CONFIG=self.config)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.calls = []

    def source(self, rel, text="%% Satisfies: GEN-05\nflowchart LR\n  a[A] -->|x| b[B]\n"):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def fake(self, **kwargs):
        return mock.patch.object(render.subprocess, "run", side_effect=fake_mmdc(self.calls, **kwargs))

    def main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = render.main(list(args))
        return code, out.getvalue() + err.getvalue()


# --------------------------------------------------------------------------- G-6 stamp
class StampTests(unittest.TestCase):
    def test_stamp_line_is_what_the_gate_reads(self):
        data = b"%% Satisfies: C1-01\nC4Context\n  title T\n"
        src = helpers.ROOT / "diagrams" / "c4" / "c1-context.mmd"
        m = verify.STAMP.match(render.stamp_line(src, data))
        self.assertIsNotNone(m, "render.py's stamp must match scripts/verify.py STAMP (G-6)")
        self.assertEqual(m.group(1), "diagrams/c4/c1-context.mmd")
        self.assertEqual(m.group(2), sha256(data))

    def test_stamp_changes_with_the_source(self):
        src = helpers.ROOT / "diagrams" / "c4" / "c1-context.mmd"
        self.assertNotEqual(render.stamp_line(src, b"a\n"), render.stamp_line(src, b"b\n"))


# --------------------------------------------------------------------------- render()
class RenderTests(Sandbox):
    def test_writes_the_mirrored_stamped_svg(self):
        src = self.source("diagrams/sequence/deep/s.mmd")
        with self.fake():
            out = render.render(src)
        self.assertEqual(out, "rendered/sequence/deep/s.svg", "diagrams/<p>.mmd -> rendered/<p>.svg")
        text = (self.root / out).read_text(encoding="utf-8")
        first, rest = text.split("\n", 1)
        m = verify.STAMP.match(first)
        self.assertIsNotNone(m, "line 1 is the stamp (G-6)")
        self.assertEqual(m.group(1), "diagrams/sequence/deep/s.mmd")
        self.assertEqual(m.group(2), sha256(src.read_bytes()))
        self.assertTrue(rest.startswith("<svg"), "the SVG starts on line 2")
        self.assertEqual(rest.rstrip("\n"), FAKE_SVG)
        self.assertTrue(text.endswith("\n"))
        ET.fromstring(text)  # a comment before the root element keeps the file well-formed XML

    def test_runs_mmdc_with_input_and_output(self):
        src = self.source("diagrams/c4/x.mmd")
        with self.fake():
            render.render(src)
        self.assertEqual(len(self.calls), 1)
        cmd, kwargs = self.calls[0]
        self.assertEqual(cmd[:3], [str(self.mmdc), "-i", str(src)])
        self.assertEqual(cmd[3], "-o")
        self.assertNotIn("-p", cmd, "-p only when scripts/puppeteer-config.json exists")
        self.assertEqual(kwargs.get("cwd"), str(self.root))

    def test_passes_the_puppeteer_config_when_present(self):
        self.config.parent.mkdir(parents=True)
        self.config.write_text("{}\n", encoding="utf-8")
        src = self.source("diagrams/c4/x.mmd")
        with self.fake():
            render.render(src)
        cmd = self.calls[0][0]
        self.assertIn("-p", cmd)
        self.assertEqual(cmd[cmd.index("-p") + 1], str(self.config))

    def test_failed_render_raises_and_keeps_the_old_svg(self):
        src = self.source("diagrams/c4/x.mmd")
        old = self.rendered / "c4" / "x.svg"
        old.parent.mkdir(parents=True)
        old.write_text("OLD RENDER\n", encoding="utf-8")
        with self.fake(code=1, svg=None):
            with self.assertRaises(RuntimeError):
                render.render(src)
        with self.fake(code=0, svg=None):  # exit 0 but no SVG written
            with self.assertRaises(RuntimeError):
                render.render(src)
        self.assertEqual(old.read_text(encoding="utf-8"), "OLD RENDER\n")

    def test_timeout_raises_without_writing(self):
        src = self.source("diagrams/c4/x.mmd")

        def hang(cmd, **kwargs):
            raise subprocess.TimeoutExpired(cmd, kwargs.get("timeout"))

        with mock.patch.object(render.subprocess, "run", side_effect=hang):
            with self.assertRaises(RuntimeError):
                render.render(src)
        self.assertFalse((self.rendered / "c4" / "x.svg").exists())

    def test_xml_declaration_is_refused(self):
        src = self.source("diagrams/c4/x.mmd")
        with self.fake(svg='<?xml version="1.0" encoding="UTF-8"?>\n' + FAKE_SVG):
            with self.assertRaises(RuntimeError):
                render.render(src)
        self.assertFalse((self.rendered / "c4" / "x.svg").exists(),
                         "a stamp before an XML declaration would make invalid XML, so nothing is written")


# --------------------------------------------------------------------------- main()
class MainTests(Sandbox):
    def test_all_sources_by_default(self):
        self.source("diagrams/c4/a.mmd")
        self.source("diagrams/sequence/b.mmd")
        with self.fake():
            code, out = self.main()
        self.assertEqual(code, 0, out)
        self.assertIn("2 rendered, 0 failed", out)
        self.assertTrue((self.rendered / "c4" / "a.svg").is_file())
        self.assertTrue((self.rendered / "sequence" / "b.svg").is_file())

    def test_one_failure_exits_1_and_renders_the_rest(self):
        self.source("diagrams/c4/a.mmd")
        self.source("diagrams/c4/broken.mmd")
        with self.fake(fail_for=("broken.mmd",)):
            code, out = self.main()
        self.assertEqual(code, 1, out)
        self.assertIn("1 rendered, 1 failed", out)
        self.assertTrue((self.rendered / "c4" / "a.svg").is_file())
        self.assertFalse((self.rendered / "c4" / "broken.svg").exists())

    def test_named_sources_only(self):
        a = self.source("diagrams/c4/a.mmd")
        self.source("diagrams/c4/b.mmd")
        with self.fake():
            code, out = self.main(str(a))
        self.assertEqual(code, 0, out)
        self.assertTrue((self.rendered / "c4" / "a.svg").is_file())
        self.assertFalse((self.rendered / "c4" / "b.svg").exists())

    def test_relative_path_from_the_repository_root(self):
        self.source("diagrams/probe-render-only/one.mmd")
        with self.fake():
            code, out = self.main("diagrams/probe-render-only/one.mmd")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.rendered / "probe-render-only" / "one.svg").is_file())

    def test_usage_errors_exit_2(self):
        not_mmd = self.source("diagrams/c4/notes.txt")
        outside = self.source("elsewhere/x.mmd")
        with self.fake():
            for args in ([str(self.diagrams / "c4" / "nope.mmd")], [str(not_mmd)], [str(outside)]):
                with self.subTest(args=args):
                    code, out = self.main(*args)
                    self.assertEqual(code, 2, out)
                    self.assertIn("error", out)
        self.assertEqual(self.calls, [], "nothing is rendered after a usage error")

    def test_missing_renderer_exits_2(self):
        self.source("diagrams/c4/a.mmd")
        self.mmdc.unlink()
        with self.fake():
            code, out = self.main()
        self.assertEqual(code, 2, out)
        self.assertIn("npm ci", out)

    def test_no_sources_exit_0(self):
        with self.fake():
            code, out = self.main()
        self.assertEqual(code, 0, out)
        self.assertIn("no diagram sources", out)


# --------------------------------------------------------------------------- real renderer
@unittest.skipUnless(REAL_MMDC.is_file(), "node_modules/.bin/mmdc is not installed (run 'npm ci')")
class RealRendererTests(Sandbox):
    """End to end with the pinned renderer (G-8): front matter on line 1, Satisfies after it."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch.multiple(render, MMDC=REAL_MMDC, PUPPETEER_CONFIG=REAL_PUPPETEER_CONFIG)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_real_render_is_stamped_and_well_formed(self):
        src = self.source("diagrams/deployment/probe.mmd",
                          "---\ntitle: Render probe\n---\n%% Satisfies: GEN-05\nflowchart LR\n"
                          "  a[Alpha] -->|calls| b[Beta]\n")
        code, out = self.main(str(src))
        self.assertEqual(code, 0, out)
        text = (self.rendered / "deployment" / "probe.svg").read_text(encoding="utf-8")
        first, rest = text.split("\n", 1)
        m = verify.STAMP.match(first)
        self.assertIsNotNone(m, first)
        self.assertEqual((m.group(1), m.group(2)), ("diagrams/deployment/probe.mmd", sha256(src.read_bytes())))
        self.assertTrue(rest.lstrip().startswith("<svg"), rest[:80])
        root = ET.fromstring(text)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn("Render probe", text, "the front-matter title reaches the SVG")

    def test_real_syntax_error_exits_1_and_writes_nothing(self):
        src = self.source("diagrams/c4/broken.mmd", "%% Satisfies: GEN-05\nflowchart LR\n  a[unclosed --> b\n")
        code, out = self.main(str(src))
        self.assertEqual(code, 1, out)
        self.assertFalse((self.rendered / "c4" / "broken.svg").exists())


if __name__ == "__main__":
    unittest.main()
