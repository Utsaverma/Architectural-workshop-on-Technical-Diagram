"""Check-first contract test for the v2 offline local fallback views (TASK-08, T037).

Contract: specs/001-smart-home-architecture/contracts/diagram-contracts.md section 6 (V-a..V-d).
Requirement: AI-03 (assignment.md section 5.7, decision D-05: offline local fallback); spec.md
User Story 6, scenarios 1 and 2. Names and aliases come from data-model.md section 1; the v2
elements are section 1.5. Parsing is tests/helpers.py (research.md R-04).

Reuse (plan step 1). V-a, V-b and V-c say the v2 views meet the rules of contract sections 2, 4
and 5, so the v1 test classes run on the v2 files, every check included (the contract rules,
the probe additions and the review regressions):

* V2ContainerTest runs test_c2_container.C2ContainerTest on diagrams/v2/c2-container.mmd;
* V2SequenceTest runs test_seq_switch_on_light.SequenceSwitchOnLightTest on
  diagrams/v2/seq-switch-on-light.mmd;
* V2DeploymentTest, V2DeploymentProbeTest and V2DeploymentReviewFixTest run the three
  test_deployment classes on diagrams/v2/deployment.mmd.

The v1 methods read their file paths from module constants (SOURCE, VIEW, RENDER, PREVIEW).
`_on_v2` gives each inherited method, and each module-level helper it calls, a copy of its
module's namespace with those constants set to the v2 paths. The v1 test modules themselves
are not changed. Only these definitions differ from v1, each for a reason the contract gives:

* V-a: the Smart Home Hub becomes `System_Boundary(hub, "Smart Home Hub")` (or a
  `Container_Boundary`) around the section 1.5 components, so C2-e takes `hub` as a boundary
  outside the platform, and the section 1.5 elements count as catalogue elements.
* V-b: the cloud path sits in one branch of the new "cloud unreachable" alt block, so the v1
  TIMED_OUT branch is an alt nested inside it. The v1 probe tests call a branch the failure
  branch when any message in it, nested ones included, names TIMED_OUT or FAILED; that would
  make the whole cloud branch a failure branch. Here a branch is a failure branch when its own
  label, or a message whose innermost alt branch it is, names TIMED_OUT or FAILED. For a view
  with one alt block, as v1 has, the two readings are the same.

V-d checks the v1 sources. EvolutionSummaryTest encodes US6 scenario 2 and plan step 4 (T042):
the "Architecture evolution" section of docs/ai-mcp-notes.md lists every changed element (each
alias whose declaration differs between a v1 view and its v2 view) and every affected view.

Probe additions (test-writer, TASK-08 #4). V2SequenceProbeTest reads the section 4 rules on the
cloud path itself (V-b): the inherited S-d, SEQ-01 and S-g checks can be met by the resync block
after the alt, or by the whole cloud branch, which holds both the TIMED_OUT text and the
happy-path pushes. It also checks US6 scenario 1 ("through the hub") in the sequence.
V2HubProbeTest checks, on the v2 Container and Deployment views, US6 scenario 1 (a client
reaches the devices through the hub), and the local automation and the reconnect sync of the
US6 goal and independent test.
"""
from __future__ import annotations

import re
import types
import unittest

from tests import helpers
from tests import test_c2_container as c2
from tests import test_deployment as dep
from tests import test_seq_switch_on_light as seq

# path rule: diagrams/<p>.mmd -> rendered/<p>.svg -> docs/views/<p>.md
C2_SOURCE = "diagrams/v2/c2-container.mmd"
C2_RENDER = "rendered/v2/c2-container.svg"
C2_PREVIEW = "docs/views/v2/c2-container.md"
SEQ_SOURCE = "diagrams/v2/seq-switch-on-light.mmd"
SEQ_PREVIEW = "docs/views/v2/seq-switch-on-light.md"
DEP_SOURCE = "diagrams/v2/deployment.mmd"
DEP_RENDER = "rendered/v2/deployment.svg"
DEP_PREVIEW = "docs/views/v2/deployment.md"
# each v2 view and the v1 view it evolves (contract section 6)
PAIRS = (
    ("diagrams/c4/c2-container.mmd", C2_SOURCE),
    ("diagrams/sequence/seq-switch-on-light.mmd", SEQ_SOURCE),
    ("diagrams/deployment/deployment.mmd", DEP_SOURCE),
)
V2_DIR = "diagrams/v2"
REQUIREMENT = "AI-03"
# data-model.md section 1.5, in table order; V-a and V-c name all four, V-b names two
LOCAL = ("localApi", "localAutomation", "cloudSync", "localStore")
SEQ_LOCAL = ("localApi", "cloudSync")
HUB = ("hub", "Smart Home Hub")
HUB_BOUNDARY_MACROS = ("System_Boundary", "Container_Boundary")
CLIENTS = ("mobile", "web")
LAN = ("LAN",)
# plan, Security-relevant line: the reviewer checks that the LAN path is authenticated in the
# labels. A LAN request names its transport security and the credential it carries.
SECURE_TRANSPORT = re.compile(r"\b(HTTPS|TLS|WSS)\b")
CREDENTIAL = re.compile(r"\bJWT\b|\btoken\b", re.I)
CLOUD_UNREACHABLE = re.compile(r"cloud unreachable", re.I)
NOTES = "docs/ai-mcp-notes.md"
SUMMARY_HEADING = "Architecture evolution"


