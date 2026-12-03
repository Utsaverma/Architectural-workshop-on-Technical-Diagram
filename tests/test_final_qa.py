"""Probe tests for TASK-09, polish and final QA (test-writer, TASK-09 #4).

Plan plans/TASK-09-polish-final-qa.md. The rules of its scope that no other module in tests/
checks:

* T043, DEL-03: docs/ai-mcp-notes.md has exactly one '## ' section for each of the five DEL-03
  topics, each with content. tests/test_ai_mcp.py checks three of them, and
  'verify.py --complete --bonus' checks only that a heading naming each topic exists.
* T043, "Prompts used" is quoted from the log, with dates (plan step 1): every prompt the
  section quotes next to a log id equals that line's `request` in logs/ai-interactions.jsonl (a
  commit id in square brackets stands for the id the log gives, as the section says), its date
  is the line's `timestamp` and its agent is the line's `agent`. Every log id the section cites
  is in the committed log, or the line that cites it says it is not in the committed log yet
  (a lane returns its log lines; the driving session appends them on main).
* T043, "AI-generated improvements" links the AIR findings and the v2 views (plan step 1): a
  link to the heading of every finding in the "Review findings" table, and a link to every v2
  view. Every in-page anchor of the notes resolves to one of its headings.
* T043, real content only: "Tools explored" gives the renderer and the MCP server the versions
  package.json, package-lock.json and .mcp.json pin.
* T043, the AI-05 line of "Architecture evolution" (plan step 1): no 'TODO: human' is left on
  it; it quotes the human's answer 'Yes, record it as the review (Recommended)' with log
  20261203T113125Z-human-TASK-08-signoff-3 and that line's time, and every option it quotes is
  in that line's `human_decision`.
* T044, GEN-08 and DEL-04: README.md links the source, render and preview of every view under
  diagrams/, the v2 views included (tests/test_coverage.py checks the five core views), and the
  AI & MCP notes (tests/test_coverage_probe.py checks that link only with VERIFY_BONUS=1). Each
  'Satisfies' cell of the README's view tables names only IDs that the source's
  '%% Satisfies:' line lists (GEN-09, Constitution II).
* T046, layout only (plan step 3, "Not in this task"): every TASK-09 commit that changes a view
  source changes only one of the views T046 lists, and changes no element, relationship,
  label or note wording: the parsed content, with '<br/>' breaks and spacing taken out, is the
  same before and after. Offsets, layout config, front-matter config, element order, link length
  and direction hints are layout. A preview page changes only in its Mermaid block, so its
  narrative stays as it was. The check reads the git history and skips where there is none.

Not automated here: GEN-06's "no overlapping labels in the rendered output" needs a browser
layout of the SVG. Its check is the diagram-render-check skill, outside the repository, which the
human accepted as T046's check-first (log 20261203T114812Z-human-TASK-09-readiness).

Standard library only (Python 3.8).
"""
import json
import os
import re
import subprocess
import unittest
from collections import Counter
from pathlib import Path

from tests import helpers
from tests import test_ai_mcp as notes_md
from tests import test_coverage as tc

ROOT = helpers.ROOT
NOTES_REL = "docs/ai-mcp-notes.md"
NOTES = ROOT / NOTES_REL
LOG = ROOT / "logs" / "ai-interactions.jsonl"
README = "README.md"
TASK = "TASK-09"

# assignment.md DEL-03: one section for each of the five topics
DEL03 = ("Prompts used", "AI-generated improvements", "MCP setup/configuration", "Tools explored",
         "Limitations encountered")
PROMPTS, IMPROVEMENTS, TOOLS = DEL03[0], DEL03[1], DEL03[3]
FINDINGS, EVOLUTION = "Review findings", "Architecture evolution"
# plan step 1: the human's logged answer at the TASK-08 sign-off, which replaces TASK-08's line
# "Human review of the AI output (AI-05): TODO: human"
AI05_LOG = "20261203T113125Z-human-TASK-08-signoff-3"
AI05_TIME = "2026-12-03T11:31:25Z"
AI05_ANSWER = "'Yes, record it as the review (Recommended)'"
# plan "Write scope", T046: the views a layout-only edit may touch
T046_VIEWS = ("diagrams/c4/c3-component-device-control.mmd", "diagrams/sequence/seq-switch-on-light.mmd",
              "diagrams/deployment/deployment.mmd")
T046_VIEW_DIR = "diagrams/v2/"
CLI = "@mermaid-js/mermaid-cli"

