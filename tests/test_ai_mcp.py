"""Probe tests for the TASK-07 deliverables outside the views (test-writer, TASK-07 #5).

Plan plans/TASK-07-ai-mcp-review.md writes three things besides the accepted view fixes, and no
module in tests/ read them before this one:

* ``.mcp.json`` (T033, plan step 1; the plan is Security-relevant): every server that a package
  runner (npx) starts is pinned to an exact version, and a secret only ever appears as an
  environment-variable placeholder (CLAUDE.md; assignment.md AI-04 "secrets redacted").
* ``docs/ai-mcp-notes.md`` (plan "Done when"; spec.md US5 scenarios 1 and 2): the sections
  "MCP setup/configuration", "Review findings" and "Limitations encountered" (plan write scope);
  the setup section shows the configuration ``.mcp.json`` holds and names the server and version
  (plan step 1) and links evidence of the tool call (AI-01, AI-04); the findings table has the
  AI-02 columns, IDs AIR-01.. in order (data-model.md section 5), a category (missing /
  bottleneck / SPOF), a severity (High / Medium / Low), a human decision with a reason on every
  row and the resulting change that decision implies (data-model.md section 5, AI-05), at least
  three rows (spec.md SC-006), a rationale per finding (plan step 3), and a review of all five
  core views (plan Goal; data-model.md section 2 paths).
* ``docs/evidence/`` (plan Security line; AI-04): no secret in the configuration, the notes or
  the evidence, and no personal data there either: no absolute home-folder path and no email
  address (review finding SEC-07-04; the human's answer 'Fix it now', log
  20261203T060649Z-human-TASK-07-triage-5). Placeholders such as ``<scratchpad>`` stay allowed.

Each detector is first proven on built fixtures (a passing and a failing case), so a green run
on the repository means the files are clean, not that the check is blind. Fixture secrets are
assembled at run time, so this file holds no secret-shaped literal. Failure messages name the
kind of secret and its line, never the value.

Standard library only (Python 3.8).
"""
import json
import re
import unittest
from urllib.parse import unquote

from tests import helpers

ROOT = helpers.ROOT
MCP_CONFIG = ROOT / ".mcp.json"
NOTES = ROOT / "docs" / "ai-mcp-notes.md"
EVIDENCE = ROOT / "docs" / "evidence"

# plan "Write scope": the sections TASK-07 writes in the notes
SETUP, FINDINGS, LIMITATIONS = "MCP setup/configuration", "Review findings", "Limitations encountered"
# data-model.md section 2: the five core view sources (plan Goal: the review covers all five)
CORE_SOURCES = (
    "diagrams/c4/c1-context.mmd",
    "diagrams/c4/c2-container.mmd",
    "diagrams/c4/c3-component-device-control.mmd",
    "diagrams/sequence/seq-switch-on-light.mmd",
    "diagrams/deployment/deployment.mmd",
)
# assignment.md AI-02 acceptance criteria: the findings table's columns
COLUMNS = ("ID", "Finding", "Category", "Severity", "Decision", "Resulting change")
CATEGORIES = ("missing", "bottleneck", "spof")  # AI-02
SEVERITIES = ("high", "medium", "low")  # data-model.md section 5
DECISIONS = ("accepted", "rejected", "deferred")  # data-model.md section 5
DEFERRED_CHANGE = "none (deferred)"  # data-model.md section 5
MIN_FINDINGS = 3  # spec.md SC-006
MIN_REASON_WORDS = 3  # "each with a reason" (data-model.md section 5): a few words, not a bare verdict

# ------------------------------------------------------------------ .mcp.json rules
RUNNERS = ("npx", "bunx", "pnpx")  # package runners whose package argument carries the version
RUNNER_FLAGS = ("-y", "--yes", "-q", "--quiet", "--no-install", "--prefer-offline")
_PINNED = re.compile(r"^(?:@[a-z0-9][a-z0-9._-]*/)?[a-z0-9][a-z0-9._-]*"
                     r"@(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?)$")
