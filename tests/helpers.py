"""Shared helpers for the check-first tests (T005): a small Mermaid parser and the catalogue.

Standard library only; runs on Python 3.8+. research.md R-04: the per-view tests parse the
Mermaid sources with regular expressions, never the rendered SVG.

What it understands:

* every source: YAML front matter (top-level scalar keys only), the diagram type line,
  ``title`` (front matter wins over a ``title`` statement), and the ``%% Satisfies:`` IDs
  (first 10 lines, ranges expanded as in scripts/verify.py). ``accTitle``/``accDescr`` text,
  multi-line ``accDescr { ... }`` included, is skipped.
* C4 (``C4Context``, ``C4Container``, ``C4Component``, ...): element macros
  (alias, kind, label, technology, description, enclosing boundary), boundaries (nested),
  and ``Rel``/``BiRel``/``Rel_*`` (label, technology; source and target as written, and
  ``directed_pairs`` as drawn, so ``Rel_Back(a, b)`` gives b -> a). ``$name="value"``
  arguments are read.
* ``sequenceDiagram``: participants and actors (``as`` label, ``box``), implicit
  participants, ordered messages with their enclosing ``alt``/``opt``/``par``/... branches,
  and notes.
* ``flowchart``/``graph``: nodes (shape, label, enclosing subgraph as the renderer places
  it), nested subgraphs, and edges (``-->``, ``---``, ``-.->``, ``==>``, ``|label|`` and
  ``-- label -->`` forms, chains and ``&``).

Lines it cannot read are reported in ``Diagram.warnings`` and ``Diagram.unparsed``; they never
raise. ``check_aliases`` fails such a line when it names a catalogue alias (G-4).

The element catalogue comes from data-model.md section 1 (table shapes fixed there), and
the reference catalogue from assignment.md section 7.
"""
from __future__ import annotations

import re
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS = ROOT / "diagrams"
FEATURE = ROOT / "specs" / "001-smart-home-architecture"
DATA_MODEL = FEATURE / "data-model.md"
ASSIGNMENT = ROOT / "assignment.md"

# contracts G-5: C1 <= 15 elements; C2, C3 <= 25; sequence <= 15 participants;
# deployment <= 40 nodes. Keyed by diagram type (data-model section 2).
SIZE_LIMITS = {
    "C4Context": 15,
    "C4Container": 25,
    "C4Component": 25,
    "sequenceDiagram": 15,
    "flowchart": 40,
    "graph": 40,
}
ALIAS_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9]*")

_REQ = r"[A-Z][A-Z0-9]{0,3}"
_SATISFIES = re.compile(r"^\s*%%\s*Satisfies:\s*(.+?)\s*$")
_BR = re.compile(r"<br\s*/?>|\n", re.I)


# =========================================================================== small utilities
def expand_ids(text: str) -> List[str]:
    """'C2-01..C2-03, GEN-01' or 'C2-08..09' -> explicit ID list (same rule as verify.py)."""
    out = []  # type: List[str]
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        m = re.fullmatch(r"(%s)-(\d{2})\s*\.\.\s*(?:(%s)-)?(\d{2})" % (_REQ, _REQ), part)
        if m:
            prefix, lo, prefix2, hi = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
            if prefix2 and prefix2 != prefix:
                out.append("<bad range %s>" % part)
                continue
            out.extend("%s-%02d" % (prefix, n) for n in range(lo, hi + 1))
        else:
            out.append(part)
    return out


def satisfies_ids(text: str) -> Optional[List[str]]:
    """IDs of the first '%% Satisfies:' line within the first 10 lines, or None (G-1)."""
    for line in text.splitlines()[:10]:
        m = _SATISFIES.match(line)
        if m:
            return expand_ids(m.group(1))
    return None


def _unquote(value: str) -> str:
    v = value.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def _label_text(value: str) -> str:
    """Unquote a label and drop Markdown-string backticks."""
    v = _unquote(value)
    if len(v) >= 2 and v[0] == "`" and v[-1] == "`":
        v = v[1:-1]
    return v


def first_line(label: str) -> str:
    """The text before the first <br>, <br/>, <br /> or newline, stripped (data-model alias rules)."""
    return _BR.split(label, 1)[0].strip()


def _front_matter_end(lines: List[str]) -> int:
    """Index of the first body line; 0 when there is no front matter.

    As in Mermaid, front matter counts only when the very first line is '---'.
    """
    if not lines or lines[0].strip() != "---" or lines[0].startswith((" ", "\t")):
        return 0
    for i in range(1, len(lines)):
        if lines[i].rstrip() == "---":
            return i + 1
    return 0


def _parse_front_matter(lines: List[str]) -> Dict[str, str]:
    fm = OrderedDict()  # type: Dict[str, str]
    for raw in lines:
        if not raw.strip() or raw[0] in " \t" or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*?)\s*$", raw)
        if m:
            fm[m.group(1)] = _unquote(m.group(2))
    return dict(fm)