# =========================================================================== reuse machinery
def _rebind(func, namespace):
    """A copy of a function that looks its globals up in `namespace`."""
    copy = types.FunctionType(func.__code__, namespace, func.__name__, func.__defaults__,
                              func.__closure__)
    copy.__kwdefaults__ = func.__kwdefaults__
    copy.__doc__ = func.__doc__
    copy.__qualname__ = func.__qualname__
    return copy


def _on_v2(module, **replace):
    """Class decorator: the methods a v2 test class inherits from `module`'s test classes run
    with `module`'s globals, except for the names in `replace` (the v2 paths, and any helper
    the contract reads differently). Module-level functions of `module` are copied the same
    way, so a helper such as test_deployment._svg_edges reads the v2 render too. A method the
    v2 class defines itself is kept as written."""
    namespace = dict(vars(module))
    namespace.update(replace)
    for name, value in list(namespace.items()):
        if name not in replace and isinstance(value, types.FunctionType) \
                and value.__module__ == module.__name__:
            namespace[name] = _rebind(value, namespace)

    def decorate(cls):
        own = set(vars(cls))
        for base in reversed(cls.__mro__[1:]):
            if base.__module__ != module.__name__:
                continue
            for name, value in vars(base).items():
                if name in own:
                    continue
                if isinstance(value, types.FunctionType):
                    setattr(cls, name, _rebind(value, namespace))
                elif isinstance(value, classmethod):
                    setattr(cls, name, classmethod(_rebind(value.__func__, namespace)))
        return cls
    return decorate


def _innermost_alt(message):
    """(block, keyword, label) of the innermost alt branch a message sits in, or None."""
    ref = next((r for r in reversed(message.blocks) if r.kind == "alt"), None)
    return None if ref is None else (ref.block, ref.keyword, ref.label)


def _failure_branches_nested(d):
    """V-b reading of the v1 failure branch (S-g, SEQ-06) for nested alt blocks: the keys of
    the alt branches whose own label, or whose own messages (those whose innermost alt branch
    it is), name TIMED_OUT or FAILED."""
    out = set()
    for idx, blk in enumerate(d.blocks):
        if blk.kind != "alt":
            continue
        for keyword, label in blk.branches:
            key = (idx, keyword, label)
            own = [m.text for m in d.messages if _innermost_alt(m) == key]
            if seq.FAILURE_WORDS.search("\n".join([label] + own)):
                out.add(key)
    return out


def _catalogue():
    return helpers.load_catalogue()


def _local_entries():
    return [e for e in _catalogue() if e.section.split()[0] == "1.5"]


def _cloud_side():
    """Data-model section 1.2 containers other than the two client apps: the cloud backend."""
    return {e.alias for e in _catalogue() if e.section.split()[0] == "1.2"} - set(CLIENTS)


def _load(path):
    p = helpers.ROOT / path
    return helpers.load_view(path) if p.is_file() else None