_LOG_ID = re.compile(r"`(\d{8}T\d{6}Z-[A-Za-z0-9][A-Za-z0-9-]*)`")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
_NOT_YET_LOGGED = re.compile(r"(?i)\bnot in the committed log\b")
# the section's one change to a quoted prompt: a pre-rebase commit id shown as [`<current id>`]
_BRACKETED_ID = re.compile(r"\\\[`[0-9a-f]{7,40}`\\\]")
# '- **Kind**, <date>, `<log id>`: "<prompt>" Also `<id>`, ...' ("Steps every task repeated")
_EXAMPLE = re.compile(r"^\s*[-*]\s+\*\*(?P<kind>.+?)\*\*,\s*(?P<date>\S+),\s*`(?P<id>[^`]+)`:\s*"
                      r"\"(?P<quote>.*)\"\.?(?:\s+Also\b(?P<also>.*))?$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_ANY_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^\s)>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
_OPTION = re.compile(r"'[^']*\(Recommended\)'")


# ====================================================================== small readers
def notes_lines():
    return NOTES.read_text(encoding="utf-8").splitlines()


def section(lines, name, level=2):
    """The lines of the one heading of `level` called `name` (case-insensitive), or None."""
    found = [body for heading, body in notes_md.blocks(lines, level) if heading.lower() == name.lower()]
    return found[0] if len(found) == 1 else None


def load_log():
    """{log id: log line} of the committed AI interaction log."""
    out = {}
    for no, line in enumerate(LOG.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            row = json.loads(line)
            out[row["id"]] = row
    return out


def quote_matches(quote, request):
    """True when the quoted prompt is the log's request, a bracketed commit id standing for any
    commit id ('Prompts used' says a pre-rebase id is shown as the current id, in brackets)."""
    pattern = _BRACKETED_ID.sub("[0-9a-f]{7,40}", re.escape(quote.strip()))
    return re.fullmatch(pattern, request.strip()) is not None


def agent_matches(cell, agent):
    """The Agent cell starts with the log's agent, read with spaces for dashes."""
    return re.sub(r"\s+", " ", cell.lower()).startswith(agent.lower().replace("-", " "))


def slug(heading):
    """The anchor GitHub gives a Markdown heading (without the -1, -2 suffix of repeats)."""
    text = re.sub(r"`", "", heading).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(lines):
    """Every anchor the headings of these lines (outside code) give, repeats numbered."""
    out, seen = set(), Counter()
    for line in notes_md.prose(lines):
        m = _HEADING.match(line)
        if not m:
            continue
        s = slug(m.group(2))
        out.add(s if not seen[s] else "%s-%d" % (s, seen[s]))
        seen[s] += 1
    return out


def link_targets(lines):
    """Every Markdown link target of these lines, outside code."""
    return [t for line in notes_md.prose(lines) for t in _ANY_LINK.findall(line)]


def table(lines, *columns):
    """[(cells by lower-case column name)] of the first table with all these columns."""
    text = notes_md.prose(lines)
    want = [c.lower() for c in columns]
    for i in range(len(text) - 1):
        header, sep = notes_md.row_cells(text[i]), notes_md.row_cells(text[i + 1])
        if not header or not sep or not all(re.fullmatch(r":?-{3,}:?", c) for c in sep):
            continue
        names = [notes_md.plain(h).lower() for h in header]
        if not all(c in names for c in want):
            continue
        rows = []
        for line in text[i + 2:]:
            cells = notes_md.row_cells(line)
            if cells is None:
                break
            rows.append(dict(zip(names, cells)))
        return rows
    return None


def view_paths(source_rel):
    """(render, preview) of a diagrams/<p>.mmd source, by the path rule."""
    return tc.render_of(source_rel), tc.preview_of(source_rel)


# ====================================================================== layout-only comparison
_BREAKS = re.compile(r"(?:<br\s*/?>|\s)+", re.I)
_LINK_LENGTH = ((re.compile(r"-{2,}"), "--"), (re.compile(r"={2,}"), "=="), (re.compile(r"\.{2,}"), "."))
FLOWCHART = ("flowchart", "graph", "flowchart-elk")


def flat(text):
    """The words of a label: '<br/>' breaks and runs of spaces read as one space."""
    return _BREAKS.sub(" ", text or "").strip()


def link_kind(arrow):
    """A flowchart link without its length: '--->' and '-->' are the same arrow."""
    for pattern, short in _LINK_LENGTH:
        arrow = pattern.sub(short, arrow)
    return arrow


def _named(named):
    return tuple(sorted((k, flat(v)) for k, v in named.items()))


def content(text):
    """What a layout-only edit must keep, as {part: value}. Lists whose order is layout (the
    elements, the participants, the nodes and edges) are sorted; the messages, notes and blocks
    of a sequence keep their order, because that order is the narrative."""
    d = helpers.parse(text)
    kind = d.type or ""
    out = {"diagram type": kind, "title": flat(d.title), "satisfies": d.satisfies,
           "unparsed statements": sorted(flat(s) for _, s in d.unparsed)}
    if kind.startswith("C4"):
        out["elements"] = sorted((e.alias, e.macro, flat(e.label), flat(e.technology), flat(e.description),
                                  e.boundary or "", _named(e.named)) for e in d.elements)
        out["boundaries"] = sorted((b.alias, b.macro, flat(b.label), flat(b.type), b.parent or "",
                                    _named(b.named)) for b in d.boundaries)
        # direction hints (Rel_D, Rel_L, ...) are layout; the drawn arrows (directed_pairs) are not
        out["relationships"] = sorted((tuple(sorted(r.directed_pairs)), flat(r.label), flat(r.technology),
                                       flat(r.description), _named(r.named)) for r in d.rels)
    elif kind == "sequenceDiagram":
        out["participants"] = sorted((p.alias, flat(p.label), p.kind, flat(p.box)) for p in d.participants)
        out["messages"] = [(m.source, m.target, m.arrow, flat(m.text),
                            tuple((b.kind, b.keyword, flat(b.label)) for b in m.blocks)) for m in d.messages]
        out["notes"] = [(sum(1 for m in d.messages if m.line < n.line), tuple(n.participants), flat(n.text))
                        for n in d.notes]
        out["blocks"] = [(b.kind, tuple((k, flat(label)) for k, label in b.branches), b.parent)
                         for b in d.blocks]
    elif kind in FLOWCHART:
        out["nodes"] = sorted((n.id, n.shape or "", flat(n.label), n.parent or "") for n in d.nodes.values())
        out["subgraphs"] = sorted((s.id, flat(s.label), s.parent or "") for s in d.subgraphs.values())
        out["edges"] = sorted((e.source, e.target, link_kind(e.arrow), flat(e.label)) for e in d.edges)
    return out


def content_changes(before, after):
    """One line per part whose content differs between two versions of a source."""
    a, b = content(before), content(after)
    out = []
    for part in sorted(set(a) | set(b)):
        x, y = a.get(part), b.get(part)
        if x == y:
            continue
        if isinstance(x, list) and isinstance(y, list):
            gone = list((Counter(x) - Counter(y)).elements())
            new = list((Counter(y) - Counter(x)).elements())
            if not gone and not new:
                first = next(i for i, (p, q) in enumerate(zip(x, y)) if p != q)
                out.append("%s: the order changed at item %d: %r became %r" % (part, first + 1, x[first], y[first]))
            else:
                out.append("%s: only before %r; only after %r" % (part, gone, new))
        else:
            out.append("%s: %r became %r" % (part, x, y))
    return out


def narrative(preview_text):
    """A preview page without its fenced code blocks (the Mermaid copy of the source)."""
    return "\n".join(line.rstrip() for line in notes_md.prose(preview_text.splitlines())).strip()


# ====================================================================== git
def _git(args):
    """git's standard output in the repository root, or None when git is missing or fails."""
    try:
        done = subprocess.run(["git", "-C", str(ROOT)] + list(args), stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, universal_newlines=True, timeout=60, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def has_history():
    """True when this checkout is a git work tree with its complete history (not an archive copy
    or a shallow clone)."""
    top = _git(["rev-parse", "--show-toplevel"])
    if top is None or Path(top.strip()).resolve() != ROOT.resolve():
        return False
    return (_git(["rev-parse", "--is-shallow-repository"]) or "").strip() == "false"


def task_commits(task):
    """[(commit, parent, subject)] of the non-merge commits reachable from HEAD whose subject
    starts with '<task>:', oldest first."""
    out = _git(["log", "--no-merges", "--reverse", "--format=%H%x09%P%x09%s", "HEAD"]) or ""
    rows = []
    for line in out.splitlines():
        commit, parents, subject = (line.split("\t", 2) + ["", ""])[:3]
        if subject.startswith(task + ":") and parents.split():
            rows.append((commit, parents.split()[0], subject))
    return rows


def changed_files(parent, commit):
    """[(status letter, path)] of the files a commit changes, renames read as delete and add."""
    out = _git(["diff-tree", "-r", "--no-commit-id", "--no-renames", "--name-status", parent, commit]) or ""
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if "\t" in line]


def file_at(commit, path):
    return _git(["show", "%s:%s" % (commit, path)])


# ====================================================================== T043: the notes
class NotesSectionsTest(unittest.TestCase):
    """DEL-03: one section for each of the five topics, each with content."""

    def test_del_03_one_section_per_topic_with_content(self):
        self.assertTrue(NOTES.is_file(), "%s does not exist (DEL-03)" % NOTES_REL)
        headings = [h.lower() for h, _ in notes_md.blocks(notes_lines(), 2)]
        for topic in DEL03:
            with self.subTest(section=topic):
                self.assertEqual(headings.count(topic.lower()), 1, "DEL-03: %s needs exactly one '## %s' "
                                 "section" % (NOTES_REL, topic))
                body = section(notes_lines(), topic)
                self.assertTrue([ln for ln in notes_md.prose(body) if ln.strip()],
                                "DEL-03: the '## %s' section is empty" % topic)


class PromptsUsedTest(unittest.TestCase):
    """Plan step 1: 'Prompts used' is quoted from the log, with dates; real content only."""

    @classmethod
    def setUpClass(cls):
        cls.log = load_log() if LOG.is_file() else {}

    def prompts(self):
        self.assertTrue(LOG.is_file(), "logs/ai-interactions.jsonl does not exist (CONTRIBUTING.md section 8)")
        body = section(notes_lines(), PROMPTS)
        self.assertIsNotNone(body, "%s has no single '## %s' section (DEL-03)" % (NOTES_REL, PROMPTS))
        return notes_md.prose(body)

    def quoted(self):
        """[(where, log id, date, agent cell or None, quoted prompt)] of the section's tables
        (Date | Log line | Agent | Prompt) and its example bullets."""
        out = []
        lines = self.prompts()
        for i in range(len(lines) - 1):
            header, sep = notes_md.row_cells(lines[i]), notes_md.row_cells(lines[i + 1])
            if not header or not sep or not all(re.fullmatch(r":?-{3,}:?", c) for c in sep):
                continue
            names = [notes_md.plain(h).lower() for h in header]
            if not all(c in names for c in ("date (utc)", "log line", "agent", "prompt")):
                continue
            for line in lines[i + 2:]:
                cells = notes_md.row_cells(line)
                if cells is None:
                    break
                row = dict(zip(names, cells))
                m = _LOG_ID.search(row.get("log line", ""))
                out.append((line.strip()[:60], m.group(1) if m else row.get("log line", ""),
                            row.get("date (utc)", ""), row.get("agent", ""), row.get("prompt", "")))
        for line in lines:
            m = _EXAMPLE.match(line)
            if m:
                out.append((line.strip()[:60], m.group("id"), m.group("date"), None, m.group("quote")))
        return out

    def test_every_quoted_prompt_is_the_log_request_with_its_date_and_agent(self):
        quoted = self.quoted()
        self.assertTrue(quoted, "'## %s' quotes no prompt next to a log id and a date" % PROMPTS)
        for where, log_id, date, agent, prompt in quoted:
            with self.subTest(log_line=log_id):
                self.assertIn(log_id, self.log, "%r cites log line %r, which the committed log does not "
                              "have (real content only)" % (where, log_id))
                row = self.log[log_id]
                self.assertRegex(date, _DATE, "%r: the date must be a UTC time from the log" % where)
                self.assertEqual(date, row.get("timestamp"), "%r: the date must be the log line's timestamp"
                                 % where)
                if agent is not None:
                    self.assertTrue(agent_matches(agent, row.get("agent", "")), "%r: the agent %r is not the "
                                    "log line's agent %r" % (where, agent, row.get("agent")))
                self.assertTrue(quote_matches(prompt, row.get("request", "")), "%r: the quoted prompt is not "
                                "the log line's request, quoted exactly:\nquoted: %s\nlogged: %s"
                                % (where, prompt, row.get("request")))

    def test_every_cited_log_id_is_in_the_committed_log_or_marked_as_not_yet(self):
        cited = 0
        for line in self.prompts():
            for log_id in _LOG_ID.findall(line):
                cited += 1
                if log_id in self.log:
                    continue
                with self.subTest(log_line=log_id):
                    self.assertRegex(line, _NOT_YET_LOGGED, "'## %s' cites log line %r, which the committed "
                                     "log does not have, and its line does not say it is not in the committed "
                                     "log yet (real content only)" % (PROMPTS, log_id))
        self.assertTrue(cited, "'## %s' cites no log line" % PROMPTS)


class ImprovementsLinksTest(unittest.TestCase):
    """Plan step 1: 'AI-generated improvements' links the AIR findings and the v2 views."""

    def improvements(self):
        body = section(notes_lines(), IMPROVEMENTS)
        self.assertIsNotNone(body, "%s has no single '## %s' section (DEL-03)" % (NOTES_REL, IMPROVEMENTS))
        return body

    def test_every_review_finding_is_linked(self):
        findings = section(notes_lines(), FINDINGS)
        self.assertIsNotNone(findings, "%s has no '## %s' section (AI-02)" % (NOTES_REL, FINDINGS))
        header, rows = notes_md.findings_table(findings)
        self.assertTrue(rows, "the '## %s' section has no findings table" % FINDINGS)
        ids = [notes_md.plain(cells[[h.lower() for h in header].index("id")]) for _, cells in rows]
        heading_of = {}
        for heading, _ in notes_md.blocks(findings, 3):
            m = re.match(r"^(AIR-\d{2,})\b", heading)
            if m:
                heading_of[m.group(1)] = slug(heading)
        linked = {t[1:] for t in link_targets(self.improvements()) if t.startswith("#")}
        for air in ids:
            with self.subTest(finding=air):
                self.assertIn(air, heading_of, "'## %s' has no '### %s ...' heading to link to" % (FINDINGS, air))
                self.assertIn(heading_of[air], linked, "'## %s' must link finding %s (#%s), plan step 1"
                              % (IMPROVEMENTS, air, heading_of[air]))

    def test_every_v2_view_is_linked(self):
        sources = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "diagrams" / "v2").glob("*.mmd"))
        self.assertTrue(sources, "no v2 view under diagrams/v2/ (AI-03)")
        linked = set()
        for target in link_targets(self.improvements()):
            path = target.split("#", 1)[0]
            if path and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", path):
                linked.add(os.path.normpath(os.path.join("docs", path)).replace(os.sep, "/"))
        for source in sources:
            with self.subTest(view=source):
                self.assertTrue(linked & ({source} | set(view_paths(source))),
                                "'## %s' must link the v2 view %s (its source, render or preview), plan step 1"
                                % (IMPROVEMENTS, source))

    def test_every_in_page_anchor_of_the_notes_resolves(self):
        lines = notes_lines()
        known = anchors(lines)
        broken = sorted({t for t in link_targets(lines) if t.startswith("#") and t[1:] not in known})
        self.assertEqual(broken, [], "in-page links of %s that match no heading" % NOTES_REL)