def split_front_matter(text: str) -> Tuple[Dict[str, str], str]:
    """(front-matter dict, body text). Nested keys (e.g. under 'config:') read as ''."""
    lines = text.splitlines(True)
    end = _front_matter_end([ln.rstrip("\r\n") for ln in lines])
    if not end:
        return {}, text
    return _parse_front_matter([ln.rstrip("\r\n") for ln in lines[1:end - 1]]), "".join(lines[end:])


# =========================================================================== records
class Declaration(NamedTuple):
    """One place where a view gives an alias a visible name (used by the G-4 check)."""
    alias: str
    name: str
    what: str
    line: int


@dataclass
class C4Element:
    alias: str
    macro: str
    kind: str  # person | system | container | component
    label: str
    technology: str
    description: str
    external: bool
    boundary: Optional[str]  # innermost enclosing boundary alias
    line: int
    named: Dict[str, str] = field(default_factory=dict)  # $name="value" arguments


@dataclass
class C4Boundary:
    alias: str
    macro: str
    label: str
    type: str
    parent: Optional[str]
    line: int
    named: Dict[str, str] = field(default_factory=dict)


@dataclass
class C4Rel:
    """source and target are the first two arguments as written. The drawn arrow can differ:
    the pinned renderer draws Rel_Back(a, b) from b to a, and BiRel with a head at each end.
    A check on direction uses directed_pairs, never (source, target)."""
    macro: str
    source: str
    target: str
    label: str
    technology: str
    description: str
    line: int
    named: Dict[str, str] = field(default_factory=dict)

    @property
    def directed_pairs(self) -> List[Tuple[str, str]]:
        """Every (tail, head) arrow the renderer draws: reversed for Rel_Back, both for BiRel."""
        if self.macro == "Rel_Back":
            return [(self.target, self.source)]
        pairs = [(self.source, self.target)]
        if self.macro == "BiRel":
            pairs.append((self.target, self.source))
        return pairs


@dataclass
class Participant:
    alias: str
    label: str
    kind: str  # participant | actor
    declared: bool  # False when it only appears in a message
    box: Optional[str]
    line: int


class BlockRef(NamedTuple):
    block: int  # index into Diagram.blocks
    kind: str  # alt | opt | par | loop | critical | break | rect
    keyword: str  # the branch keyword: alt/else, par/and, critical/option, or the kind
    label: str


@dataclass
class Message:
    index: int
    source: str
    target: str
    arrow: str
    text: str
    activation: str  # '+', '-' or ''
    blocks: Tuple[BlockRef, ...]
    line: int


@dataclass
class Block:
    kind: str
    branches: List[Tuple[str, str]]  # (keyword, label), first is (kind, label)
    parent: Optional[int]
    line: int


@dataclass
class Note:
    position: str  # 'left of' | 'right of' | 'over'
    participants: List[str]
    text: str
    line: int


@dataclass
class Node:
    id: str
    shape: Optional[str]
    label: Optional[str]  # latest explicit label, None when the node is never labelled
    labels: List[str]  # every explicit label, in order
    # the subgraph the renderer draws the node in: the first one, in closing order, whose own
    # body mentions it (by label or only in an edge); None when no subgraph body mentions it
    parent: Optional[str]
    line: int

    @property
    def name(self) -> str:
        return first_line(self.label) if self.label is not None else self.id


@dataclass
class Subgraph:
    id: str
    label: str
    parent: Optional[str]
    line: int

    @property
    def name(self) -> str:
        return first_line(self.label)


@dataclass
class Edge:
    source: str
    target: str
    arrow: str
    label: str
    line: int