# =========================================================================== V-a
@_on_v2(c2, SOURCE=C2_SOURCE, RENDER=C2_RENDER, PREVIEW=C2_PREVIEW)
class V2ContainerTest(c2.C2ContainerTest):
    """V-a: every contract section 2 rule (and every v1 C2 check) on the v2 Container view,
    plus the hub boundary with the section 1.5 components and the LAN path."""

    # The v1 setUpClass sets 'diagram' only when the source exists. Without this line a missing
    # v2 source would fall back to the v1 class's loaded view.
    diagram = None

    # ----------------------------------------------------------------- section 2, read for V-a
    def test_externals_outside_boundary(self) -> None:
        """C2-e with V-a: owner and member (Person) and devices, idp, push (external) sit outside
        the platform; the Smart Home Hub is the boundary V-a names, also outside it."""
        d = self.view()
        for alias in c2.PEOPLE + tuple(a for a in c2.EXTERNALS if a != HUB[0]):
            with self.subTest(alias=alias):
                e = d.element(alias)
                self.assertIsNotNone(e, "%s is not declared" % alias)
                if alias in c2.PEOPLE:
                    self.assertEqual(e.kind, "person")
                else:
                    self.assertTrue(e.external, "%s must be an external element" % alias)
                self.assertFalse(self.inside(alias), "%s must sit outside the boundary" % alias)
        with self.subTest(alias=HUB[0]):
            b = d.boundary(HUB[0])
            self.assertIsNotNone(b, "V-a: System_Boundary(hub, \"Smart Home Hub\") is missing")
            self.assertIn(b.macro, HUB_BOUNDARY_MACROS)
            self.assertEqual(b.label, HUB[1])
            self.assertFalse(self.inside(HUB[0]), "the hub boundary must sit outside the platform")

    def test_elements_come_from_the_catalogue(self) -> None:
        """Constitution IV with V-a: every element is a data-model section 1.1, 1.2 or 1.5
        entry."""
        allowed = {e.alias for e in self.catalogue if c2._section(e) in ("1.1", "1.2", "1.5")}
        extra = [e.alias for e in self.view().elements if e.alias not in allowed]
        self.assertEqual(extra, [])

    # ----------------------------------------------------------------- V-a additions
    def test_v_a_satisfies_ai_03(self) -> None:
        """G-1: the v2 view lists AI-03, the requirement it evolves the design for."""
        self.assertIn(REQUIREMENT, self.view().satisfies or [])

    def test_v_a_hub_is_one_boundary(self) -> None:
        """V-a: the hub is declared once, as the boundary; it is not also an element."""
        d = self.view()
        self.assertIsNone(d.element(HUB[0]), "hub is the boundary in v2; do not declare it again")
        self.assertEqual(len([b for b in d.boundaries if b.alias == HUB[0]]), 1)

    def test_v_a_local_components_sit_in_the_hub_boundary(self) -> None:
        """V-a: localApi, localAutomation, cloudSync and localStore sit inside the hub boundary
        (so outside the platform), each with a technology (C2-09)."""
        d = self.view()
        for alias in LOCAL:
            with self.subTest(alias=alias):
                e = d.element(alias)
                self.assertIsNotNone(e, "V-a: %s is not declared" % alias)
                self.assertIn(HUB[0], d.ancestors(alias), "V-a: %s must sit inside the hub boundary"
                              % alias)
                self.assertFalse(self.inside(alias), "%s must sit outside the platform" % alias)
                self.assertTrue(e.technology.strip(), "%s needs a technology (C2-09)" % alias)

    def test_v_a_mobile_reaches_the_local_api_over_the_lan(self) -> None:
        """V-a: a relationship mobile -> localApi whose technology mentions LAN."""
        rels = [r for r in self.rels_between("mobile", "localApi", False) if c2._names(r.technology, LAN)]
        self.assertTrue(rels, "V-a: no mobile -> localApi relationship with LAN in its technology")

    def test_v_a_lan_path_is_authenticated(self) -> None:
        """Plan (Security-relevant line), US6 scenario 1: the mobile -> localApi relationship
        names its transport security (HTTPS, TLS or WSS) and the credential (JWT or token)."""
        rels = self.rels_between("mobile", "localApi", False)
        self.assertTrue(rels, "V-a: no mobile -> localApi relationship")
        for rel in rels:
            with self.subTest(line=rel.line):
                text = "%s %s" % (rel.label, rel.technology)
                self.assertRegex(text, SECURE_TRANSPORT, "the LAN path must name HTTPS, TLS or WSS")
                self.assertRegex(text, CREDENTIAL, "the LAN path must name the JWT or token it checks")

    def test_v_a_local_components_take_part_in_relationships(self) -> None:
        """US6 independent test: the local control path, the local automation and the reconnect
        sync are drawn, so each section 1.5 component has a relationship."""
        d = self.view()
        ends = {a for r in d.rels for a in (r.source, r.target)}
        self.assertEqual([a for a in LOCAL if a not in ends], [],
                         "these section 1.5 components have no relationship")

    def test_v_a_local_store_names_its_owners(self) -> None:
        """C2-05 / FND-02-06 applied to the new store: the Local State Store description names,
        by canonical name, every hub component with a relationship into it."""
        d = self.view()
        names = {e.alias: e.name for e in self.catalogue}
        store = d.element("localStore")
        self.assertIsNotNone(store, "localStore is not declared")
        owners = sorted({tail for r in d.rels for tail, head in r.directed_pairs
                         if head == "localStore" and tail in LOCAL})
        self.assertTrue(owners, "no hub component writes to the Local State Store")
        missing = [names[o] for o in owners if names[o] not in store.description]
        self.assertEqual(missing, [], "the Local State Store description must name its owners")