class ToolsExploredTest(unittest.TestCase):
    """Plan step 1, real content only: the versions 'Tools explored' gives are the pinned ones."""

    def rows(self):
        body = section(notes_lines(), TOOLS)
        self.assertIsNotNone(body, "%s has no single '## %s' section (DEL-03)" % (NOTES_REL, TOOLS))
        rows = table(body, "Tool", "Version")
        self.assertTrue(rows, "'## %s' has no table with 'Tool' and 'Version' columns" % TOOLS)
        return rows

    def row_naming(self, name):
        found = [r for r in self.rows() if name in r["tool"]]
        self.assertTrue(found, "'## %s' has no row for %s" % (TOOLS, name))
        return found[0]

    def test_the_renderer_row_gives_the_pinned_versions(self):
        pin = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["devDependencies"][CLI]
        locked = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))["packages"]
        version = notes_md.plain(self.row_naming(CLI)["version"])
        self.assertRegex(version, r"(?<![\d.])%s(?![\d.])" % re.escape(pin),
                         "'## %s' must give %s the version package.json pins, %s" % (TOOLS, CLI, pin))
        m = re.search(r"\bMermaid (\d+\.\d+\.\d+)", version)
        if m:
            self.assertEqual(m.group(1), locked.get("node_modules/mermaid", {}).get("version"),
                             "'## %s' names a Mermaid version that package-lock.json does not lock" % TOOLS)

    def test_every_pinned_mcp_server_row_gives_its_version(self):
        servers = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8")).get("mcpServers", {})
        checked = 0
        for name, server in servers.items():
            for package in notes_md.runner_packages(server) or []:
                version = notes_md.pinned_version(package)
                if version is None:
                    continue
                checked += 1
                bare = package[:-(len(version) + 1)]
                with self.subTest(package=package):
                    self.assertRegex(notes_md.plain(self.row_naming(bare)["version"]),
                                     r"(?<![\d.])%s(?![\d.])" % re.escape(version),
                                     "'## %s' must give %s the version .mcp.json pins, %s" % (TOOLS, bare, version))
        self.assertTrue(checked, "no pinned MCP server package in .mcp.json")