class Diagram:
    """A parsed Mermaid source. Only the attributes of its diagram family are filled."""

    def __init__(self, text: str, path=None) -> None:
        self.path = path
        self.text = text
        self.type = None  # type: Optional[str]
        self.direction = None  # type: Optional[str]
        self.title = None  # type: Optional[str]
        self.front_matter = {}  # type: Dict[str, str]
        self.satisfies = satisfies_ids(text)
        # C4
        self.elements = []  # type: List[C4Element]
        self.boundaries = []  # type: List[C4Boundary]
        self.rels = []  # type: List[C4Rel]
        # sequence
        self.participants = []  # type: List[Participant]
        self.messages = []  # type: List[Message]
        self.blocks = []  # type: List[Block]
        self.notes = []  # type: List[Note]
        # flowchart
        self.nodes = OrderedDict()  # type: Dict[str, Node]
        self.subgraphs = OrderedDict()  # type: Dict[str, Subgraph]
        self.edges = []  # type: List[Edge]
        self.warnings = []  # type: List[str]
        self.unparsed = []  # type: List[Tuple[int, str]]  # (line, statement) the parser cannot read
        self._decls = []  # type: List[Declaration]

    # ----- lookups
    def element(self, alias: str) -> Optional[C4Element]:
        return next((e for e in self.elements if e.alias == alias), None)

    def boundary(self, alias: str) -> Optional[C4Boundary]:
        return next((b for b in self.boundaries if b.alias == alias), None)

    def participant(self, alias: str) -> Optional[Participant]:
        return next((p for p in self.participants if p.alias == alias), None)

    def ancestors(self, ident: str) -> List[str]:
        """Enclosing subgraphs (flowchart) or boundaries (C4), innermost first."""
        out = []  # type: List[str]
        if ident in self.nodes or ident in self.subgraphs:
            item = self.nodes.get(ident) or self.subgraphs.get(ident)
            parent = item.parent
            while parent is not None and parent not in out:
                out.append(parent)
                sg = self.subgraphs.get(parent)
                parent = sg.parent if sg else None
            return out
        item = self.element(ident) or self.boundary(ident)
        parent = None
        if isinstance(item, C4Element):
            parent = item.boundary
        elif isinstance(item, C4Boundary):
            parent = item.parent
        while parent is not None and parent not in out:
            out.append(parent)
            b = self.boundary(parent)
            parent = b.parent if b else None
        return out

    def declarations(self) -> List[Declaration]:
        """Every (alias, visible name) pair the view declares, implicit ones included."""
        return list(self._decls)

    def element_count(self) -> int:
        """Elements for G-5: C4 elements (not boundaries), participants, or flowchart nodes."""
        t = self.type or ""
        if t.startswith("C4"):
            return len({e.alias for e in self.elements})
        if t == "sequenceDiagram":
            return len(self.participants)
        if t in ("flowchart", "graph", "flowchart-elk"):
            return len(self.nodes)
        return 0


# =========================================================================== entry points
def parse(text: str, path=None) -> Diagram:
    d = Diagram(text, path)
    lines = text.splitlines()
    start = _front_matter_end(lines)
    if start:
        d.front_matter = _parse_front_matter(lines[1:start - 1])
    body = [(i + 1, lines[i]) for i in range(start, len(lines))]
    header = None
    for k, (_, raw) in enumerate(body):
        s = raw.strip()
        if s and not s.startswith("%%"):
            header = k
            break
    if header is None:
        d.warnings.append("no diagram type line")
        return d
    parts = body[header][1].strip().rstrip(";").split()
    d.type = parts[0]
    rest = body[header + 1:]
    title_stmt = None
    if d.type.startswith("C4"):
        title_stmt = _parse_c4(d, rest)
    elif d.type == "sequenceDiagram":
        title_stmt = _parse_sequence(d, rest)
    elif d.type in ("flowchart", "graph", "flowchart-elk"):
        d.direction = parts[1] if len(parts) > 1 else None
        _parse_flowchart(d, rest)
    else:
        d.warnings.append("line %d: diagram type %r is not parsed" % (body[header][0], d.type))
    d.title = d.front_matter.get("title") or title_stmt
    return d


def load_view(path) -> Diagram:
    """Parse a source file; a relative path is taken from the repository root."""
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    return parse(p.read_text(encoding="utf-8"), path)


def view_paths() -> List[Path]:
    """Every diagrams/**/*.mmd, sorted."""
    if not DIAGRAMS.is_dir():
        return []
    return sorted(DIAGRAMS.rglob("*.mmd"))


_ACC_DESCR_BLOCK = re.compile(r"^accDescr\s*\{")


def _statements(rows):
    """Yield (line_no, stripped) for lines that are not blank, comments or accessibility text.

    A multi-line 'accDescr {' block is description text up to its closing '}', so its lines
    (and that '}', which must not close a C4 boundary) are skipped too.
    """
    in_descr = False
    for no, raw in rows:
        s = raw.strip()
        if in_descr:
            in_descr = "}" not in s
            continue
        if not s or s.startswith("%%"):
            continue
        m = _ACC_DESCR_BLOCK.match(s)
        if m:
            in_descr = "}" not in s[m.end():]
            continue
        if re.match(r"^acc(Title|Descr)\b", s):
            continue
        yield no, s


def _not_understood(d: Diagram, no: int, stmt: str) -> None:
    d.warnings.append("line %d: not understood: %s" % (no, stmt))
    d.unparsed.append((no, stmt))


# =========================================================================== C4
_C4_ELEMENTS = {}  # type: Dict[str, Tuple[str, bool]]
for _base, _kind in (("Person", "person"), ("System", "system"), ("SystemDb", "system"),
                     ("SystemQueue", "system"), ("Container", "container"),
                     ("ContainerDb", "container"), ("ContainerQueue", "container"),
                     ("Component", "component"), ("ComponentDb", "component"),
                     ("ComponentQueue", "component")):
    _C4_ELEMENTS[_base] = (_kind, False)
    _C4_ELEMENTS[_base + "_Ext"] = (_kind, True)
_C4_TYPED_BOUNDARIES = {"Boundary", "Deployment_Node", "Node", "Node_L", "Node_R"}
_C4_BOUNDARIES = _C4_TYPED_BOUNDARIES | {"Enterprise_Boundary", "System_Boundary", "Container_Boundary"}
_C4_RELS = {"Rel", "BiRel", "Rel_U", "Rel_Up", "Rel_D", "Rel_Down", "Rel_L", "Rel_Left", "Rel_R",
            "Rel_Right", "Rel_Back", "Rel_Neighbor", "Rel_Back_Neighbor", "RelIndex"}