# =========================================================================== V-b
@_on_v2(seq, VIEW=SEQ_SOURCE, PREVIEW=SEQ_PREVIEW, failure_branches=_failure_branches_nested)
class V2SequenceTest(seq.SequenceSwitchOnLightTest):
    """V-b: the contract section 4 rules (and every v1 sequence check) on the v2 sequence view
    for the cloud path, plus the "cloud unreachable" branch and the resync after it."""

    # As in V2ContainerTest: a missing v2 source must not fall back to the v1 class's view.
    diagram = None
    load_error = None

    def unreachable_branches(self):
        """Keys (block, keyword, label) of the alt branches labelled 'cloud unreachable'."""
        d = self.view()
        return [(idx, kw, label) for idx, blk in enumerate(d.blocks) if blk.kind == "alt"
                for kw, label in blk.branches if CLOUD_UNREACHABLE.search(label)]

    def test_v_b_satisfies_ai_03(self):
        """G-1: the v2 view lists AI-03."""
        self.assertIn(REQUIREMENT, self.view().satisfies or [])

    def test_v_b_declares_the_local_participants(self):
        """V-b with G-4: the Local Control API and the Cloud Sync Agent are declared with their
        canonical names (data-model section 1.5, Views column: v2 SEQ)."""
        d = self.view()
        names = {e.alias: e.name for e in helpers.load_catalogue()}
        for alias in SEQ_LOCAL:
            with self.subTest(alias=alias):
                p = d.participant(alias)
                self.assertIsNotNone(p, "V-b: participant %r is missing" % alias)
                self.assertTrue(p.declared, "V-b: %r must be declared, not implicit" % alias)
                self.assertEqual(p.label, names[alias])

    def test_v_b_only_section_1_5_aliases_drawn_for_seq(self):
        """Data-model section 1.5, Views column: only localApi and cloudSync appear in v2 SEQ."""
        d = self.view()
        others = [a for a in LOCAL if a not in SEQ_LOCAL and d.participant(a) is not None]
        self.assertEqual(others, [])

    def test_v_b_cloud_unreachable_branch_uses_the_local_api(self):
        """V-b, US6 scenario 1: an alt branch labelled 'cloud unreachable' holds mobile ->
        localApi and a message to light."""
        d = self.view()
        keys = self.unreachable_branches()
        self.assertTrue(keys, "V-b: no alt branch label contains 'cloud unreachable'")
        for key in keys:
            msgs = seq.branch_messages(d, key)
            if ("mobile", "localApi") in {(m.source, m.target) for m in msgs} \
                    and any(m.target == "light" for m in msgs):
                return
        self.fail("V-b: no 'cloud unreachable' branch holds mobile->localApi and a message to light")

    def test_v_b_cloud_unreachable_branch_stays_on_the_home_side(self):
        """US6 scenario 1: when the cloud is unreachable, no message in that branch goes to or
        comes from a cloud backend container (data-model section 1.2 other than the apps)."""
        d = self.view()
        cloud = _cloud_side()
        keys = self.unreachable_branches()
        self.assertTrue(keys, "V-b: no alt branch label contains 'cloud unreachable'")
        for key in keys:
            for m in seq.branch_messages(d, key):
                with self.subTest(line=m.line):
                    self.assertNotIn(m.source, cloud)
                    self.assertNotIn(m.target, cloud)

    def test_v_b_state_syncs_after_the_block(self):
        """V-b: after the 'cloud unreachable' alt block, outside it, a cloudSync -> mqttBroker
        message syncs state."""
        d = self.view()
        blocks = {key[0] for key in self.unreachable_branches()}
        self.assertTrue(blocks, "V-b: no alt branch label contains 'cloud unreachable'")
        for b in blocks:
            inside = [m.index for m in d.messages if any(r.block == b for r in m.blocks)]
            last = max(inside) if inside else -1
            syncs = [m for m in d.messages if (m.source, m.target) == ("cloudSync", "mqttBroker")
                     and m.index > last and not any(r.block == b for r in m.blocks)
                     and "state" in m.text.lower()]
            if syncs:
                return
        self.fail("V-b: no cloudSync->mqttBroker state sync after the 'cloud unreachable' block")

    def test_v_b_lan_request_is_authenticated(self):
        """Plan (Security-relevant line): the mobile -> localApi request names its transport
        security and its credential, and the Local Control API authorizes it."""
        d = self.view()
        reqs = [m for m in d.messages if (m.source, m.target) == ("mobile", "localApi")]
        self.assertTrue(reqs, "V-b: no mobile->localApi message")
        for m in reqs:
            with self.subTest(line=m.line):
                self.assertRegex(m.text, SECURE_TRANSPORT)
                self.assertRegex(m.text, CREDENTIAL)
        local = "\n".join(m.text for m in d.messages if "localApi" in (m.source, m.target))
        self.assertIn("authoriz", local.lower(), "the Local Control API must authorize the request")


