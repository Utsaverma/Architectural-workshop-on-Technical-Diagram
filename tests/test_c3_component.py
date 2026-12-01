"""Check-first tests for the C3 Component view of the Device Control Service (TASK-04, T021).

Encodes contracts/diagram-contracts.md section 3 (C3-a .. C3-f) for
diagrams/c4/c3-component-device-control.mmd, the section 0 rules that apply to it
(G-1 placement, G-2, G-3, G-4, G-5), and two rules the TASK-04 plan states for the source
(step T022): the command outcome events of data-model.md section 4 and the MQTT topics of
data-model.md section 5. C3-g (commandId / idempotency, retry/timeout in the labels) is a
review-only rule and is not automated here.

Probe additions (test-writer, TASK-04 #3):

* section 0 rules the first version left to the gate for this view: G-1 (every Satisfies ID
  exists in assignment.md), G-2 (a C4 title is a 'title' statement), G-3 (every relationship
  end is a declared element, each declared once), G-6 (the render stamp matches the current
  source) and G-7 (the preview page, T024);
* C3-03 consistency with C2 beyond the name: every outside element is used by a component and
  keeps its C2 kind and technology; every arrow across the boundary refines a C2 arrow of the
  Device Control Service in the same direction and over its protocol; every C2 arrow between
  the service and a container this view shows, or that the catalogue lists for C3, is drawn;
* C3-04 (assignment.md section 5.4, spec.md US3 scenario 2, data-model.md section 4): the labels
  give the command path in order (authorize, validate, record PENDING, dispatch, publish,
  state report, ACKED, outcome event) and the whole path hangs off the intake; a failed check
  is rejected at once with 403 / 422 and stores no command; the Command Tracker names every
  state of the section 4 state machine (C3-02);
* plan step T022: the Event Bus arrow carries only the two outcome events; every MQTT topic is a
  section 5 topic in its direction; the outcome events, topics and command order match the
  sequence diagram (the plan's read-only context);
* plan step T024: the narrative traces the command path in order and names every state.

Review-fix regression tests (implementer, TASK-04 #7, findings FND-04-01 .. FND-04-06):

* FND-04-01 (C3-03): every C2 neighbour of the service that the catalogue keeps out of this view
  (the Automation & Scheduling Engine) is named in the narrative as left out;
* FND-04-02 (GEN-06): the label of a short arrow between neighbouring components stays beside
  that arrow (layout read from the source: declaration order, $c4ShapeInRow, c4ShapeMargin);
* FND-04-03 (GEN-06): no label line runs into its technology line (renderer model below);
* FND-04-04 (C3-04, US3 scenario 2): the record step names the new commandId, and SENT comes
  after the publish, in the labels and in the narrative, as in the sequence diagram;
* FND-04-06 (GEN-07): the narrative opens with the view's purpose and scope.

Review-fix regression test (implementer, TASK-04 #8, finding FND-04-07, human decision
TASK-04:triage:1):

* FND-04-07 (C3-02): the Authorization Checker's description names the userId and homeId that
  the API Gateway forwards from the validated JWT (the sequence diagram's forward message), and
  the checker keeps its one link, from the Command API Controller.
"""
import hashlib
import re
import unittest
from collections import Counter, deque
from urllib.parse import unquote

from tests.helpers import (ASSIGNMENT, ROOT, check_aliases, check_satisfies, check_size,
                           load_catalogue, load_view, split_front_matter)

VIEW = "diagrams/c4/c3-component-device-control.mmd"
RENDER = "rendered/c4/c3-component-device-control.svg"  # path rule: diagrams/<p> -> rendered/<p>
PREVIEW = "docs/views/c4/c3-component-device-control.md"  # path rule: -> docs/views/<p>.md
C2_VIEW = "diagrams/c4/c2-container.mmd"
SEQ_VIEW = "diagrams/sequence/seq-switch-on-light.mmd"  # plan context: path order, event names
BOUNDARY = "deviceControl"
BOUNDARY_NAME = "Device Control Service"

# contracts C3-c
REQUIRED_COMPONENTS = ("cmdApi", "authz", "cmdValidator", "dispatcher", "responseConsumer",
                       "tracker", "eventPublisher")
EXPECTED_COMPONENTS = ("registryClient", "timeoutHandler", "cmdRepo")
MIN_COMPONENTS = 5
# contracts C3-d
REQUIRED_EXTERNALS = ("apiGateway", "mqttBroker", "eventBus", "coreDb")
EXPECTED_EXTERNALS = ("registry",)
# contracts C3-e
REQUIRED_RELS = (("apiGateway", "cmdApi"), ("dispatcher", "mqttBroker"),
                 ("mqttBroker", "responseConsumer"), ("eventPublisher", "eventBus"))
# contracts C3-f
REQUIRED_PATHS = (("cmdApi", "dispatcher"), ("responseConsumer", "eventPublisher"))
# data-model.md section 4 (command outcome events) and section 5 (MQTT topics)
OUTCOME_EVENTS = ("DeviceCommandAcknowledged", "DeviceCommandFailed")
STATE_EVENT = "DeviceStateChanged"
COMMANDS_TOPIC = "homes/{homeId}/devices/{deviceId}/commands"
STATE_TOPIC = "homes/{homeId}/devices/{deviceId}/state"
# data-model.md section 4: the command state machine owned by the Command Tracker (C3-02)
STATES = ("PENDING", "SENT", "ACKED", "FAILED", "TIMED_OUT")
# C3-04, data-model.md section 4 order: (stage, pattern on the relationship label with <br>
# flattened, alias the arrow must point at or None). A failed check stops before PENDING.
COMMAND_PATH = (
    ("authorize", r"(?i)\bauthori[sz]", "authz"),
    ("validate", r"(?i)\bvalidat", "cmdValidator"),
    ("record PENDING", r"\bPENDING\b", None),
    ("dispatch", r"(?i)\bdispatch", None),
    ("publish the command", re.escape(COMMANDS_TOPIC), "mqttBroker"),
    ("state report", re.escape(STATE_TOPIC), None),
    ("acknowledge", r"\bACKED\b", None),
    ("publish the outcome event", r"\bDeviceCommand(?:Acknowledged|Failed)\b", "eventBus"),
)
# C3-04: "A request that fails a check is rejected at once (403/422) and stores no command."
REJECTIONS = (("authz", "403"), ("cmdValidator", "422"))
NOT_STORED = (r"(?i)\bnothing\b[^.;]*\bstored\b|\bno command\b[^.;]*\bstored\b"
              r"|\bstores no command\b|\bnot stored\b")