_C4_IGNORED = {"UpdateElementStyle", "UpdateRelStyle", "UpdateBoundaryStyle", "UpdateLayoutConfig",
               "AddElementTag", "AddRelTag", "AddBoundaryTag"}
_C4_STMT = re.compile(r"^(?P<macro>[A-Za-z_]+)\s*\((?P<args>.*)\)\s*(?P<open>\{)?\s*$")


def _c4_args(text: str) -> Tuple[List[str], Dict[str, str]]:
    parts, cur, quoted = [], [], False
    for ch in text:
        if ch == '"':
            quoted = not quoted
        if ch == "," and not quoted:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    positional, named = [], {}  # type: List[str], Dict[str, str]
    for a in parts:
        a = a.strip()
        m = re.match(r"^\$(\w+)\s*=\s*(.*)$", a)
        if m:
            named[m.group(1)] = _unquote(m.group(2))
        else:
            positional.append(_unquote(a))
    return positional, named


def _arg(pos: List[str], i: int) -> str:
    return pos[i] if len(pos) > i else ""


def _parse_c4(d: Diagram, rows) -> Optional[str]:
    title = None
    stack = []  # type: List[str]
    pending = None  # boundary declared without '{' on its line
    for no, s in _statements(rows):
        m = re.match(r"^title\s+(.+?)\s*$", s)
        if m:
            title = m.group(1)
            continue
        if s == "{" and pending:
            stack.append(pending)
            pending = None
            continue
        if s == "}":
            if stack:
                stack.pop()
            else:
                d.warnings.append("line %d: '}' without an open boundary" % no)
            continue
        m = _C4_STMT.match(s)
        if not m:
            _not_understood(d, no, s)
            continue
        macro = m.group("macro")
        pos, named = _c4_args(m.group("args"))
        pending = None
        parent = stack[-1] if stack else None
        if macro in _C4_ELEMENTS:
            kind, external = _C4_ELEMENTS[macro]
            if kind in ("container", "component"):
                techn, descr = named.get("techn", _arg(pos, 2)), named.get("descr", _arg(pos, 3))
            else:
                techn, descr = named.get("techn", ""), named.get("descr", _arg(pos, 2))
            el = C4Element(_arg(pos, 0), macro, kind, _arg(pos, 1), techn, descr, external, parent, no,
                           named)
            d.elements.append(el)
            d._decls.append(Declaration(el.alias, el.label, macro, no))
        elif macro in _C4_BOUNDARIES:
            btype = named.get("type", _arg(pos, 2) if macro in _C4_TYPED_BOUNDARIES else "")
            b = C4Boundary(_arg(pos, 0), macro, _arg(pos, 1), btype, parent, no, named)
            d.boundaries.append(b)
            d._decls.append(Declaration(b.alias, b.label, macro, no))
            if m.group("open"):
                stack.append(b.alias)
            else:
                pending = b.alias
        elif macro in _C4_RELS:
            if macro == "RelIndex":
                pos = pos[1:]
            d.rels.append(C4Rel(macro, _arg(pos, 0), _arg(pos, 1), _arg(pos, 2),
                                named.get("techn", _arg(pos, 3)), named.get("descr", _arg(pos, 4)), no,
                                named))
        elif macro not in _C4_IGNORED:
            d.warnings.append("line %d: unknown C4 macro %s" % (no, macro))
            d.unparsed.append((no, s))
    if stack:
        d.warnings.append("boundary %r is never closed" % stack[-1])
    return title


# =========================================================================== sequence
_SEQ_PART = re.compile(r"^(?:create\s+)?(participant|actor)\s+(\S+?)(?:\s+as\s+(.+?))?\s*$")
_SEQ_MSG = re.compile(
    r"^(?P<src>[^\s:;,<>+\-][^:;,<>]*?)\s*"
    r"(?P<arrow><<-->>|<<->>|-->>|->>|--x|-x|--\)|-\)|-->|->)\s*"
    r"(?P<act>[+-]?)\s*"
    r"(?P<dst>[^\s:;,<>+\-][^:;,<>]*?)\s*:(?P<text>.*)$")
_SEQ_NOTE = re.compile(r"^note\s+(left of|right of|over)\s+([^:]+?)\s*:\s*(.*?)\s*$", re.I)
_SEQ_OPEN = re.compile(r"^(alt|opt|loop|par|par_over|critical|break|rect)\b\s*(.*?)\s*$")
_SEQ_BRANCH = re.compile(r"^(else|and|option)\b\s*(.*?)\s*$")
_SEQ_BRANCH_OF = {"else": "alt", "and": "par", "option": "critical"}
_SEQ_IGNORE = re.compile(r"^(autonumber|activate|deactivate|destroy|links?|properties|details)\b")