# =========================================================================== V-c
DEP_PATHS = dict(VIEW=DEP_SOURCE, PREVIEW=DEP_PREVIEW, RENDER=DEP_RENDER)


@_on_v2(dep, **DEP_PATHS)
class V2DeploymentTest(dep.DeploymentViewTest):
    """V-c: every contract section 5 rule on the v2 deployment view, plus the section 1.5
    components in the Home LAN and the LAN path."""

    diagram = None  # the v1 setUpClass always sets it; kept for symmetry with the classes above

    def test_v_c_satisfies_ai_03(self):
        """G-1: the v2 view lists AI-03."""
        self.assertIn(REQUIREMENT, self.view().satisfies or [])

    def test_v_c_local_components_sit_in_the_home_lan(self):
        """V-c: localApi, localAutomation, cloudSync and localStore are nodes inside homeLan."""
        d = self.view()
        for alias in LOCAL:
            with self.subTest(alias=alias):
                self.assertIn(alias, d.nodes, "V-c: %r must be declared as a node" % alias)
                self.assertTrue(self.placed_in(d, alias, "homeLan"),
                                "V-c: %r must sit in homeLan; it sits in %r" % (alias, d.ancestors(alias)))

    def test_v_c_mobile_reaches_the_local_api_over_the_lan(self):
        """V-c: an edge mobile -> localApi labelled with LAN."""
        edges = [e for e in d_edges(self.view(), "mobile", "localApi") if c2._names(e.label, LAN)]
        self.assertTrue(edges, "V-c: no mobile -> localApi edge with LAN in its label")

    def test_v_c_lan_path_is_authenticated(self):
        """Plan (Security-relevant line): the mobile -> localApi edge names its transport
        security and the credential the hub checks."""
        edges = d_edges(self.view(), "mobile", "localApi")
        self.assertTrue(edges, "V-c: no mobile -> localApi edge")
        for e in edges:
            with self.subTest(line=e.line):
                self.assertRegex(e.label, SECURE_TRANSPORT)
                self.assertRegex(e.label, CREDENTIAL)


def d_edges(d, source, target):
    """Edges drawn from source to target."""
    return [e for e in d.edges if (e.source, e.target) == (source, target)]


@_on_v2(dep, **DEP_PATHS)
class V2DeploymentProbeTest(dep.DeploymentProbeTest):
    """V-c: the v1 deployment probe checks on the v2 deployment view."""


@_on_v2(dep, **DEP_PATHS)
class V2DeploymentReviewFixTest(dep.DeploymentReviewFixTest):
    """V-c: the v1 deployment review regressions on the v2 deployment view."""


