"""Replace API keys written out in posts with YOUR_CLIENT_ID / YOUR_CLIENT_SECRET (blog.aspose.cloud, 3 Dec 2026).

    .venv/bin/python scripts/ops/key_placeholders.py --tenant aspose.cloud             # dry run
    .venv/bin/python scripts/ops/key_placeholders.py --tenant aspose.cloud --write

1. A value is a key when some post gives it to a credential name (core.audit.repo._SECRET) or passes it with a second
   value to an API client constructor (Api("…", "…")). Each key is then replaced everywhere.
2. Damaged copies (cut, or with a character lost) are replaced when a credential name stands before a hex value that
   starts with the first 8 characters of a known key.
3. Values after `gist` are never touched. Name before the value decides the placeholder; else UUID = id, 32 hex = secret.
4. Translations queued for retranslation (older than their English post) are left alone and listed: touching them would
   drop the retranslation. Files are edited as bytes (line endings kept). Key values are never printed.
"""
import argparse
import collections
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.audit.repo import _SECRET  # noqa: E402
from core.tenant import load_tenant  # noqa: E402

UUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
HEX = r"[0-9a-fA-F]{32}"
VAL = re.compile(rf"(?<![0-9A-Za-z])(?:{UUID}|{HEX})(?![0-9A-Za-z])")
PAIR = re.compile(rf"Api(?:Client)?\(\s*[\"']({UUID}|{HEX})[\"']\s*,\s*[\"']({UUID}|{HEX})[\"']")
NAMED = re.compile(r"""(?i)\b\w*(?:secret|client_?id|app_?sid|app_?key|api_?key)\w*\s*["'\]]*\s*(?:=>|=|:)\s*["']?"""
                   r"([0-9a-f][0-9a-f-]{15,44})(?![0-9A-Za-z])")


def placeholder(value: str, before: str) -> str:
    m = re.search(r"(\w+)[\"'\]]*\s*(?:=>|=|:|\()\s*[\\\"']*$", before)
    name = (m.group(1) if m else "").lower()
    if re.search(r"secret|app_?key|api_?key", name):
        return "YOUR_CLIENT_SECRET"
    if re.search(r"client_?id|app_?sid", name):
        return "YOUR_CLIENT_ID"
    return "YOUR_CLIENT_ID" if "-" in value else "YOUR_CLIENT_SECRET"


def replace(text: str, keys: set[str]) -> tuple[str, int]:
    heads = {k[:8] for k in keys}
    out, n = [], 0
    for ln in text.split("\n"):
        hits = {}
        for m in VAL.finditer(ln):
            if m.group(0) in keys and "gist " not in ln[max(0, m.start() - 40):m.start()]:
                hits[m.span()] = m.group(0)
        for m in NAMED.finditer(ln):
            if m.group(1)[:8] in heads and not any(a <= m.start(1) < b for a, b in hits):
                hits[m.span(1)] = m.group(1)
        for (a, b), v in sorted(hits.items(), reverse=True):
            ln = ln[:a] + placeholder(v, ln[:a]) + ln[b:]
            n += 1
        out.append(ln)
    return "\n".join(out), n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tenant", required=True)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--include-queued", action="store_true")
    a = ap.parse_args()
    host = next(h for h in load_tenant(a.tenant).raw["hosts"] if h.get("local_path"))
    repo = Path(host["local_path"])
    texts = {f: f.read_bytes().decode("utf-8", "surrogateescape") for f in sorted((repo / "content").rglob("*.md"))}
    keys = set()
    for t in texts.values():
        keys |= {m.group(1) for m in _SECRET.finditer(t)}
        for m in PAIR.finditer(t):
            keys |= set(m.groups())
    when, cur = {}, 0
    log = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off", "log", "--format=@%ct", "--name-only",
                          "--no-renames", "--", "content"], capture_output=True, text=True).stdout
    for ln in log.split("\n"):
        if ln.startswith("@"):
            cur = int(ln[1:])
        elif ln:
            when.setdefault(ln, cur)
    done, queued, total = collections.Counter(), collections.Counter(), 0
    for f, t in texts.items():
        new, n = replace(t, keys)
        if not n:
            continue
        rel, en = str(f.relative_to(repo)), str((f.parent / "index.md").relative_to(repo))
        if f.name != "index.md" and when.get(rel, 0) < when.get(en, 0) and not a.include_queued:
            queued[f.parent.name] += 1
            continue
        done["en" if f.name == "index.md" else "translation"] += 1
        total += n
        if a.write:
            f.write_bytes(new.encode("utf-8", "surrogateescape"))
    print(f"{len(keys)} keys; {total} places in {dict(done)} files; left (queued): {sum(queued.values())} files in "
          f"{len(queued)} posts")
    for p, n in queued.most_common():
        print("  queued", n, p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