def _parse_sequence(d: Diagram, rows) -> Optional[str]:
    title = None
    stack = []  # type: List[Tuple[str, object]]  # ('box', label) | ('block', index)

    def participant(alias, label, kind, declared, no):
        box = next((v for k, v in reversed(stack) if k == "box"), None)
        p = d.participant(alias)
        if p is None:
            p = Participant(alias, label if label is not None else alias, kind, declared, box, no)
            d.participants.append(p)
        elif declared:
            if label is not None:
                p.label = label
            p.kind, p.declared = kind, True
        if declared:
            d._decls.append(Declaration(alias, label if label is not None else alias, kind, no))
        return p

    for no, s in _statements(rows):
        m = re.match(r"^title(?:\s*:\s*|\s+)(.+?)\s*$", s)
        if m:
            title = m.group(1)
            continue
        m = re.match(r"^box\b\s*(.*?)\s*$", s)
        if m:
            stack.append(("box", m.group(1)))
            continue
        m = _SEQ_PART.match(s)
        if m:
            participant(m.group(2), m.group(3), m.group(1), True, no)
            continue
        m = _SEQ_OPEN.match(s)
        if m:
            parent = next((v for k, v in reversed(stack) if k == "block"), None)
            d.blocks.append(Block(m.group(1), [(m.group(1), m.group(2))], parent, no))
            stack.append(("block", len(d.blocks) - 1))
            continue
        m = _SEQ_BRANCH.match(s)
        if m:
            if not stack or stack[-1][0] != "block":
                d.warnings.append("line %d: %s outside a block" % (no, m.group(1)))
                continue
            blk = d.blocks[stack[-1][1]]
            if _SEQ_BRANCH_OF[m.group(1)] != blk.kind:
                d.warnings.append("line %d: %s inside %s" % (no, m.group(1), blk.kind))
            blk.branches.append((m.group(1), m.group(2)))
            continue
        if s == "end":
            if stack:
                stack.pop()
            else:
                d.warnings.append("line %d: 'end' without an open block" % no)
            continue
        m = _SEQ_NOTE.match(s)
        if m:
            d.notes.append(Note(m.group(1).lower(), [p.strip() for p in m.group(2).split(",")],
                                m.group(3), no))
            continue
        if _SEQ_IGNORE.match(s):
            continue
        m = _SEQ_MSG.match(s)
        if m:
            src, dst = m.group("src").strip(), m.group("dst").strip()
            for alias in (src, dst):
                participant(alias, None, "participant", False, no)
            refs = []
            for kind, v in stack:
                if kind == "block":
                    blk = d.blocks[v]
                    kw, label = blk.branches[-1]
                    refs.append(BlockRef(v, blk.kind, kw, label))
            d.messages.append(Message(len(d.messages), src, dst, m.group("arrow"),
                                      m.group("text").strip(), m.group("act"), tuple(refs), no))
            continue
        _not_understood(d, no, s)
    if stack:
        d.warnings.append("a box or block is never closed with 'end'")
    for p in d.participants:
        if not p.declared:
            d._decls.append(Declaration(p.alias, p.alias, "participant (implicit)", p.line))
    return title


# =========================================================================== flowchart
_FC_SKIP = re.compile(r"^(classDef|class|style|linkStyle|click|direction)\b")
_FC_ID = re.compile(r"[A-Za-z0-9_]+")
_FC_SHAPES = [  # opener, closers; longest openers first
    ("(((", (")))",)), ("((", ("))",)), ("([", ("])",)), ("[[", ("]]",)), ("[(", (")]",)),
    ("{{", ("}}",)), ("[/", ("/]", "\\]")), ("[\\", ("\\]", "/]")), (">", ("]",)),
    ("[", ("]",)), ("(", (")",)), ("{", ("}",)),
]
_FC_SHAPE_NAMES = {
    ("(((", ")))"): "double-circle", ("((", "))"): "circle", ("([", "])"): "stadium",
    ("[[", "]]"): "subroutine", ("[(", ")]"): "cylinder", ("{{", "}}"): "hexagon",
    ("[/", "/]"): "parallelogram", ("[/", "\\]"): "trapezoid",
    ("[\\", "\\]"): "parallelogram-alt", ("[\\", "/]"): "trapezoid-alt",
    (">", "]"): "asymmetric", ("[", "]"): "rect", ("(", ")"): "round", ("{", "}"): "rhombus",
}
_FC_LINK = re.compile(r"[<ox]?(?:-{2,}[>ox]|-{3,}|-\.+-[>ox]?|={2,}[>ox]|={3,}|~{3,})")
_FC_TEXT_LINK = re.compile(r"(?P<head>[<ox]?)(?P<open>--|==|-\.)\s*(?P<text>\S.*?)\s*"
                           r"(?P<close>-{2,}[>ox]|-{3,}|\.-+[>ox]?|={2,}[>ox]|={3,})")
_FC_PIPE = re.compile(r"\s*\|(?P<label>[^|]*)\|")