_PLACEHOLDER = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*\}")
_SECRET_NAME = re.compile(r"(?i)token|secret|passw(?:or)?d|api[_-]?key|apikey|auth|credential|cookie"
                          r"|private[_-]?key")
_AUTH_SCHEME = re.compile(r"(?i)^\s*(?:Bearer|Basic|Token)\s+")

# ------------------------------------------------------------------ secret detector
SECRET_PATTERNS = (
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key id", re.compile(r"(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Z0-9])")),
    ("GitHub token", re.compile(r"(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("npm token", re.compile(r"(?<![A-Za-z0-9])npm_[A-Za-z0-9]{36}(?![A-Za-z0-9])")),
    ("Slack token", re.compile(r"(?<![A-Za-z0-9])xox[abposr]-[A-Za-z0-9-]{10,}")),
    ("sk- API key", re.compile(r"(?<![A-Za-z0-9-])sk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}")),
    ("Google API key", re.compile(r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}")),
    ("JSON Web Token", re.compile(r"(?<![A-Za-z0-9_-])eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}"
                                  r"\.[A-Za-z0-9_-]{10,}")),
    ("npm auth setting", re.compile(r"_auth(?:Token)?\s*[=:]\s*[\"']?(?!\$\{)[A-Za-z0-9+/=_-]{8,}")),
    ("bearer credential", re.compile(r"(?i)\bBearer\s+(?!\$\{)[A-Za-z0-9._~+/-]{20,}")),
    ("credentials in a URL", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@\"'<>]+:[^/\s@\"'<>]+@[^\s/\"'<>]+")),
)


def secret_findings(text):
    """[(line number, kind)] for every secret-shaped string in text."""
    out = []
    for no, line in enumerate(text.splitlines(), 1):
        for kind, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                out.append((no, kind))
    return out


# ------------------------------------------------------------------ personal-data detector (SEC-07-04)
# Absolute paths that name the user's home folder (also in the dashed form Claude Code gives a
# project's scratch folder) or the macOS per-user temp folder, and email addresses. A name segment
# must be a literal name: a placeholder such as <scratchpad>, <name>, ${USER} or $HOME never matches.
_NOT_AFTER_PATH_CHAR = r"(?<![A-Za-z0-9._-])"
PERSONAL_DATA_PATTERNS = (
    ("home-folder path", re.compile(_NOT_AFTER_PATH_CHAR + r"/(?:Users|home)/[A-Za-z0-9._-]+/")),
    ("macOS per-user temp folder", re.compile(_NOT_AFTER_PATH_CHAR + r"(?:/private)?/var/folders/[A-Za-z0-9._+-]+/")),
    ("encoded home-folder path", re.compile(r"(?<![A-Za-z0-9])-Users-[A-Za-z0-9._]+-")),
    ("email address", re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*"
                                 r"\.[A-Za-z]{2,}(?![A-Za-z0-9-])")),
)


def personal_data_findings(text):
    """[(line number, kind)] for every home-folder path or email address in text."""
    out = []
    for no, line in enumerate(text.splitlines(), 1):
        for kind, pattern in PERSONAL_DATA_PATTERNS:
            if pattern.search(line):
                out.append((no, kind))
    return out


def runner_packages(server):
    """The package arguments of a server started by a package runner, or None for other servers."""
    command = str(server.get("command", "")).strip()
    if command.rsplit("/", 1)[-1] not in RUNNERS:
        return None
    args = [str(a) for a in server.get("args", [])]
    out, i = [], 0
    while i < len(args):
        a = args[i]
        if a in ("-p", "--package"):
            if i + 1 < len(args):
                out.append(args[i + 1])
            i += 2
            continue
        if a.startswith("--package="):
            out.append(a.split("=", 1)[1])
        elif not a.startswith("-"):
            out.append(a)  # the package to run; what follows are its own arguments
            break
        i += 1
    return out


def pinned_version(package):
    """The exact version a package argument pins ('@scope/name@1.2.3' -> '1.2.3'), or None."""
    m = _PINNED.match(package)
    return m.group(1) if m else None


