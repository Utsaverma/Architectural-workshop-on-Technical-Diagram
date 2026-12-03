"""Checks for the accepted AI review findings of TASK-07 and for the review fixes of triage 3.

Plan plans/TASK-07-ai-mcp-review.md, step 5a (human, log 20261202T090310Z-human-TASK-07-triage-3).

* ``AcceptedFindingsTest`` holds the 26 T036 checks: one or more per accepted row of
  docs/ai-mcp-notes.md "Review findings" (AIR-02..AIR-12, AIR-14, AIR-15) and three on the
  decisions table (AI-02, AI-05, data-model.md section 5). In T036 they ran as a scratch module
  outside the repository; FND-07-02 moved them here, so the gate re-runs them. Their names and
  assertions follow the table in docs/evidence/TASK-07-t036-fixes.md "Check-first".
* ``TriageThreeFixesTest`` holds one regression check or more per finding fixed at triage 3
  (FND-07-01, 03, 04, 05, 06, 07, 08, 09, 10 and SEC-07-01, 02, 03).
* ``SignoffTenReworkTest`` holds the checks of the rework the human asked for at the sign-off
  (log 20261203T073356Z-human-TASK-07-signoff-10): the optional FND-07-06 label on Timeout &
  Retry Handler -> Command Tracker covers both overdue cases and fits between its two boxes, and
  every commit id that the notes, docs/evidence/ and the plan's Evidence cite is on the branch
  (an id from before a rebase may stay only in the plan's map, next to the current id of the
  same patch). The commit-id checks read the git history and skip where there is none (an
  archive copy or a shallow clone).

Sources are parsed with tests/helpers.py (research.md R-04), never the rendered SVG. The module
needs nothing else from tests/, so it also runs on an older checkout of the lane (the red run).

Standard library only (Python 3.8).
"""
import re
import subprocess
import unittest
from pathlib import Path

from tests import helpers

ROOT = helpers.ROOT
NOTES = "docs/ai-mcp-notes.md"
T036_EVIDENCE = "docs/evidence/TASK-07-t036-fixes.md"
PLAN = "plans/TASK-07-ai-mcp-review.md"
OVERVIEW = "docs/architecture.md"

C2 = "diagrams/c4/c2-container.mmd"
C3 = "diagrams/c4/c3-component-device-control.mmd"
SEQ = "diagrams/sequence/seq-switch-on-light.mmd"
DEP = "diagrams/deployment/deployment.mmd"
C2_PREVIEW = "docs/views/c4/c2-container.md"
C3_PREVIEW = "docs/views/c4/c3-component-device-control.md"
SEQ_PREVIEW = "docs/views/sequence/seq-switch-on-light.md"
DEP_PREVIEW = "docs/views/deployment/deployment.md"

# The human's answer on the findings (step 4) and the triage of the T036 review (step 5a).
DECISION_LOG = "20261202T060256Z-human-TASK-07-blocker-2"
DECISION_RECORDED = "2026-12-02T06:02:56Z"
DECISION_OPTION = "'AI's recommendation (Recommended)'"
TRIAGE_LOG = "20261202T090310Z-human-TASK-07-triage-3"
MCP_GO_AHEAD_LOG = "20261202T045949Z-human-mcp-go-ahead"

DEFERRED = ("AIR-01", "AIR-13")
DEFERRED_CHANGE = "none (deferred)"
# FND-07-10: no C2 narrative bullet longer than the longest one before T036 (the FC-01 control
# bullet, 515 characters at commit b0f6c92). Constitution V asks for a short narrative.
C2_BULLET_MAX = 515

# The rework at the sign-off (human, chat, recorded 2026-12-03T07:33:56Z).
SIGNOFF_LOG = "20261203T073356Z-human-TASK-07-signoff-10"
EVIDENCE_DIR = "docs/evidence"
# FND-07-06 label fit: Timeout & Retry Handler and Command Tracker sit side by side in the C3
# layout, two c4ShapeMargin apart, and the pinned renderer draws their label in that gap. The
# 12 px label font measures about 6.5 px per character (tests/test_c2_container.py
# LABEL_CHAR_WIDTH), so a label line of gap / 6.5 characters or fewer stays clear of both boxes.
LABEL_CHAR_WIDTH = 6.5
DEFAULT_SHAPE_MARGIN = 50  # the renderer's default when the front matter does not set it
# A commit id as these files cite it: 7 to 40 lower-case hex digits, either in backticks of
# their own (`2339363`: an id can be all digits) or, anywhere else, with a letter and a digit (so
# plain numbers, such as the timestamps in the MCP transcript, and words like 'defaced' are not
# read as ids). An all-digit id inside a longer code span is not found.
_HEX_TOKEN = re.compile(r"\b[0-9a-f]{7,40}\b")
# The plan's map of rebased ids: a table whose header has 'Current id' and 'Earlier ids'.
MAP_CURRENT, MAP_EARLIER = "current id", "earlier ids"