def _split_statements(line: str) -> List[str]:
    out, cur, quoted, depth = [], [], False, 0
    for ch in line:
        if ch == '"':
            quoted = not quoted
        elif not quoted and ch in "[({":
            depth += 1
        elif not quoted and ch in "])}":
            depth = max(0, depth - 1)
        if ch == ";" and not quoted and depth == 0:
            out.append("".join(cur))
            cur = []
            continue
        cur.append(ch)
    out.append("".join(cur))
    return [x.strip() for x in out if x.strip()]


def _read_shape(s: str, i: int):
    """(shape, label, end) for a node shape starting at s[i], or None."""
    for opener, closers in _FC_SHAPES:
        if not s.startswith(opener, i):
            continue
        j = i + len(opener)
        k = j
        while k < len(s) and s[k] == " ":
            k += 1
        if k < len(s) and s[k] == '"':
            q = s.find('"', k + 1)
            if q < 0:
                return None
            label = s[k + 1:q]
            k = q + 1
            while k < len(s) and s[k] == " ":
                k += 1
            for c in closers:
                if s.startswith(c, k):
                    return _FC_SHAPE_NAMES[(opener, c)], _label_text(label), k + len(c)
            return None
        best = None
        for c in closers:
            p = s.find(c, j)
            if p >= 0 and (best is None or p < best[0]):
                best = (p, c)
        if best is None:
            return None
        return _FC_SHAPE_NAMES[(opener, best[1])], _label_text(s[j:best[0]].strip()), best[0] + len(best[1])
    return None


def _read_node(s: str, i: int):
    """(id, shape, label, end) for a node reference at s[i], or None."""
    m = _FC_ID.match(s, i)
    if not m:
        return None
    nid, i = m.group(0), m.end()
    shape = label = None
    if s.startswith("@{", i):
        close = s.find("}", i)
        if close < 0:
            return None
        body = s[i + 2:close]
        ms = re.search(r"\bshape\s*:\s*([\w-]+)", body)
        ml = re.search(r"\blabel\s*:\s*(\"[^\"]*\"|'[^']*'|[^,}]+)", body)
        shape = ms.group(1) if ms else "rect"
        label = _label_text(ml.group(1).strip()) if ml else None
        i = close + 1
    else:
        got = _read_shape(s, i)
        if got:
            shape, label, i = got
    mc = re.match(r":::[\w-]+", s[i:])
    if mc:
        i += mc.end()
    return nid, shape, label, i


def _read_link(s: str, i: int):
    """(arrow, label, end) for a link starting at s[i], or None."""
    m = _FC_LINK.match(s, i)
    if m:
        arrow, end = m.group(0), m.end()
        mp = _FC_PIPE.match(s, end)
        if mp:
            return arrow, _label_text(mp.group("label").strip()), mp.end()
        return arrow, "", end
    m = _FC_TEXT_LINK.match(s, i)
    if m:
        arrow = m.group("head") + ("-" if m.group("open") == "-." else "") + m.group("close")
        return arrow, _label_text(m.group("text").strip()), m.end()
    return None


def _skip_ws(s: str, i: int) -> int:
    while i < len(s) and s[i] in " \t":
        i += 1
    return i


def _parse_fc_statement(s: str):
    """([[(id, shape, label), ...] per group], [(arrow, label), ...]) or None."""
    groups, links, i = [], [], 0
    while True:
        group = []
        while True:
            i = _skip_ws(s, i)
            got = _read_node(s, i)
            if got is None:
                return None
            nid, shape, label, i = got
            group.append((nid, shape, label))
            i = _skip_ws(s, i)
            if i < len(s) and s[i] == "&":
                i += 1
                continue
            break
        groups.append(group)
        i = _skip_ws(s, i)
        if i >= len(s):
            return groups, links
        link = _read_link(s, i)
        if link is None:
            return None
        arrow, label, i = link
        links.append((arrow, label))
        if _skip_ws(s, i) >= len(s):
            return None  # a link with no target