# =========================================================================== V-d
class V1UntouchedTest(unittest.TestCase):
    """V-d: the v1 sources declare none of the section 1.5 aliases."""

    def test_v_d_section_1_5_lists_the_local_fallback_elements(self):
        """The four section 1.5 aliases the contract names are the catalogue's section 1.5."""
        self.assertEqual(tuple(e.alias for e in _local_entries()), LOCAL)

    def test_v_d_v1_sources_hold_no_section_1_5_alias(self):
        """V-d: no v1 source declares or names a section 1.5 alias outside a comment."""
        v2 = (helpers.ROOT / V2_DIR).resolve()
        paths = [p for p in helpers.view_paths() if v2 not in p.resolve().parents]
        self.assertTrue(paths, "no v1 sources found")
        for path in paths:
            rel = path.relative_to(helpers.ROOT).as_posix()
            d = helpers.load_view(path)
            body = "\n".join(ln for ln in d.text.splitlines() if not ln.strip().startswith("%%"))
            for alias in LOCAL:
                with self.subTest(view=rel, alias=alias):
                    self.assertNotIn(alias, {x.alias for x in d.declarations()})
                    self.assertNotRegex(body, r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % alias)


# =========================================================================== T042 summary
def _signatures(d):
    """{alias: what the view declares about it}, per diagram family, boundaries included."""
    out = {}
    if (d.type or "").startswith("C4"):
        for e in d.elements:
            out[e.alias] = ("element", e.macro, e.label, e.technology, e.description, e.boundary)
        for b in d.boundaries:
            out[b.alias] = ("boundary", b.macro, b.label, b.type, b.parent)
    elif d.type == "sequenceDiagram":
        for p in d.participants:
            out[p.alias] = ("participant", p.kind, p.label, p.box)
    else:
        for n in d.nodes.values():
            out[n.id] = ("node", n.shape, n.label, n.parent)
        for s in d.subgraphs.values():
            out[s.id] = ("subgraph", s.label, s.parent)
    return out


def _shown_name(alias, views, index):
    """Canonical name of a catalogue alias, or the first label line a view gives it."""
    if alias in index:
        return index[alias].name
    for d in views:
        sig = _signatures(d).get(alias)
        if sig is not None:
            label = sig[2] if sig[0] in ("element", "boundary", "participant", "node") else sig[1]
            return helpers.first_line(label or alias)
    return alias


def changed_elements(v1, v2):
    """Aliases added, removed or declared differently between a v1 view and its v2 view."""
    a, b = _signatures(v1), _signatures(v2)
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


class EvolutionSummaryTest(unittest.TestCase):
    """US6 scenario 2, AI-03 and plan step 4 (T042): the before/after summary in the
    'Architecture evolution' section of docs/ai-mcp-notes.md."""

    def section(self):
        path = helpers.ROOT / NOTES
        self.assertTrue(path.is_file(), "%s is missing" % NOTES)
        text = c2._section_prose(path.read_text(encoding="utf-8"), SUMMARY_HEADING)
        self.assertTrue(text.strip(), "%s has no '## %s' section yet (T042)" % (NOTES, SUMMARY_HEADING))
        return text

    def views(self):
        out = []
        for v1, v2 in PAIRS:
            d1, d2 = _load(v1), _load(v2)
            if d2 is None:
                self.fail("%s does not exist yet (T038-T040)" % v2)
            out.append((v1, v2, d1, d2))
        return out

    def test_summary_names_every_affected_view(self):
        """US6 scenario 2: the summary names each v2 view and the v1 view it evolves."""
        text = self.section()
        for v1, v2 in PAIRS:
            with self.subTest(view=v2):
                self.assertIn(v2, text)
                self.assertIn(v1, text)

    def test_summary_lists_every_changed_element(self):
        """US6 scenario 2, AI-03 'the list of changed elements': every alias added, removed or
        declared differently between a v1 view and its v2 view is named in the summary."""
        text = self.section()
        index = helpers.catalogue_index(_catalogue())
        for v1, v2, d1, d2 in self.views():
            for alias in changed_elements(d1, d2):
                name = _shown_name(alias, (d2, d1), index)
                with self.subTest(view=v2, alias=alias):
                    self.assertIn(name, text, "the summary does not name %r (%s), changed in %s"
                                  % (name, alias, v2))

    def test_summary_names_the_new_elements(self):
        """AI-03: the section 1.5 elements are named by their canonical names."""
        text = self.section()
        for e in _local_entries():
            with self.subTest(alias=e.alias):
                self.assertIn(e.name, text)

    def test_summary_records_the_prompts(self):
        """Plan step 4 (T042): the summary records the prompts used."""
        self.assertRegex(self.section(), r"(?i)prompts? used")