_BR = re.compile(r"<br\s*/?>", re.I)
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_FIELD = re.compile(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*:\s*(.*?)\s*$")


# ====================================================================== reading
def read(rel):
    path = ROOT / rel
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def flat(text):
    """Label text with every <br> read as a space and runs of spaces collapsed."""
    return re.sub(r"\s+", " ", _BR.sub(" ", text or "")).strip()


def prose_lines(text):
    """The lines outside fenced code blocks."""
    out, fence = [], None
    for line in text.splitlines():
        m = _FENCE.match(line)
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        out.append(line)
    return out


def section(text, heading, level=2):
    """The prose lines under '<level #> heading' up to the next heading of that level or higher."""
    out, inside = [], False
    for line in prose_lines(text):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m and len(m.group(1)) <= level:
            inside = len(m.group(1)) == level and m.group(2).strip().lower() == heading.lower()
            continue
        if inside:
            out.append(line)
    return out


def bullets(lines):
    """The '- ' bullets of the lines, continuation lines joined, emphasis markers removed."""
    out, open_item = [], False
    for line in lines:
        if re.match(r"^[-*]\s+\S", line):
            out.append(line[2:].strip())
            open_item = True
        elif open_item and line.startswith((" ", "\t")) and line.strip():
            out[-1] += " " + line.strip()
        else:
            open_item = False
    return [re.sub(r"\*\*", "", b) for b in out]


def narrative(rel):
    return bullets(section(read(rel), "Narrative"))


def bullet(items, key):
    """The first bullet that starts with key (case-insensitive), or ''."""
    return next((b for b in items if b.lower().startswith(key.lower())), "")


def table_rows(lines):
    """{finding id: {lower-case column: cell}} of the first table with an 'ID' column."""
    rows, header = {}, None
    for line in lines:
        s = line.strip()
        if not (s.startswith("|") and s.endswith("|")):
            if header is not None and rows:
                break
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", s[1:-1])]
        if header is None:
            if any(c.strip("*` ").lower() == "id" for c in cells):
                header = [c.strip("*` ").lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        row = dict(zip(header, cells))
        rows[row.get("id", "").strip("*` ")] = row
    return rows


def detail_blocks(lines):
    """{finding id: {field: value}} of the '### AIR-nn ...' blocks."""
    out, current = {}, None
    for line in lines:
        m = re.match(r"^###\s+(AIR-\d{2,})\b", line)
        if m:
            current = out.setdefault(m.group(1), {})
            continue
        if line.startswith("### "):
            current = None
            continue
        f = _FIELD.match(line)
        if f and current is not None:
            current.setdefault(f.group(1).strip(), f.group(2))
    return out


def plan_evidence():
    return "\n".join(section(read(PLAN), "Evidence"))


# ====================================================================== git (sign-off rework)
def _git(args, stdin=None):
    """git's standard output in the repository root, or None when git is missing or fails."""
    try:
        done = subprocess.run(["git", "-C", str(ROOT)] + list(args), input=stdin, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, universal_newlines=True, timeout=60, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def branch_commits():
    """The full ids of every commit reachable from HEAD, or None where this checkout has no
    complete git history of its own (no git, an archive copy, a shallow clone)."""
    top = _git(["rev-parse", "--show-toplevel"])
    if top is None or Path(top.strip()).resolve() != ROOT.resolve():
        return None
    if (_git(["rev-parse", "--is-shallow-repository"]) or "").strip() != "false":
        return None
    out = _git(["rev-list", "HEAD"])
    return set(out.split()) if out else None


def commit_ids(text):
    """[(line number, token)] of the commit-id tokens in text."""
    out = []
    for no, line in enumerate(text.splitlines(), 1):
        for m in _HEX_TOKEN.finditer(line):
            tok = m.group(0)
            ticked = line[m.start() - 1:m.start()] == "`" and line[m.end():m.end() + 1] == "`"
            if ticked or (re.search(r"[a-f]", tok) and re.search(r"\d", tok)):
                out.append((no, tok))
    return out


def resolve_commit(token):
    """The full id of the commit token names in this repository's objects, or None."""
    out = _git(["rev-parse", "--verify", "--quiet", token + "^{commit}"])
    return out.strip() if out else None


def patch_ids(full_ids):
    """{full commit id: stable patch id} for the given commits (git patch-id --stable)."""
    if not full_ids:
        return {}
    shown = _git(["show", "--no-color", "--no-ext-diff"] + sorted(full_ids))
    out = _git(["patch-id", "--stable"], stdin=shown) if shown else None
    pairs = (line.split() for line in (out or "").splitlines())
    return {c: p for p, c in (x for x in pairs if len(x) == 2)}


def id_map_rows(lines):
    """[(line number, current id cell, earlier ids cell)] of the plan's map table, and the set of
    line numbers (1-based, within lines) that the table occupies."""
    rows, header, taken = [], None, set()
    for no, line in enumerate(lines, 1):
        s = line.strip()
        if not (s.startswith("|") and s.endswith("|")):
            header = None
            continue
        cells = [c.strip().strip("*` ").lower() for c in s[1:-1].split("|")]
        raw = [c.strip() for c in s[1:-1].split("|")]
        if header is None:
            if MAP_CURRENT in cells and MAP_EARLIER in cells:
                header = (cells.index(MAP_CURRENT), cells.index(MAP_EARLIER))
                taken.add(no)
            continue
        taken.add(no)
        if all(re.fullmatch(r":?-{3,}:?", c) for c in raw):
            continue
        rows.append((no, raw[header[0]], raw[header[1]]))
    return rows, taken


class Base(unittest.TestCase):
    """Parsed views, preview narratives and notes, loaded once per class."""

    @classmethod
    def setUpClass(cls):
        cls.views = {}
        for rel in (C2, C3, SEQ, DEP):
            cls.views[rel] = helpers.parse(read(rel), rel)
        notes = read(NOTES)
        cls.notes_text = notes
        cls.findings = section(notes, "Review findings")
        cls.setup = section(notes, "MCP setup/configuration")
        cls.limitations = section(notes, "Limitations encountered")
        cls.rows = table_rows(cls.findings)
        cls.blocks = detail_blocks(cls.findings)

    # ----------------------------------------------------------------- lookups
    def element(self, view, alias):
        el = self.views[view].element(alias)
        self.assertIsNotNone(el, "%s declares no %s" % (view, alias))
        return el

    def rel(self, view, source, target):
        found = [r for r in self.views[view].rels if (r.source, r.target) == (source, target)]
        self.assertTrue(found, "%s has no Rel(%s, %s)" % (view, source, target))
        return found[0]

    def edge(self, source, target):
        found = [e for e in self.views[DEP].edges if (e.source, e.target) == (source, target)]
        self.assertTrue(found, "%s has no edge %s -> %s" % (DEP, source, target))
        return found[0]

    def messages(self, source, target):
        return [m for m in self.views[SEQ].messages if (m.source, m.target) == (source, target)]

    def failure_branch(self):
        """The SEQ messages of the alt branch that ends TIMED_OUT (contract S-g)."""
        d = self.views[SEQ]
        keys = set()
        for idx, blk in enumerate(d.blocks):
            if blk.kind != "alt":
                continue
            for keyword, label in blk.branches:
                if "TIMED_OUT" in label:
                    keys.add((idx, keyword, label))
        self.assertTrue(keys, "%s has no alt branch labelled TIMED_OUT" % SEQ)
        return [m for m in d.messages if any((r.block, r.keyword, r.label) in keys for r in m.blocks)]

    def bullet_of(self, rel, key):
        text = bullet(narrative(rel), key)
        self.assertTrue(text, "%s has no '%s' narrative bullet" % (rel, key))
        return text

    def overview_bullet(self, key):
        text = bullet(bullets(prose_lines(read(OVERVIEW))), key)
        self.assertTrue(text, "%s has no '%s' bullet" % (OVERVIEW, key))
        return text


# ====================================================================== T036 (26 checks)
class AcceptedFindingsTest(Base):
    """The accepted rows of 'Review findings', as T036 applied them (moved here by FND-07-02)."""

    # ----------------------------------------------------------------- AIR-02
    def test_air02_c2_realtime_checks_jwt_and_home_membership(self):
        text = self.element(C2, "realtime").description
        self.assertIn("JWT", text, "AIR-02: the C2 Realtime Gateway does not name the JWT")
        self.assertRegex(text, r"(?i)\bon connect\b", "AIR-02: the JWT check is not 'on connect'")
        self.assertRegex(text, r"(?i)only to that home's members",
                         "AIR-02: the C2 Realtime Gateway does not limit pushes to the home's members")

    def test_air02_dep_wss_label_names_jwt_check_on_connect(self):
        label = flat(self.edge("loadBalancer", "realtime").label)
        self.assertIn("WSS", label, "AIR-02 (contract D-e): the WebSocket edge keeps WSS")
        self.assertIn("JWT checked on connect", label, "AIR-02: the DEP WSS label names no JWT check")

    def test_air02_dep_narrative_has_realtime_gateway_check_the_jwt(self):
        text = self.bullet_of(DEP_PREVIEW, "Clients and internal traffic")
        self.assertRegex(text, r"Realtime Gateway checks the JWT when a WebSocket connects",
                         "AIR-02: the DEP client bullet does not have the Realtime Gateway check the JWT")
        self.assertNotRegex(text, r"(?i)JWTs that the API Gateway validates",
                            "AIR-02: the DEP client bullet still has the API Gateway validate the WebSocket JWTs")

    # ----------------------------------------------------------------- AIR-03
    def test_air03_c2_and_c3_broker_limit_each_hub_to_its_own_topics(self):
        for view in (C2, C3):
            with self.subTest(view=view):
                text = self.element(view, "mqttBroker").description
                self.assertRegex(text, r"each hub certificate may use only its own homes/\{homeId\}/",
                                 "AIR-03: the %s IoT MQTT Broker does not limit a hub to its own topics" % view)

    def test_air03_dep_hub_link_names_the_topic_acl(self):
        label = flat(self.edge("hub", "mqttBroker").label)
        text = label + " " + self.bullet_of(DEP_PREVIEW, "Hub link")
        self.assertRegex(text, r"(?i)topic ACL", "AIR-03: the DEP hub link names no topic ACL")

    # ----------------------------------------------------------------- AIR-04
    def test_air04_c2_api_gateway_routes_state_reads(self):
        r = self.rel(C2, "apiGateway", "deviceState")
        self.assertEqual(flat(r.label), "Routes state reads")
        self.assertEqual(flat(r.technology), "HTTPS (internal)")

    def test_air04_c2_fc02_bullet_names_the_state_read(self):
        text = self.bullet_of(C2_PREVIEW, "FC-02")
        self.assertRegex(text, r"API Gateway[^.]*\bstate reads?\b[^.]*Device State Service",
                         "AIR-04: the FC-02 bullet does not route state reads through the API Gateway "
                         "to the Device State Service")

    # ----------------------------------------------------------------- AIR-05
    def test_air05_c3_timeout_handler_redispatches_pending(self):
        text = self.element(C3, "timeoutHandler").description
        for what, pattern in (("PENDING", r"\bPENDING\b"), ("SENT", r"\bSENT\b"),
                              ("re-dispatch", r"(?i)\bre-?dispatch"), ("same commandId", r"same commandId"),
                              ("time out", r"(?i)\btimes?\b(?: \w+)? out\b|TIMED_OUT")):
            with self.subTest(what=what):
                self.assertRegex(text, pattern, "AIR-05: the Timeout & Retry Handler does not name %s" % what)

    def test_air05_c3_acknowledge_bullet_names_the_pending_redispatch(self):
        text = self.bullet_of(C3_PREVIEW, "Acknowledge")
        self.assertRegex(text, r"\bPENDING\b", "AIR-05: the Acknowledge bullet does not name PENDING")
        self.assertRegex(text, r"(?i)\bre-?dispatch", "AIR-05: the Acknowledge bullet names no re-dispatch")

    # ----------------------------------------------------------------- AIR-06
    def test_air06_c2_broker_forwards_hub_online_offline(self):
        label = flat(self.rel(C2, "mqttBroker", "deviceState").label)
        self.assertIn("online/offline", label, "AIR-06: the broker -> Device State Service label")
        self.assertIn("Last Will", label, "AIR-06: the broker -> Device State Service label")

    def test_air06_seq_failure_note_says_hub_marked_offline(self):
        notes = [flat(n.text) for n in self.views[SEQ].notes]
        self.assertTrue(any(re.search(r"Device State Service has marked it offline", n) for n in notes),
                        "AIR-06: no SEQ note says the Device State Service marked the hub offline")

    def test_air06_narratives_name_hub_presence(self):
        self.assertIn("online/offline", self.bullet_of(C2_PREVIEW, "FC-02"), "AIR-06: C2 FC-02 bullet")
        self.assertRegex(self.bullet_of(SEQ_PREVIEW, "Failure branch"), r"marked it offline|Last Will",
                         "AIR-06: the SEQ failure bullet does not say the hub is marked offline")

    # ----------------------------------------------------------------- AIR-07
    def test_air07_c2_event_bus_to_realtime_read_by_every_replica(self):
        self.assertIn("every replica", flat(self.rel(C2, "eventBus", "realtime").label),
                      "AIR-07: the Event Bus -> Realtime Gateway label")

    def test_air07_narratives_name_the_fan_out_design_and_scale_path(self):
        for rel, key in ((C2_PREVIEW, "FC-02"), (DEP_PREVIEW, "Clients and internal traffic")):
            with self.subTest(preview=rel):
                text = self.bullet_of(rel, key)
                self.assertRegex(text, r"(?i)every (?:Realtime Gateway )?replica reads all state events",
                                 "AIR-07: the fan-out design is not named")
                self.assertRegex(text, r"routing by `?homeId`?", "AIR-07: the scale path is not named")

    # ----------------------------------------------------------------- AIR-08
    def test_air08_dep_api_gateway_and_services_redundant(self):
        d = self.views[DEP]
        self.assertIn("Multi-AZ", d.nodes["apiGateway"].label, "AIR-08: the DEP API Gateway")
        self.assertIn("2+ replicas per service", d.subgraphs["k8sCluster"].label, "AIR-08: the Kubernetes Cluster")

    def test_air08_dep_and_overview_narratives(self):
        self.assertRegex(self.bullet_of(DEP_PREVIEW, "Placement"), r"at least two replicas",
                         "AIR-08: the DEP Placement bullet")
        self.assertRegex(self.bullet_of(DEP_PREVIEW, "Notation"), r"Multi-AZ marks the redundant API Gateway",
                         "AIR-08: the DEP Notation bullet")
        text = self.overview_bullet("Resilience and observability")
        self.assertIn("API Gateway", text, "AIR-08: the overview's Resilience bullet")
        self.assertRegex(text, r"two replicas", "AIR-08: the overview's Resilience bullet")

    # ----------------------------------------------------------------- AIR-09
    def test_air09_dep_jwks_is_cached(self):
        self.assertIn("cached", flat(self.edge("apiGateway", "idp").label), "AIR-09: the JWKS label")
        self.assertRegex(self.bullet_of(DEP_PREVIEW, "Clients and internal traffic"),
                         r"Identity Provider outage blocks only new sign-ins and token refresh",
                         "AIR-09: the DEP client bullet")

    # ----------------------------------------------------------------- AIR-10
    def test_air10_c2_rule_commands_jittered_and_rate_limited(self):
        self.assertIn("(jittered, rate-limited)", flat(self.rel(C2, "automation", "deviceControl").label))
        text = self.bullet_of(C2_PREVIEW, "FC-03")
        self.assertRegex(text, r"(?i)\bjitter", "AIR-10: the FC-03 bullet names no jitter")
        self.assertIn("leader election or sharding by homeId", text, "AIR-10: the FC-03 bullet")

    # ----------------------------------------------------------------- AIR-11
    def test_air11_c2_key_decisions_name_the_core_db_scale_path(self):
        text = self.bullet_of(C2_PREVIEW, "Key decisions")
        self.assertIn("read replicas", text, "AIR-11: the Key decisions bullet")
        self.assertIn("a database of its own for the Device Control Service", text,
                      "AIR-11: the Key decisions bullet")

    # ----------------------------------------------------------------- AIR-12
    def test_air12_c2_notification_reads_recipients(self):
        r = self.rel(C2, "notification", "userHome")
        self.assertEqual(flat(r.label), "Reads recipients, push tokens, preferences")
        self.assertEqual(flat(r.technology), "HTTPS (internal)")
        self.assertIn("push tokens", self.bullet_of(C2_PREVIEW, "FC-05"), "AIR-12: the FC-05 bullet")

    # ----------------------------------------------------------------- AIR-14
    def test_air14_seq_request_carries_the_idempotency_key(self):
        msgs = self.messages("mobile", "apiGateway")
        self.assertTrue(msgs, "no Mobile App -> API Gateway message")
        self.assertIn("idempotency key", flat(msgs[0].text), "AIR-14: the SEQ request")

    def test_air14_seq_failure_branch_retries_before_timed_out(self):
        branch = self.failure_branch()
        retry = [m.index for m in branch if (m.source, m.target) == ("deviceControl", "mqttBroker")
                 and re.search(r"(?i)\bretry\b", m.text)]
        expiry = [m.index for m in branch if (m.source, m.target) == ("deviceControl", "deviceControl")
                  and "after retries" in m.text]
        self.assertTrue(expiry, "AIR-14: the ack-timer message does not say 'after retries'")
        self.assertTrue(retry and min(retry) < min(expiry), "AIR-14: no retry publish drawn before it")
        self.assertIn("idempotency key", self.bullet_of(SEQ_PREVIEW, "Acceptance"), "AIR-14: Acceptance bullet")

    # ----------------------------------------------------------------- AIR-15
    def test_air15_dep_hub_link_bullet_names_backoff_and_jitter(self):
        text = self.bullet_of(DEP_PREVIEW, "Hub link")
        self.assertIn("exponential backoff", text, "AIR-15: the Hub link bullet")
        self.assertRegex(text, r"\bjitter\b", "AIR-15: the Hub link bullet")

    # ----------------------------------------------------------------- the decisions table
    def test_every_row_has_the_human_decision_with_a_reason(self):
        self.assertTrue(self.rows, "'Review findings' has no table")
        for fid, row in self.rows.items():
            with self.subTest(finding=fid):
                cell = row.get("decision", "")
                self.assertNotIn("TODO", cell, "%s still waits for the human" % fid)
                want = "deferred" if fid in DEFERRED else "accepted"
                m = re.match(r"^\*\*(accepted|deferred)\*\*(.*)$", cell)
                self.assertTrue(m, "%s decision %r is not **accepted** or **deferred**" % (fid, cell[:40]))
                self.assertEqual(m.group(1), want, "%s: the human's answer was %s" % (fid, want))
                self.assertGreaterEqual(len(re.findall(r"[A-Za-z]{3,}", m.group(2))), 3, "%s gives no reason" % fid)

    def test_resulting_change_filled(self):
        self.assertTrue(self.rows, "'Review findings' has no table")
        for fid, row in self.rows.items():
            with self.subTest(finding=fid):
                change = re.sub(r"\*\*|`", "", row.get("resulting change", "")).strip()
                self.assertTrue(change and "TODO" not in change, "%s has no resulting change" % fid)
                self.assertNotRegex(change, r"(?i)^pending\b", "%s: the change still waits for the decision" % fid)
                if fid in DEFERRED:
                    self.assertEqual(change, DEFERRED_CHANGE)
                else:
                    self.assertFalse(change.lower().startswith("none"), "%s is accepted" % fid)

    def test_blocks_record_the_decision_source(self):
        self.assertTrue(self.rows, "'Review findings' has no table")
        for fid in self.rows:
            with self.subTest(finding=fid):
                block = self.blocks.get(fid, {})
                self.assertIn(DECISION_LOG, block.get("Human decision", ""),
                              "%s block: 'Human decision' does not cite %s" % (fid, DECISION_LOG))
                self.assertTrue(block.get("Resulting change", "").strip(), "%s block: no 'Resulting change'" % fid)


# ====================================================================== triage 3
class TriageThreeFixesTest(Base):
    """Regression checks for the review findings fixed at triage 3 (plan step 5a)."""

    # ----------------------------------------------------------------- FND-07-01
    def test_fnd_07_01_no_claim_that_the_human_allowed_the_scratch_checks(self):
        """The logged answer says nothing about scratch checks, so no record says the human
        allowed them; the notes and the evidence name where the claim came from."""
        claim = re.compile(r"(?i)allowed by the human|the human allowed (?:this|the T035) approach")
        for rel, text in ((NOTES, self.notes_text), (T036_EVIDENCE, read(T036_EVIDENCE)),
                          (PLAN + " Evidence", plan_evidence())):
            with self.subTest(file=rel):
                self.assertNotRegex(text, claim, "FND-07-01: %s says the human allowed the scratch checks" % rel)
        for rel, text in (("notes Limitations", "\n".join(self.limitations)), (T036_EVIDENCE, read(T036_EVIDENCE))):
            with self.subTest(source_named_in=rel):
                self.assertRegex(text, r"relaunch note[^.]*`?TASK-07:blocker:2`?",
                                 "FND-07-01: %s does not say the sentence came from the relaunch note" % rel)

    # ----------------------------------------------------------------- FND-07-02
    def test_fnd_07_02_the_t036_checks_are_in_the_gate(self):
        """The notes and the evidence point at this module, not at a scratch module outside it."""
        for rel, text in (("notes Limitations", "\n".join(self.limitations)), (T036_EVIDENCE, read(T036_EVIDENCE))):
            with self.subTest(file=rel):
                self.assertIn("tests/test_ai_review_fixes.py", text, "FND-07-02: %s" % rel)
                self.assertNotRegex(text, r"(?i)is not part of the gate|checks are not in the gate|"
                                    r"the gate does not re-run them", "FND-07-02: %s" % rel)

    # ----------------------------------------------------------------- FND-07-03
    def test_fnd_07_03_the_logged_answer_is_quoted_and_dated_as_recorded(self):
        decisions = bullet(bullets(self.findings), "Decisions")
        self.assertIn(DECISION_OPTION, decisions, "FND-07-03: the Decisions bullet does not quote the logged option")
        self.assertIn("recorded " + DECISION_RECORDED, decisions, "FND-07-03: say 'recorded', not 'answered'")
        self.assertNotIn("Take the AI recommendations as listed", self.notes_text,
                         "FND-07-03: the paraphrase is still shown as a quote")
        answered = re.compile(r"(?i)\banswer(?:ed)?\W+(?:at\s+)?" + re.escape(DECISION_RECORDED))
        for rel, text in ((NOTES, self.notes_text), (T036_EVIDENCE, read(T036_EVIDENCE)),
                          (PLAN + " Evidence", plan_evidence())):
            with self.subTest(file=rel):
                self.assertNotRegex(text, answered, "FND-07-03: %s gives the recording time as the answer time" % rel)
        for fid, block in self.blocks.items():
            human = block.get("Human decision", "")
            if DECISION_RECORDED in human:
                with self.subTest(finding=fid):
                    self.assertIn("recorded " + DECISION_RECORDED, human, "FND-07-03: %s block" % fid)
        self.assertNotIn("the human's words", self.blocks.get("AIR-12", {}).get("Resulting change", ""),
                         "FND-07-03: the AIR-12 words were proposed by the AI")

    # ----------------------------------------------------------------- FND-07-04
    def test_fnd_07_04_triage_answer_on_the_retry_and_the_re_layout(self):
        for fid, what in (("AIR-14", r"(?i)\bretry\b"), ("AIR-04", r"(?i)re-layout"), ("AIR-12", r"(?i)re-layout")):
            with self.subTest(finding=fid):
                human = self.blocks.get(fid, {}).get("Human decision", "")
                self.assertIn(TRIAGE_LOG, human, "FND-07-04: the %s decision does not cite triage 3" % fid)
                self.assertRegex(human, what, "FND-07-04: the %s decision does not name what was accepted" % fid)

    # ----------------------------------------------------------------- FND-07-05
    def test_fnd_07_05_the_gateway_forwards_the_idempotency_key(self):
        msgs = self.messages("apiGateway", "deviceControl")
        self.assertTrue(msgs, "no API Gateway -> Device Control Service message")
        self.assertIn("idempotency key", flat(msgs[0].text), "FND-07-05: step 4 drops the key")
        self.assertRegex(self.bullet_of(SEQ_PREVIEW, "Acceptance"), r"(?i)\bforwards?\b[^.]*\bkey\b",
                         "FND-07-05: the Acceptance bullet does not say the key is forwarded")

    # ----------------------------------------------------------------- FND-07-06
    def test_fnd_07_06_pending_commands_have_a_dispatch_deadline(self):
        self.assertRegex(self.element(C3, "coreDb").description, r"\bdispatch and ack deadlines\b",
                         "FND-07-06: the Core DB stores no dispatch deadline")
        self.assertRegex(self.element(C3, "timeoutHandler").description, r"PENDING[^.;]*dispatch deadline",
                         "FND-07-06: the Timeout & Retry Handler does not name the PENDING timer")
        self.assertRegex(self.bullet_of(C3_PREVIEW, "Record and dispatch"), r"PENDING[^.]*dispatch deadline",
                         "FND-07-06: the record step saves no dispatch deadline")
        ack = self.bullet_of(C3_PREVIEW, "Acknowledge")
        self.assertRegex(ack, r"PENDING after its dispatch deadline", "FND-07-06: the Acknowledge bullet")
        self.assertRegex(ack, r"(?i)\bhub ignores\b[^.]*\bcommandId\b", "FND-07-06: duplicate commandId")

    # ----------------------------------------------------------------- FND-07-07
    def test_fnd_07_07_last_will_is_credited_with_offline_only(self):
        label = flat(self.rel(C2, "mqttBroker", "deviceState").label)
        self.assertIn("birth message / Last Will", label, "FND-07-07: the broker -> Device State Service label")
        self.assertIn("birth message", self.bullet_of(C2_PREVIEW, "FC-02"), "FND-07-07: the C2 FC-02 bullet")
        only_will = re.compile(r"online/offline(?: status)?\W*\((?:MQTT )?Last Will\)")
        for rel in (C2, C2_PREVIEW):
            with self.subTest(file=rel):
                self.assertNotRegex(flat(read(rel)), only_will, "FND-07-07: %s" % rel)

    # ----------------------------------------------------------------- FND-07-08, SEC-07-02
    def test_fnd_07_08_setup_limits_the_server_to_its_go_ahead(self):
        text = " ".join(self.setup)
        self.assertRegex(text, r"(?i)project-scoped", "FND-07-08: the server's scope is not stated")
        self.assertRegex(text, r"(?i)asks each user to approve", "SEC-07-02: the per-user approval is not stated")
        self.assertRegex(text, r"(?i)TASK-07 only[^.]*own go-ahead", "SEC-07-02: a later start needs its own go-ahead")
        self.assertIn(MCP_GO_AHEAD_LOG, text)

    # ----------------------------------------------------------------- FND-07-09
    def test_fnd_07_09_t036_evidence_records_its_prompt(self):
        prompt = " ".join(section(read(T036_EVIDENCE), "Prompt"))
        self.assertTrue(prompt.strip(), "FND-07-09: %s has no '## Prompt' section" % T036_EVIDENCE)
        self.assertIn("T036: apply the accepted findings test-first", prompt, "FND-07-09: plan step 5 is not quoted")
        self.assertRegex(prompt, r"(?i)workflow script", "FND-07-09: the pipeline step's author is not named")
        self.assertRegex(prompt, r"(?i)not (?:typed|written) by the human", "FND-07-09")

    # ----------------------------------------------------------------- FND-07-10
    def test_fnd_07_10_c2_narrative_bullets_stay_short(self):
        items = narrative(C2_PREVIEW)
        self.assertTrue(3 <= len(items) <= 6, "the C2 narrative has %d bullets" % len(items))
        for b in items:
            with self.subTest(bullet=b[:30]):
                self.assertLessEqual(len("- " + b), C2_BULLET_MAX, "FND-07-10: a C2 bullet of %d characters"
                                     % len("- " + b))

    # ----------------------------------------------------------------- SEC-07-01
    def test_sec_07_01_the_supply_chain_risk_acceptance_is_recorded(self):
        found = [b for b in bullets(self.limitations) if TRIAGE_LOG in b and re.search(r"(?i)\baccept", b)]
        self.assertTrue(found, "SEC-07-01: no limitation records the human's acceptance with %s" % TRIAGE_LOG)
        self.assertTrue(any("237" in b and "Puppeteer" in b for b in found),
                        "SEC-07-01: the accepted risk (237-package tree, Puppeteer's Chrome) is not named")

    # ----------------------------------------------------------------- SEC-07-03
    def test_sec_07_03_the_generate_file_write_is_stated(self):
        text = " ".join(self.setup + self.limitations)
        self.assertRegex(text, r"<folder>/<name>\.svg", "SEC-07-03: the file the tool writes is not named")
        self.assertRegex(text, r"(?i)leave out `?folder`?[^.]*outside the repository",
                         "SEC-07-03: no advice on where the tool may write")


# ====================================================================== sign-off rework
class SignoffTenReworkTest(Base):
    """The rework asked for at the sign-off (log 20261203T073356Z-human-TASK-07-signoff-10)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.reachable = branch_commits()

    def need_history(self):
        if self.reachable is None:
            self.skipTest("no complete git history here (an archive copy or a shallow clone)")

    def on_branch(self, token):
        return any(full.startswith(token) for full in self.reachable)

    # ----------------------------------------------------------------- FND-07-06 (optional label)
    def test_fnd_07_06_timeout_label_covers_both_overdue_cases(self):
        """The label names both cases the Timeout & Retry Handler handles: a command never
        published (still PENDING after its dispatch deadline) is sent again, and a command with no
        ack is retried and then TIMED_OUT. PENDING and dispatch are not used on this arrow:
        tests/test_c3_component.py reads them as command-path stages, whose arrows start at an
        element reached from the API Gateway, and nothing calls the handler."""
        r = self.rel(C3, "timeoutHandler", "tracker")
        label = flat(r.label)
        self.assertRegex(label, r"(?i)\b(?:unsent|not (?:yet )?(?:sent|published))\b[^;]*\bre-?(?:send|publish)",
                         "FND-07-06: the label does not say that a command never published is sent again")
        self.assertRegex(label, r"(?i)\bno ack\b[^;]*\bretry\b[^;]*\bTIMED_OUT\b",
                         "FND-07-06: the label does not keep 'no ack: retry, then TIMED_OUT'")
        self.assertEqual(flat(r.technology), "scheduled call")

    def test_fnd_07_06_timeout_label_fits_between_its_boxes(self):
        """Each line of the label is short enough for the gap between the two boxes."""
        text = read(C3)
        body = helpers.split_front_matter(text)[1]
        m = re.search(r"(?m)^\s+c4ShapeMargin:\s*(\d+)\s*$", text[:len(text) - len(body)])
        margin = int(m.group(1)) if m else DEFAULT_SHAPE_MARGIN
        most = int(2 * margin // LABEL_CHAR_WIDTH)
        r = self.rel(C3, "timeoutHandler", "tracker")
        for line in _BR.split(r.label):
            with self.subTest(line=line):
                self.assertLessEqual(len(line.strip()), most, "FND-07-06: the label line %r is wider than the "
                                     "%d px gap between the boxes (about %d characters)" % (line, 2 * margin, most))

    # ----------------------------------------------------------------- commit ids
    def test_notes_and_evidence_cite_only_commits_on_the_branch(self):
        """Every commit id in the notes and in docs/evidence/ is on the branch: an id from before
        a rebase is replaced by the current id of the same patch."""
        self.need_history()
        files = [NOTES] + sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / EVIDENCE_DIR).iterdir()
                                 if p.suffix in (".md", ".txt"))
        stale = ["%s line %d: %s" % (rel, no, tok) for rel in files for no, tok in commit_ids(read(rel))
                 if not self.on_branch(tok)]
        self.assertEqual(stale, [], "commit ids that are not on the branch:\n" + "\n".join(stale))

    def test_plan_evidence_cites_old_ids_only_in_its_map(self):
        """In the plan's Evidence an id from before a rebase stays only in the map table
        ('Current id', 'Earlier ids'); every other id there is on the branch."""
        self.need_history()
        lines = section(read(PLAN), "Evidence")
        rows, taken = id_map_rows(lines)
        self.assertTrue(rows, "the plan's Evidence has no map of rebased ids (a table with '%s' and '%s')"
                        % (MAP_CURRENT, MAP_EARLIER))
        stale = ["Evidence line %d: %s" % (no, tok) for no, tok in commit_ids("\n".join(lines))
                 if no not in taken and not self.on_branch(tok)]
        self.assertEqual(stale, [], "ids outside the map that are not on the branch:\n" + "\n".join(stale))

    def test_plan_map_pairs_each_earlier_id_with_the_same_patch_on_the_branch(self):
        """Each row of the map gives one current id, on the branch, and the earlier ids of the same
        patch (git patch-id --stable); an earlier id this clone no longer has is not compared."""
        self.need_history()
        rows, _ = id_map_rows(section(read(PLAN), "Evidence"))
        self.assertTrue(rows, "the plan's Evidence has no map of rebased ids")
        pairs, wanted = [], set()
        for no, current_cell, earlier_cell in rows:
            current = [t for _, t in commit_ids(current_cell)]
            earlier = [t for _, t in commit_ids(earlier_cell)]
            with self.subTest(row=no):
                self.assertEqual(len(current), 1, "map row %d: give exactly one current id" % no)
                self.assertTrue(earlier, "map row %d: no earlier id" % no)
                self.assertTrue(self.on_branch(current[0]), "map row %d: %s is not on the branch" % (no, current[0]))
            if len(current) != 1:
                continue
            full = resolve_commit(current[0])
            for tok in earlier:
                old = resolve_commit(tok)
                if full and old:
                    pairs.append((no, current[0], tok, full, old))
                    wanted.update((full, old))
        pid = patch_ids(wanted)
        for no, cur, tok, full, old in pairs:
            with self.subTest(row=no, earlier=tok):
                self.assertIn(full, pid, "map row %d: no patch id for %s" % (no, cur))
                self.assertEqual(pid.get(old), pid.get(full),
                                 "map row %d: %s is not the same patch as %s" % (no, tok, cur))


if __name__ == "__main__":
    unittest.main()
