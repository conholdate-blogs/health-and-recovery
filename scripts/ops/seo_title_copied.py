"""Posts sharing one seoTitle (check post_seo_title_copied) as a review page: each post's own title beside the title
Google gets, its description, and its search traffic (all languages, Search Console, 3 months), sorted into fix steps.

  .venv/bin/python scripts/ops/seo_title_copied.py --tenant aspose.cloud [--months 3] [--offline]

Writes reports/<tenant>/seo-title-copied-<date>.html (template scripts/templates/seo_title_review.html); it names the
posts' authors, so it is gitignored (no person names in this public repo). GSC rows are
cached in data/<tenant>/gsc-pages-<start>_<end>.json (--offline reuses the newest).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from core.paths import tenant_paths  # noqa: E402
from core.tenant import load_tenant  # noqa: E402

FM = re.compile(r"\A﻿?---\s*\r?\n(.*?)\r?\n---", re.S)


STEPS = [
    {"id": "7a", "name": "7a: translated", "short": "wrong title, has translations",
     "fix": "New search title written in English and 21 languages; wrong descriptions replaced."},
    {"id": "7b", "name": "7b: English, seen in Google", "short": "wrong title, has impressions",
     "fix": "New search title and description written for each post, using its real searches where they fit."},
    {"id": "7c", "name": "7c: English, not seen", "short": "wrong title, no impressions",
     "fix": "New search title and description written for each post, search phrase first."},
    {"id": "7d", "name": "7d: unclear", "short": "title fits partly",
     "fix": "Read one by one: 14 already fit, 31 got a new title."},
    {"id": "fits", "name": "Fits", "short": "title matches the post",
     "fix": "Proposed: keep the title. A few are two posts on the same topic, and a few matches may be by chance."},
]
NOTES = {  # why the titles are wrong, shown at the top of the page
    "blog.aspose.cloud": "not the post authors. Almost all wrong titles came in with the import from WordPress to Hugo "
                         "on 1 Sep 2022; the archived old pages we found showed each post's own title.",
}
# words too common on these blogs to tell two topics apart
STOP = set("a an and or to in of the for from with using use via on your by how is into as api apis rest cloud aspose "
           "groupdocs conholdate sdk saaspose file files online free convert create work net c#".split())


def norm(value) -> str:
    return str(value or "").strip().lower()


def overlap(a, b) -> float:
    """Share of the shorter title's telling words that are also in the other title."""
    x, y = ({re.sub(r"s$", "", w) for w in re.findall(r"[a-z0-9#+]+", norm(v)) if w not in STOP and len(w) > 1}
            for v in (a, b))
    return len(x & y) / max(1, min(len(x), len(y)))


def front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    m = FM.match(text)
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        out = {}
        for key in ("title", "seoTitle", "url", "description"):
            k = re.search(rf"^{key}:\s*(.*)$", m.group(1), re.M)
            if k:
                out[key] = k.group(1).strip().strip("\"'")
        return out


def gsc_pages(tenant, months: int, offline: bool) -> dict:
    ddir = tenant_paths(tenant.property).data
    if offline:
        cached = sorted(ddir.glob("gsc-pages-*.json"))
        if cached:
            return json.loads(cached[-1].read_text())
    end = date.today() - timedelta(days=3)
    start = end - timedelta(days=30 * months)
    cache = ddir / f"gsc-pages-{start}_{end}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    from core.google_auth import get_credentials
    from core.gsc import API_MAX_ROWS, GSCClient

    credentials, _ = get_credentials(key_env=tenant.credentials_env)
    gsc, pages = GSCClient(credentials), {}
    for site in tenant.gsc_properties:
        start_row = 0
        while True:
            rows = gsc.search_analytics(site, str(start), str(end), ["page"], row_limit=API_MAX_ROWS,
                                        start_row=start_row)
            for r in rows:
                pages[r["keys"][0]] = [r["clicks"], r["impressions"]]
            if len(rows) < API_MAX_ROWS:
                break
            start_row += len(rows)
    cache.write_text(json.dumps(pages))
    return pages


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tenant", required=True)
    ap.add_argument("--months", type=int, default=3)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--proposals", type=Path, help="JSON {url: {title, desc, step}}: new texts shown beside the old")
    args = ap.parse_args()
    tenant = load_tenant(args.tenant)
    host = next(h for h in tenant.hosts if h.get("local_path"))
    repo, name = Path(host["local_path"]), host["host"]

    posts = {}  # folder -> {lang: fm}
    for f in repo.glob("content/**/index*.md"):
        lang = f.name[len("index."):-len(".md")] if f.name != "index.md" else ""
        posts.setdefault(f.parent, {})[lang] = front_matter(f)

    groups = defaultdict(list)
    for folder, by in posts.items():
        en = by.get("")
        if en and en.get("seoTitle"):
            groups[str(en["seoTitle"]).strip().lower()].append(folder)

    traffic = defaultdict(lambda: [0, 0])
    for url, (c, i) in gsc_pages(tenant, args.months, args.offline).items():
        path = re.sub(r"^https?://[^/]+", "", url)
        path = re.sub(r"^/[a-z]{2}(-[a-z]+)?/", "/", path)  # drop language prefix
        traffic[path.rstrip("/") + "/"][0] += c
        traffic[path.rstrip("/") + "/"][1] += i

    descs = Counter(norm(by[""].get("description")) for by in posts.values() if "" in by)
    proposals = json.loads(args.proposals.read_text(encoding="utf-8")) if args.proposals else {}
    rows = []
    for folders in groups.values():
        if len(folders) < 2:
            continue
        for f in folders:
            en = posts[f][""]
            url = "/" + str(en.get("url", "")).strip("/") + "/"
            translations = len(posts[f]) - 1
            clicks, impressions = traffic.get(url, [0, 0])
            fit = overlap(en["seoTitle"], en.get("title", ""))
            step = ("fits" if fit > .99 else "7d" if fit >= .5 else "7a" if translations
                    else "7b" if impressions else "7c")
            desc = str(en.get("description") or "")
            new = proposals.get(url, {})
            rows.append({"step": new.get("step", step), "new": new.get("title", ""), "new_desc": new.get("desc", ""),
                         "section": f.parent.name, "date": f.name[:10], "url": url,
                         "title": str(en.get("title", "")), "seo": str(en["seoTitle"]), "seo_n": len(folders),
                         "desc": desc, "desc_n": descs[norm(desc)] if desc else 0, "tr": translations,
                         "clicks": clicks, "imp": impressions, "author": str(en.get("author") or "not set")})

    page = (ROOT / "scripts/templates/seo_title_review.html").read_text(encoding="utf-8")
    sub = (f"{len(rows)} posts share {len({norm(r['seo']) for r in rows})} search titles (seoTitle). Posts are sorted "
           f"into steps by how many words the search title shares with the post's own title. Traffic: Google Search, "
           f"last {args.months} months, all languages. Made {date.today():%d %b %Y}.")
    note = f"<p><strong>Cause:</strong> {html.escape(NOTES[name])}</p>" if name in NOTES else ""
    for mark, value in (("__HOST__", name), ("__NOTE__", note), ("__SUB__", sub), ("__STEPS__", json.dumps(STEPS)),
                        ("__ROWS__", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/"))):
        page = page.replace(mark, value)
    out = tenant_paths(tenant.property).reports / f"seo-title-copied-{date.today()}.html"
    out.write_text(page, encoding="utf-8")
    print(f"{name}: {len(rows)} posts;", dict(sorted(Counter(r["step"] for r in rows).items())))
    print("->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
