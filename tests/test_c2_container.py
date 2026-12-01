"""Check-first contract test for the C4 Container view (T011).

Source: diagrams/c4/c2-container.mmd. Rules: contracts/diagram-contracts.md section 2 (C2-a..C2-g)
and the section 0 rules a parsed source shows (G-1 placement, G-2, G-3, G-4, G-5).
Requirements: C2-01..C2-09, FC-01..FC-05, GEN-03, GEN-04, GEN-06, GEN-09. Names and aliases
come from data-model.md sections 1.1 and 1.2; parsing is tests/helpers.py (research.md R-04).

Direction (C2-f): a pair written 'a -> b' in the contract must be drawn from a to b; a pair
marked '<->' may be drawn either way. A check on direction reads directed_pairs.

The preview check encodes the plan's "Done when": the C2 narrative maps FC-01..FC-05 to the
containers that serve them (assignment.md section 2.1, C2 column; spec.md US1 scenario 2).

Probe additions (test-writer): the section 0 rules the first version left to the gate for this
view (G-1 IDs exist in assignment.md, G-2 title statement, G-6 render stamp, G-7 preview page,
T016); C2-e people as Person(...); the data-model section 3 reference relationships R-01..R-14
with their protocols (plan step 3, T013); assignment.md C2-03 (every app HTTP call goes through
the API Gateway) and C2-08 (the Context relationships are refined to container level).

Review regressions (FND-02-01..06): command acks and device look-ups of the Device Control
Service; the Context description has the boundary's scope; the Identity Provider flows are
refined; relationship labels sit next to their arrows in the render; the preview names the
reference render; every data store names its owning services (C2-05).
"""
from __future__ import annotations

import hashlib
import re
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import unquote

from tests import helpers

SOURCE = "diagrams/c4/c2-container.mmd"
RENDER = "rendered/c4/c2-container.svg"  # path rule: diagrams/<p>.mmd -> rendered/<p>.svg
PREVIEW = "docs/views/c4/c2-container.md"
CONTEXT_SOURCE = "diagrams/c4/c1-context.mmd"  # C2-08: the C1 relationships to refine
BOUNDARY = ("smartHome", "Smart Home Platform")
CONTAINERS = ("mobile", "web", "apiGateway", "realtime", "userHome", "registry", "deviceControl",
              "deviceState", "automation", "notification")  # C2-b
