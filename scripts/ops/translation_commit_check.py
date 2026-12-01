"""Check recent translation-agent commits against their English posts, to find bugs in the translation agent.

    .venv/bin/python scripts/ops/translation_commit_check.py --tenant aspose.cloud --since 2026-11-28 [--csv out.csv]

Read-only. Takes every translation file (index.<lang>.md) changed by a commit whose message starts with "Translate
articles for" or "Retranslate articles for" since --since, reads the file and its English index.md as they are now
(HEAD, what is live after a deploy), and compares them:

  conflict_markers     git conflict markers in the file
  code_block_count     number of fenced code blocks differs from the English
  code_block_lang      opening info string (```python) differs
  code_block_changed   code inside a block differs from the English (translated comments, lost or moved lines)
  snippet_markers      <!--[CODE_SNIPPET_START/END]--> markers differ in number
  fence_problem        stray / glued fence the English post does not have
  shortcodes           the {{< name >}} shortcodes differ (lost, added, renamed)
  fm_keys              front-matter keys differ (lost or translated keys)
  fm_value_changed     a value that must stay the same differs (url, date, cover image, draft, author)
  fm_untranslated      title / description identical to the English
  fm_markup            ** or \\" in translated front matter the English does not have
  fm_garbled           translated title / description is not a translation (several lines, far too long)
  headings             number of ## / ### headings differs
  images               number of images differs
  links                number of Markdown links differs by more than 1
  length               prose length ratio to the English below 0.45 or above 3 (cut off or padded)
  cut_off              body looks cut off, the English does not
  english_left         3+ prose lines identical to English lines (40+ characters; link definitions, links, tables
                       and headings excluded)
  heading_untranslated a heading identical to an English heading that has 2+ translatable words, one of 4+ letters
                       (product names, abbreviations, platforms, code, URLs, {#anchor} do not count: keep_terms);
                       docs/handoffs/translation-agent-untranslated-headings.md
  secret               real-looking credential the English does not have

Prints counts per check and per commit; --csv writes one row per issue.
"""
import argparse
import collections
import csv
import re
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from core.audit import repo as R  # noqa: E402
from core.audit.keep_terms import translatable_words  # noqa: E402
from core.tenant import load_tenant  # noqa: E402