def _secret_value_problem(value):
    """Why a value under a secret-like name is not a placeholder, or None."""
    rest = _PLACEHOLDER.sub("", _AUTH_SCHEME.sub("", str(value)))
    if re.search(r"[A-Za-z0-9]", rest):
        return "holds a literal value, not only ${VAR} placeholders"
    return None


def config_secret_problems(config):
    """Problems with secrets in a parsed .mcp.json; [] when every secret is a placeholder."""
    problems = []
    servers = config.get("mcpServers", {}) if isinstance(config, dict) else {}
    for name, server in servers.items():
        if not isinstance(server, dict):
            continue
        for field in ("env", "headers"):
            for key, value in (server.get(field) or {}).items():
                if _SECRET_NAME.search(key):
                    why = _secret_value_problem(value)
                    if why:
                        problems.append("server %r %s %r %s" % (name, field, key, why))
        args = [str(a) for a in server.get("args", [])]
        for i, a in enumerate(args):
            flag, eq, value = a.partition("=")
            if not flag.startswith("-") or not _SECRET_NAME.search(flag):
                continue
            if not eq:
                value = args[i + 1] if i + 1 < len(args) else ""
            why = _secret_value_problem(value)
            if why:
                problems.append("server %r argument %r %s" % (name, flag, why))
    return problems


# ------------------------------------------------------------------ Markdown reading
_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*(\S*)")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^\s)>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
_FIELD = re.compile(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*:\s*(.*?)\s*$")


def _closes(line, fence):
    return re.match(r"^ {0,3}%s+\s*$" % re.escape(fence[0]), line) is not None and \
        len(line.strip()) >= len(fence)


def blocks(lines, level):
    """[(heading, lines)] for each heading of exactly `level` '#' outside fenced code. A heading
    of a lower level (fewer '#') ends the block; deeper headings stay inside it."""
    out, fence, current = [], None, None
    for line in lines:
        if fence is not None:
            if _closes(line, fence):
                fence = None
        else:
            m = _FENCE_OPEN.match(line)
            if m:
                fence = m.group(1)
            else:
                h = _HEADING.match(line)
                if h and len(h.group(1)) <= level:
                    current = (h.group(2), []) if len(h.group(1)) == level else None
                    if current is not None:
                        out.append(current)
                    continue
        if current is not None:
            current[1].append(line)
    return out


def prose(lines):
    """The lines outside fenced code blocks."""
    out, fence = [], None
    for line in lines:
        if fence is not None:
            if _closes(line, fence):
                fence = None
            continue
        m = _FENCE_OPEN.match(line)
        if m:
            fence = m.group(1)
            continue
        out.append(line)
    return out


def code_blocks(lines):
    """[(language, body)] of the fenced code blocks; an unclosed fence yields nothing."""
    out, fence, lang, body = [], None, "", []
    for line in lines:
        if fence is not None:
            if _closes(line, fence):
                out.append((lang, "\n".join(body)))
                fence = None
            else:
                body.append(line)
            continue
        m = _FENCE_OPEN.match(line)
        if m:
            fence, lang, body = m.group(1), m.group(2).lower(), []
    return out


def row_cells(line):
    s = line.strip()
    if len(s) < 2 or not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s[1:-1])]


def findings_table(lines):
    """(header, [(line, cells)]) of the first table whose header has an 'ID' column, or (None, [])."""
    text = prose(lines)
    for i in range(len(text) - 1):
        header, sep = row_cells(text[i]), row_cells(text[i + 1])
        if not header or not sep or not any(plain(h).lower() == "id" for h in header):
            continue
        if not all(re.fullmatch(r":?-{3,}:?", c) for c in sep):
            continue
        rows = []
        for line in text[i + 2:]:
            cells = row_cells(line)
            if cells is None:
                break
            rows.append((line, cells))
        return [plain(h) for h in header], rows
    return None, []


def plain(cell):
    """A cell's text without Markdown emphasis and code backticks."""
    return re.sub(r"\*\*|__|`", "", cell).strip()


def decision_of(cell):
    """(decision word, reason text) of a Decision cell, or (None, text)."""
    text = plain(cell)
    m = re.match(r"^(%s)\b(.*)$" % "|".join(DECISIONS), text, re.I | re.S)
    if not m:
        return None, text
    return m.group(1).lower(), m.group(2)