QUEUES = ("mqttBroker", "eventBus")  # C2-c
DATABASES = ("coreDb", "telemetryDb", "stateCache")  # C2-d
PEOPLE = ("owner", "member")  # C2-e
EXTERNALS = ("hub", "devices", "idp", "push")  # C2-e
REQUIRED_IDS = helpers.expand_ids("C2-01..C2-09, FC-01..FC-05")
# C2-f: (from, to, either direction allowed)
REQUIRED_RELS = (
    ("mobile", "apiGateway", False),
    ("web", "apiGateway", False),
    ("realtime", "mobile", True),
    ("realtime", "web", True),
    ("apiGateway", "deviceControl", False),
    ("deviceControl", "mqttBroker", False),
    ("mqttBroker", "hub", True),
    ("hub", "devices", False),
    ("eventBus", "realtime", False),
    ("eventBus", "notification", False),
    ("notification", "push", False),
    ("automation", "deviceControl", False),
    ("deviceControl", "coreDb", False),
    ("deviceState", "stateCache", False),
    ("deviceState", "telemetryDb", False),
)
EVENT_PUBLISHERS = (("deviceControl", "eventBus"), ("deviceState", "eventBus"))  # C2-f: one of
# assignment.md section 2.1, C2 column: the containers that serve each capability
CAPABILITY_CONTAINERS = (
    ("FC-01", ("mobile", "web", "deviceControl")),
    ("FC-02", ("realtime", "deviceState", "eventBus")),
    ("FC-03", ("automation",)),
    ("FC-04", ("apiGateway",)),
    ("FC-05", ("notification",)),
)
CLIENTS = ("mobile", "web")  # C2-03: the apps whose HTTP calls must enter through the gateway
# data-model.md section 3 ("Labels are guidance, protocols are required"), plan step 3 / T013:
# (ref, from, to, either direction allowed, protocol words). Each protocol item is a tuple of
# alternatives, and the relationship's technology must name one word of every item. The
# direction follows contract C2-f where it allows either way (R-03, R-07). R-09 (contract C2-f:
# at least one publisher) and R-14 (direct, or through a broker rule to the bus) have their own
# checks below. R-11's msgGateway is optional (C1-04 COULD).
BUS = ("Kafka", "AMQP")
LOCAL_RADIO = ("Zigbee", "Z-Wave", "Thread", "Wi-Fi")
STORE = ("SQL", "Redis")  # R-13: "SQL/TCP, Redis protocol"
REFERENCE_RELS = (
    ("R-01", "owner", "mobile", False, (("UI",),)),
    ("R-01", "owner", "web", False, (("UI",),)),
    ("R-01", "member", "mobile", False, (("UI",),)),
    ("R-01", "member", "web", False, (("UI",),)),
    ("R-02", "mobile", "apiGateway", False, (("HTTPS",), ("JWT",))),
    ("R-02", "web", "apiGateway", False, (("HTTPS",), ("JWT",))),
    ("R-03", "realtime", "mobile", True, (("WSS",),)),
    ("R-03", "realtime", "web", True, (("WSS",),)),
    ("R-04", "mobile", "idp", False, (("OIDC",),)),
    ("R-04", "web", "idp", False, (("OIDC",),)),
    ("R-05", "apiGateway", "deviceControl", False, (("HTTPS",),)),
    ("R-05", "apiGateway", "userHome", False, (("HTTPS",),)),
    ("R-05", "apiGateway", "registry", False, (("HTTPS",),)),
    ("R-05", "apiGateway", "automation", False, (("HTTPS",),)),
    ("R-06", "deviceControl", "mqttBroker", False, (("MQTT",), ("TLS",))),
    ("R-07", "mqttBroker", "hub", True, (("MQTT",), ("TLS",))),
    ("R-08", "hub", "devices", False, (LOCAL_RADIO,)),
    ("R-10", "eventBus", "realtime", False, (BUS,)),
    ("R-10", "eventBus", "notification", False, (BUS,)),
    ("R-10", "eventBus", "automation", False, (BUS,)),
    ("R-11", "notification", "push", False, (("HTTPS",),)),
    ("R-12", "automation", "deviceControl", False, (("HTTPS",),)),
    ("R-13", "deviceControl", "coreDb", False, (STORE,)),
    ("R-13", "deviceState", "stateCache", False, (STORE,)),
    ("R-13", "deviceState", "telemetryDb", False, (STORE,)),
)


def _section(entry: helpers.CatalogueEntry) -> str:
    return entry.section.split()[0]


def _names(technology: str, words) -> bool:
    """True when the technology names one of the words as a whole word, ignoring case."""
    return any(re.search(r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(w), technology, re.I)
               for w in words)


def _assignment_ids():
    """Requirement IDs of assignment.md: the key cell of every table row ('| C2-01 | ...')."""
    text = helpers.ASSIGNMENT.read_text(encoding="utf-8")
    return set(re.findall(r"^\|\s*([A-Z][A-Z0-9]{0,3}-\d{2})\s*\|", text, re.M))