INTAKE = "apiGateway"
# FND-04-03: how the pinned renderer lays out a relationship label (measured in the committed
# render: the two lines of 'a<br/>b' sit at -6 / +6 px around the label point and the
# technology at +17 px). Line i of N sits at LABEL_PITCH * (i - (N - 1) / 2) px.
LABEL_PITCH = 12
# FND-04-02: renderer defaults when the source does not set them (mermaid C4 configuration).
DEFAULT_SHAPE_MARGIN = 50
DEFAULT_SHAPES_IN_ROW = 4
# FND-04-01, FND-04-06: wording that says the narrative leaves an element out of this view
LEFT_OUT = r"(?i)\bleft out\b|\bleaves? out\b|\bnot (?:shown|drawn)\b"

_BR = re.compile(r"<br\s*/?>", re.I)
_STEP = re.compile(r"^\s*(\d+)[.)]\s")  # a leading step number: '3. Record PENDING'
_EVENT = re.compile(r"\bDevice[A-Z][A-Za-z]+\b")  # a CamelCase domain event name (section 5)
_PATH = re.compile(r"[\w{}]+(?:/[\w{}]+){2,}")  # a slash path of 3+ segments: an MQTT topic
_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*(\S*)")
_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?([^\s)>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")


def _rel_text(rel):
    return " ".join((rel.label, rel.technology, rel.description))


def _flat(text):
    """Label text with every <br> read as a space."""
    return _BR.sub(" ", text)


def _topics(text):
    """MQTT topics a C3 text names; a <br> inside a topic splits it, so the topic checks fail."""
    return _PATH.findall(_flat(text))


def _seq_flat(text):
    """Sequence message text with <br> read as a space, except next to a '/': the sequence
    diagram wraps a long topic there, and its rendered text joins the pieces."""
    text = re.sub(r"/\s*<br\s*/?>\s*|\s*<br\s*/?>\s*/", "/", text, flags=re.I)
    return _flat(text)


def _words(text):
    return {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9]*", text)}


def _protocol_words(technology):
    """The words of a technology outside parentheses: 'HTTPS (internal)' -> {'https'}."""
    return _words(re.sub(r"\([^)]*\)", " ", technology))


def _assignment_ids():
    """Requirement IDs of assignment.md: the key cell of every table row ('| C3-01 | ...')."""
    text = ASSIGNMENT.read_text(encoding="utf-8")
    return set(re.findall(r"^\|\s*([A-Z][A-Z0-9]{0,3}-\d{2})\s*\|", text, re.M))


def _preview_parts(text):
    """(H1 texts, top-level '## Narrative' bullets, image targets, mermaid block bodies) of a
    preview page (contract G-7). Headings, bullets and images count only outside fenced code
    blocks; an unclosed fence yields no block. Same reading as tests/test_c2_container.py."""
    h1, bullets, images, blocks = [], [], [], []
    section, fence, lang, body = None, None, "", []
    for line in text.splitlines():
        if fence is not None:
            closing = re.match(r"^ {0,3}%s+\s*$" % re.escape(fence[0]), line)
            if closing and len(line.strip()) >= len(fence):
                if lang == "mermaid":
                    blocks.append("\n".join(body))
                fence = None
            else:
                body.append(line)
            continue
        m = _FENCE_OPEN.match(line)
        if m:
            fence, lang, body = m.group(1), m.group(2).lower(), []
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            level = len(m.group(1))
            if level == 1:
                h1.append(m.group(2))
            if level <= 2:
                section = m.group(2) if level == 2 else None
            continue
        if section == "Narrative" and re.match(r"^[-*+]\s+\S", line):
            bullets.append(line)
        images.extend(_IMAGE.findall(line))
    return h1, bullets, images, blocks


class C3ComponentViewTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        path = ROOT / VIEW
        cls.exists = path.is_file()
        cls.d = load_view(VIEW) if cls.exists else None
        c2 = ROOT / C2_VIEW
        cls.c2 = load_view(C2_VIEW) if c2.is_file() else None
        cls.catalogue = load_catalogue()

    def setUp(self):
        self.assertTrue(self.exists, "%s does not exist yet" % VIEW)

    # ----------------------------------------------------------------- helpers
    def _components(self):
        return [e for e in self.d.elements if e.boundary == BOUNDARY]

    def _outside(self):
        return [e for e in self.d.elements if e.boundary != BOUNDARY]

    def _rels_between(self, tail, head):
        return [r for r in self.d.rels if (tail, head) in r.directed_pairs]

    def _graph(self):
        g = {}
        for r in self.d.rels:
            for tail, head in r.directed_pairs:
                g.setdefault(tail, set()).add(head)
        return g

    def _reaches(self, start, goal):
        g, seen, todo = self._graph(), {start}, deque([start])
        while todo:
            node = todo.popleft()
            if node == goal:
                return True
            for nxt in g.get(node, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        return False

    # ----------------------------------------------------------------- section 0
    def test_parses_cleanly(self):
        self.assertEqual(self.d.warnings, [], "the parser could not read every line")

    def test_satisfies_placement_and_ids(self):  # G-1, GEN-09
        self.assertEqual(check_satisfies(self.d), [])
        for rid in ("C3-01", "C3-02", "C3-03", "C3-04", "C3-05"):
            self.assertIn(rid, self.d.satisfies or [], "%% Satisfies: must list %s" % rid)

    def test_relationships_have_label_and_technology(self):  # G-3
        self.assertTrue(self.d.rels, "the view has no relationships")
        for r in self.d.rels:
            self.assertTrue(r.label.strip(), "line %d: relationship without a label" % r.line)
            self.assertTrue(r.technology.strip(),
                            "line %d: relationship without a technology" % r.line)

    def test_aliases_carry_canonical_names(self):  # G-4
        self.assertEqual(check_aliases(self.d, self.catalogue), [])

    def test_size_limit(self):  # G-5
        self.assertEqual(check_size(self.d), [])

    def test_every_element_is_a_c3_catalogue_entry(self):  # data-model section 1, Views column
        idx = {e.alias: e for e in self.catalogue}
        for el in self.d.elements:
            entry = idx.get(el.alias)
            self.assertIsNotNone(entry, "line %d: %r is not in the element catalogue"
                                 % (el.line, el.alias))
            self.assertIn("C3", [v.strip() for v in entry.views.split(",")],
                          "line %d: the catalogue does not list %r for the C3 view"
                          % (el.line, el.alias))

    # ----------------------------------------------------------------- C3-a, C3-b
    def test_c3a_type_and_title(self):
        self.assertEqual(self.d.type, "C4Component")
        self.assertIsNotNone(self.d.title, "the view has no title (G-2)")
        self.assertIn(BOUNDARY_NAME, self.d.title)

    def test_c3b_single_container_boundary(self):
        self.assertEqual(len(self.d.boundaries), 1,
                         "exactly one boundary, found %s" % [b.alias for b in self.d.boundaries])
        b = self.d.boundaries[0]
        self.assertEqual((b.macro, b.alias, b.label),
                         ("Container_Boundary", BOUNDARY, BOUNDARY_NAME))
        self.assertIsNone(self.d.element(BOUNDARY),
                          "%r is the boundary; it must not also be an element" % BOUNDARY)

    # ----------------------------------------------------------------- C3-c
    def _assert_component(self, alias):
        el = self.d.element(alias)
        self.assertIsNotNone(el, "component %r is missing" % alias)
        self.assertEqual(el.macro, "Component", "%r must be declared with Component(...)" % alias)
        self.assertEqual(el.boundary, BOUNDARY, "%r must sit inside the %r boundary"
                         % (alias, BOUNDARY))
        self.assertTrue(el.technology.strip(), "%r needs a technology" % alias)
        self.assertTrue(el.description.strip(), "%r needs a responsibility" % alias)

    def test_c3c_required_components(self):
        for alias in REQUIRED_COMPONENTS:
            with self.subTest(component=alias):
                self._assert_component(alias)

    def test_c3c_expected_components_when_present(self):
        for alias in EXPECTED_COMPONENTS:
            if self.d.element(alias) is not None:
                with self.subTest(component=alias):
                    self._assert_component(alias)

    def test_c3c_at_least_five_components_inside(self):
        comps = self._components()
        self.assertGreaterEqual(len(comps), MIN_COMPONENTS)
        for el in comps:
            self.assertEqual(el.kind, "component",
                             "line %d: only components sit inside the boundary" % el.line)

    # ----------------------------------------------------------------- C3-d
    def _assert_external(self, alias):
        el = self.d.element(alias)
        self.assertIsNotNone(el, "external element %r is missing" % alias)
        self.assertIsNone(el.boundary, "%r must sit outside the boundary" % alias)
        if self.c2 is not None:
            other = self.c2.element(alias)
            self.assertIsNotNone(other, "%r is not declared in %s" % (alias, C2_VIEW))
            self.assertEqual(el.label, other.label, "%r must carry its C2 name" % alias)

    def test_c3d_required_externals(self):
        for alias in REQUIRED_EXTERNALS:
            with self.subTest(external=alias):
                self._assert_external(alias)

    def test_c3d_expected_externals_when_present(self):
        for alias in EXPECTED_EXTERNALS:
            if self.d.element(alias) is not None:
                with self.subTest(external=alias):
                    self._assert_external(alias)

    def test_c3d_every_outside_element_matches_c2_by_name(self):  # C3-03 acceptance
        self.assertIsNotNone(self.c2, "%s is needed for the C3-03 cross-check" % C2_VIEW)
        for el in self._outside():
            with self.subTest(external=el.alias):
                other = self.c2.element(el.alias)
                self.assertIsNotNone(other, "line %d: %r is not declared in %s"
                                     % (el.line, el.alias, C2_VIEW))
                self.assertEqual(el.label, other.label)

    # ----------------------------------------------------------------- C3-e
    def test_c3e_required_relationships(self):
        for tail, head in REQUIRED_RELS:
            with self.subTest(rel="%s->%s" % (tail, head)):
                rels = self._rels_between(tail, head)
                self.assertTrue(rels, "no relationship %s -> %s" % (tail, head))
                self.assertTrue(any(r.technology.strip() for r in rels),
                                "%s -> %s needs a technology" % (tail, head))

    def test_c3e_path_to_core_db(self):
        inside = {e.alias for e in self._components()}
        writers = [(tail, r) for r in self.d.rels for tail, head in r.directed_pairs
                   if head == "coreDb" and tail in inside]
        self.assertTrue(writers, "no component reaches coreDb (directly or through cmdRepo)")
        for tail, r in writers:
            self.assertTrue(r.technology.strip(), "line %d: %s -> coreDb needs a technology"
                            % (r.line, tail))
            if tail == "cmdRepo":
                self.assertTrue(any(self._reaches(c, "cmdRepo") for c in inside if c != "cmdRepo"),
                                "cmdRepo writes coreDb but no component uses cmdRepo")

    # ----------------------------------------------------------------- C3-f
    def test_c3f_command_path_is_readable(self):
        for start, goal in REQUIRED_PATHS:
            with self.subTest(path="%s ~> %s" % (start, goal)):
                self.assertTrue(self._reaches(start, goal),
                                "following relationships from %s does not reach %s" % (start, goal))

    # ----------------------------------------------------------------- plan T022 (data-model 4, 5)
    def test_outcome_events_only_on_event_bus(self):
        rels = self._rels_between("eventPublisher", "eventBus")
        self.assertTrue(rels, "no relationship eventPublisher -> eventBus")
        text = " ".join(_rel_text(r) for r in rels)
        for event in OUTCOME_EVENTS:
            self.assertIn(event, text, "eventPublisher -> eventBus must name %s" % event)
        for r in self.d.rels:
            self.assertNotIn(STATE_EVENT, _rel_text(r),
                             "line %d: %s is published by the Device State Service, not here"
                             % (r.line, STATE_EVENT))

    def test_mqtt_topics_follow_conventions(self):
        out = " ".join(_rel_text(r) for r in self._rels_between("dispatcher", "mqttBroker"))
        self.assertIn(COMMANDS_TOPIC, out)
        back = " ".join(_rel_text(r) for r in self._rels_between("mqttBroker", "responseConsumer"))
        self.assertIn(STATE_TOPIC, back)

    # ================================================================= probe additions
    # ----------------------------------------------------------------- probe helpers
    def _inside(self):
        return {e.alias for e in self._components()}

    def _stage_rels(self, pattern, head):
        """Relationships whose flattened label matches the stage, drawn into head when given."""
        return [r for r in self.d.rels if re.search(pattern, _flat(r.label))
                and (head is None or any(h == head for _, h in r.directed_pairs))]

    def _need_c2(self):
        self.assertIsNotNone(self.c2, "%s is needed for the C3-03 cross-check" % C2_VIEW)
        return self.c2

    def _preview(self):
        path = ROOT / PREVIEW
        self.assertTrue(path.is_file(), "%s does not exist yet (T024)" % PREVIEW)
        return path, _preview_parts(path.read_text(encoding="utf-8"))

    def _sequence(self):
        if not (ROOT / SEQ_VIEW).is_file():
            self.skipTest("%s does not exist (TASK-03)" % SEQ_VIEW)
        return load_view(SEQ_VIEW)

    # ----------------------------------------------------------------- section 0
    def test_satisfies_ids_exist_in_assignment(self):  # G-1, GEN-09
        self.assertTrue(self.d.satisfies, "the view has no '%% Satisfies:' IDs")
        known = _assignment_ids()
        self.assertEqual([i for i in self.d.satisfies if i not in known], [],
                         "these Satisfies IDs are not requirement IDs of assignment.md")

    def test_title_is_a_statement(self):  # G-2: a C4 view's title is a 'title ...' statement
        _, body = split_front_matter(self.d.text)
        self.assertRegex(body, r"(?m)^[ \t]*title[ \t]+\S",
                         "the C4 view needs a 'title ...' statement after the front matter")

    def test_relationship_endpoints_are_declared(self):  # G-3, C3-03
        declared = {e.alias for e in self.d.elements}
        for r in self.d.rels:
            for end in (r.source, r.target):
                with self.subTest(line=r.line, end=end):
                    self.assertIn(end, declared, "line %d: relationship end %r is not a declared "
                                  "element" % (r.line, end))

    def test_each_element_is_declared_once(self):  # C3-c / C3-d placement is read per alias
        twice = sorted(a for a, n in Counter(e.alias for e in self.d.elements).items() if n > 1)
        self.assertEqual(twice, [], "declared more than once: %s" % twice)

    def test_render_is_stamped_from_the_current_source(self):  # G-6, GEN-02, GEN-05
        render = ROOT / RENDER
        self.assertTrue(render.is_file(), "%s does not exist yet (T023)" % RENDER)
        digest = hashlib.sha256((ROOT / VIEW).read_bytes()).hexdigest()
        with render.open(encoding="utf-8") as fh:
            first = fh.readline().rstrip("\r\n")
        self.assertEqual(first, "<!-- source: %s sha256:%s -->" % (VIEW, digest),
                         "the render is stale or unstamped: run python3 scripts/render.py %s"
                         % VIEW)

    def test_preview_title_and_narrative(self):  # G-7, GEN-07
        _, (h1, bullets, _, _) = self._preview()
        self.assertTrue(h1, "%s needs an H1 title" % PREVIEW)
        self.assertTrue(3 <= len(bullets) <= 6,
                        "the '## Narrative' section has %d bullets; it needs 3-6" % len(bullets))

    def test_preview_image_links_the_render(self):  # G-7, GEN-02
        path, (_, _, images, _) = self._preview()
        render = (ROOT / RENDER).resolve()
        targets = [(path.parent / unquote(t.split("#", 1)[0])).resolve() for t in images
                   if not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", t)]
        self.assertIn(render, targets, "no image link in %s resolves to %s" % (PREVIEW, RENDER))
        self.assertTrue(render.is_file(), "%s does not exist yet (T023)" % RENDER)

    def test_preview_mermaid_block_equals_the_source(self):  # G-7
        _, (_, _, _, blocks) = self._preview()
        self.assertEqual(len(blocks), 1, "%s needs exactly one ```mermaid block" % PREVIEW)
        source = (ROOT / VIEW).read_text(encoding="utf-8")
        self.assertEqual(blocks[0], source[:-1] if source.endswith("\n") else source,
                         "the ```mermaid block in %s differs from %s" % (PREVIEW, VIEW))

    # ----------------------------------------------------------------- C3-03 (C3-d) with C2
    def test_c3d_every_outside_element_is_used_by_a_component(self):
        """C3-03: the outside elements are the containers, brokers and DBs the components use,
        so each one has a relationship with a component inside the boundary."""
        inside = self._inside()
        for el in self._outside():
            with self.subTest(external=el.alias):
                used = any(el.alias in pair and set(pair) & inside
                           for r in self.d.rels for pair in r.directed_pairs)
                self.assertTrue(used, "line %d: %r has no relationship with a component"
                                % (el.line, el.alias))

    def test_c3d_outside_elements_keep_their_c2_kind_and_technology(self):
        """C3-03 'consistent with C2': an outside element keeps its C2 macro (container, DB or
        queue shape) and its C2 technology, not only its name."""
        c2 = self._need_c2()
        for el in self._outside():
            other = c2.element(el.alias)
            if other is None:
                continue  # test_c3d_every_outside_element_matches_c2_by_name reports it
            with self.subTest(external=el.alias):
                self.assertEqual(el.macro, other.macro,
                                 "line %d: %r is %s here but %s in C2"
                                 % (el.line, el.alias, el.macro, other.macro))
                self.assertEqual(el.technology, other.technology,
                                 "line %d: %r has another technology than in C2"
                                 % (el.line, el.alias))

    def test_c3d_boundary_crossing_relationships_refine_c2(self):
        """C3-03: every arrow between a component and an outside element refines a C2 arrow
        between the Device Control Service and that element, in the same direction, and its
        technology names the C2 protocol (the words outside parentheses)."""
        c2, inside = self._need_c2(), self._inside()
        for r in self.d.rels:
            for tail, head in r.directed_pairs:
                if (tail in inside) == (head in inside):
                    continue
                pair = (BOUNDARY, head) if tail in inside else (tail, BOUNDARY)
                with self.subTest(line=r.line, rel="%s -> %s" % (tail, head)):
                    refined = [x for x in c2.rels if pair in x.directed_pairs]
                    self.assertTrue(refined, "line %d: %s -> %s crosses the boundary, but C2 has "
                                    "no %s -> %s" % ((r.line, tail, head) + pair))
                    have = _words(r.technology)
                    self.assertTrue(any(_protocol_words(x.technology) <= have for x in refined),
                                    "line %d: technology %r names none of the C2 protocols %s"
                                    % (r.line, r.technology, [x.technology for x in refined]))

    def test_c3d_c2_relationships_of_the_service_are_refined(self):
        """C3-03: each C2 arrow between the Device Control Service and an element that this
        view shows, or that the catalogue lists for the C3 view, is drawn here between a
        component and that element, in the same direction. (C2 neighbours the catalogue keeps
        out of C3, such as the Automation & Scheduling Engine, are not required.)"""
        c2, inside = self._need_c2(), self._inside()
        shown = {e.alias for e in self._outside()}
        for_c3 = {e.alias for e in self.catalogue
                  if "C3" in [v.strip() for v in e.views.split(",")]}
        drawn = {p for r in self.d.rels for p in r.directed_pairs}
        for x in c2.rels:
            for tail, head in x.directed_pairs:
                if BOUNDARY not in (tail, head) or tail == head:
                    continue
                other = head if tail == BOUNDARY else tail
                if other not in shown and other not in for_c3:
                    continue
                with self.subTest(c2_line=x.line, rel="%s -> %s" % (tail, head)):
                    if tail == BOUNDARY:
                        ok = any((c, other) in drawn for c in inside)
                    else:
                        ok = any((other, c) in drawn for c in inside)
                    self.assertTrue(ok, "C2 line %d draws %s -> %s, but no component arrow "
                                    "refines it here" % (x.line, tail, head))

    # ----------------------------------------------------------------- C3-04 (C3-e, C3-f)
    def test_c3f_labels_number_the_command_path_in_order(self):
        """C3-04, US3 scenario 2, data-model section 4: the labels give the command path in its
        order: authorize, validate, record PENDING, dispatch, publish the command, state report,
        ACKED, outcome event. Several stages are sibling calls of the Command API Controller,
        so the order is read from each stage label's leading step number ('3. Record PENDING')."""
        steps = []
        for stage, pattern, head in COMMAND_PATH:
            with self.subTest(stage=stage):
                rels = self._stage_rels(pattern, head)
                self.assertTrue(rels, "no relationship label names the %r stage%s"
                                % (stage, " on an arrow into %s" % head if head else ""))
                numbers = [int(m.group(1)) for m in (_STEP.match(_flat(r.label)) for r in rels)
                           if m]
                self.assertTrue(numbers, "the %r label (line %d) has no leading step number, so "
                                "its place in the command path cannot be read"
                                % (stage, rels[0].line))
                steps.append((stage, min(numbers)))
        if len(steps) == len(COMMAND_PATH):
            order = [n for _, n in steps]
            self.assertTrue(all(a < b for a, b in zip(order, order[1:])),
                            "the step numbers do not follow the data-model section 4 order: %s"
                            % steps)

    def test_c3f_command_path_hangs_off_the_intake(self):
        """C3-04: a reader follows the path from the intake (apiGateway -> cmdApi): every stage
        arrow starts at an element reached from the API Gateway, and the path ends on the Event
        Bus."""
        for stage, pattern, head in COMMAND_PATH:
            for r in self._stage_rels(pattern, head):
                for tail, _ in r.directed_pairs:
                    with self.subTest(stage=stage, line=r.line):
                        self.assertTrue(self._reaches(INTAKE, tail),
                                        "line %d: the %r arrow starts at %s, which is not reached "
                                        "from %s" % (r.line, stage, tail, INTAKE))
        self.assertTrue(self._reaches(INTAKE, "eventBus"),
                        "following relationships from %s does not reach eventBus" % INTAKE)

    def test_c3e_failed_checks_reject_at_once(self):
        """C3-04: a request that fails a check is rejected at once (403 on authorization, 422 on
        validation) and stores no command: the arrow into each checker (or its description)
        says so."""
        for alias, code in REJECTIONS:
            with self.subTest(checker=alias):
                el = self.d.element(alias)
                self.assertIsNotNone(el, "component %r is missing" % alias)
                rels = [r for r in self.d.rels if any(h == alias for _, h in r.directed_pairs)]
                text = " ".join([_flat(_rel_text(r)) for r in rels] + [el.description])
                self.assertRegex(text, r"\b%s\b" % code, "%s must show the %s rejection"
                                 % (alias, code))
                self.assertRegex(text, NOT_STORED, "%s must say a rejected request stores no "
                                 "command" % alias)

    def test_c3c_tracker_names_every_command_state(self):
        """C3-02 (Command Tracker: state machine PENDING -> SENT -> ACKED / FAILED / TIMED_OUT),
        data-model section 4: the tracker's description or its arrows name every state."""
        el = self.d.element("tracker")
        self.assertIsNotNone(el, "component 'tracker' is missing")
        rels = [r for r in self.d.rels if "tracker" in (r.source, r.target)]
        text = " ".join([el.description] + [_flat(_rel_text(r)) for r in rels])
        for state in STATES:
            with self.subTest(state=state):
                self.assertRegex(text, r"\b%s\b" % state, "the Command Tracker does not name %s"
                                 % state)

    # ----------------------------------------------------------------- plan T022 (sections 4, 5)
    def test_event_publisher_carries_only_outcome_events(self):
        """Plan T022: eventPublisher -> eventBus carries only DeviceCommandAcknowledged and
        DeviceCommandFailed (not DeviceCommandRequested, not DeviceStateChanged)."""
        rels = self._rels_between("eventPublisher", "eventBus")
        self.assertTrue(rels, "no relationship eventPublisher -> eventBus")
        for r in rels:
            extra = sorted(set(_EVENT.findall(_flat(_rel_text(r)))) - set(OUTCOME_EVENTS))
            self.assertEqual(extra, [], "line %d: eventPublisher -> eventBus names other events"
                             % r.line)

    def test_mqtt_topics_are_section_5_topics_in_their_direction(self):
        """Plan T022, data-model section 5: every topic a relationship names is one of the two
        conventions, unbroken; the commands topic runs from a component to the broker (cloud ->
        hub) and the state topic from the broker to a component (hub -> cloud)."""
        inside = self._inside()
        for r in self.d.rels:
            for topic in _topics(_rel_text(r)):
                with self.subTest(line=r.line, topic=topic):
                    self.assertIn(topic, (COMMANDS_TOPIC, STATE_TOPIC),
                                  "line %d: %r is not a data-model section 5 topic"
                                  % (r.line, topic))
                    pairs = r.directed_pairs
                    if topic == COMMANDS_TOPIC:
                        ok = any(h == "mqttBroker" and t in inside for t, h in pairs)
                    else:
                        ok = any(t == "mqttBroker" and h in inside for t, h in pairs)
                    self.assertTrue(ok, "line %d: %r is drawn in the wrong direction"
                                    % (r.line, topic))

    def test_outcome_events_and_topics_match_the_sequence(self):
        """Plan context: the event names and topics C3 uses match the sequence diagram: the events
        deviceControl publishes to eventBus there are the eventPublisher -> eventBus events here;
        the commands topic of deviceControl -> mqttBroker there is the dispatcher -> mqttBroker
        topic here; the state topic of hub -> mqttBroker there is the mqttBroker ->
        responseConsumer topic here."""
        seq = self._sequence()

        def seq_text(src, dst):
            return " ".join(_seq_flat(m.text) for m in seq.messages
                            if m.source == src and m.target == dst)

        def c3_text(src, dst):
            return " ".join(_flat(_rel_text(r)) for r in self._rels_between(src, dst))

        pairs = (("outcome events", _EVENT.findall,
                  ("eventPublisher", "eventBus"), (BOUNDARY, "eventBus")),
                 ("commands topic", _topics,
                  ("dispatcher", "mqttBroker"), (BOUNDARY, "mqttBroker")),
                 ("state topic", _topics,
                  ("mqttBroker", "responseConsumer"), ("hub", "mqttBroker")))
        for what, find, here, there in pairs:
            with self.subTest(item=what):
                seq_items = set(find(seq_text(*there)))
                self.assertTrue(seq_items, "the sequence names no %s on %s -> %s"
                                % ((what,) + there))
                self.assertEqual(set(find(c3_text(*here))), seq_items,
                                 "the %s on %s -> %s differ from the sequence diagram"
                                 % ((what,) + here))

    def test_command_path_order_matches_the_sequence(self):
        """Plan context, C3-04 'the order the sequence diagram shows': the stages that the
        sequence shows on the Device Control Service's own messages come in the same order there
        as the step numbers here."""
        seq = self._sequence()
        msgs = [m for m in seq.messages if BOUNDARY in (m.source, m.target)]
        here, there = [], []
        for stage, pattern, head in COMMAND_PATH:
            at = next((m.index for m in msgs if re.search(pattern, _seq_flat(m.text))), None)
            numbers = [int(m.group(1)) for m in (_STEP.match(_flat(r.label))
                                                 for r in self._stage_rels(pattern, head)) if m]
            if at is not None and numbers:
                here.append((min(numbers), stage))
                there.append((at, stage))
        self.assertGreaterEqual(len(here), 3, "too few shared stages to compare: %s" % here)
        self.assertEqual([s for _, s in sorted(here)], [s for _, s in sorted(there)],
                         "C3 steps %s, sequence messages %s" % (sorted(here), sorted(there)))

    # ----------------------------------------------------------------- plan T024 (preview)
    def test_preview_narrative_traces_the_command_path_and_states(self):
        """Plan T024: the narrative traces the command path in the data-model section 4 order
        (authorize, validate, PENDING, SENT, ACKED, outcome event) and names every state."""
        _, (_, bullets, _, _) = self._preview()
        text = " ".join(bullets)
        for state in STATES:
            with self.subTest(state=state):
                self.assertRegex(text, r"\b%s\b" % state, "the narrative does not name %s" % state)
        marks = (("authorize", r"(?i)\bauthori[sz]"), ("validate", r"(?i)\bvalidat"),
                 ("PENDING", r"\bPENDING\b"), ("SENT", r"\bSENT\b"), ("ACKED", r"\bACKED\b"),
                 ("outcome event", r"\bDeviceCommand(?:Acknowledged|Failed)\b"))
        found = []
        for name, pattern in marks:
            m = re.search(pattern, text)
            self.assertIsNotNone(m, "the narrative does not trace the %r stage" % name)
            found.append((m.start(), name))
        self.assertEqual([n for _, n in sorted(found)], [n for n, _ in marks],
                         "the narrative traces the stages out of order")

    # ================================================================= review fixes (TASK-04 #7)
    # ----------------------------------------------------------------- review-fix helpers
    def _layout_config(self):
        """(c4ShapeMargin from the front matter, $c4ShapeInRow from UpdateLayoutConfig)."""
        body = split_front_matter(self.d.text)[1]
        front = self.d.text[:len(self.d.text) - len(body)]
        m = re.search(r"(?m)^\s+c4ShapeMargin:\s*(\d+)\s*$", front)
        margin = int(m.group(1)) if m else DEFAULT_SHAPE_MARGIN
        m = re.search(r"(?m)^\s*UpdateLayoutConfig\(.*\$c4ShapeInRow\s*=\s*\"?(\d+)", body)
        per_row = int(m.group(1)) if m else DEFAULT_SHAPES_IN_ROW
        return margin, per_row

    def _rel_offsets(self):
        """{(source, target): (offsetX, offsetY)} from the UpdateRelStyle statements."""
        out = {}
        for m in re.finditer(r"(?m)^\s*UpdateRelStyle\(\s*(\w+)\s*,\s*(\w+)\s*,(.*)\)\s*$",
                             self.d.text):
            named = dict(re.findall(r"\$(\w+)\s*=\s*\"?(-?[\d.]+)\"?", m.group(3)))
            out[(m.group(1), m.group(2))] = (float(named.get("offsetX", 0)),
                                             float(named.get("offsetY", 0)))
        return out

    def _publish_step(self):
        """The step number of the label that publishes the command on the commands topic."""
        rels = self._stage_rels(re.escape(COMMANDS_TOPIC), "mqttBroker")
        numbers = [int(m.group(1)) for m in (_STEP.match(_flat(r.label)) for r in rels) if m]
        self.assertTrue(numbers, "no numbered label publishes the command on %s" % COMMANDS_TOPIC)
        return min(numbers)

    # ----------------------------------------------------------------- FND-04-01 (C3-03)
    def test_preview_names_the_c2_neighbours_left_out(self):
        """FND-04-01: each C2 neighbour of the Device Control Service that this view does not
        show, because the catalogue keeps it out of C3 (the Automation & Scheduling Engine, which
        issues rule commands), is named in a narrative bullet that says it is left out, so a
        reader does not take the API Gateway for the only caller."""
        c2, (_, (_, bullets, _, _)) = self._need_c2(), self._preview()
        shown = {e.alias for e in self._outside()}
        for_c3 = {e.alias for e in self.catalogue
                  if "C3" in [v.strip() for v in e.views.split(",")]}
        left = set()
        for x in c2.rels:
            for tail, head in x.directed_pairs:
                other = head if tail == BOUNDARY else tail if head == BOUNDARY else None
                if other and other != BOUNDARY and other not in shown and other not in for_c3:
                    left.add(other)
        for alias in sorted(left):
            name = c2.element(alias).label
            with self.subTest(left_out=alias):
                self.assertTrue(any(name in b and re.search(LEFT_OUT, b) for b in bullets),
                                "no narrative bullet says that %r (a C2 neighbour of the %s) is "
                                "left out of this view" % (name, BOUNDARY_NAME))

    # ----------------------------------------------------------------- FND-04-02 (GEN-06)
    def test_neighbour_labels_stay_beside_their_arrow(self):
        """FND-04-02: an arrow between neighbouring components (side by side in a row, or one
        above the other) is short, because the gap between their boxes is two c4ShapeMargin.
        The renderer puts a label's left edge at the arrow midpoint's x plus offsetX and its
        centre line at the midpoint's y plus offsetY; both offsets stay within one
        c4ShapeMargin, so the label sits beside its own arrow and not under the boxes or on the
        boundary border. The renderer places the components in declaration order,
        $c4ShapeInRow per row."""
        margin, per_row = self._layout_config()
        grid = {e.alias: divmod(i, per_row) for i, e in enumerate(self._components())}
        offsets = self._rel_offsets()
        for r in self.d.rels:
            a, b = grid.get(r.source), grid.get(r.target)
            if a is None or b is None or abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
                continue
            dx, dy = offsets.get((r.source, r.target), (0.0, 0.0))
            with self.subTest(line=r.line, rel="%s -> %s" % (r.source, r.target)):
                self.assertTrue(abs(dx) <= margin and abs(dy) <= margin,
                                "line %d: the label of the short arrow %s -> %s is moved by "
                                "(%g, %g), more than c4ShapeMargin %d from the arrow"
                                % (r.line, r.source, r.target, dx, dy, margin))

    # ----------------------------------------------------------------- FND-04-03 (GEN-06)
    def test_label_lines_keep_clear_of_the_technology_line(self):
        """FND-04-03: the renderer centres the N label lines on the label point (line i at
        LABEL_PITCH * (i - (N - 1) / 2) px) and puts the technology 17 px below the point. A
        last label line below the point is closer than one-line spacing and touches the
        technology line, so a label's last non-empty line sits at or above the point (a
        two-line label ends with an empty '<br/>' line)."""
        for r in self.d.rels:
            lines = _BR.split(r.label)
            filled = [i for i, text in enumerate(lines) if text.strip()]
            with self.subTest(line=r.line):
                self.assertTrue(filled, "line %d: empty label" % r.line)
                below = LABEL_PITCH * (filled[-1] - (len(lines) - 1) / 2.0)
                self.assertLessEqual(below, 0, "line %d: the last label line sits %g px below the "
                                     "label point and runs into the technology line; end the "
                                     "label with an empty '<br/>' line" % (r.line, below))

    # ----------------------------------------------------------------- FND-04-04 (C3-04)
    def test_record_step_names_the_new_command_id(self):
        """FND-04-04, C3-04 'persist (PENDING, commandId)', data-model section 4 (commandId is
        created at PENDING): the numbered record step names the new commandId."""
        rels = [r for r in self._stage_rels(r"\bPENDING\b", None) if _STEP.match(_flat(r.label))]
        self.assertTrue(rels, "no numbered label records the command as PENDING")
        for r in rels:
            with self.subTest(line=r.line):
                self.assertRegex(_flat(r.label), r"\bcommandId\b", "line %d: the record step does "
                                 "not name the new commandId" % r.line)

    def test_sent_follows_the_publish(self):
        """FND-04-04, US3 scenario 2 ('in the order the sequence diagram shows'): the sequence
        publishes the command and then records SENT. A numbered label that names SENT is not
        numbered before the publish step, and an unnumbered one ties SENT to the publish."""
        seq = self._sequence()
        msgs = [m for m in seq.messages if BOUNDARY in (m.source, m.target)]
        pub = next((m.index for m in msgs if COMMANDS_TOPIC in _seq_flat(m.text)), None)
        sent = next((m.index for m in msgs if re.search(r"\bSENT\b", _seq_flat(m.text))), None)
        self.assertTrue(pub is not None and sent is not None and pub < sent,
                        "the sequence diagram no longer publishes before SENT")
        publish = self._publish_step()
        rels = [r for r in self.d.rels if re.search(r"\bSENT\b", _flat(r.label))]
        self.assertTrue(rels, "no relationship label says when the command becomes SENT")
        for r in rels:
            m = _STEP.match(_flat(r.label))
            with self.subTest(line=r.line):
                if m:
                    self.assertGreaterEqual(int(m.group(1)), publish, "line %d: SENT is on step %s, "
                                            "before the publish (step %d)"
                                            % (r.line, m.group(1), publish))
                else:
                    self.assertRegex(_flat(r.label), r"(?i)\bpublish", "line %d: this label names "
                                     "SENT but does not say it follows the publish" % r.line)

    def test_preview_narrative_marks_sent_after_the_publish(self):
        """FND-04-04: the narrative, like the labels, has the command published on the commands
        topic before it is marked SENT."""
        _, (_, bullets, _, _) = self._preview()
        text = " ".join(bullets)
        pub, sent = text.find(COMMANDS_TOPIC), re.search(r"\bSENT\b", text)
        self.assertGreaterEqual(pub, 0, "the narrative does not name %s" % COMMANDS_TOPIC)
        self.assertIsNotNone(sent, "the narrative does not name SENT")
        self.assertLess(pub, sent.start(), "the narrative marks the command SENT before it "
                        "publishes it")

    # ----------------------------------------------------------------- FND-04-06 (GEN-07)
    def test_preview_narrative_opens_with_purpose_and_scope(self):
        """FND-04-06, GEN-07 (narrative: purpose, scope, key decisions): the first bullet gives
        the purpose ('Purpose ...'), names the service it decomposes, says why that service
        (research R-05: it is on the sequence diagram's path) and what the view leaves out."""
        _, (_, bullets, _, _) = self._preview()
        self.assertTrue(bullets, "the '## Narrative' section has no bullets")
        first = bullets[0]
        self.assertRegex(first, r"(?i)^[-*+]\s+(?:\*\*)?purpose\b",
                         "the first narrative bullet does not open with the view's purpose")
        self.assertIn(BOUNDARY_NAME, first, "the first bullet does not name %s" % BOUNDARY_NAME)
        self.assertRegex(first, r"(?i)\bsequence\b", "the first bullet does not say why this "
                         "service was chosen (research R-05: the sequence diagram's path)")
        self.assertRegex(first, LEFT_OUT, "the first bullet does not say what the view leaves out")

    # ================================================================= review fixes (TASK-04 #8)
    # ----------------------------------------------------------------- FND-04-07 (C3-02)
    def test_authz_names_the_forwarded_token_claims(self):
        """FND-04-07, C3-02 (each component with its responsibility), human decision
        TASK-04:triage:1 (2026-12-01T17:52:45Z): the Authorization Checker's description says
        where the user and home it checks come from: the userId and homeId that the API Gateway
        forwards from the validated JWT, as the sequence diagram shows (the gateway validates the
        JWT, then forwards {userId, homeId, ...} to the Device Control Service). The decision
        adds no element and no relationship: only the Command API Controller calls the checker,
        and the checker calls nothing."""
        msgs = self._sequence().messages
        self.assertTrue(any(m.source == m.target == INTAKE and re.search(r"\bJWT\b", m.text)
                            for m in msgs),
                        "the sequence diagram no longer has the %s validate the JWT" % INTAKE)
        forward = " ".join(_seq_flat(m.text) for m in msgs
                           if m.source == INTAKE and m.target == BOUNDARY)
        claims = ("userId", "homeId")
        for claim in claims:
            self.assertRegex(forward, r"\b%s\b" % claim, "the sequence diagram's %s -> %s message "
                             "no longer forwards %s" % (INTAKE, BOUNDARY, claim))
        authz, gateway = self.d.element("authz"), self.d.element(INTAKE)
        self.assertIsNotNone(authz, "the view has no Authorization Checker (authz)")
        self.assertIsNotNone(gateway, "the view has no %s" % INTAKE)
        text = _flat(authz.description)
        with self.subTest(item="source of the user and home"):
            for claim in claims:
                self.assertRegex(text, r"\b%s\b" % claim, "line %d: the Authorization Checker's "
                                 "description does not name the forwarded %s" % (authz.line, claim))
            self.assertIn(gateway.label, text, "line %d: the Authorization Checker's description "
                          "does not name the %s that forwards the claims"
                          % (authz.line, gateway.label))
            self.assertRegex(text, r"(?i)\bforward", "line %d: the description does not say the "
                             "claims are forwarded" % authz.line)
            self.assertRegex(text, r"\bJWT\b", "line %d: the description does not say the claims "
                             "come from the validated JWT" % authz.line)
        with self.subTest(item="no new relationship"):
            pairs = sorted({p for r in self.d.rels for p in r.directed_pairs if "authz" in p})
            self.assertEqual(pairs, [("cmdApi", "authz")], "the Authorization Checker's links "
                             "changed; the decision adds no relationship")


if __name__ == "__main__":
    unittest.main()
