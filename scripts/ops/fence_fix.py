"""Repair code blocks a translation split in two (the translation agent's bug before its 28 Nov fix).

Pattern: a translation has extra bare ``` lines inside a code block, so the rest of the code is shown as text (its
`# ---` comments as headings, live). The fix drops extra bare ``` lines so the fence lines equal the English post's
(same count, same language tags, in order); of the choices that do, it takes the one whose blocks are closest in
length to the English blocks, and leaves the file when two fit equally. A file is written only when afterwards its
fences pair up and the code-fence check finds nothing.

Usage: fence_fix.py <repo> <issues.csv> [--write] [--skip <post folder>…]
Prints one line per file: fixed / left (why).
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.audit.repo import fence_count, fence_problems  # noqa: E402

FENCE = re.compile(r"^\s*```(.*)$")
MARK = re.compile(r"^\s*<!--\[(COMPLETE_)?CODE_SNIPPET_(START|END)\]-->\s*$")


def near(lines: list[str], n: int, step: int) -> str:
    """The next non-blank line after (step 1) or before (step -1) line n."""
    n += step
    while 0 <= n < len(lines) and not lines[n].strip():
        n += step
    return lines[n] if 0 <= n < len(lines) else ""


CODEISH = re.compile(r"^\s*(import \S|from \S+ import |def \w+\(|class \w+|if __name__|public |private |return\b"
                     r"|[{}]\s*$|\w+\s*=\s*\w+\()")


def outside(body: str) -> tuple[int, int]:
    """(headings, code-like lines) outside code blocks."""
    heads = code = 0
    inside = False
    for ln in body.split("\n"):
        if FENCE.match(ln):
            inside = not inside
        elif not inside:
            heads += bool(re.match(r"^#{1,6} ", ln))
            code += bool(CODEISH.match(ln))
    return heads, code


def markers_ok(body: str) -> bool:
    """Every snippet START marker is followed by a fence and every END marker follows one."""
    lines = body.split("\n")
    for n, ln in enumerate(lines):
        m = MARK.match(ln)
        if m and not FENCE.match(near(lines, n, 1 if m.group(2) == "START" else -1)):
            return False
    return True


def split_fm(text: str) -> tuple[str, str]:
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    return (text[:m.end()], text[m.end():]) if m else ("", text)


def fence_lines(body: str) -> list[tuple[int, str]]:
    return [(n, m.group(1).strip()) for n, ln in enumerate(body.split("\n")) if (m := FENCE.match(ln))]


def block_sizes(fences: list[tuple[int, str]]) -> list[int]:
    return [fences[k + 1][0] - fences[k][0] for k in range(0, len(fences) - 1, 2)]


def repair(body: str, english: str) -> tuple[str | None, str]:
    """Drop the extra bare ``` lines so the fences equal the English post's; when several choices fit, take the one
    whose code blocks are closest in length to the English blocks (a unique best one, else leave the file)."""
    t, e = fence_lines(body), fence_lines(english)
    extra = len(t) - len(e)
    if extra <= 0:
        return None, f"no extra fence ({len(t)} vs {len(e)} in English)"
    lines = body.split("\n")
    # a fence just before an END marker closes the snippet: never the stray one
    bare = [k for k, (n, tag) in enumerate(t) if not tag and not MARK.match(near(lines, n, 1))]
    if extra > 4 or len(bare) > 60:
        return None, f"{extra} extra fences"
    e_tags, e_sizes = [tag for _, tag in e], block_sizes(e)
    scored = []
    for drop in combinations(bare, extra):
        keep = [f for k, f in enumerate(t) if k not in set(drop)]
        if [tag for _, tag in keep] != e_tags:
            continue
        scored.append((sum(abs(a - b) for a, b in zip(block_sizes(keep), e_sizes, strict=True)), drop))
    if not scored:
        return None, "no choice gives the English fences"
    scored.sort()
    if len(scored) > 1 and scored[0][0] == scored[1][0]:
        return None, "two choices fit equally"
    gone = {t[k][0] for k in scored[0][1]}
    return "\n".join(ln for n, ln in enumerate(lines) if n not in gone), f"dropped {extra}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("issues")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--skip", nargs="*", default=[])
    a = ap.parse_args()
    repo = Path(a.repo)
    files = sorted({r["file"] for r in csv.DictReader(open(a.issues)) if r["check"] == "code_fence_misplaced"})
    fixed = 0
    for rel in files:
        path = repo / rel
        if any(s in rel for s in a.skip):
            print(f"left  {rel}: skipped (queued)")
            continue
        if not path.exists():
            print(f"left  {rel}: gone")
            continue
        english = path.parent / "index.md"
        if path.name == "index.md" or not english.exists():
            print(f"left  {rel}: English post (by hand)")
            continue
        fm, body = split_fm(path.read_text(encoding="utf-8"))
        english_body = split_fm(english.read_text(encoding="utf-8"))[1]
        new, why = repair(body, english_body)
        if new is None:
            print(f"left  {rel}: {why}")
        elif fence_count(new) % 2 or fence_problems(new):
            print(f"left  {rel}: still broken after the repair")
        elif not markers_ok(new):
            print(f"left  {rel}: a snippet marker has no fence next to it")
        elif (o := outside(new))[0] != (en := outside(english_body))[0] or o[1] > en[1]:
            print(f"left  {rel}: headings / code lines outside blocks {o} vs English {en}")
        else:
            fixed += 1
            print(f"fixed {rel}")
            if a.write:
                path.write_text(fm + new, encoding="utf-8")
    print(f"{fixed} of {len(files)} files {'fixed' if a.write else 'can be fixed'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
