"""Check-first tests for the sequence view "switch ON a smart light" (T017, TASK-03).

Contract: specs/001-smart-home-architecture/contracts/diagram-contracts.md section 4 (S-a..S-h),
plus the per-view parts of section 0 that the tests own (G-2 title, G-3 labels, G-4 aliases,
G-5 size). S-i (the optional notification) is a review item and is not checked here.

The source is parsed with tests/helpers.py (research.md R-04), never the rendered SVG. A
missing source makes every test fail, so the red run before authoring is visible.
"""
import re
import unittest

from tests import helpers

VIEW = "diagrams/sequence/seq-switch-on-light.mmd"

# S-b: participants (or actors) the view must declare with 'as <canonical name>'.
REQUIRED_PARTICIPANTS = (
    "owner", "mobile", "web", "apiGateway", "deviceControl", "mqttBroker",
    "hub", "light", "deviceState", "eventBus", "realtime",
)

# S-d: the happy path, in this order. None as a source means "any participant".
HAPPY_PATH = (
    ("mobile", "apiGateway"),
    ("apiGateway", "deviceControl"),
    ("deviceControl", "mqttBroker"),
    ("mqttBroker", "hub"),
    ("hub", "light"),
    ("light", "hub"),
    ("hub", "mqttBroker"),
    (None, "deviceState"),
    ("deviceState", "eventBus"),
    ("eventBus", "realtime"),
)

FAILURE_WORDS = re.compile(r"TIMED_OUT|FAILED")
WSS_WORDS = re.compile(r"WSS|WebSocket", re.I)