def fields(lines):
    """{'Field name': value} of the '- **Field name**: value' bullets of a block."""
    out = {}
    for line in prose(lines):
        m = _FIELD.match(line)
        if m:
            out.setdefault(m.group(1).strip(), m.group(2))
    return out


def link_targets(lines):
    """The relative link targets (anchors and URLs with a scheme left out) of prose lines."""
    out = []
    for line in prose(lines):
        for target in _LINK.findall(line):
            if target.startswith("#") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
                continue
            out.append(unquote(target.split("#", 1)[0]))
    return out


# ====================================================================== detector fixtures
def _built_secrets():
    """One sample per detector kind, assembled at run time (no secret-shaped literal in this file)."""
    return {
        "private key block": "-----BEGIN " + "RSA PRIVATE" + " KEY-----",
        "AWS access key id": "key AK" + "IA" + "Q" * 16 + " end",
        "GitHub token": "token gh" + "p_" + "a1" * 18,
        "npm token": "np" + "m_" + "b2" * 18,
        "Slack token": "xo" + "xb-" + "1234567890-abcdef",
        "sk- API key": "key s" + "k-" + "ant-" + "c3" * 12,
        "Google API key": "AI" + "za" + "d" * 35,
        "JSON Web Token": "e" + "yJ" + "h" * 12 + ".e" + "yJ" + "p" * 12 + "." + "s" * 12,
        "npm auth setting": "//registry.example/:_auth" + "Token=" + "e" * 20,
        "bearer credential": "Authorization: Bear" + "er " + "f" * 24,
        "credentials in a URL": "https://" + "user:" + "pw" + "@example.com/x",
    }


CLEAN_SAMPLES = (
    "integrity sha512-CcJV+IcW5YSUj55wfoKFGYtjazzKHJGgxbp4j84x53uzC25BBhYeRSkRbw7k6gcILE83bBz98pUUay6R+8jH6A==",
    "HTTPS POST command {deviceId, state: ON} with JWT bearer token and idempotency key",
    '"env": {"GITHUB_TOKEN": "${GITHUB_TOKEN}"}',
    "Authorization: Bearer ${API_TOKEN}",
    '<svg xmlns="http://www.w3.org/2000/svg" style="mask-image: url(#a)">',
    "branch task/TASK-07-ai-mcp-review-and-more-words-here",
    "npx -y @peng-shawn/mermaid-mcp-server@0.3.0",
)


def _built_personal_data():
    """(kind, sample) per personal-data form, with a made-up name, assembled at run time."""
    name = "alex"
    return (
        ("home-folder path", "/Us" + "ers/" + name + "/workspace/repo/docs"),
        ("home-folder path", "cwd `/ho" + "me/" + name + "/.npm/_npx`"),
        ("macOS per-user temp folder", "/private" + "/var/fol" + "ders/" + "xy/abc123def/T/out.svg"),
        ("macOS per-user temp folder", "/var/fol" + "ders/" + "xy/abc123def/T/"),
        ("encoded home-folder path", "/private/tmp/claude-501/-Us" + "ers-" + name + "-workspace-repo/scratchpad"),
        ("email address", "Author: " + name + "." + "doe" + "@" + "example" + ".com"),
    )


CLEAN_PERSONAL_SAMPLES = (
    "`<scratchpad>/mcp-out/c1-context.svg`",
    '"folder": "<scratchpad>/mcp-out"',
    "/Users/<name>/workspace and /home/${USER}/.npm and $HOME/.cache",
    "~/.cache/puppeteer",
    "homes/{homeId}/devices/{deviceId}/state",
    "https://example.com/home/index/",
    "npx -y @peng-shawn/mermaid-mcp-server@0.3.0 with mermaid@12.4.1",
    "font-size:16px;fill:#333;}@keyframes edge-animation-frame",
    "Co-Authored-By: a model, the trailer quoted without its address",
)