MSG = re.compile(r"^(Re)?[Tt]ranslate articles for")
NAME = re.compile(r"(^|/)index\.([A-Za-z]{2,3}(?:-[A-Za-z]+)?)\.md$")
FM = re.compile(r"\A﻿?---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
FENCE = re.compile(r"^\s*```(.*)$")
SNIP = re.compile(r"<!--\s*\[(?:COMPLETE_)?CODE_SNIPPET_(?:START|END)\]\s*-->")
SHORT = re.compile(r"\{\{[<%]\s*/?\s*([\w-]+)")
LINK = re.compile(r"\]\((?!#)[^)\s]+")
IMG = re.compile(r"!\[[^\]]*\]\(|<img\s", re.I)
CONFLICT = re.compile(r"^(<<<<<<< |>>>>>>> |=======\s*$)", re.M)
SAME_KEYS = ("url", "date", "draft", "author", "lastmod")
NON_LATIN = {"ar", "fa", "he", "ja", "ko", "zh", "zh-hant", "ru", "uk", "th", "el", "bg", "hi"}


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout


def split(text):
    text = text.replace("\r\n", "\n")
    m = FM.match(text)
    if not m:
        return {}, text
    try:
        d = yaml.load(m.group(1), Loader=R._LOADER)
    except yaml.YAMLError:
        d = None
    return (d if isinstance(d, dict) else {"__invalid__": True}), text[m.end():]


def blocks(body):
    """[(info, [code lines])] of fenced blocks, and the prose lines outside them."""
    out, prose, cur = [], [], None
    for ln in body.split("\n"):
        m = FENCE.match(ln)
        if m:
            if cur is None:
                cur = (m.group(1).strip(), [])
            else:
                out.append(cur)
                cur = None
            continue
        (cur[1] if cur is not None else prose).append(ln)
    if cur is not None:
        out.append(cur)
    return out, prose


def norm(lines):
    return [ln.rstrip() for ln in lines if ln.strip()]


def heads(prose):
    c = collections.Counter()
    for ln in prose:
        m = re.match(r"^(#{2,3})\s", ln)
        if m:
            c[m.group(1)] += 1
    return dict(c)


def latin_share(prose):
    text = re.sub(r"\[[^\]]*\]\([^)]*\)|`[^`]*`|<[^>]+>|\{\{.*?\}\}|https?://\S+", "", " ".join(prose))
    letters = [ch for ch in text if ch.isalpha()]
    return sum(1 for ch in letters if ch.isascii()) / len(letters) if letters else 0


def check(lang, tr_text, en_text):
    issues = []
    add = lambda c, d: issues.append((c, d))  # noqa: E731
    if CONFLICT.search(tr_text):
        add("conflict_markers", "git conflict markers in the file")
    tfm, tbody = split(tr_text)
    efm, ebody = split(en_text)
    tb, tprose = blocks(tbody)
    eb, eprose = blocks(ebody)
    if len(tb) != len(eb):
        add("code_block_count", f"{len(tb)} code blocks, English {len(eb)}")
    else:
        for i, ((ti, tc), (ei, ec)) in enumerate(zip(tb, eb, strict=True), 1):
            if ti != ei:
                add("code_block_lang", f"block {i}: ```{ti} vs English ```{ei}")
            a, b = norm(tc), norm(ec)
            if a != b:
                diff = next((f"{x.strip()[:60]!r} vs English {y.strip()[:60]!r}"
                             for x, y in zip(a, b, strict=False) if x != y),
                            f"{len(a)} lines vs English {len(b)}")
                add("code_block_changed", f"block {i}: {diff}")
    if len(SNIP.findall(tbody)) != len(SNIP.findall(ebody)):
        add("snippet_markers", f"{len(SNIP.findall(tbody))} snippet markers, English {len(SNIP.findall(ebody))}")
    tf, ef = R.fence_problems(tbody), R.fence_problems(ebody)
    if len(tf) > len(ef):
        add("fence_problem", f"line {tf[0][0]}: {tf[0][1]}")
    ts, es = collections.Counter(SHORT.findall(tbody)), collections.Counter(SHORT.findall(ebody))
    if ts != es:
        add("shortcodes", f"{dict(ts - es) or ''} added, {dict(es - ts) or ''} lost")
    if tfm.get("__invalid__"):
        add("fm_keys", "front matter is not valid YAML")
    elif efm:
        lost, extra = set(efm) - set(tfm), set(tfm) - set(efm)
        if lost or extra:
            add("fm_keys", f"lost {sorted(lost)} extra {sorted(extra)}".replace("[] ", "").strip())
        for k in SAME_KEYS:
            if k in efm and k in tfm and str(tfm[k]).strip("/") != str(efm[k]).strip("/"):
                ok = k == "url" and str(tfm[k]).strip("/") in (f"{lang}/{str(efm[k]).strip('/')}",)
                if not ok:
                    add("fm_value_changed", f"{k}: {str(tfm[k])[:60]!r} vs English {str(efm[k])[:60]!r}")
        if R.cover_image(efm) and R.cover_image(tfm) != R.cover_image(efm):
            add("fm_value_changed", f"cover image {R.cover_image(tfm)!r} vs English {R.cover_image(efm)!r}")
        for k in ("title", "description"):
            tv, ev = str(tfm.get(k) or "").strip(), str(efm.get(k) or "").strip()
            if tv and ev and tv == ev and len(ev) > 15:
                add("fm_untranslated", f"{k} identical to the English: {ev[:60]!r}")
            g = R.garbled_text(tv, ev) if tv and ev else None
            if g:
                add("fm_garbled", f"{k}: {g}")
        tm = {f for f, *_ in R.front_matter_markup(tfm)}
        em = {f for f, *_ in R.front_matter_markup(efm)}
        if tm - em:
            add("fm_markup", f"markup in {sorted(tm - em)}")
        if set(R.escaped_values(tfm)) - set(R.escaped_values(efm)):
            add("fm_markup", f'\\" in {sorted(set(R.escaped_values(tfm)) - set(R.escaped_values(efm)))}')
    th, eh = heads(tprose), heads(eprose)
    if th != eh:
        add("headings", f"{th} vs English {eh}")
    ti, ei = len(IMG.findall(tbody)), len(IMG.findall(ebody))
    if ti != ei:
        add("images", f"{ti} images, English {ei}")
    tl, el = len(LINK.findall("\n".join(tprose))), len(LINK.findall("\n".join(eprose)))
    if abs(tl - el) > 1:
        add("links", f"{tl} links, English {el}")
    tlen, elen = len("".join(tprose).strip()), len("".join(eprose).strip())
    if elen > 400:
        r = tlen / elen
        low = 0.3 if lang.split("-")[0] in ("zh", "ja", "ko") else 0.45  # CJK text is about a third as long
        if r < low or r > 3:
            add("length", f"prose {r:.2f}x the English")
    if R.body_cut_off(tbody) and not R.body_cut_off(ebody):
        add("cut_off", R.body_cut_off(tbody))
    eset = {ln.strip() for ln in eprose if len(ln.strip()) >= 40}
    keep = re.compile(r"[-*\d. ]*\[[^\]]*\]\([^)]*\)\W*|\s*\[[^\]]+\]:\s*\S+.*|<[^>]+>|\{\{.*\}\}|\|.*\||\S+")
    same = [ln.strip() for ln in tprose if ln.strip() in eset and not keep.fullmatch(ln.strip())]
    same = [ln for ln in same if not re.match(r"#{1,6}\s", ln)]
    if len(same) >= 3:
        add("english_left", f"{len(same)} prose lines identical to the English, e.g. {same[0][:60]!r}")
    # headings kept in English that have 2+ translatable words: product names, abbreviations (PDF, REST, API, C#),
    # platforms, code and URLs do not count (keep_terms, the translation agent's keep-in-English rules), and
    # one-word headings such as 'Conclusion' are often the same word in the target language
    kept, glued = [], 0
    elines = ebody.split("\n")
    eh = {}
    for n, ln in enumerate(elines):
        s = ln.strip()
        if re.match(r"#{2,4}\s", s):
            words = translatable_words(re.sub(r"\{#[^}]*\}|[*_]", " ", s.lstrip("#")))
            # 'ODT to DOCX in C# .NET' is all technical terms plus connectors: needs a real word of 4+ letters
            if len(words) >= 2 and any(len(w) >= 4 for w in words):
                eh[s] = n + 1 < len(elines) and bool(elines[n + 1].strip())  # paragraph glued below it
    for ln in tprose:
        if ln.strip() in eh:
            kept.append(ln.strip())
            glued += eh[ln.strip()]
    if kept:
        add("heading_untranslated", f"{len(kept)} heading(s) kept in English ({glued} with text right below, no "
                                    f"blank line), e.g. {kept[0][:70]!r}")
    if len(R.secret_literals(tbody)) > len(R.secret_literals(ebody)):
        add("secret", "credential-like literal the English does not have")
    return issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tenant", required=True)
    ap.add_argument("--since", required=True)
    ap.add_argument("--csv")
    a = ap.parse_args()
    hosts = [h for h in load_tenant(a.tenant).raw["hosts"] if h.get("local_path")]
    rows, files = [], {}
    for h in hosts:
        repo = Path(h["local_path"])
        log = git(repo, "log", f"--since={a.since}", "--name-only", "--format=@@%h|%s")
        commit = None
        for ln in log.splitlines():
            if ln.startswith("@@"):
                sha, msg = ln[2:].split("|", 1)
                commit = sha if MSG.match(msg) else None
            elif commit and ln.strip() and NAME.search(ln):
                files.setdefault((repo, ln.strip()), commit)  # newest translation commit of the file
    for (repo, path), commit in sorted(files.items(), key=lambda x: x[0][1]):
        lang = NAME.search(path).group(2)
        en_path = NAME.sub(r"\1index.md", path)
        tr = git(repo, "show", f"HEAD:{path}")
        en = git(repo, "show", f"HEAD:{en_path}")
        if not tr or not en:
            continue
        for c, d in check(lang, tr, en):
            rows.append({"commit": commit, "file": path, "lang": lang, "check": c, "detail": d})
    print(f"{a.tenant}: {len(files)} translation files from translation commits since {a.since}, "
          f"{len({r['file'] for r in rows})} with issues, {len(rows)} issues")
    by = collections.Counter(r["check"] for r in rows)
    for c, n in by.most_common():
        nf = len({r["file"] for r in rows if r["check"] == c})
        print(f"  {c:20s} {n:4d} issues in {nf} files")
    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["commit", "file", "lang", "check", "detail"])
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {a.csv}")


if __name__ == "__main__":
    main()