def _parse_flowchart(d: Diagram, rows) -> None:
    # Zone membership follows the pinned renderer: Mermaid registers a subgraph at its 'end'
    # and gives a node to the first registered subgraph whose own body mentions it, by label
    # or only in an edge. So an inner subgraph wins over its outer one, an earlier zone wins
    # over a later one, and a top-level line never takes a node out of a zone.
    stack = []  # type: List[str]
    mentions = []  # type: List[List[str]]  # node ids named in each open subgraph's own body
    placed = set()  # type: set

    def close() -> None:
        sid, ids = stack.pop(), mentions.pop()
        for nid in ids:
            if nid not in placed:
                d.nodes[nid].parent = sid
                placed.add(nid)

    for no, line in _statements(rows):
        if line == "end":
            if stack:
                close()
            else:
                d.warnings.append("line %d: 'end' without an open subgraph" % no)
            continue
        m = re.match(r"^subgraph\s+(.+?)\s*$", line)
        if m:
            rest = m.group(1)
            mi = re.match(r"^([A-Za-z0-9_]+)\s*(\[.*\])\s*$", rest)
            if mi:
                got = _read_shape(mi.group(2), 0)
                sid, label = mi.group(1), (got[1] if got else mi.group(2))
            else:
                sid = label = _unquote(rest)
            d.subgraphs[sid] = Subgraph(sid, label, stack[-1] if stack else None, no)
            d._decls.append(Declaration(sid, first_line(label), "subgraph", no))
            stack.append(sid)
            mentions.append([])
            continue
        if _FC_SKIP.match(line):
            continue
        for stmt in _split_statements(line):
            parsed = _parse_fc_statement(stmt)
            if parsed is None:
                _not_understood(d, no, stmt)
                continue
            groups, links = parsed
            for group in groups:
                for nid, shape, label in group:
                    node = d.nodes.get(nid)
                    if node is None:
                        node = Node(nid, None, None, [], None, no)
                        d.nodes[nid] = node
                    if mentions:
                        mentions[-1].append(nid)
                    if shape is not None:
                        node.shape = shape
                    if label is not None:
                        node.label = label
                        node.labels.append(label)
                        d._decls.append(Declaration(nid, first_line(label), "node", no))
            for k, (arrow, label) in enumerate(links):
                for a in groups[k]:
                    for b in groups[k + 1]:
                        d.edges.append(Edge(a[0], b[0], arrow, label, no))
    if stack:
        d.warnings.append("subgraph %r is never closed with 'end'" % stack[-1])
        while stack:  # best effort: close the open subgraphs, innermost first
            close()
    # an edge may point at a subgraph: that id is a subgraph, not a node
    for sid in d.subgraphs:
        node = d.nodes.pop(sid, None)
        if node is not None and node.labels:
            d.warnings.append("%r is used both as a node and as a subgraph" % sid)
    d._decls = [x for x in d._decls if not (x.what == "node" and x.alias in d.subgraphs)]
    for node in d.nodes.values():
        if not node.labels:
            d._decls.append(Declaration(node.id, node.id, "node (unlabelled)", node.line))


# =========================================================================== catalogue
_KEY = re.compile(r"^[A-Z]+-[A-Z0-9]+$")
_OPTIONAL_MARK = re.compile(r"\s*\*\(optional\)\*\s*$")


@dataclass(frozen=True)
class CatalogueEntry:
    key: str
    alias: str
    name: str
    kind: str
    technology: str
    views: str
    section: str


@dataclass(frozen=True)
class AssignmentEntry:
    key: str
    name: str
    kind: str
    technology: str
    appears: str


def _section_lines(text: str, heading: str) -> List[str]:
    """Lines of the '## ' section whose heading matches the regex, up to the next '## '."""
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if start is None:
            if re.match(heading, ln):
                start = i + 1
        elif ln.startswith("## "):
            return lines[start:i]
    if start is None:
        raise ValueError("section %r not found" % heading)
    return lines[start:]


def _cells(line: str) -> Optional[List[str]]:
    s = line.strip()
    if len(s) < 2 or not (s.startswith("|") and s.endswith("|")):
        return None
    cells = [c.strip() for c in s[1:-1].split("|")]
    if cells[0] == "Key" or all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
        return None  # header or separator row
    return cells


def parse_catalogue(text: str) -> List[CatalogueEntry]:
    """Rows of data-model.md section 1 (Key | Alias | Canonical name | Kind | Technology | Views)."""
    entries, section = [], ""
    for ln in _section_lines(text, r"^## 1\.\s"):
        m = re.match(r"^### (.+?)\s*$", ln)
        if m:
            section = m.group(1)
            continue
        cells = _cells(ln)
        if cells is None:
            continue
        if len(cells) != 6:
            raise ValueError("data-model section 1 row needs 6 cells, has %d: %s" % (len(cells), ln))
        key, alias, name, kind, tech, views = cells
        if not _KEY.match(key):
            raise ValueError("data-model section 1 row has a malformed key: %s" % ln)
        ma = re.fullmatch(r"`([^`]+)`", alias)
        if not ma:
            raise ValueError("data-model section 1 alias must be wrapped in backticks: %s" % ln)
        entries.append(CatalogueEntry(key, ma.group(1), name, kind, tech, views, section))
    if not entries:
        raise ValueError("no catalogue rows in data-model section 1")
    return entries


def parse_assignment_catalogue(text: str) -> List[AssignmentEntry]:
    """Rows of assignment.md section 7, with the '*(optional)*' marker removed from names."""
    rows = []
    for ln in _section_lines(text, r"^## 7\.\s"):
        cells = _cells(ln)
        if cells is None:
            continue
        if len(cells) != 5:
            raise ValueError("assignment.md section 7 row needs 5 cells, has %d: %s" % (len(cells), ln))
        key, name, kind, tech, appears = cells
        rows.append(AssignmentEntry(key, _OPTIONAL_MARK.sub("", name).strip(), kind, tech, appears))
    if not rows:
        raise ValueError("no rows in assignment.md section 7")
    return rows