class DetectorFixtureTest(unittest.TestCase):
    """The detectors themselves, on passing and failing fixtures."""

    def test_secret_detector_finds_each_kind(self):
        for kind, sample in _built_secrets().items():
            with self.subTest(kind=kind):
                self.assertIn(kind, [k for _, k in secret_findings(sample)])

    def test_secret_detector_passes_clean_text(self):
        for sample in CLEAN_SAMPLES:
            with self.subTest(sample=sample[:40]):
                self.assertEqual(secret_findings(sample), [])

    def test_sec_07_04_personal_data_detector_finds_each_kind(self):
        for kind, sample in _built_personal_data():
            with self.subTest(kind=kind, sample=sample[:12]):
                self.assertIn(kind, [k for _, k in personal_data_findings(sample)])

    def test_sec_07_04_personal_data_detector_passes_clean_text_and_placeholders(self):
        for sample in CLEAN_PERSONAL_SAMPLES + CLEAN_SAMPLES:
            with self.subTest(sample=sample[:40]):
                self.assertEqual(personal_data_findings(sample), [])

    def test_pin_reader(self):
        good = {"@scope/pkg@1.2.3": "1.2.3", "pkg@0.3.0": "0.3.0", "pkg@1.0.0-beta.1": "1.0.0-beta.1"}
        for package, version in good.items():
            with self.subTest(package=package):
                self.assertEqual(pinned_version(package), version)
        for package in ("pkg", "pkg@latest", "@scope/pkg", "@scope/pkg@^1.2.3", "pkg@~1.2.3", "pkg@1.2",
                        "pkg@1.x", "pkg@>=1.0.0"):
            with self.subTest(package=package):
                self.assertIsNone(pinned_version(package))

    def test_runner_packages(self):
        self.assertEqual(runner_packages({"command": "npx", "args": ["-y", "a@1.0.0", "--flag"]}), ["a@1.0.0"])
        self.assertEqual(runner_packages({"command": "npx", "args": ["-p", "a@1.0.0", "cmd"]}),
                         ["a@1.0.0", "cmd"])
        self.assertIsNone(runner_packages({"command": "node", "args": ["server.js"]}))

    def test_config_secret_reader(self):
        bad = {"mcpServers": {"s": {"command": "npx", "args": ["-y", "a@1.0.0", "--api-key", "abc123def456"],
                                    "env": {"API_KEY": "abc123def456"},
                                    "headers": {"Authorization": "Bearer abc123def456"}}}}
        self.assertEqual(len(config_secret_problems(bad)), 3)
        good = {"mcpServers": {"s": {"command": "npx", "args": ["-y", "a@1.0.0", "--api-key=${API_KEY}"],
                                     "env": {"API_KEY": "${API_KEY}", "LOG_LEVEL": "info"},
                                     "headers": {"Authorization": "Bearer ${TOKEN}"}}}}
        self.assertEqual(config_secret_problems(good), [])


# ====================================================================== .mcp.json
class McpConfigTest(unittest.TestCase):
    """T033 / plan step 1 and the plan's Security line, on the committed .mcp.json."""

    def config(self):
        self.assertTrue(MCP_CONFIG.is_file(), "T033: .mcp.json does not exist")
        try:
            data = json.loads(MCP_CONFIG.read_text(encoding="utf-8"))
        except ValueError as exc:
            self.fail(".mcp.json is not valid JSON: %s" % exc)
        servers = data.get("mcpServers") if isinstance(data, dict) else None
        self.assertIsInstance(servers, dict, ".mcp.json needs an 'mcpServers' object")
        self.assertTrue(servers, "T033: .mcp.json configures no MCP server")
        return data

    def test_t033_every_runner_package_is_pinned_to_an_exact_version(self):
        """Plan step 1: the server is configured at a pinned version, so every package a runner
        (npx) starts names an exact version, never a range or a dist-tag."""
        pinned = []
        for name, server in self.config()["mcpServers"].items():
            packages = runner_packages(server) if isinstance(server, dict) else None
            if packages is None:
                continue
            with self.subTest(server=name):
                self.assertTrue(packages, "server %r runs %s with no package argument"
                                % (name, server.get("command")))
                for package in packages:
                    self.assertIsNotNone(pinned_version(package), "server %r: package %r is not pinned to "
                                         "an exact version (name@X.Y.Z)" % (name, package))
                    pinned.append(package)
        self.assertTrue(pinned, "plan step 1: no server in .mcp.json names an exact package version")

    def test_t033_secrets_are_environment_variable_placeholders(self):
        """CLAUDE.md and AI-04: a secret in env, headers or arguments is a ${VAR} placeholder only."""
        problems = config_secret_problems(self.config())
        self.assertEqual(problems, [], "secrets in .mcp.json:\n" + "\n".join(problems))