class Ai05LineTest(unittest.TestCase):
    """Plan step 1: the AI-05 line of 'Architecture evolution' quotes the human's logged answer."""

    def ai05_lines(self):
        body = section(notes_lines(), EVOLUTION)
        self.assertIsNotNone(body, "%s has no '## %s' section (AI-03)" % (NOTES_REL, EVOLUTION))
        return [ln for ln in notes_md.prose(body) if "AI-05" in ln]

    def test_no_ai_05_line_is_left_todo(self):
        todo = [ln.strip()[:100] for ln in self.ai05_lines() if "TODO: human" in ln]
        self.assertEqual(todo, [], "plan step 1: the AI-05 line of '## %s' must carry the human's logged "
                         "answer, not 'TODO: human'" % EVOLUTION)

    def test_ai_05_line_quotes_the_answer_with_its_log_id_and_time(self):
        lines = [ln for ln in self.ai05_lines() if "Human review of the AI output" in ln]
        self.assertEqual(len(lines), 1, "'## %s' needs one 'Human review of the AI output' (AI-05) line"
                         % EVOLUTION)
        line = lines[0]
        for needed in (AI05_ANSWER, "`%s`" % AI05_LOG, AI05_TIME):
            with self.subTest(needed=needed):
                self.assertIn(needed, line, "plan step 1: the AI-05 line must quote %s" % needed)

    def test_ai_05_line_quotes_only_what_the_log_line_records(self):
        self.assertTrue(LOG.is_file(), "logs/ai-interactions.jsonl does not exist")
        row = load_log().get(AI05_LOG)
        self.assertIsNotNone(row, "the committed log has no line %s" % AI05_LOG)
        self.assertEqual(row.get("timestamp"), AI05_TIME, "the AI-05 line's time is not the log line's")
        decision = row.get("human_decision") or ""
        lines = [ln for ln in self.ai05_lines() if "`%s`" % AI05_LOG in ln]
        self.assertTrue(lines, "no AI-05 line cites %s" % AI05_LOG)
        for option in _OPTION.findall(lines[0]):
            with self.subTest(option=option):
                self.assertIn(option, decision, "the AI-05 line quotes %s, which log line %s does not record "
                              "as the human's answer (never invent human decisions)" % (option, AI05_LOG))


