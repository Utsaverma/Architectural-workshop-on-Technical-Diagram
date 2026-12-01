"""Check-first tests for the sequence view "switch ON a smart light" (T017, TASK-03).

Contract: specs/001-smart-home-architecture/contracts/diagram-contracts.md section 4 (S-a..S-h),
plus the per-view parts of section 0 that the tests own (G-2 title, G-3 labels, G-4 aliases,
G-5 size). S-i (the optional notification) is a review item and is not checked here.

The probe step added stricter readings of S-d, S-e, S-f and S-g, the assignment.md section 5.5
acceptance criteria (SEQ-01..SEQ-07), the data-model section 5 MQTT topics, and the preview
narrative items from the plan (T020) and the spec.md edge cases.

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

# Probe additions (test-writer, TASK-03 step 3). Each test below names the rule or the
# acceptance text it comes from.
PREVIEW = "docs/views/sequence/seq-switch-on-light.md"
# data-model.md section 5: the MQTT topics (cloud -> hub, hub -> cloud).
COMMAND_TOPIC = "homes/{homeId}/devices/{deviceId}/commands"
STATE_TOPIC = "homes/{homeId}/devices/{deviceId}/state"
# data-model.md section 1.1, X-DEV technology: the local protocols between hub and device.
LOCAL_PROTOCOL = re.compile(r"Zigbee|Z-Wave|Thread|Matter|Wi-?Fi", re.I)
# assignment.md SEQ-07 key data 'state: ON'.
STATE_ON = re.compile(r"state\s*:\s*ON\b")
BR = re.compile(r"<br\s*/?>", re.I)


def flat(text):
    """Text without <br> tags and whitespace, so a topic wrapped over lines still matches."""
    return re.sub(r"\s+", "", BR.sub("", text))


def branch_messages(d, key):
    """Messages inside the 'alt' branch key = (block index, keyword, label), nested ones included."""
    return [m for m in d.messages if any((r.block, r.keyword, r.label) == key for r in m.blocks)]


def failure_branches(d):
    """Keys of the 'alt' branches whose label or messages name TIMED_OUT or FAILED (S-g)."""
    out = set()
    for idx, blk in enumerate(d.blocks):
        if blk.kind != "alt":
            continue
        for keyword, label in blk.branches:
            key = (idx, keyword, label)
            text = "\n".join([label] + [m.text for m in branch_messages(d, key)])
            if FAILURE_WORDS.search(text):
                out.add(key)
    return out


def in_branches(message, keys):
    return any((r.block, r.keyword, r.label) in keys for r in message.blocks)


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

    # ================================================================= probe additions
    # ----------------------------------------------------------------- G-1 traceability
    def test_g_1_satisfies_lists_the_automated_rules_requirements(self):
        """G-1/GEN-09: the view claims SEQ-01..SEQ-07, the Req column of rules S-a..S-h."""
        ids = self.view().satisfies or []
        for rid in ["SEQ-%02d" % n for n in range(1, 8)]:
            self.assertIn(rid, ids, "G-1: the '%%%% Satisfies:' line must list %s" % rid)

    # ----------------------------------------------------------------- S-d, SEQ-01
    def test_s_d_happy_path_holds_outside_the_failure_branch(self):
        """S-d with SEQ-01: the ordered chain, ending at both clients, is on the happy path.
        A message inside a TIMED_OUT/FAILED 'alt' branch does not count for it."""
        d = self.view()
        fail = failure_branches(d)
        happy = [m for m in d.messages if not in_branches(m, fail)]
        at = -1
        for source, target in HAPPY_PATH:
            found = next((m.index for m in happy if m.index > at and m.target == target
                          and (source is None or m.source == source)), None)
            self.assertIsNotNone(found, "S-d: no %s->%s message after message %d outside the "
                                 "TIMED_OUT/FAILED branch" % (source or "<any>", target, at))
            at = found
        for client in ("mobile", "web"):
            self.assertTrue(any(m.index > at and (m.source, m.target) == ("realtime", client) for m in happy),
                            "S-d: realtime->%s must follow eventBus->realtime outside the TIMED_OUT/FAILED "
                            "branch" % client)

    def test_seq_01_both_clients_get_the_confirmed_on_state(self):
        """SEQ-01/SEQ-04 and US2 scenario 1: the flow ends with the confirmed ON state on both
        clients, so a happy-path realtime->client message carries 'state: ON'."""
        d = self.view()
        fail = failure_branches(d)
        for client in ("mobile", "web"):
            pushes = [m for m in d.messages if (m.source, m.target) == ("realtime", client)
                      and not in_branches(m, fail)]
            self.assertTrue(any(STATE_ON.search(m.text) for m in pushes),
                            "SEQ-01: a realtime->%s message outside the failure branch must carry "
                            "'state: ON'" % client)

    # ----------------------------------------------------------------- S-e, SEQ-02, SEQ-07
    def test_s_e_terms_are_in_message_or_note_text(self):
        """S-e as written: the terms are in message or note text, not only in a block label."""
        d = self.view()
        text = "\n".join([m.text for m in d.messages] + [n.text for n in d.notes]).lower()
        self.assertTrue("jwt" in text or "token" in text, "S-e: a message or note must mention the JWT/token")
        for word in ("authoriz", "validat", "commandid"):
            self.assertIn(word, text, "S-e: a message or note must contain %r" % word)

    def test_seq_02_api_gateway_validates_the_jwt(self):
        """SEQ-02: 'JWT validation (API Gateway)': a message to or from apiGateway, or a note
        over it, says the JWT/token is validated."""
        d = self.view()
        texts = [m.text for m in d.messages if "apiGateway" in (m.source, m.target)]
        texts += [n.text for n in d.notes if "apiGateway" in n.participants]
        ok = [t for t in texts if "validat" in t.lower() and ("jwt" in t.lower() or "token" in t.lower())]
        self.assertTrue(ok, "SEQ-02: the API Gateway must validate the JWT/token")

    def test_seq_07_messages_carry_the_key_data(self):
        """SEQ-07: messages carry the key data deviceId, commandId and 'state: ON'."""
        text = "\n".join(m.text for m in self.view().messages)
        for key in ("deviceid", "commandid"):
            self.assertIn(key, text.lower(), "SEQ-07: the messages must carry %r" % key)
        self.assertRegex(text, STATE_ON, "SEQ-07: the messages must carry 'state: ON'")

    # ----------------------------------------------------------------- S-f, SEQ-05
    def accept_replies(self):
        """apiGateway->mobile messages with '202' between mobile->apiGateway and hub->light."""
        request, to_light = self.find("mobile", "apiGateway"), self.find("hub", "light")
        self.assertIsNotNone(request, "S-f: no mobile->apiGateway request")
        self.assertIsNotNone(to_light, "S-f: no hub->light message")
        return [m for m in self.view().messages if (m.source, m.target) == ("apiGateway", "mobile")
                and "202" in m.text and request < m.index < to_light]

    def test_s_f_202_answers_the_command_request(self):
        """S-f: the '202' is a response: apiGateway answers mobile's request before hub->light."""
        self.assertTrue(self.accept_replies(), "S-f: an apiGateway->mobile '202' must answer mobile->apiGateway "
                        "before hub->light")

    def test_seq_05_202_reply_carries_the_command_id(self):
        """SEQ-05: an immediate '202 Accepted {commandId}' reply."""
        replies = self.accept_replies()
        self.assertTrue(any("commandid" in m.text.lower() for m in replies),
                        "SEQ-05: the 202 reply to mobile must carry the commandId")

    # ----------------------------------------------------------------- S-g, SEQ-06
    def test_s_g_failure_branch_does_not_show_the_light_on(self):
        """SEQ-06 and US2 scenario 3: in the failure branch the light's shown state does not
        change, so no message to mobile or web there carries 'state: ON'."""
        d = self.view()
        fail = failure_branches(d)
        self.assertTrue(fail, "S-g: no 'alt' branch names TIMED_OUT or FAILED")
        for m in d.messages:
            if in_branches(m, fail) and m.target in ("mobile", "web"):
                self.assertNotRegex(m.text, STATE_ON, "SEQ-06: line %d tells %s 'state: ON' in the failure "
                                    "branch" % (m.line, m.target))

    # ----------------------------------------------------------------- SEQ-03, data-model 5
    def test_seq_03_broker_to_hub_is_mqtt_over_tls(self):
        """SEQ-03: IoT MQTT Broker -> Smart Home Hub (MQTT/TLS)."""
        msgs = [m for m in self.view().messages if (m.source, m.target) == ("mqttBroker", "hub")]
        self.assertTrue(msgs, "SEQ-03: no mqttBroker->hub message")
        for m in msgs:
            for word in ("mqtt", "tls"):
                self.assertIn(word, m.text.lower(), "SEQ-03: line %d must mention %s" % (m.line, word.upper()))

    def test_seq_03_hub_and_light_talk_a_local_protocol(self):
        """SEQ-03: Smart Home Hub <-> Smart Light over a local protocol (data-model X-DEV)."""
        for pair in (("hub", "light"), ("light", "hub")):
            msgs = [m for m in self.view().messages if (m.source, m.target) == pair]
            self.assertTrue(msgs, "SEQ-03: no %s->%s message" % pair)
            for m in msgs:
                self.assertRegex(m.text, LOCAL_PROTOCOL, "SEQ-03: line %d must name the local protocol "
                                 "(Zigbee, Z-Wave, Thread/Matter or Wi-Fi)" % m.line)

    def test_mqtt_topics_follow_the_data_model(self):
        """Plan step T018 and data-model section 5: the command and state topics."""
        d = self.view()
        for pair, topic in ((("deviceControl", "mqttBroker"), COMMAND_TOPIC), (("hub", "mqttBroker"), STATE_TOPIC)):
            msgs = [m for m in d.messages if (m.source, m.target) == pair]
            self.assertTrue(any(flat(topic) in flat(m.text) for m in msgs),
                            "data-model 5: a %s->%s message must name the topic %s" % (pair[0], pair[1], topic))

    # ----------------------------------------------------------------- preview narrative
    def narrative(self):
        """The '## Narrative' section of the preview page, up to the next '## ' heading."""
        try:
            lines = (helpers.ROOT / PREVIEW).read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            self.fail("%s cannot be read: %s" % (PREVIEW, exc))
        start = next((i for i, ln in enumerate(lines) if ln.strip() == "## Narrative"), None)
        self.assertIsNotNone(start, "G-7: %s has no '## Narrative' section" % PREVIEW)
        out = []
        for ln in lines[start + 1:]:
            if ln.startswith("## "):
                break
            out.append(ln)
        return "\n".join(out)

    def test_t020_narrative_covers_acceptance_confirmation_and_failure(self):
        """Plan T020 and Done when: the narrative covers acceptance vs confirmation, both
        clients and the failure branch."""
        text = self.narrative()
        low = text.lower()
        self.assertIn("accept", low, "T020: the narrative must explain the command acceptance")
        self.assertIn("confirm", low, "T020: the narrative must explain the state confirmation")
        for client in ("Mobile App", "Web App"):
            self.assertIn(client, text, "T020: the narrative must name the %s" % client)
        self.assertTrue("fail" in low or "timed_out" in low, "T020: the narrative must cover the failure branch")

    def test_edge_case_narrative_notes_one_connected_client(self):
        """spec.md Edge Cases: with only one client connected, a disconnected client sees the
        current state when it reconnects. The narrative notes this."""
        self.assertIn("reconnect", self.narrative().lower(),
                      "Edge case: the narrative must note that a disconnected client catches up when it reconnects")


if __name__ == "__main__":
    unittest.main()
