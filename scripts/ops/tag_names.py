"""Clean tag names of a blog repo: symbols that break or blur the tag URL, then typos, junk and duplicates.

    .venv/bin/python scripts/ops/tag_names.py <repo> --symbols          [--write]   # .NET -> dotnet, Node.js -> nodejs, ...
    .venv/bin/python scripts/ops/tag_names.py <repo> --fixes <json>     [--write]   # {"old tag": "new tag" or null}
    .venv/bin/python scripts/ops/tag_names.py <repo> --duplicates       [--write]   # same tag twice in a post

For C# use taxonomy_fix.py --hash first. Product names (Aspose.Words Cloud) and version numbers keep their dots.
A translation that is queued for retranslation (older than its English post) is skipped and listed.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.ops.taxonomy_fix import FM, commit_times, parse, region, render  # noqa: E402


def symbols(tag: str) -> str:
    """One tag without the symbols that Hugo drops, keeps or turns into a folder in the tag URL."""
    t = tag.replace("&amp;", "and")
    t = re.sub(r"(?i)c\+\+", "cpp", t)
    t = re.sub(r"(?i)\bcsharp\.net\b", lambda m: m.group(0)[:-4], t)
    t = re.sub(r"(?i)\bnode\.js\b", "nodejs", t)
    t = re.sub(r"(?i)(?<!\w)\.net\b", "dotnet", t)
    t = re.sub(r"(?i)(?<!\w)\.(?=[a-z]{3,4}\b)", "", t)  # .glb to .fbx
    t = re.sub(r"(?i)\bpdf/a", "PDF-A", t)
    t = re.sub(r"\s*\(([^)]*)\)", r" \1", t)
    return re.sub(r"\s+", " ", re.sub(r"[?'\"]+$", "", t)).strip()


def key(tag: str) -> str:
    return re.sub(r"\s+", "-", tag.strip().lower())


def unique(tags: list[str]) -> list[str]:
    seen, out = set(), []
    for t in tags:
        if t and key(t) not in seen:
            seen.add(key(t))
            out.append(t)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", type=Path)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--symbols", action="store_true")
    mode.add_argument("--fixes", type=Path)
    mode.add_argument("--duplicates", action="store_true")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    fixes = json.loads(a.fixes.read_text()) if a.fixes else {}
    times, n, posts, skipped, problems, pairs = commit_times(a.repo), 0, set(), [], [], {}
    for en in sorted(a.repo.glob("content/**/index.md")):
        t_en = times.get(str(en.relative_to(a.repo)), 0)
        for f in [en, *sorted(en.parent.glob("index.*.md"))]:
            raw = f.read_bytes().decode("utf-8")
            m = FM.match(raw)
            d = parse(m.group(2)) if m else None
            if not d or not isinstance(d.get("tags"), list):
                continue
            old = ["" if x is None else str(x) for x in d["tags"]]
            if a.symbols:
                new = [symbols(x) for x in old]
            elif a.fixes:
                new = [fixes.get(x, x) or "" for x in old]
            else:
                new = old
            pairs.update({x: y for x, y in zip(old, new) if x != y})
            if new == old and not a.duplicates:
                continue
            new = unique(new)
            if new == old:
                continue
            rel = str(f.relative_to(a.repo))
            if f != en and times.get(rel, 0) < t_en:
                skipped.append(rel)
                continue
            fm, nl = m.group(2), "\r\n" if "\r\n" in m.group(2) else "\n"
            s, e, style, indent = region(fm, nl, "tags")
            fm2 = fm[:s] + render("tags", new, style, indent, nl) + fm[e:]
            after = parse(fm2)
            if not after or after.get("tags") != new or {**after, "tags": 0} != {**d, "tags": 0}:
                problems.append(rel)
                continue
            n += 1
            posts.add(en.parent)
            if a.write:
                f.write_bytes((raw[:m.start(2)] + fm2 + raw[m.end(2):]).encode("utf-8"))
    print(f"{'written' if a.write else 'would change'}: {n} files in {len(posts)} posts; queued translations skipped: "
          f"{len(skipped)}; files needing a hand fix: {len(problems)}")
    for x, y in sorted(pairs.items()):
        print(f"  {x!r} -> {y!r}")
    for r in [*(f"queued: {x}" for x in skipped), *(f"hand fix: {x}" for x in problems)]:
        print(" ", r)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
