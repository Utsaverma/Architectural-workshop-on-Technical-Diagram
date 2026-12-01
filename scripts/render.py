#!/usr/bin/env python3
"""Render Mermaid sources to hash-stamped SVGs (T003, research.md R-03).

Usage:
    python3 scripts/render.py                                  # every diagrams/**/*.mmd
    python3 scripts/render.py diagrams/c4/c2-container.mmd ... # only these sources

For each diagrams/<p>.mmd this runs the pinned renderer
    node_modules/.bin/mmdc -i <source> -o <temp>.svg [-p scripts/puppeteer-config.json]
(the -p option only when that file exists) and writes rendered/<p>.svg whose first line is
    <!-- source: diagrams/<p>.mmd sha256:<hex> -->
where <hex> is the SHA-256 of the source bytes. scripts/verify.py (contract G-6) recomputes
the hash and fails on a missing or stale stamp. A failed render leaves the old SVG untouched.

Standard library only; runs on Python 3.8+.
Exit code: 0 = every source rendered; 1 = a render failed; 2 = usage error or no renderer.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS = ROOT / "diagrams"
RENDERED = ROOT / "rendered"
MMDC = ROOT / "node_modules" / ".bin" / "mmdc"
PUPPETEER_CONFIG = ROOT / "scripts" / "puppeteer-config.json"
TIMEOUT_SECONDS = 300


def stamp_line(src: Path, data: bytes) -> str:
    """The first line of a render: source path (repository-relative, POSIX) and its hash."""
    return "<!-- source: %s sha256:%s -->" % (src.relative_to(ROOT).as_posix(),
                                              hashlib.sha256(data).hexdigest())


def resolve_source(arg: str) -> Path:
    """A command-line path (relative to the current folder or the repository root) -> source."""
    p = Path(arg)
    for cand in ([p] if p.is_absolute() else [Path.cwd() / p, ROOT / p]):
        if cand.is_file():
            src = cand.resolve()
            break
    else:
        raise ValueError("no such file: %s" % arg)
    if src.suffix != ".mmd":
        raise ValueError("not a .mmd source: %s" % arg)
    try:
        src.relative_to(DIAGRAMS)
    except ValueError:
        raise ValueError("not under diagrams/: %s" % arg)
    return src


def render(src: Path) -> str:
    """Render one source to rendered/<p>.svg; returns that path. Raises RuntimeError on failure."""
    out = RENDERED / src.relative_to(DIAGRAMS).with_suffix(".svg")
    data = src.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_svg = Path(tmp) / "out.svg"
        cmd = [str(MMDC), "-i", str(src), "-o", str(tmp_svg)]
        if PUPPETEER_CONFIG.is_file():
            cmd += ["-p", str(PUPPETEER_CONFIG)]
        try:
            proc = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  universal_newlines=True, timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            raise RuntimeError("mmdc timed out after %d s" % TIMEOUT_SECONDS)
        if proc.returncode != 0 or not tmp_svg.is_file():
            tail = proc.stdout.strip().splitlines()[-12:]
            raise RuntimeError("mmdc exit %d:\n    %s" % (proc.returncode, "\n    ".join(tail)))
        svg = tmp_svg.read_text(encoding="utf-8")
    if src.read_bytes() != data:
        raise RuntimeError("the source changed while it was rendering; run again")
    if svg.lstrip().startswith("<?xml"):
        raise RuntimeError("the SVG starts with an XML declaration; a stamp line before it would "
                           "make the file invalid XML")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(stamp_line(src, data) + "\n" + svg)
        if not svg.endswith("\n"):
            fh.write("\n")
    return out.relative_to(ROOT).as_posix()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sources", nargs="*", help="diagrams/<p>.mmd files (default: all)")
    a = ap.parse_args(argv)

    if not MMDC.is_file():
        print("error: %s not found; run 'npm ci' first" % MMDC.relative_to(ROOT).as_posix(),
              file=sys.stderr)
        return 2
    try:
        srcs = [resolve_source(s) for s in a.sources]
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if not a.sources:
        srcs = sorted(p.resolve() for p in DIAGRAMS.rglob("*.mmd")) if DIAGRAMS.is_dir() else []
    if not srcs:
        print("no diagram sources under diagrams/")
        return 0

    failed = 0
    for src in srcs:
        name = src.relative_to(ROOT).as_posix()
        try:
            out = render(src)
        except RuntimeError as exc:
            failed += 1
            print("FAIL %s: %s" % (name, exc))
            continue
        print("ok   %s -> %s" % (name, out))
    print("%d rendered, %d failed" % (len(srcs) - failed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
