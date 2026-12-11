"""Where each blog host is served from (Ceph or AWS S3) and whether it serves correctly; writes reports/hosting.json,
shown on the site's Hosting page and as a Ceph/AWS label beside each blog (Shoaib Khan, 11 Dec 2026).

    .venv/bin/python scripts/ops/hosting_check.py            # all blogs + their blog-qa hosts (~10 min)
    .venv/bin/python scripts/ops/hosting_check.py blog.aspose.cloud blog-qa.aspose.cloud

Per host, read-only GET/HEAD requests with a cache-busting query (so the CDN asks the origin):
- served from: origin headers of five key files (x-rgw-object-type / tx000…-default request id = Ceph;
  x-amz-id-2 / 16-character request id = AWS S3);
- pages: up to 3,000 sitemap paths answer 200 (QA hosts: the paths of their own sitemap on the QA host);
- redirects: up to 400 random Redirects.json keys of the production repo answer 301 to the file's target (by path);
- missing page 404; URL without the trailing slash (301 to the slash URL is right; 200 = two URLs per page);
- `Content-Encoding: aws-chunked` (Ceph upload without the checksum setting: compression and some clients break);
- charset on robots.txt / llms.txt; home page `noindex` (QA hosts must have it).
Blogs come from the tenants' `collections: blogs`; the repo from each host's `local_path`.
"""
from __future__ import annotations

import gzip
import http.client
import json
import random
import re
import ssl
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "hosting.json"
MAX_PAGES, MAX_REDIRECTS = 3000, 400
try:
    import certifi
    CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # pragma: no cover
    CTX = ssl.create_default_context()


def blogs() -> list[tuple[str, str]]:
    """(production host, local repo path) of every blog in the tenants' blogs collection, in brand order."""
    out = []
    for f in sorted((REPO / "tenants").glob("*.yaml")):
        t = yaml.safe_load(f.read_text(encoding="utf-8"))
        if not isinstance(t, dict) or t.get("published") is False:
            continue
        paths = {h["host"]: h.get("local_path") for h in t.get("hosts") or []}
        for h in (t.get("collections") or {}).get("blogs") or []:
            if paths.get(h):
                out.append((h, paths[h]))
    return out


def req(url: str, method: str = "GET", enc: str = "identity"):
    u = urllib.parse.urlsplit(url)
    for _ in range(3):
        try:
            conn = http.client.HTTPSConnection(u.netloc, timeout=30, context=CTX)
            path = urllib.parse.quote(u.path or "/", safe="/%:@!$&'()*+,;=-._~") + (f"?{u.query}" if u.query else "")
            conn.request(method, path, headers={"User-Agent": "site-health-audit", "Accept-Encoding": enc})
            r = conn.getresponse()
            body = r.read() if method == "GET" else b""
            return r.status, {k.lower(): v for k, v in r.getheaders()}, body
        except Exception:
            continue
    return 0, {}, b""


def origin(h: dict) -> str:
    rid = h.get("x-amz-request-id", "")
    if h.get("x-rgw-object-type") or rid.startswith("tx0"):
        return "Ceph"
    if rid or h.get("x-amz-id-2"):
        return "AWS"
    return ""


def _path(t: str) -> str:
    return (urllib.parse.urlsplit(urllib.parse.unquote(t)).path or "/").rstrip("/")