# =========================================================================== probe (TASK-08 #4)
# Test-writer probe: rules of the plan's scope that the tests above let through. Each test
# names the rule or scenario it reads.
class V2SequenceProbeTest(unittest.TestCase):
    """V-b: the section 4 rules held by the cloud path itself, and US6 scenario 1 in the
    sequence."""

    diagram = None

    @classmethod
    def setUpClass(cls):
        cls.diagram = _load(SEQ_SOURCE)

    def view(self):
        if self.diagram is None:
            self.fail("%s does not exist yet (T039)" % SEQ_SOURCE)
        return self.diagram

    def unreachable_branches(self):
        """Keys (block, keyword, label) of the alt branches labelled 'cloud unreachable'."""
        d = self.view()
        keys = [(idx, kw, label) for idx, blk in enumerate(d.blocks) if blk.kind == "alt"
                for kw, label in blk.branches if CLOUD_UNREACHABLE.search(label)]
        self.assertTrue(keys, "V-b: no alt branch label contains 'cloud unreachable'")
        return keys

    def cloud_path(self):
        """V-b 'the cloud path': the messages up to the end of the 'cloud unreachable' alt
        block, outside its 'cloud unreachable' branches and outside the TIMED_OUT/FAILED
        branches (S-g). The resync after the block is not part of it."""
        d = self.view()
        keys = set(self.unreachable_branches())
        blocks = {k[0] for k in keys}
        end = max((m.index for m in d.messages if any(r.block in blocks for r in m.blocks)),
                  default=-1)
        fail = _failure_branches_nested(d)
        return [m for m in d.messages if m.index <= end and not seq.in_branches(m, keys)
                and not seq.in_branches(m, fail)]

    def test_v_b_s_d_cloud_path_confirms_on_to_both_clients(self):
        """V-b with S-d and SEQ-01: the cloud path itself runs the S-d chain in order and ends
        with realtime -> mobile and realtime -> web carrying 'state: ON'. The resync after the
        block repeats eventBus -> realtime -> both clients, so it must not stand in for it."""
        path = self.cloud_path()
        at = -1
        for source, target in seq.HAPPY_PATH:
            found = next((m.index for m in path if m.index > at and m.target == target
                          and (source is None or m.source == source)), None)
            self.assertIsNotNone(found, "V-b/S-d: the cloud path has no %s->%s message after message %d"
                                 % (source or "<any>", target, at))
            at = found
        for client in CLIENTS:
            with self.subTest(client=client):
                pushes = [m for m in path if m.index > at and (m.source, m.target) == ("realtime", client)]
                self.assertTrue(pushes, "V-b/S-d: the cloud path has no realtime->%s after "
                                "eventBus->realtime" % client)
                self.assertTrue(any(seq.STATE_ON.search(m.text) for m in pushes),
                                "V-b/SEQ-01: the cloud path's realtime->%s must carry 'state: ON'" % client)

    def test_v_b_s_g_failure_branch_itself_tells_both_clients(self):
        """V-b with S-g and SEQ-06: a TIMED_OUT/FAILED alt branch sends, in its own messages
        (those whose innermost alt branch it is), a message to both mobile and web. The cloud
        branch around it holds the happy-path pushes, so it must not stand in for it."""
        d = self.view()
        fail = _failure_branches_nested(d)
        self.assertTrue(fail, "V-b/S-g: no alt branch names TIMED_OUT or FAILED")
        for key in fail:
            own = [m for m in d.messages if _innermost_alt(m) == key]
            if set(CLIENTS) <= {m.target for m in own}:
                return
        self.fail("V-b/S-g: no TIMED_OUT/FAILED alt branch sends a message to both mobile and web "
                  "itself (alt blocks on %s)" % ", ".join(sorted({"line %d" % d.blocks[k[0]].line
                                                                   for k in fail})))

    def test_us6_s1_unreachable_branch_reaches_the_light_through_the_hub(self):
        """US6 scenario 1 'from a client on the home network to the devices through the hub':
        in a 'cloud unreachable' branch, after mobile -> localApi, the Smart Home Hub or a hub
        component (data-model section 1.5) sends the message to light."""
        d = self.view()
        hub_side = (HUB[0],) + LOCAL
        for key in self.unreachable_branches():
            msgs = seq.branch_messages(d, key)
            asks = [m.index for m in msgs if (m.source, m.target) == ("mobile", "localApi")]
            if asks and any(m.target == "light" and m.source in hub_side and m.index > min(asks)
                            for m in msgs):
                return
        self.fail("US6 scenario 1: no 'cloud unreachable' branch has mobile->localApi followed by a "
                  "message to light from %s" % ", ".join(hub_side))