def load_catalogue(path=None) -> List[CatalogueEntry]:
    return parse_catalogue(Path(path or DATA_MODEL).read_text(encoding="utf-8"))


def load_assignment_catalogue(path=None) -> List[AssignmentEntry]:
    return parse_assignment_catalogue(Path(path or ASSIGNMENT).read_text(encoding="utf-8"))


def catalogue_index(entries: List[CatalogueEntry]) -> Dict[str, CatalogueEntry]:
    return OrderedDict((e.alias, e) for e in entries)


# =========================================================================== checks
def _where(d: Diagram) -> str:
    return str(d.path) if d.path is not None else "<source>"


def check_satisfies(d: Diagram) -> List[str]:
    """Contracts G-1 placement (Constitution II 1.0.2). Empty list = pass.

    The '%% Satisfies: <IDs>' line is line 1, or the line straight after YAML front matter,
    which must start on line 1 because Mermaid reads front matter only there. Either way it
    is within the first 10 lines. scripts/verify.py checks the 10-line window and that every
    ID exists in assignment.md.
    """
    where = _where(d)
    lines = d.text.splitlines()
    start = _front_matter_end(lines)
    if not start:
        first = next((ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("%%")), "")
        if first == "---":
            return ["%s: YAML front matter must start on line 1 and close with '---' (G-1)" % where]
    line = lines[start] if start < len(lines) else ""
    if re.match(r"^\s*%%\s*Satisfies:\s*$", line):
        return ["%s line %d: the '%%%% Satisfies:' line lists no IDs (G-1)" % (where, start + 1)]
    if not _SATISFIES.match(line):
        at = "line 1" if not start else "line %d, straight after the front matter" % (start + 1)
        return ["%s: the '%%%% Satisfies: <IDs>' line must be on %s (G-1)" % (where, at)]
    if start >= 10:
        return ["%s line %d: the '%%%% Satisfies:' line must be within the first 10 lines (G-1)"
                % (where, start + 1)]
    return []


def check_aliases(d: Diagram, catalogue: List[CatalogueEntry]) -> List[str]:
    """Contracts G-4. Returns one message per problem (empty list = pass).

    * A catalogue alias carries its canonical name (C4 label, sequence 'as' text, or the
      first line of a flowchart label). An unlabelled flowchart node or an undeclared
      sequence participant shows its alias, so a catalogue alias there fails.
    * A non-catalogue alias does not collide with the catalogue: it does not equal a
      catalogue alias ignoring case.
    * A non-catalogue alias does not collide with itself: one view gives it one name only.
    * A line the parser cannot read (Diagram.unparsed) does not name a catalogue alias as a
      whole word, because the name it gives that alias could not be checked. Lines without
      one only warn, so a later view never needs a parser change for them.
    """
    idx = catalogue_index(catalogue)
    lower = {a.lower(): a for a in idx}
    by_alias = OrderedDict()  # type: Dict[str, List[Declaration]]
    for decl in d.declarations():
        by_alias.setdefault(decl.alias, []).append(decl)
    problems = []
    for alias, decls in by_alias.items():
        entry = idx.get(alias)
        if entry is not None:
            for x in decls:
                if x.name != entry.name:
                    problems.append("%s line %d: catalogue alias %r is shown as %r; it must carry its "
                                    "canonical name %r (G-4)" % (_where(d), x.line, alias, x.name, entry.name))
            continue
        if alias.lower() in lower:
            problems.append("%s line %d: alias %r would collide with catalogue alias %r (G-4)"
                            % (_where(d), decls[0].line, alias, lower[alias.lower()]))
        names = []
        for x in decls:
            if x.name not in names:
                names.append(x.name)
        if len(names) > 1:
            problems.append("%s line %d: alias %r collides with itself: one view names it %s (G-4)"
                            % (_where(d), decls[0].line, alias, " and ".join(repr(n) for n in names)))
    for no, stmt in d.unparsed:
        found = []
        for alias in idx:
            m = re.search(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(alias), stmt)
            if m:
                found.append((m.start(), alias))
        if found:
            problems.append("%s line %d: the parser cannot read this line, so it cannot check the name "
                            "of catalogue %s %s; write the line in a form tests/helpers.py reads (G-4)"
                            % (_where(d), no, "alias" if len(found) == 1 else "aliases",
                               ", ".join(repr(a) for _, a in sorted(found))))
    return problems


def check_size(d: Diagram) -> List[str]:
    """Contracts G-5. Empty list = pass, or no limit is defined for the diagram type."""
    limit = SIZE_LIMITS.get(d.type or "")
    if limit is None:
        return []
    n = d.element_count()
    if n <= limit:
        return []
    unit = ("participants" if d.type == "sequenceDiagram"
            else "nodes" if d.type in ("flowchart", "graph") else "elements")
    return ["%s: %d %s, more than the %d allowed for %s (G-5)" % (_where(d), n, unit, limit, d.type)]
