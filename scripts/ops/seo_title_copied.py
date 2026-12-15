"""Copied seoTitles on a blog (check post_seo_title_copied): who keeps each shared seoTitle, what the copies are, and
their search traffic (all languages, Search Console, 3 months), so each copy can be removed or given its own title.

  .venv/bin/python scripts/ops/seo_title_copied.py --tenant aspose.cloud [--months 3] [--offline]

Writes reports/<tenant>/seo-title-copied-<date>.csv (one row per copying post) and prints a summary. GSC rows are
cached in data/<tenant>/gsc-pages-<start>_<end>.json (--offline reuses the newest).
"""
from __future__ import annotations

import argparse
import csv
import difflib
import json
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from core.paths import tenant_paths  # noqa: E402
from core.tenant import load_tenant  # noqa: E402

FM = re.compile(r"\A﻿?---\s*\r?\n(.*?)\r?\n---", re.S)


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

    def ratio(fm):
        return difflib.SequenceMatcher(None, str(fm.get("title", "")).lower(),
                                       str(fm.get("seoTitle", "")).lower()).ratio()

    rows = []
    for folders in groups.values():
        if len(folders) < 2:
            continue
        folders.sort(key=lambda f: -ratio(posts[f][""]))
        keeper = folders[0]
        for f in folders[1:]:
            en = posts[f][""]
            url = "/" + str(en.get("url", "")).strip("/") + "/"
            langs = [lg for lg in posts[f] if lg]
            tr_seo = sum(1 for lg in langs if posts[f][lg].get("seoTitle"))
            c, i = traffic.get(url, [0, 0])
            rows.append({
                "post": str(f.relative_to(repo / "content")),
                "year": f.name[:4],
                "url": url,
                "title": en.get("title", ""),
                "seoTitle": en.get("seoTitle", ""),
                "keeper": keeper.name,
                "group_size": len(folders),
                "translations": len(langs),
                "translations_with_seoTitle": tr_seo,
                "clicks": c,
                "impressions": i,
                "title_vs_seo": round(ratio(en), 2),
            })
    rows.sort(key=lambda r: (-r["impressions"], r["post"]))
    out = tenant_paths(tenant.property).reports / f"seo-title-copied-{date.today()}.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    groups_n = sum(1 for v in groups.values() if len(v) > 1)
    print(f"{name}: {len(rows)} posts copy a seoTitle ({groups_n} shared titles); window {args.months} months")
    by_year = defaultdict(int)
    for r in rows:
        by_year[r["year"]] += 1
    print("by year:", dict(sorted(by_year.items())))
    for lo, hi, label in [(1000, 10**12, ">= 1000"), (100, 999, "100-999"), (1, 99, "1-99"), (0, 0, "0")]:
        print(f"  impressions {label}: {sum(1 for r in rows if lo <= r['impressions'] <= hi)}")
    print("clicks total:", sum(r["clicks"] for r in rows), " impressions total:", sum(r["impressions"] for r in rows))
    print("->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