_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*(\S*)")
_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?([^\s)>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")


def _preview_parts(text: str):
    """(H1 texts, top-level '## Narrative' bullets, image targets, mermaid block bodies) of a
    preview page (contract G-7). Headings, bullets and images count only outside fenced code
    blocks; an unclosed fence yields no block."""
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


def _narrative_bullets(text: str):
    """The bullet lines of the '## Narrative' section of a preview page."""
    bullets, inside = [], False
    for line in text.splitlines():
        if re.match(r"^##\s+Narrative\s*$", line):
            inside = True
            continue
        if inside and re.match(r"^#{1,2}\s", line):
            break
        if inside and re.match(r"^\s*[-*]\s+\S", line):
            bullets.append(line.strip())
    return bullets


def _section_prose(text: str, heading: str) -> str:
    """The text of a '## <heading>' section of a preview page, outside fenced code blocks."""
    out, inside, fence = [], False, None
    for line in text.splitlines():
        if fence is not None:
            if re.match(r"^ {0,3}%s+\s*$" % re.escape(fence[0]), line) and \
                    len(line.strip()) >= len(fence):
                fence = None
            continue
        m = _FENCE_OPEN.match(line)
        if m:
            fence = m.group(1)
            continue
        if re.match(r"^#{1,2}\s", line):
            inside = re.match(r"^##\s+%s\s*$" % re.escape(heading), line) is not None
            continue
        if inside:
            out.append(line)
    return "\n".join(out)


# FND-02-04: a relationship label must read as its arrow's label. The pinned renderer draws the
# relationships in source order, each as a <line> (the first) or a quadratic <path>, followed by
# its <text> lines (label, then [technology]); a text box is estimated from its character count.
SVG_NS = "{http://www.w3.org/2000/svg}"
REL_STROKE = "#444444"
LABEL_CHAR_WIDTH = 6.5  # px per character at the 12px label font; the widest measured is ~6.7
LABEL_LINE_HEIGHT = 17.0  # px, the measured box height of one 12px label line
MAX_LABEL_GAP = 40.0  # px between a label's box and its own arrow


def _render_relationships(svg_text: str):
    """[(curve points, [(text, (x0, y0, x1, y1))...])...] in drawing order."""
    root = ET.fromstring(svg_text)
    out = []
    for parent in root.iter():
        current = None
        for child in list(parent):
            tag = child.tag.replace(SVG_NS, "")
            marked = child.get("marker-end") or child.get("marker-start")
            if tag in ("line", "path") and child.get("stroke") == REL_STROKE and marked:
                current = (_curve_points(tag, child), [])
                out.append(current)
            elif tag == "text" and current is not None:
                text = "".join(child.itertext())
                x, y = float(child.get("x")), float(child.get("y"))
                for tspan in child:
                    y += float(tspan.get("dy") or 0)
                half = len(text) * LABEL_CHAR_WIDTH / 2
                mid = y + 2.0  # the measured box centre sits 2 px below the text's y
                current[1].append((text, (x - half, mid - LABEL_LINE_HEIGHT / 2, x + half,
                                          mid + LABEL_LINE_HEIGHT / 2)))
            elif tag != "text":
                current = None
    return out


def _curve_points(tag: str, el, steps: int = 200):
    if tag == "line":
        x1, y1, x2, y2 = (float(el.get(k)) for k in ("x1", "y1", "x2", "y2"))
        return [(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps + 1)]
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", el.get("d"))]
    (x0, y0, cx, cy, x2, y2) = nums[:6]  # 'M x0,y0 Q cx,cy x2,y2'
    pts = []
    for i in range(steps + 1):
        t = i / steps
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t ** 2
        pts.append((a * x0 + b * cx + c * x2, a * y0 + b * cy + c * y2))
    return pts


def _gap(points, box) -> float:
    """Shortest distance from a sampled curve to a box (0 when the curve enters the box)."""
    best = None
    for px, py in points:
        dx = max(box[0] - px, 0.0, px - box[2])
        dy = max(box[1] - py, 0.0, py - box[3])
        d = (dx * dx + dy * dy) ** 0.5
        best = d if best is None else min(best, d)
    return best if best is not None else float("inf")


class C2ContainerTest(unittest.TestCase):
    diagram = None  # type: helpers.Diagram
    catalogue = []  # type: list

    @classmethod
    def setUpClass(cls) -> None:
        cls.catalogue = helpers.load_catalogue()
        if (helpers.ROOT / SOURCE).is_file():
            cls.diagram = helpers.load_view(SOURCE)

    def view(self) -> helpers.Diagram:
        if self.diagram is None:
            self.fail("%s does not exist yet (T013)" % SOURCE)
        return self.diagram

    def rels_between(self, src: str, dst: str, either: bool):
        out = []
        for rel in self.view().rels:
            pairs = rel.directed_pairs
            if (src, dst) in pairs or (either and (dst, src) in pairs):
                out.append(rel)
        return out

    def inside(self, alias: str) -> bool:
        return BOUNDARY[0] in self.view().ancestors(alias)

    def check_member(self, alias: str, macro: str) -> None:
        e = self.view().element(alias)
        self.assertIsNotNone(e, "%s is not declared" % alias)
        self.assertEqual(e.macro, macro)
        self.assertTrue(e.technology.strip(), "%s needs a technology (C2-09)" % alias)
        self.assertTrue(self.inside(alias), "%s must sit inside the %s boundary" % (alias, BOUNDARY[0]))

    # ----------------------------------------------------------------- section 0 rules
    def test_satisfies_header(self) -> None:
        """G-1: the '%% Satisfies:' line is in place and lists C2-01..C2-09 and FC-01..FC-05."""
        d = self.view()
        self.assertEqual(helpers.check_satisfies(d), [])
        missing = [i for i in REQUIRED_IDS if i not in (d.satisfies or [])]
        self.assertEqual(missing, [], "the Satisfies line must list every requirement it covers")

    def test_parser_reads_every_line(self) -> None:
        """tests/helpers.py reads every statement, so the checks below see the whole view."""
        self.assertEqual(self.view().warnings, [])

    def test_title(self) -> None:
        """G-2: the view has a title statement."""
        self.assertTrue((self.view().title or "").strip(), "the view needs a 'title ...' statement")

    def test_canonical_names(self) -> None:
        """G-4: catalogue aliases carry their canonical names; no collisions."""
        self.assertEqual(helpers.check_aliases(self.view(), self.catalogue), [])

    def test_size(self) -> None:
        """G-5: a C2 view has at most 25 elements."""
        d = self.view()
        self.assertEqual(helpers.check_size(d), [])
        self.assertLessEqual(d.element_count(), 25)

    def test_elements_come_from_the_catalogue(self) -> None:
        """Constitution IV: every element is a data-model section 1.1 or 1.2 entry."""
        allowed = {e.alias for e in self.catalogue if _section(e) in ("1.1", "1.2")}
        extra = [e.alias for e in self.view().elements if e.alias not in allowed]
        self.assertEqual(extra, [])

    def test_relationships_labelled_with_technology(self) -> None:
        """G-3, C2-07: every relationship has a label and a technology."""
        rels = self.view().rels
        self.assertTrue(rels, "the view has no relationships")
        for rel in rels:
            with self.subTest(line=rel.line):
                self.assertTrue(rel.label.strip(), "%s -> %s has no label" % (rel.source, rel.target))
                self.assertTrue(rel.technology.strip(),
                                "%s -> %s has no technology" % (rel.source, rel.target))

    def test_relationship_endpoints_are_declared(self) -> None:
        """C2-f: every relationship joins two declared elements."""
        d = self.view()
        known = {e.alias for e in d.elements} | {b.alias for b in d.boundaries}
        for rel in d.rels:
            with self.subTest(line=rel.line):
                self.assertIn(rel.source, known)
                self.assertIn(rel.target, known)

    # ----------------------------------------------------------------- section 2 rules
    def test_type_and_boundary(self) -> None:
        """C2-a: C4Container with System_Boundary(smartHome, "Smart Home Platform")."""
        d = self.view()
        self.assertEqual(d.type, "C4Container")
        b = d.boundary(BOUNDARY[0])
        self.assertIsNotNone(b, "System_Boundary(%s, ...) is missing" % BOUNDARY[0])
        self.assertEqual((b.macro, b.label), ("System_Boundary", BOUNDARY[1]))

    def test_containers(self) -> None:
        """C2-b: the ten containers sit inside the boundary, each with a technology."""
        for alias in CONTAINERS:
            with self.subTest(alias=alias):
                self.check_member(alias, "Container")

    def test_brokers(self) -> None:
        """C2-c: ContainerQueue(mqttBroker) and ContainerQueue(eventBus), each with technology."""
        for alias in QUEUES:
            with self.subTest(alias=alias):
                self.check_member(alias, "ContainerQueue")

    def test_databases(self) -> None:
        """C2-d: ContainerDb(coreDb), (telemetryDb), (stateCache), each with technology."""
        for alias in DATABASES:
            with self.subTest(alias=alias):
                self.check_member(alias, "ContainerDb")

    def test_externals_outside_boundary(self) -> None:
        """C2-e: owner and member (Person) and hub, devices, idp, push (external) sit outside."""
        d = self.view()
        for alias in PEOPLE + EXTERNALS:
            with self.subTest(alias=alias):
                e = d.element(alias)
                self.assertIsNotNone(e, "%s is not declared" % alias)
                if alias in PEOPLE:
                    self.assertEqual(e.kind, "person")
                else:
                    self.assertTrue(e.external, "%s must be an external element" % alias)
                self.assertFalse(self.inside(alias), "%s must sit outside the boundary" % alias)

    def test_required_relationships(self) -> None:
        """C2-f: the required relationships exist, each with a technology."""
        for src, dst, either in REQUIRED_RELS:
            with self.subTest(rel="%s %s %s" % (src, "<->" if either else "->", dst)):
                rels = [r for r in self.rels_between(src, dst, either) if r.technology.strip()]
                self.assertTrue(rels, "no relationship %s -> %s with a technology" % (src, dst))

    def test_domain_events_published(self) -> None:
        """C2-f: deviceControl -> eventBus or deviceState -> eventBus."""
        found = [r for src, dst in EVENT_PUBLISHERS for r in self.rels_between(src, dst, False)
                 if r.technology.strip()]
        self.assertTrue(found, "need deviceControl -> eventBus or deviceState -> eventBus")

    def test_hub_link_is_mqtt_over_tls(self) -> None:
        """C2-g: the mqttBroker <-> hub technology mentions MQTT and TLS."""
        rels = self.rels_between("mqttBroker", "hub", True)
        self.assertTrue(rels, "no mqttBroker <-> hub relationship")
        for rel in rels:
            with self.subTest(line=rel.line):
                self.assertIn("MQTT", rel.technology)
                self.assertIn("TLS", rel.technology)

    # ----------------------------------------------------------------- preview (Done when)
    def test_narrative_maps_capabilities_to_containers(self) -> None:
        """Plan 'Done when' and US1 scenario 2: the narrative maps FC-01..FC-05 to containers."""
        path = helpers.ROOT / PREVIEW
        self.assertTrue(path.is_file(), "%s does not exist yet (T016)" % PREVIEW)
        bullets = _narrative_bullets(path.read_text(encoding="utf-8"))
        self.assertTrue(bullets, "%s has no '## Narrative' bullets" % PREVIEW)
        names = {e.alias: e.name for e in self.catalogue}
        for fc, aliases in CAPABILITY_CONTAINERS:
            with self.subTest(capability=fc):
                lines = [b for b in bullets if re.search(r"\b%s\b" % fc, b)]
                self.assertTrue(lines, "no narrative bullet names %s" % fc)
                text = " ".join(lines)
                self.assertTrue(any(names[a] in text for a in aliases),
                                "the %s bullet names none of %s"
                                % (fc, ", ".join(names[a] for a in aliases)))

    # ----------------------------------------------------------------- probe additions (section 0)
    def test_satisfies_ids_exist_in_assignment(self) -> None:
        """G-1, GEN-09: every ID on the Satisfies line exists in assignment.md."""
        d = self.view()
        self.assertTrue(d.satisfies, "the view has no '%% Satisfies:' IDs")
        known = _assignment_ids()
        self.assertEqual([i for i in d.satisfies if i not in known], [],
                         "these Satisfies IDs are not requirement IDs of assignment.md")

    def test_title_is_a_statement(self) -> None:
        """G-2: a C4 view carries its title as a 'title ...' statement (front matter is for
        flowcharts)."""
        _, body = helpers.split_front_matter(self.view().text)
        self.assertRegex(body, r"(?m)^[ \t]*title[ \t]+\S",
                         "the C4 view needs a 'title ...' statement after the front matter")

    def test_render_is_stamped_from_the_current_source(self) -> None:
        """G-6, GEN-02, GEN-05: the render's first line stamps the sha256 of the current source."""
        self.view()
        render = helpers.ROOT / RENDER
        self.assertTrue(render.is_file(), "%s does not exist yet (T014)" % RENDER)
        digest = hashlib.sha256((helpers.ROOT / SOURCE).read_bytes()).hexdigest()
        with render.open(encoding="utf-8") as fh:
            first = fh.readline().rstrip("\r\n")
        self.assertEqual(first, "<!-- source: %s sha256:%s -->" % (SOURCE, digest),
                         "the render is stale or unstamped: run python3 scripts/render.py %s"
                         % SOURCE)

    # ----------------------------------------------------------------- probe additions (section 2)
    def test_people_are_person_elements(self) -> None:
        """C2-e: owner and member are declared with Person(...), as in the Context view (C1-c)."""
        d = self.view()
        for alias in PEOPLE:
            with self.subTest(alias=alias):
                e = d.element(alias)
                self.assertIsNotNone(e, "%s is not declared" % alias)
                self.assertEqual(e.macro, "Person")

    def test_reference_relationships_name_their_protocol(self) -> None:
        """Plan step 3 (T013), data-model section 3 R-01..R-13: each reference relationship is
        drawn and its technology names the required protocol (C2-07, GEN-04)."""
        for ref, src, dst, either, protocols in REFERENCE_RELS:
            with self.subTest(ref=ref, rel="%s %s %s" % (src, "<->" if either else "->", dst)):
                rels = self.rels_between(src, dst, either)
                self.assertTrue(rels, "%s: no relationship %s -> %s" % (ref, src, dst))
                good = [r for r in rels if all(_names(r.technology, words) for words in protocols)]
                self.assertTrue(good, "%s: the %s -> %s technology %r must name %s"
                                % (ref, src, dst, [r.technology for r in rels],
                                   " and ".join("/".join(words) for words in protocols)))

    def test_domain_events_name_the_bus_protocol(self) -> None:
        """Data-model R-09 with contract C2-f: a publisher -> eventBus relationship names
        Kafka or AMQP."""
        found = [r for src, dst in EVENT_PUBLISHERS for r in self.rels_between(src, dst, False)
                 if _names(r.technology, BUS)]
        self.assertTrue(found, "need deviceControl -> eventBus or deviceState -> eventBus over "
                               "Kafka/AMQP")

    def test_state_reports_reach_the_device_state_service(self) -> None:
        """Data-model R-14: mqttBroker -> deviceState over MQTT/TLS, or a broker rule to the bus
        (mqttBroker -> eventBus -> deviceState)."""
        direct = [r for r in self.rels_between("mqttBroker", "deviceState", False)
                  if _names(r.technology, ("MQTT",)) and _names(r.technology, ("TLS",))]
        via_bus = (self.rels_between("mqttBroker", "eventBus", False)
                   and self.rels_between("eventBus", "deviceState", False))
        self.assertTrue(direct or via_bus,
                        "no mqttBroker -> deviceState (MQTT/TLS) and no mqttBroker -> eventBus -> "
                        "deviceState path")

    def test_app_http_calls_go_through_the_api_gateway(self) -> None:
        """C2-03 (assignment.md section 5.3): every client -> backend HTTP call goes through the
        API Gateway, so no HTTP(S) arrow runs from an app to another element in the boundary."""
        d = self.view()
        for rel in d.rels:
            for tail, head in rel.directed_pairs:
                if tail not in CLIENTS or head == "apiGateway" or head in CLIENTS:
                    continue
                if not self.inside(head):
                    continue
                with self.subTest(line=rel.line, rel="%s -> %s" % (tail, head)):
                    self.assertFalse(_names(rel.technology, ("HTTP", "HTTPS", "REST")),
                                     "%s -> %s uses %r; app HTTP calls must go through the API "
                                     "Gateway (C2-03)" % (tail, head, rel.technology))

    def test_context_relationships_are_refined(self) -> None:
        """C2-08: every Context-view relationship is refined to container level: the same pair
        (either direction), with the Smart Home Platform replaced by an element inside the
        boundary."""
        d = self.view()
        if not (helpers.ROOT / CONTEXT_SOURCE).is_file():
            self.fail("%s does not exist yet (T012)" % CONTEXT_SOURCE)
        context = helpers.load_view(CONTEXT_SOURCE)
        self.assertTrue(context.rels, "the Context view has no relationships")

        def same(c1_alias: str, c2_alias: str) -> bool:
            return self.inside(c2_alias) if c1_alias == BOUNDARY[0] else c1_alias == c2_alias

        arrows = [pair for rel in d.rels for pair in rel.directed_pairs]
        for rel in context.rels:
            with self.subTest(context_line=rel.line, rel="%s -> %s" % (rel.source, rel.target)):
                found = any((same(rel.source, a) and same(rel.target, b))
                            or (same(rel.source, b) and same(rel.target, a)) for a, b in arrows)
                self.assertTrue(found, "the Context relationship %s -> %s has no container-level "
                                       "refinement" % (rel.source, rel.target))

    # ------------------------------------------------------------ probe additions (G-7 preview)
    def preview(self):
        path = helpers.ROOT / PREVIEW
        if not path.is_file():
            self.fail("%s does not exist yet (T016)" % PREVIEW)
        return path, _preview_parts(path.read_text(encoding="utf-8"))

    def test_preview_title_and_narrative(self) -> None:
        """G-7, GEN-07: the preview has an H1 title and a '## Narrative' of 3-6 bullets."""
        _, (h1, bullets, _, _) = self.preview()
        self.assertTrue(h1, "%s needs an H1 title" % PREVIEW)
        self.assertTrue(3 <= len(bullets) <= 6,
                        "the '## Narrative' section has %d bullets; it needs 3-6" % len(bullets))

    def test_preview_image_links_the_render(self) -> None:
        """G-7, GEN-02: an image link whose relative path resolves to the existing render."""
        path, (_, _, images, _) = self.preview()
        render = (helpers.ROOT / RENDER).resolve()
        targets = [(path.parent / unquote(t.split("#", 1)[0])).resolve() for t in images
                   if not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", t)]
        self.assertIn(render, targets, "no image link in %s resolves to %s" % (PREVIEW, RENDER))
        self.assertTrue(render.is_file(), "%s does not exist yet (T014)" % RENDER)

    def test_preview_mermaid_block_equals_the_source(self) -> None:
        """G-7, R-07: exactly one mermaid block, whose content equals the source file exactly."""
        _, (_, _, _, blocks) = self.preview()
        self.assertEqual(len(blocks), 1, "%s needs exactly one ```mermaid block" % PREVIEW)
        source = (helpers.ROOT / SOURCE).read_text(encoding="utf-8")
        self.assertEqual(blocks[0], source[:-1] if source.endswith("\n") else source,
                         "the ```mermaid block in %s differs from %s" % (PREVIEW, SOURCE))

    # ------------------------------------------------------------ review regressions (FND-02)
    def test_device_control_receives_acks_and_looks_up_devices(self) -> None:
        """FND-02-01: the Device Control Service tracks each command's outcome, so the hub's
        acks come back to it through the IoT MQTT Broker (mqttBroker -> deviceControl over
        MQTT/TLS), and it checks the target device in the Device Registry Service
        (deviceControl -> registry over HTTPS). The Component view refines both (data-model
        section 3: "The C3, SEQ and DEP views refine them")."""
        acks = [r for r in self.view().rels if ("mqttBroker", "deviceControl") in r.directed_pairs
                and _names(r.technology, ("MQTT",)) and _names(r.technology, ("TLS",))]
        self.assertTrue(acks, "no mqttBroker -> deviceControl arrow over MQTT/TLS for command acks")
        lookups = [r for r in self.rels_between("deviceControl", "registry", False)
                   if _names(r.technology, ("HTTPS",))]
        self.assertTrue(lookups, "no deviceControl -> registry relationship over HTTPS")

    def test_context_description_has_the_boundary_scope(self) -> None:
        """FND-02-02, C2-08 with C1-01: the Container view puts the Mobile App and Web App inside
        the Smart Home Platform boundary, so the Context view describes the platform as including
        both apps, not as a system 'behind' them."""
        self.view()
        if not (helpers.ROOT / CONTEXT_SOURCE).is_file():
            self.fail("%s does not exist yet (T012)" % CONTEXT_SOURCE)
        system = helpers.load_view(CONTEXT_SOURCE).element(BOUNDARY[0])
        self.assertIsNotNone(system, "the Context view declares no %s" % BOUNDARY[0])
        for app in ("mobile", "web"):
            with self.subTest(app=app):
                self.assertTrue(self.inside(app), "%s must sit inside the boundary" % app)
                self.assertRegex(system.description, r"(?i)\b%s\b" % app,
                                 "the Context description of the platform must name the %s app"
                                 % app)
        self.assertNotRegex(system.description, r"(?i)\b(behind|in front of|used by|serves)\b",
                            "the Context description places the platform outside the apps, but "
                            "the Container boundary holds them")

    def test_identity_flows_are_refined(self) -> None:
        """FND-02-03, C2-08: each flow the Context view names on its Identity Provider arrow is
        drawn at container level: sign-in as the apps' OIDC relationships (R-04), and token
        validation, when C1 names it, as an API Gateway -> idp relationship (the gateway does the
        JWT validation, C2-03)."""
        self.view()
        if not (helpers.ROOT / CONTEXT_SOURCE).is_file():
            self.fail("%s does not exist yet (T012)" % CONTEXT_SOURCE)
        context = helpers.load_view(CONTEXT_SOURCE)
        labels = " ".join(r.label for r in context.rels if "idp" in (r.source, r.target))
        self.assertTrue(labels, "the Context view has no Identity Provider relationship")
        if re.search(r"(?i)\bsign", labels):
            for app in CLIENTS:
                with self.subTest(flow="sign-in", app=app):
                    self.assertTrue(self.rels_between(app, "idp", False),
                                    "C1 names sign-in, but %s -> idp is missing" % app)
        if re.search(r"(?i)\b(validat\w*|verif\w*)\b", labels):
            with self.subTest(flow="token validation"):
                self.assertTrue(self.rels_between("apiGateway", "idp", True),
                                "C1 names token validation (%r), but no apiGateway <-> idp "
                                "relationship refines it" % labels)

    def test_relationship_labels_sit_next_to_their_arrows(self) -> None:
        """FND-02-04, GEN-06: in the committed render every relationship label (intent and
        [technology]) lies within MAX_LABEL_GAP (40 px) of its own arrow, so it reads as that
        arrow's label and not as a free caption."""
        rels = self.view().rels
        render = helpers.ROOT / RENDER
        self.assertTrue(render.is_file(), "%s does not exist yet (T014)" % RENDER)
        drawn = _render_relationships(render.read_text(encoding="utf-8"))
        self.assertEqual(len(drawn), len(rels), "the render draws %d relationships, the source "
                         "has %d" % (len(drawn), len(rels)))
        for rel, (points, texts) in zip(rels, drawn):
            with self.subTest(line=rel.line, rel="%s -> %s" % (rel.source, rel.target)):
                self.assertTrue(texts, "the render draws no label for this relationship")
                first = re.split(r"<br\s*/?>", rel.label)[0].strip()
                self.assertEqual(texts[0][0].strip(), first, "render and source are out of order")
                box = (min(b[0] for _, b in texts), min(b[1] for _, b in texts),
                       max(b[2] for _, b in texts), max(b[3] for _, b in texts))
                gap = _gap(points, box)
                self.assertLessEqual(gap, MAX_LABEL_GAP, "the label %r sits %.0f px from its arrow"
                                     % (first, gap))

    def test_preview_names_the_reference_render(self) -> None:
        """FND-02-05: the '## Source' section says the image is the reference render and that a
        live Mermaid preview of the block may lay labels out differently."""
        path, _ = self.preview()
        prose = _section_prose(path.read_text(encoding="utf-8"), "Source")
        self.assertRegex(prose, r"(?i)reference render",
                         "'## Source' must say the committed SVG is the reference render")
        self.assertRegex(prose, r"(?i)live\b.*\bpreview",
                         "'## Source' must say a live Mermaid preview may differ")

    def test_data_stores_name_their_owning_services(self) -> None:
        """FND-02-06, C2-05: every data store shows its owning service: each container with a
        relationship into the store is named, by its canonical name, in the store's
        description."""
        d = self.view()
        names = {e.alias: e.name for e in self.catalogue}
        for db in DATABASES:
            store = d.element(db)
            owners = sorted({tail for r in d.rels for tail, head in r.directed_pairs
                             if head == db and tail in CONTAINERS})
            with self.subTest(store=db):
                self.assertIsNotNone(store, "%s is not declared" % db)
                self.assertTrue(owners, "no service writes to %s" % db)
                missing = [names[o] for o in owners if names[o] not in store.description]
                self.assertEqual(missing, [], "the %s description %r does not name its owning "
                                 "service(s)" % (names[db], store.description))


if __name__ == "__main__":
    unittest.main()