def check(host: str, repo: str) -> dict:
    qa = host.startswith("blog-qa.")
    prod = host.replace("blog-qa.", "blog.", 1)
    rnd = random.Random(host)
    cb = rnd.randint(1, 10**9)
    files = {}
    for p in ["/", "/robots.txt", "/sitemap.xml", "/index.xml", "/llms.txt"]:
        s, h, b = req(f"https://{host}{p}?cb={cb}")
        files[p] = {"status": s, "served": origin(h), "type": h.get("content-type", ""),
                    "encoding": h.get("content-encoding", ""), "modified": h.get("last-modified", "")}
    seen = [f["served"] for f in files.values() if f["served"]]
    served = max(set(seen), key=seen.count) if seen else "unknown"

    paths, todo, done = set(), [f"https://{host}/sitemap.xml"], set()
    while todo:
        u = todo.pop()
        if u in done:
            continue
        done.add(u)
        _, _, b = req(u)
        if b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
        for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", b.decode("utf-8", "replace")):
            sp = urllib.parse.urlsplit(loc)
            if sp.netloc in (host, prod):
                (todo.append(f"https://{host}{sp.path}") if loc.endswith(".xml") else paths.add(sp.path))
    paths = sorted(paths)
    sample = paths if len(paths) <= MAX_PAGES else rnd.sample(paths, MAX_PAGES)

    def page(p):
        s, h, _ = req(f"https://{host}{p}?cb={cb}", method="HEAD")
        return p, s, h.get("content-encoding", "")
    with ThreadPoolExecutor(16) as ex:
        pr = list(ex.map(page, sample))

    redirects = json.loads((Path(repo) / "Redirects.json").read_text(encoding="utf-8"))
    keys = [k for k in redirects if k.startswith("/")]
    sk = keys if len(keys) <= MAX_REDIRECTS else rnd.sample(keys, MAX_REDIRECTS)

    def red(k):
        s, h, _ = req(f"https://{host}{k}")
        loc = h.get("location", "")
        return k, s, s in (301, 308) and bool(loc) and _path(loc) == _path(redirects[k])
    with ThreadPoolExecutor(16) as ex:
        rr = list(ex.map(red, sk))

    no_slash = None
    deep = [x for x in paths if x.endswith("/") and x.count("/") > 3]
    if deep or paths:
        p = rnd.choice(deep or paths).rstrip("/")
        s, h, _ = req(f"https://{host}{p}")
        no_slash = {"path": p, "status": s, "location": h.get("location", "")}
    _, h, b = req(f"https://{host}/?cb={cb}r")
    m = re.search(rb'<meta name="?robots"?[^>]*content="?([^">]+)', b)
    robots = (m.group(1).decode() if m else "") + " " + h.get("x-robots-tag", "")
    txt = [f for p, f in files.items() if p.endswith(".txt") and f["status"] == 200]

    def counts(xs):
        return {str(k): sum(1 for x in xs if x == k) for k in sorted(set(xs))}
    return {
        "host": host, "env": "qa" if qa else "production", "blog": prod, "served": served, "files": files,
        "pages": {"total": len(paths), "checked": len(pr), "ok": sum(1 for x in pr if x[1] == 200),
                  "status": counts([x[1] for x in pr]), "bad": [[x[0], x[1]] for x in pr if x[1] != 200][:10]},
        "redirects": {"keys": len(keys), "checked": len(rr), "ok": sum(1 for x in rr if x[2]),
                      "status": counts([x[1] for x in rr]), "bad": [[x[0], x[1]] for x in rr if not x[2]][:10]},
        "missing": req(f"https://{host}/no-such-page-{cb}/")[0],
        "no_slash": no_slash,
        "aws_chunked": {"pages": sum(1 for x in pr if "aws-chunked" in x[2]),
                        "files": sum(1 for f in files.values() if "aws-chunked" in f["encoding"])},
        "txt_charset": all("charset" in f["type"].lower() for f in txt) if txt else None,
        "noindex": "noindex" in robots.lower(),
    }


def main(argv: list[str]) -> int:
    pairs = []
    for prod, repo in blogs():
        pairs += [(prod, repo), (prod.replace("blog.", "blog-qa.", 1), repo)]
    order = [p[0] for p in pairs]
    if argv:
        pairs = [p for p in pairs if p[0] in argv]
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    old_hosts = {h["host"]: h for h in old.get("hosts", [])}
    with ThreadPoolExecutor(len(pairs) or 1) as ex:
        results = list(ex.map(lambda p: check(*p), pairs))
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    for r in results:  # since when it is served from where it is now
        prev = old_hosts.get(r["host"]) or {}
        r["checked"] = now
        r["served_since"] = prev.get("served_since") if prev.get("served") == r["served"] else now
        old_hosts[r["host"]] = r
        print(f'{r["host"]}: {r["served"]}, pages {r["pages"]["ok"]}/{r["pages"]["checked"]}, '
              f'redirects {r["redirects"]["ok"]}/{r["redirects"]["checked"]}, missing {r["missing"]}', file=sys.stderr)
    out = {"checked": now, "hosts": [old_hosts[h] for h in order if h in old_hosts]}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(REPO)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