# ====================================================================== notes
class AiMcpNotesTest(unittest.TestCase):
    """Plan 'Done when', spec.md US5, AI-01, AI-02, AI-04, AI-05, data-model.md section 5."""

    def notes(self):
        self.assertTrue(NOTES.is_file(), "docs/ai-mcp-notes.md does not exist (T033)")
        return NOTES.read_text(encoding="utf-8").splitlines()

    def section(self, name):
        found = [lines for heading, lines in blocks(self.notes(), 2) if heading.lower() == name.lower()]
        self.assertTrue(found, "docs/ai-mcp-notes.md has no '## %s' section" % name)
        return found[0]

    def table(self):
        header, rows = findings_table(self.section(FINDINGS))
        self.assertIsNotNone(header, "'## %s' has no findings table with an 'ID' column" % FINDINGS)
        return header, rows

    def column(self, header, name):
        names = [h.lower() for h in header]
        self.assertIn(name.lower(), names, "the findings table has no %r column" % name)
        return names.index(name.lower())

    def rows(self):
        """[(finding id, {lower-case column name: cell})] for every table row."""
        header, rows = self.table()
        out = []
        for line, cells in rows:
            self.assertEqual(len(cells), len(header), "findings row has %d cells, the header %d: %s"
                             % (len(cells), len(header), line.strip()[:80]))
            out.append((plain(cells[self.column(header, "ID")]),
                        dict(zip([h.lower() for h in header], cells))))
        return out

    def details(self):
        """{finding id: fields} of the '### AIR-nn ...' blocks of the findings section."""
        out = {}
        for heading, lines in blocks(self.section(FINDINGS), 3):
            m = re.match(r"^(AIR-\d{2,})\b", heading)
            if m:
                out[m.group(1)] = fields(lines)
        return out

    # ----------------------------------------------------------------- sections and setup
    def test_notes_have_the_task_07_sections(self):
        """Plan write scope: 'MCP setup/configuration', 'Review findings', 'Limitations encountered'."""
        for name in (SETUP, FINDINGS, LIMITATIONS):
            with self.subTest(section=name):
                self.assertTrue([ln for ln in self.section(name) if ln.strip()],
                                "the '## %s' section is empty" % name)

    def test_us5_setup_shows_the_committed_configuration(self):
        """US5 scenario 1 and AI-04: the setup section shows how the connection is configured, as
        a JSON block equal to the committed .mcp.json."""
        self.assertTrue(MCP_CONFIG.is_file(), "T033: .mcp.json does not exist")
        committed = json.loads(MCP_CONFIG.read_text(encoding="utf-8"))
        shown = []
        for lang, body in code_blocks(self.section(SETUP)):
            if lang in ("json", "jsonc"):
                try:
                    shown.append(json.loads(body))
                except ValueError:
                    continue
        self.assertTrue(shown, "'## %s' shows no JSON configuration block" % SETUP)
        self.assertIn(committed, shown, "the configuration shown in '## %s' differs from .mcp.json" % SETUP)

    def test_t033_setup_names_the_pinned_server_and_version(self):
        """Plan step 1: the notes record the server name and version that .mcp.json pins."""
        self.assertTrue(MCP_CONFIG.is_file(), "T033: .mcp.json does not exist")
        servers = json.loads(MCP_CONFIG.read_text(encoding="utf-8")).get("mcpServers", {})
        text = "\n".join(prose(self.section(SETUP)))
        checked = 0
        for name, server in servers.items():
            for package in runner_packages(server) or []:
                version = pinned_version(package)
                if version is None:
                    continue
                checked += 1
                with self.subTest(package=package):
                    self.assertIn(package[:-(len(version) + 1)], text,
                                  "'## %s' does not name the package %r" % (SETUP, package))
                    self.assertIn(version, text, "'## %s' does not name version %s" % (SETUP, version))
        self.assertTrue(checked, "no pinned server package in .mcp.json to look for in the notes")

    def test_us5_setup_links_evidence_of_a_tool_call(self):
        """US5 scenario 1, AI-01, AI-04, plan 'Done when': the setup section links evidence of a
        real tool call: a non-empty file under docs/evidence/."""
        evidence = []
        for target in link_targets(self.section(SETUP)):
            path = (NOTES.parent / target).resolve()
            if EVIDENCE.resolve() in path.parents and path.is_file() and path.stat().st_size:
                evidence.append(path)
        self.assertTrue(evidence, "'## %s' links no non-empty file under docs/evidence/" % SETUP)

    def test_every_relative_link_in_the_notes_resolves(self):
        """The notes' relative links (evidence, .mcp.json) point at files that exist."""
        broken = [t for t in link_targets(self.notes()) if not (NOTES.parent / t).exists()]
        self.assertEqual(broken, [], "broken relative links in docs/ai-mcp-notes.md")

    def test_limitations_section_lists_items(self):
        """Plan 'Not in this task' and spec.md Edge Cases: limitations are recorded as items."""
        bullets = [ln for ln in prose(self.section(LIMITATIONS)) if re.match(r"^\s*[-*+]\s+\S", ln)]
        self.assertTrue(bullets, "'## %s' lists no items" % LIMITATIONS)

    # ----------------------------------------------------------------- findings table (AI-02)
    def test_ai_02_table_has_the_required_columns(self):
        header, _ = self.table()
        missing = [c for c in COLUMNS if c.lower() not in [h.lower() for h in header]]
        self.assertEqual(missing, [], "AI-02: the findings table lacks columns")

    def test_sc_006_at_least_three_findings(self):
        self.assertGreaterEqual(len(self.rows()), MIN_FINDINGS, "SC-006: at least 3 review findings")

    def test_data_model_5_ids_run_from_air_01_in_order(self):
        ids = [i for i, _ in self.rows()]
        self.assertEqual(ids, ["AIR-%02d" % n for n in range(1, len(ids) + 1)],
                         "data-model section 5: finding IDs are AIR-01, AIR-02, ... in order")

    def test_ai_02_every_finding_has_a_category(self):
        for fid, row in self.rows():
            with self.subTest(finding=fid):
                self.assertIn(plain(row["category"]).lower(), CATEGORIES,
                              "AI-02: %s category %r is not missing, bottleneck or SPOF" % (fid, row["category"]))

    def test_data_model_5_every_finding_has_a_severity(self):
        for fid, row in self.rows():
            with self.subTest(finding=fid):
                self.assertIn(plain(row["severity"]).lower(), SEVERITIES,
                              "data-model 5: %s severity %r is not High, Medium or Low" % (fid, row["severity"]))

    def test_ai_05_every_row_has_the_human_decision_with_a_reason(self):
        """Plan 'Done when', AI-02, AI-05, data-model section 5: accepted, rejected or deferred,
        each with a reason; no row is left 'TODO: human'."""
        for fid, row in self.rows():
            with self.subTest(finding=fid):
                cell = row["decision"]
                self.assertNotIn("TODO", cell, "%s still waits for the human's decision" % fid)
                decision, reason = decision_of(cell)
                self.assertIsNotNone(decision, "%s decision %r is not accepted, rejected or deferred"
                                     % (fid, plain(cell)[:40]))
                self.assertGreaterEqual(len(re.findall(r"[A-Za-z]{2,}", reason)), MIN_REASON_WORDS,
                                        "%s: the %s decision gives no reason" % (fid, decision))

    def test_data_model_5_resulting_change_follows_the_decision(self):
        """data-model section 5: a deferred row's resulting change is 'none (deferred)'; AI-02 and
        US5 scenario 2: an accepted row names its resulting change."""
        for fid, row in self.rows():
            decision, _ = decision_of(row["decision"])
            change = plain(row["resulting change"])
            with self.subTest(finding=fid, decision=decision):
                self.assertTrue(change, "%s has no resulting change" % fid)
                self.assertNotIn("TODO", change, "%s resulting change is still a TODO" % fid)
                if decision == "deferred":
                    self.assertEqual(change.lower(), DEFERRED_CHANGE,
                                     "%s is deferred, so its resulting change is %r" % (fid, DEFERRED_CHANGE))
                elif decision == "accepted":
                    self.assertFalse(change.lower().startswith("none"),
                                     "%s is accepted but names no resulting change" % fid)

    def test_plan_step_3_every_finding_has_a_rationale(self):
        """Plan step 3: each finding records its rationale (a table column or its '### AIR-nn' block)."""
        header, _ = self.table()
        has_column = "rationale" in [h.lower() for h in header]
        details = self.details()
        for fid, row in self.rows():
            with self.subTest(finding=fid):
                text = plain(row["rationale"]) if has_column else details.get(fid, {}).get("Rationale", "")
                self.assertTrue(text.strip() and "TODO" not in text, "%s records no rationale" % fid)

    def test_detail_blocks_agree_with_the_table(self):
        """A finding's '### AIR-nn' block, where it states them, gives the table's category,
        severity and human decision (AI-05: one record of what was accepted, deferred or rejected)."""
        details = self.details()
        rows = dict(self.rows())
        self.assertEqual(sorted(set(details) - set(rows)), [], "'### AIR-nn' blocks without a table row")
        for fid, row in rows.items():
            block = details.get(fid, {})
            with self.subTest(finding=fid):
                pair = block.get("Category, severity")
                if pair is not None:
                    got = [p.strip().rstrip(".").lower() for p in pair.split(",")]
                    self.assertEqual(got, [plain(row["category"]).lower(), plain(row["severity"]).lower()],
                                     "%s block says %r, the table %s, %s"
                                     % (fid, pair, row["category"], row["severity"]))
                human = block.get("Human decision")
                if human is not None:
                    self.assertNotIn("TODO", human, "%s block still waits for the human's decision" % fid)
                    self.assertEqual(decision_of(human)[0], decision_of(row["decision"])[0],
                                     "%s block's human decision differs from the table's" % fid)

    def test_plan_goal_review_covers_the_five_core_views(self):
        """Plan Goal: the AI reviews all five core views; the findings section names their sources."""
        text = "\n".join(self.section(FINDINGS))
        missing = [p for p in CORE_SOURCES if p not in text]
        self.assertEqual(missing, [], "'## %s' does not name these reviewed sources" % FINDINGS)


# ====================================================================== secrets
class NoSecretsTest(unittest.TestCase):
    """Plan Security line and AI-04 ('secrets redacted'): .mcp.json, the notes and docs/evidence/."""

    def _scan(self, detector):
        paths = [p for p in (MCP_CONFIG, NOTES) if p.is_file()]
        if EVIDENCE.is_dir():
            paths += sorted(p for p in EVIDENCE.rglob("*") if p.is_file())
        self.assertTrue(paths, "nothing to scan: .mcp.json, the notes and docs/evidence/ are missing")
        found = []
        for path in paths:
            text = path.read_text(encoding="utf-8", errors="replace")
            for no, kind in detector(text):
                found.append("%s line %d: %s" % (path.relative_to(ROOT), no, kind))
        return found

    def test_no_secret_in_the_mcp_config_notes_or_evidence(self):
        found = self._scan(secret_findings)
        self.assertEqual(found, [], "secret-shaped strings (redact them):\n" + "\n".join(found))

    def test_sec_07_04_no_home_path_or_email_in_the_mcp_config_notes_or_evidence(self):
        found = self._scan(personal_data_findings)
        self.assertEqual(found, [], "personal data (shorten to a placeholder such as <scratchpad>):\n"
                         + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