# ====================================================================== T044: the README
class ReadmeIndexTest(unittest.TestCase):
    """GEN-08 and DEL-04 for every view, v2 included, and the README's Satisfies cells."""

    def readme(self):
        if not (ROOT / README).is_file():
            if tc.COMPLETE:
                self.fail("missing deliverable %s (DEL-04)" % README)
            self.skipTest("%s does not exist yet (VERIFY_COMPLETE=1 makes this a failure)" % README)
        return (ROOT / README).read_text(encoding="utf-8")

    def test_gen_08_readme_links_every_view_source_render_and_preview(self):
        self.readme()
        targets = {t for _, t in tc.links(README)}
        sources = [p.relative_to(ROOT).as_posix() for p in helpers.view_paths()]
        self.assertTrue(sources, "no view under diagrams/")
        for source in sources:
            for target in (source,) + view_paths(source):
                with self.subTest(target=target):
                    self.assertIn(target, targets, "README.md must link %s (GEN-08: every diagram source, "
                                  "render and preview)" % target)

    def test_gen_08_readme_links_the_ai_mcp_notes_once_they_exist(self):
        self.readme()
        if not NOTES.is_file():
            self.skipTest("%s does not exist" % NOTES_REL)
        self.assertIn(NOTES_REL, {t for _, t in tc.links(README)}, "README.md must link the AI & MCP notes "
                      "%s (GEN-08, T044)" % NOTES_REL)

    def test_readme_satisfies_cells_name_only_ids_of_the_source(self):
        lines = self.readme().splitlines()
        checked = 0
        for i in range(len(lines) - 1):
            header, sep = notes_md.row_cells(lines[i]), notes_md.row_cells(lines[i + 1])
            if not header or not sep or not all(re.fullmatch(r":?-{3,}:?", c) for c in sep):
                continue
            names = [notes_md.plain(h).lower() for h in header]
            if "source" not in names or "satisfies" not in names:
                continue
            for line in lines[i + 2:]:
                cells = notes_md.row_cells(line)
                if cells is None:
                    break
                row = dict(zip(names, cells))
                m = re.search(r"\]\(\s*<?([^)\s>]+)", row.get("source", ""))
                if not m or not m.group(1).endswith(".mmd"):
                    continue
                source = m.group(1)
                checked += 1
                with self.subTest(source=source):
                    self.assertTrue((ROOT / source).is_file(), "README.md lists %s, which does not exist" % source)
                    listed = helpers.satisfies_ids((ROOT / source).read_text(encoding="utf-8")) or []
                    extra = [x for x in helpers.expand_ids(notes_md.plain(row["satisfies"])) if x not in listed]
                    self.assertEqual(extra, [], "README.md says %s satisfies IDs its '%%%% Satisfies:' line does "
                                     "not list (GEN-09)" % source)
        self.assertTrue(checked, "README.md has no view table with 'Source' and 'Satisfies' columns")