V2_HUB_VIEWS = (C2_SOURCE, DEP_SOURCE)


def _hub_scope(d):
    """The hub (C4 boundary or flowchart subgraph) and everything drawn inside it."""
    ids = set(d.nodes) | set(d.subgraphs) | {e.alias for e in d.elements} | {b.alias for b in d.boundaries}
    return {HUB[0]} | {i for i in ids if HUB[0] in d.ancestors(i)}


def _links(d):
    """(source, target, text) of every relationship (C4) or edge (flowchart) as written."""
    if (d.type or "").startswith("C4"):
        return [(r.source, r.target, " ".join((r.label, r.technology, r.description))) for r in d.rels]
    return [(e.source, e.target, e.label) for e in d.edges]


def _arrows(d):
    """(tail, head) of every drawn arrow: C4 directed_pairs; a flowchart edge as written, and
    also reversed when it has a head at its start or none at its end ('<-->', '---')."""
    if (d.type or "").startswith("C4"):
        return [p for r in d.rels for p in r.directed_pairs]
    out = []
    for e in d.edges:
        out.append((e.source, e.target))
        if e.arrow.startswith(("<", "o", "x")) or not e.arrow.endswith((">", "o", "x")):
            out.append((e.target, e.source))
    return out


def _reaches_devices_through_hub(d, start):
    """True when drawn arrows lead from `start` into the hub and on to `devices`, with every
    hop in between inside the hub. As the v2 views draw it, an arrow on the hub's border (the
    C4 boundary or the flowchart subgraph) stands for the components inside it; `start`
    itself must have its own arrow into the hub."""
    scope = _hub_scope(d)
    arrows = _arrows(d)
    todo = [h for t, h in arrows if t == start and h in scope]
    seen = set()
    while todo:
        x = todo.pop()
        if x in seen:
            continue
        seen.add(x)
        tails = {x} | (set(d.ancestors(x)) & scope)
        for t, h in arrows:
            if t in tails:
                if h == "devices":
                    return True
                if h in scope:
                    todo.append(h)
    return False


class V2HubProbeTest(unittest.TestCase):
    """US6 on the v2 Container and Deployment views: the local control path, the local
    automation and the reconnect sync are drawn on the hub."""

    def load(self, path):
        d = _load(path)
        if d is None:
            self.fail("%s does not exist yet (T038, T040)" % path)
        return d

    def test_us6_s1_client_reaches_the_devices_through_the_hub(self):
        """US6 scenario 1: a local control path from the Mobile App through the hub to the
        devices, with no cloud element on it (V-a, V-c: mobile -> localApi on the LAN)."""
        for path in V2_HUB_VIEWS:
            with self.subTest(view=path):
                self.assertTrue(_reaches_devices_through_hub(self.load(path), "mobile"),
                                "US6 scenario 1: no drawn path from mobile into the hub and on to "
                                "devices without leaving the hub")

    def test_us6_local_automation_commands_stay_in_the_hub(self):
        """US6 goal 'automations keep running on the home LAN when the cloud is unreachable':
        in the Container view the Local Automation Engine's own relationships lead, inside the
        hub, to the devices; a relationship to the cloud alone would not keep them running."""
        self.assertTrue(_reaches_devices_through_hub(self.load(C2_SOURCE), "localAutomation"),
                        "US6: the Local Automation Engine has no relationship that leads, inside the "
                        "hub, to the devices")

    def test_us6_reconnect_sync_link_is_the_cloud_sync_agents(self):
        """US6 independent test 'the reconnect sync' and V-b (cloudSync -> mqttBroker): the
        hub's link to the IoT MQTT Broker is drawn from the Cloud Sync Agent, or on the hub
        border with a label that names the Cloud Sync Agent."""
        agent = helpers.catalogue_index(_catalogue())["cloudSync"].name
        for path in V2_HUB_VIEWS:
            with self.subTest(view=path):
                links = [x for x in _links(self.load(path)) if "mqttBroker" in x[:2]]
                ok = [x for x in links if "cloudSync" in x[:2] or (HUB[0] in x[:2] and agent in x[2])]
                self.assertTrue(ok, "US6: no link between mqttBroker and cloudSync, or between "
                                "mqttBroker and the hub that names the %s" % agent)


if __name__ == "__main__":
    unittest.main()