class SequenceSwitchOnLightTest(unittest.TestCase):
    """S-a..S-h and G-2..G-5 for diagrams/sequence/seq-switch-on-light.mmd."""

    diagram = None
    load_error = None

    @classmethod
    def setUpClass(cls):
        try:
            cls.diagram = helpers.load_view(VIEW)
        except OSError as exc:  # the source does not exist yet (the check-first red run)
            cls.load_error = "%s cannot be read: %s" % (VIEW, exc)

    # ----------------------------------------------------------------- helpers
    def view(self):
        if self.diagram is None:
            self.fail(self.load_error or "%s was not loaded" % VIEW)
        return self.diagram

    def all_text(self):
        """Message texts, note texts and block branch labels, joined (S-e, S-f)."""
        d = self.view()
        parts = [m.text for m in d.messages] + [n.text for n in d.notes]
        for blk in d.blocks:
            parts.extend(label for _, label in blk.branches)
        return "\n".join(parts)

    def find(self, source, target, after=-1):
        """Index of the first message source->target after index 'after', or None."""
        for m in self.view().messages:
            if m.index > after and m.target == target and (source is None or m.source == source):
                return m.index
        return None

    # ----------------------------------------------------------------- S-a, G-2
    def test_s_a_is_a_titled_sequence_diagram(self):
        d = self.view()
        self.assertEqual(d.type, "sequenceDiagram", "S-a: the diagram type must be sequenceDiagram")
        self.assertTrue((d.title or "").strip(), "S-a/G-2: the view needs a 'title' statement")

    def test_parser_reads_every_line(self):
        d = self.view()
        self.assertEqual(d.warnings, [], "the source must be fully readable by tests/helpers.py")

    # ----------------------------------------------------------------- S-b, G-4, G-5
    def test_s_b_declares_the_catalogue_participants(self):
        d = self.view()
        names = {e.alias: e.name for e in helpers.load_catalogue()}
        for alias in REQUIRED_PARTICIPANTS:
            p = d.participant(alias)
            self.assertIsNotNone(p, "S-b: participant %r is missing" % alias)
            self.assertTrue(p.declared, "S-b: %r must be declared as participant/actor, not implicit" % alias)
            self.assertEqual(p.label, names[alias],
                             "S-b: %r must be declared 'as %s'" % (alias, names[alias]))

    def test_g_4_aliases_carry_canonical_names(self):
        problems = helpers.check_aliases(self.view(), helpers.load_catalogue())
        self.assertEqual(problems, [], "G-4:\n" + "\n".join(problems))

    def test_g_5_at_most_15_participants(self):
        problems = helpers.check_size(self.view())
        self.assertEqual(problems, [], "G-5:\n" + "\n".join(problems))

    # ----------------------------------------------------------------- G-3
    def test_g_3_every_message_and_note_is_labelled(self):
        d = self.view()
        self.assertTrue(d.messages, "the view has no messages")
        for m in d.messages:
            self.assertTrue(m.text.strip(), "G-3: line %d: message %s->%s has no label"
                            % (m.line, m.source, m.target))
        for n in d.notes:
            self.assertTrue(n.text.strip(), "G-3: line %d: note has no text" % n.line)

    # ----------------------------------------------------------------- S-c
    def test_s_c_first_message_is_owner_to_mobile(self):
        first = self.view().messages[0] if self.view().messages else None
        self.assertIsNotNone(first, "S-c: the view has no messages")
        self.assertEqual((first.source, first.target), ("owner", "mobile"),
                         "S-c: the first message must be owner->mobile")

    # ----------------------------------------------------------------- S-d
    def test_s_d_happy_path_in_order_and_both_clients_confirmed(self):
        at = -1
        for source, target in HAPPY_PATH:
            found = self.find(source, target, at)
            self.assertIsNotNone(found, "S-d: no %s->%s message after message %d"
                                 % (source or "<any>", target, at))
            at = found
        for client in ("mobile", "web"):
            self.assertIsNotNone(self.find("realtime", client, at),
                                 "S-d: realtime->%s must follow eventBus->realtime" % client)

    # ----------------------------------------------------------------- S-e
    def test_s_e_command_processing_terms(self):
        text = self.all_text().lower()
        self.assertTrue("jwt" in text or "token" in text, "S-e: mention the JWT/token validation")
        for word in ("authoriz", "validat", "commandid"):
            self.assertIn(word, text, "S-e: the message/note text must contain %r" % word)

    def test_s_e_publish_to_broker_names_mqtt(self):
        pubs = [m for m in self.view().messages if (m.source, m.target) == ("deviceControl", "mqttBroker")]
        self.assertTrue(pubs, "S-e: no deviceControl->mqttBroker message")
        for m in pubs:
            self.assertIn("mqtt", m.text.lower(), "S-e: line %d must mention MQTT" % m.line)

    # ----------------------------------------------------------------- S-f
    def test_s_f_202_reaches_mobile_before_the_light_is_switched(self):
        d = self.view()
        to_light = self.find("hub", "light")
        self.assertIsNotNone(to_light, "S-f: no hub->light message")
        accepted = [m for m in d.messages if m.target == "mobile" and "202" in m.text and m.index < to_light]
        self.assertTrue(accepted, "S-f: a '202' response must reach mobile before hub->light")
        self.assertIn("pending", self.all_text().lower(), "S-f: the text must show the 'pending' state")

    # ----------------------------------------------------------------- S-g
    def test_s_g_failure_branch_tells_both_clients(self):
        """S-g, read with SEQ-06: one branch of an 'alt' block carries TIMED_OUT or FAILED
        (in its label or its messages) and, inside that branch, both mobile and web get a message."""
        d = self.view()
        alts = [i for i, b in enumerate(d.blocks) if b.kind == "alt"]
        self.assertTrue(alts, "S-g: no 'alt' block")
        for idx in alts:
            for keyword, label in d.blocks[idx].branches:
                inside = [m for m in d.messages
                          if any(r.block == idx and r.keyword == keyword and r.label == label
                                 for r in m.blocks)]
                text = "\n".join([label] + [m.text for m in inside])
                targets = {m.target for m in inside}
                if FAILURE_WORDS.search(text) and {"mobile", "web"} <= targets:
                    return
        self.fail("S-g: no 'alt' branch mentions TIMED_OUT or FAILED and sends messages to both "
                  "mobile and web")

    # ----------------------------------------------------------------- S-h
    def test_s_h_client_updates_go_over_wss(self):
        d = self.view()
        for client in ("mobile", "web"):
            pushes = [m for m in d.messages if (m.source, m.target) == ("realtime", client)]
            self.assertTrue(pushes, "S-h: no realtime->%s message" % client)
            for m in pushes:
                self.assertRegex(m.text, WSS_WORDS, "S-h: line %d must mention WSS or WebSocket" % m.line)


if __name__ == "__main__":
    unittest.main()
