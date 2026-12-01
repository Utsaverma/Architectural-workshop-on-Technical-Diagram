#!/usr/bin/env python3
"""Quality gate for the Smart Home architecture package.

Usage:
    python3 scripts/verify.py                    # the gate (every task, before sign-off)
    python3 scripts/verify.py --complete         # + all core views, README, overview
    python3 scripts/verify.py --complete --bonus # + v2 views and AI & MCP notes
    python3 scripts/verify.py --no-render        # skip the renderer (quick local loop only)

Check groups (see specs/001-smart-home-architecture/contracts/diagram-contracts.md):
    structure  process files, task plans, status rows, tasks.md coverage
    diagrams   per source: Satisfies header (G-1), render stamp (G-6), preview page (G-7)
    scope      no classDiagram, no application/infrastructure code (G-9)
    tests      python3 -m unittest discover -s tests -t .
    render     every source renders with node_modules/.bin/mmdc (G-8)
    complete   (--complete / --bonus only) required deliverables exist

Standard library only; runs on Python 3.8+. Exit code 0 = all groups pass.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEATURE = ROOT / "specs" / "001-smart-home-architecture"
ASSIGNMENT = ROOT / "assignment.md"
DIAGRAMS = ROOT / "diagrams"
RENDERED = ROOT / "rendered"
VIEWS = ROOT / "docs" / "views"
PLANS = ROOT / "plans"
STATUS = PLANS / "_status.md"
TASKS_MD = FEATURE / "tasks.md"
MMDC = ROOT / "node_modules" / ".bin" / "mmdc"
PUPPETEER_CONFIG = ROOT / "scripts" / "puppeteer-config.json"

REQUIRED_FILES = [
    "assignment.md",
    "CONTRIBUTING.md",
    "CLAUDE.md",
    ".specify/memory/constitution.md",
    "specs/001-smart-home-architecture/spec.md",
    "specs/001-smart-home-architecture/plan.md",
    "specs/001-smart-home-architecture/research.md",
    "specs/001-smart-home-architecture/data-model.md",
    "specs/001-smart-home-architecture/quickstart.md",
    "specs/001-smart-home-architecture/tasks.md",
    "specs/001-smart-home-architecture/contracts/diagram-contracts.md",
    "plans/_status.md",
    "pipeline/task-pipeline.args.json",
]
CORE_SOURCES = [
    "diagrams/c4/c1-context.mmd",
    "diagrams/c4/c2-container.mmd",
    "diagrams/c4/c3-component-device-control.mmd",
    "diagrams/sequence/seq-switch-on-light.mmd",
    "diagrams/deployment/deployment.mmd",
]
CORE_DOCS = ["README.md", "docs/architecture.md"]
BONUS_SOURCES = [
    "diagrams/v2/c2-container.mmd",
    "diagrams/v2/seq-switch-on-light.mmd",
    "diagrams/v2/deployment.mmd",
]
BONUS_NOTES = "docs/ai-mcp-notes.md"
BONUS_NOTE_SECTIONS = [
    "prompts used",
    "ai-generated improvements",
    "mcp setup",
    "tools explored",
    "limitations",
]
STATUS_STAGES = {"not-started", "in-progress", "awaiting-human", "done"}
CODE_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".java", ".go", ".kt",
             ".swift", ".tf", ".tfvars"}
CODE_NAMES = {"Dockerfile", "Chart.yaml", "docker-compose.yml", "compose.yaml"}
CODE_ALLOWED_DIRS = {".git", "node_modules", "scripts", "tests", ".specify", ".claude", "pipeline"}

TASK_ID = re.compile(r"TASK-\d{2}")
T_ID = re.compile(r"T(\d{3})")
REQ_TOKEN = re.compile(r"\b([A-Z][A-Z0-9]{0,3})-(\d{2})\b")
STAMP = re.compile(r"^<!-- source: (\S+) sha256:([0-9a-f]{64}) -->$")


class Group:
    def __init__(self, name: str) -> None:
        self.name = name
        self.errors = []  # type: list
        self.notes = []  # type: list

    def fail(self, msg: str) -> None:
        self.errors.append(msg)

    def note(self, msg: str) -> None:
        self.notes.append(msg)

    def report(self) -> bool:
        print(("PASS " if not self.errors else "FAIL ") + self.name)
        for n in self.notes:
            print("  note: " + n)
        for e in self.errors:
            print("  - " + e)
        return not self.errors


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def sources() -> list:
    if not DIAGRAMS.is_dir():
        return []
    return sorted(DIAGRAMS.rglob("*.mmd"))


def assignment_ids() -> set:
    if not ASSIGNMENT.is_file():
        return set()
    return {"%s-%s" % m for m in REQ_TOKEN.findall(read(ASSIGNMENT))}


def expand_ids(text: str) -> list:
    """'C2-01..C2-09, GEN-01' or 'C2-01..09' -> explicit ID list."""
    out = []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        m = re.fullmatch(r"([A-Z][A-Z0-9]{0,3})-(\d{2})\s*\.\.\s*(?:([A-Z][A-Z0-9]{0,3})-)?(\d{2})", part)
        if m:
            prefix, lo, prefix2, hi = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
            if prefix2 and prefix2 != prefix:
                out.append("<bad range %s>" % part)
                continue
            out.extend("%s-%02d" % (prefix, n) for n in range(lo, hi + 1))
        else:
            out.append(part)
    return out


def expand_task_ids(text: str) -> list:
    """'T001–T009, T012' -> ['T001', ..., 'T009', 'T012']."""
    text = text.replace("–", "-").replace("—", "-").replace("..", "-")
    out = []
    for m in re.finditer(r"T(\d{3})(?:\s*-\s*T(\d{3}))?", text):
        lo = int(m.group(1))
        hi = int(m.group(2)) if m.group(2) else lo
        out.extend("T%03d" % n for n in range(lo, hi + 1))
    return out


# --------------------------------------------------------------------------- structure
def check_structure() -> Group:
    g = Group("structure")
    for f in REQUIRED_FILES:
        if not (ROOT / f).is_file():
            g.fail("missing required file: " + f)
    args_file = ROOT / "pipeline" / "task-pipeline.args.json"
    if args_file.is_file():
        try:
            json.loads(read(args_file))
        except ValueError as exc:
            g.fail("pipeline/task-pipeline.args.json is not valid JSON: %s" % exc)

    plans = {}
    for path in sorted(PLANS.glob("TASK-*.md")) if PLANS.is_dir() else []:
        m = re.fullmatch(r"(TASK-\d{2})-[a-z0-9-]+\.md", path.name)
        if not m:
            g.fail("%s: file name must be TASK-nn-<kebab-slug>.md" % rel(path))
            continue
        tid = m.group(1)
        text = read(path)
        lines = text.splitlines()
        if not lines or not lines[0].startswith("# %s:" % tid):
            g.fail("%s: first line must be '# %s: <title>'" % (rel(path), tid))
        fields = {}
        for line in lines:
            for label in ("- Depends on:", "- Branch:", "- Tasks:"):
                if line.startswith(label):
                    fields[label] = line[len(label):].strip()
        for label in ("- Depends on:", "- Branch:", "- Tasks:"):
            if label not in fields:
                g.fail("%s: missing line '%s'" % (rel(path), label))
        deps_text = fields.get("- Depends on:", "").split("(")[0]
        deps = TASK_ID.findall(deps_text)
        if not deps and deps_text.strip().lower() not in ("none", "—", "-", ""):
            g.fail("%s: 'Depends on' must list TASK ids or 'none'" % rel(path))
        branch = fields.get("- Branch:", "").strip("` ")
        if branch and not re.fullmatch(r"task/%s-[a-z0-9-]+" % tid, branch):
            g.fail("%s: branch must be task/%s-<slug>, got %r" % (rel(path), tid, branch))
        if "## Evidence" not in text:
            g.fail("%s: missing '## Evidence' section" % rel(path))
        plans[tid] = {"path": path, "deps": deps, "tasks": expand_task_ids(fields.get("- Tasks:", ""))}

    if not plans:
        g.fail("no task plans found in plans/")
    for tid, p in plans.items():
        for d in p["deps"]:
            if d not in plans:
                g.fail("%s depends on unknown %s" % (tid, d))
            if d == tid:
                g.fail("%s depends on itself" % tid)

    # cycle detection (DFS)
    state = {}

    def visit(t: str, stack: list) -> None:
        if state.get(t) == 1:
            g.fail("dependency cycle: " + " -> ".join(stack + [t]))
            return
        if state.get(t) == 2 or t not in plans:
            return
        state[t] = 1
        for d in plans[t]["deps"]:
            visit(d, stack + [t])
        state[t] = 2

    for t in plans:
        visit(t, [])

    # status rows
    if STATUS.is_file():
        rows = {}
        for line in read(STATUS).splitlines():
            m = re.match(r"\|\s*(TASK-\d{2})\b[^|]*\|\s*([a-z-]+)\s*\|", line)
            if m:
                rows.setdefault(m.group(1), []).append(m.group(2))
        for tid in plans:
            if tid not in rows:
                g.fail("plans/_status.md has no row for " + tid)
            elif len(rows[tid]) > 1:
                g.fail("plans/_status.md has %d rows for %s" % (len(rows[tid]), tid))
        for tid, stages in rows.items():
            if tid not in plans:
                g.fail("plans/_status.md row %s has no plan file" % tid)
            for s in stages:
                if s not in STATUS_STAGES:
                    g.fail("plans/_status.md %s: unknown stage %r" % (tid, s))

    # tasks.md coverage
    if TASKS_MD.is_file():
        ids = []
        for line in read(TASKS_MD).splitlines():
            m = re.match(r"^- \[( |x|X)\] (T\d{3})\b", line)
            if m:
                ids.append(m.group(2))
            elif re.match(r"^- \[( |x|X)\]", line):
                g.fail("tasks.md: malformed task line: " + line[:60])
        if len(ids) != len(set(ids)):
            g.fail("tasks.md: duplicate task ids")
        expected = ["T%03d" % n for n in range(1, len(ids) + 1)]
        if ids != expected:
            g.fail("tasks.md: task ids are not sequential from T001")
        claimed = {}
        for tid, p in plans.items():
            for t in p["tasks"]:
                claimed.setdefault(t, []).append(tid)
        for t in ids:
            if t not in claimed:
                g.fail("tasks.md %s is not claimed by any plan's '- Tasks:' line" % t)
            elif len(claimed[t]) > 1:
                g.fail("tasks.md %s is claimed by several plans: %s" % (t, ", ".join(claimed[t])))
        for t, owners in claimed.items():
            if t not in ids:
                g.fail("%s claims %s, which is not in tasks.md" % (", ".join(owners), t))
    return g


# --------------------------------------------------------------------------- diagrams
def check_diagrams() -> Group:
    g = Group("diagrams")
    srcs = sources()
    if not srcs:
        g.note("no diagram sources yet")
        return g
    known = assignment_ids()
    for src in srcs:
        p = src.relative_to(DIAGRAMS).with_suffix("")
        name = rel(src)
        text = read(src)

        # G-1 Satisfies header
        header = None
        for line in text.splitlines()[:10]:
            m = re.match(r"^\s*%%\s*Satisfies:\s*(.+?)\s*$", line)
            if m:
                header = m.group(1)
                break
        if header is None:
            g.fail("%s: no '%%%% Satisfies:' line in the first 10 lines (G-1)" % name)
        else:
            for rid in expand_ids(header):
                if rid not in known:
                    g.fail("%s: Satisfies lists %s, not an ID in assignment.md (G-1)" % (name, rid))

        # G-6 render stamp
        svg = RENDERED / p.with_suffix(".svg")
        if not svg.is_file():
            g.fail("%s: missing render %s (G-6; run python3 scripts/render.py)" % (name, rel(svg)))
        else:
            with svg.open(encoding="utf-8") as fh:
                first = fh.readline().strip()
            m = STAMP.match(first)
            digest = hashlib.sha256(src.read_bytes()).hexdigest()
            if not m:
                g.fail("%s: first line is not a source stamp (G-6)" % rel(svg))
            elif m.group(1) != name or m.group(2) != digest:
                g.fail("%s: stale render, stamp does not match %s (G-6)" % (rel(svg), name))

        # G-7 preview page
        view = VIEWS / p.with_suffix(".md")
        if not view.is_file():
            g.fail("%s: missing preview %s (G-7)" % (name, rel(view)))
            continue
        vtext = read(view)
        vname = rel(view)
        if not re.search(r"^# \S", vtext, re.M):
            g.fail("%s: no H1 title (G-7)" % vname)
        nm = re.search(r"^## Narrative\s*$(.*?)(?=^## |\Z)", vtext, re.M | re.S)
        if not nm:
            g.fail("%s: no '## Narrative' section (G-7)" % vname)
        else:
            bullets = [ln for ln in nm.group(1).splitlines() if re.match(r"^\s*[-*] \S", ln)]
            if not 3 <= len(bullets) <= 6:
                g.fail("%s: Narrative has %d bullets, needs 3-6 (G-7)" % (vname, len(bullets)))
        images = re.findall(r"!\[[^\]]*\]\(([^)\s]+\.svg)\)", vtext)
        if not any((view.parent / i).resolve() == svg.resolve() for i in images):
            g.fail("%s: no image link resolving to %s (G-7)" % (vname, rel(svg)))
        blocks = re.findall(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", vtext, re.M | re.S)
        if len(blocks) != 1:
            g.fail("%s: needs exactly one ```mermaid block, found %d (G-7)" % (vname, len(blocks)))
        elif blocks[0].rstrip("\n") != text.rstrip("\n"):
            g.fail("%s: ```mermaid block differs from %s (G-7)" % (vname, name))
    return g


# --------------------------------------------------------------------------- scope
def check_scope() -> Group:
    g = Group("scope")
    for src in sources():
        if re.search(r"^\s*classDiagram\b", read(src), re.M):
            g.fail("%s: classDiagram is out of scope (OOS-02)" % rel(src))
    for dirpath, dirnames, filenames in os.walk(str(ROOT)):
        here = Path(dirpath)
        if here == ROOT:
            dirnames[:] = [d for d in dirnames if d not in CODE_ALLOWED_DIRS]
        for fn in filenames:
            f = here / fn
            if f.suffix in CODE_EXTS or fn in CODE_NAMES:
                g.fail("%s: application/infrastructure code is out of scope (OOS-01/04)" % rel(f))
    return g


# --------------------------------------------------------------------------- tests
def check_tests(env: dict) -> Group:
    g = Group("tests")
    tdir = ROOT / "tests"
    if not tdir.is_dir() or not list(tdir.glob("test_*.py")):
        g.note("no tests yet")
        return g
    if not (tdir / "__init__.py").is_file():
        g.fail("tests/__init__.py is missing (needed for 'python3 -m unittest tests.<module>')")
        return g
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
        cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        universal_newlines=True,
    )
    summary = [ln for ln in proc.stdout.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]
    g.note(" / ".join(summary) if summary else "no unittest summary")
    if proc.returncode != 0:
        tail = proc.stdout.strip().splitlines()[-40:]
        g.fail("unittest failed:\n      " + "\n      ".join(tail))
    return g


# --------------------------------------------------------------------------- render
def check_render(skip: bool) -> Group:
    g = Group("render")
    srcs = sources()
    if not srcs:
        g.note("no diagram sources yet")
        return g
    if skip:
        g.note("skipped (--no-render); the gate requires it")
        return g
    if not MMDC.is_file():
        g.fail("node_modules/.bin/mmdc not found; run 'npm ci' (TASK-01)")
        return g
    with tempfile.TemporaryDirectory() as tmp:
        for i, src in enumerate(srcs):
            out = Path(tmp) / ("r%d.svg" % i)
            cmd = [str(MMDC), "-i", str(src), "-o", str(out)]
            if PUPPETEER_CONFIG.is_file():
                cmd += ["-p", str(PUPPETEER_CONFIG)]
            proc = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, universal_newlines=True)
            if proc.returncode != 0 or not out.is_file():
                tail = proc.stdout.strip().splitlines()[-8:]
                g.fail("%s does not render:\n      %s" % (rel(src), "\n      ".join(tail)))
    if not g.errors:
        g.note("%d source(s) rendered" % len(srcs))
    return g


# --------------------------------------------------------------------------- complete
def check_complete(bonus: bool) -> Group:
    g = Group("complete" + (" (+bonus)" if bonus else ""))
    need = CORE_SOURCES + CORE_DOCS + (BONUS_SOURCES + [BONUS_NOTES] if bonus else [])
    for f in need:
        if not (ROOT / f).is_file():
            g.fail("missing deliverable: " + f)
    if bonus and (ROOT / BONUS_NOTES).is_file():
        headings = [h.lower() for h in re.findall(r"^#{2,3} (.+)$", read(ROOT / BONUS_NOTES), re.M)]
        for sec in BONUS_NOTE_SECTIONS:
            if not any(sec in h for h in headings):
                g.fail("%s: no section heading containing %r (DEL-03)" % (BONUS_NOTES, sec))
    return g


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--complete", action="store_true", help="require all core deliverables")
    ap.add_argument("--bonus", action="store_true", help="with --complete: require bonus deliverables")
    ap.add_argument("--no-render", action="store_true", help="skip the renderer (not a gate run)")
    a = ap.parse_args()

    env = dict(os.environ)
    if a.complete:
        env["VERIFY_COMPLETE"] = "1"
    if a.bonus:
        env["VERIFY_BONUS"] = "1"

    groups = [check_structure(), check_diagrams(), check_scope(), check_tests(env),
              check_render(a.no_render)]
    if a.complete or a.bonus:
        groups.append(check_complete(a.bonus))
    ok = all([grp.report() for grp in groups])
    print("GATE " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