# ====================================================================== T046: layout only
_FIXTURE_C4 = """C4Component
title Fixture
Container_Boundary(b, "Box") {
  Component(a, "A", "tech", "does a")
  Component(c, "C", "tech", "does c")
}
Rel(a, c, "9. Event one or<br/>event two {id}<br/>", "Kafka")
UpdateRelStyle(a, c, $offsetX="21", $offsetY="98")
"""
_FIXTURE_SEQ = """sequenceDiagram
title Fixture
participant a as A
participant b as B
a->>b: 1. Ask
Note over b: Light shown as pending,<br/>not yet ON
b-->>a: 2. Answer
"""
_FIXTURE_FLOW = """---
title: Fixture
---
flowchart TB
  subgraph zone["Zone"]
    waf["WAF<br/>[Managed WAF]"]
    cdn["CDN"]
  end
  cdn -->|HTTPS 443| waf
"""


class LayoutOnlyComparisonTest(unittest.TestCase):
    """The comparison the T046 check uses: layout passes, wording does not."""

    def test_layout_edits_are_not_content(self):
        cases = [
            (_FIXTURE_C4, _FIXTURE_C4.replace("9. Event one or<br/>event two {id}<br/>",
                                              "9. Event one<br/>or event two<br/>{id}<br/><br/>")
             .replace('"21"', '"12"').replace(
                 '  Component(a, "A", "tech", "does a")\n  Component(c, "C", "tech", "does c")\n',
                 '  Component(c, "C", "tech", "does c")\n  Component(a, "A", "tech", "does a")\n')
             .replace("Rel(a, c,", "Rel_D(a, c,")),
            (_FIXTURE_SEQ, "---\nconfig:\n  sequence:\n    width: 215\n---\n" + _FIXTURE_SEQ.replace(
                "Note over b:", "Note right of b:")),
            (_FIXTURE_FLOW, _FIXTURE_FLOW.replace("[Managed WAF]", "[Managed<br/>WAF]")
             .replace("cdn -->|", "cdn --->|").replace("flowchart TB", "flowchart LR")),
        ]
        for before, after in cases:
            with self.subTest(view=before.split("\n", 1)[0]):
                self.assertNotEqual(before, after)
                self.assertEqual(content_changes(before, after), [])

    def test_wording_order_and_placement_are_content(self):
        cases = [
            ("C4 label", _FIXTURE_C4, _FIXTURE_C4.replace("event two", "event 2")),
            ("C4 technology", _FIXTURE_C4, _FIXTURE_C4.replace('"Kafka"', '"AMQP"')),
            ("C4 description", _FIXTURE_C4, _FIXTURE_C4.replace("does c", "does more")),
            ("C4 direction", _FIXTURE_C4, _FIXTURE_C4.replace("Rel(a, c,", "Rel_Back(a, c,")),
            ("C4 element kind", _FIXTURE_C4, _FIXTURE_C4.replace('Component(c, "C"', 'ComponentDb(c, "C"')),
            ("sequence note", _FIXTURE_SEQ, _FIXTURE_SEQ.replace("not yet ON", "not ON yet")),
            ("sequence message", _FIXTURE_SEQ, _FIXTURE_SEQ.replace("2. Answer", "2. Reply")),
            ("sequence order", _FIXTURE_SEQ, _FIXTURE_SEQ.replace("a->>b: 1. Ask\n", "").replace(
                "b-->>a: 2. Answer\n", "b-->>a: 2. Answer\na->>b: 1. Ask\n")),
            ("sequence participant", _FIXTURE_SEQ, _FIXTURE_SEQ.replace("as B", "as Bee")),
            ("flowchart node label", _FIXTURE_FLOW, _FIXTURE_FLOW.replace("[Managed WAF]", "[WAF]")),
            ("flowchart edge label", _FIXTURE_FLOW, _FIXTURE_FLOW.replace("HTTPS 443", "HTTP 80")),
            ("flowchart zone", _FIXTURE_FLOW, _FIXTURE_FLOW.replace('    cdn["CDN"]\n', "").replace(
                "  end\n", '  end\n  cdn["CDN"]\n')),
            ("title", _FIXTURE_FLOW, _FIXTURE_FLOW.replace("title: Fixture", "title: Other")),
        ]
        for name, before, after in cases:
            with self.subTest(change=name):
                self.assertNotEqual(before, after)
                self.assertTrue(content_changes(before, after), "the comparison misses a %s change" % name)

    def test_narrative_ignores_only_the_mermaid_block(self):
        page = "# View\n\n## Narrative\n\n- one\n- two\n- three\n\n```mermaid\nflowchart TB\n  a --> b\n```\n"
        self.assertEqual(narrative(page), narrative(page.replace("a --> b", "a --->|x| b")))
        self.assertNotEqual(narrative(page), narrative(page.replace("- two", "- 2")))

    def test_the_comparison_reads_the_t046_views(self):
        """On the views T046 edits: un-wrapping every '<br/>' is layout, and changing one label or
        note is content."""
        sources = list(T046_VIEWS) + sorted(p.relative_to(ROOT).as_posix()
                                            for p in (ROOT / T046_VIEW_DIR).glob("*.mmd"))
        for source in sources:
            path = ROOT / source
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(view=source):
                unwrapped = re.sub(r"<br\s*/?>", " ", text)
                self.assertEqual(content_changes(text, unwrapped), [])
                d = helpers.parse(text)
                lines = text.splitlines(True)
                if d.rels:
                    r = d.rels[0]
                    lines[r.line - 1] = lines[r.line - 1].replace('"%s"' % r.label, '"%s changed"' % r.label, 1)
                elif d.notes:
                    n = d.notes[0]
                    lines[n.line - 1] = lines[n.line - 1].rstrip("\n") + " changed\n"
                else:
                    e = next(e for e in d.edges if e.label)
                    lines[e.line - 1] = lines[e.line - 1].replace(e.label, e.label + " changed", 1)
                changed = "".join(lines)
                self.assertNotEqual(changed, text)
                self.assertTrue(content_changes(text, changed), "the comparison misses a wording change")


class LayoutOnlyHistoryTest(unittest.TestCase):
    """Plan step 3 and 'Not in this task': TASK-09 changes the views by layout only."""

    @classmethod
    def setUpClass(cls):
        cls.history = has_history()
        cls.commits = task_commits(TASK) if cls.history else []

    def need_history(self):
        if not self.history:
            self.skipTest("no complete git history here (an archive copy or a shallow clone)")

    def view_changes(self):
        """[(commit, subject, status, path)] of the view sources and previews TASK-09 commits change."""
        out = []
        for commit, parent, subject in self.commits:
            for status, path in changed_files(parent, commit):
                if (path.startswith("diagrams/") and path.endswith(".mmd")) or (
                        path.startswith("docs/views/") and path.endswith(".md")):
                    out.append((commit, parent, subject, status, path))
        return out

    def test_t046_changes_only_the_views_it_lists(self):
        self.need_history()
        wrong = ["%s %s: %s %s" % (c[:7], s, st, p) for c, _, s, st, p in self.view_changes()
                 if p.endswith(".mmd") and not (p in T046_VIEWS or (p.startswith(T046_VIEW_DIR)
                                                                     and "/" not in p[len(T046_VIEW_DIR):]))]
        self.assertEqual(wrong, [], "plan write scope: T046 may edit only %s and %s*.mmd"
                         % (", ".join(T046_VIEWS), T046_VIEW_DIR))

    def test_t046_source_edits_change_no_content(self):
        self.need_history()
        problems = []
        for commit, parent, subject, status, path in self.view_changes():
            if not path.endswith(".mmd"):
                continue
            where = "%s %s: %s" % (commit[:7], subject, path)
            if status != "M":
                problems.append("%s: status %s (a layout edit neither adds nor deletes a view)" % (where, status))
                continue
            before, after = file_at(parent, path), file_at(commit, path)
            if before is None or after is None:
                problems.append("%s: git cannot show this file before and after" % where)
                continue
            problems.extend("%s: %s" % (where, x) for x in content_changes(before, after))
        self.assertEqual(problems, [], "plan step 3: T046 edits are layout only; no element, relationship, label "
                         "or note wording may change:\n" + "\n".join(problems))

    def test_t046_preview_edits_keep_the_narrative(self):
        self.need_history()
        problems = []
        for commit, parent, subject, status, path in self.view_changes():
            if not path.endswith(".md"):
                continue
            where = "%s %s: %s" % (commit[:7], subject, path)
            if status != "M":
                problems.append("%s: status %s" % (where, status))
                continue
            before, after = file_at(parent, path), file_at(commit, path)
            if before is None or after is None or narrative(before) != narrative(after):
                problems.append("%s: the page changed outside its Mermaid block" % where)
        self.assertEqual(problems, [], "plan step 3: T046 changes no narrative; a preview changes only in its "
                         "Mermaid copy of the source (G-7):\n" + "\n".join(problems))


if __name__ == "__main__":
    unittest.main()
