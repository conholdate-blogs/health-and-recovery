"""Screenshots for the announcement gallery (2026-12-05): open a page, outline the element holding a text, crop.

    <venv with playwright + pillow>/bin/python scripts/ops/shot.py <spec.json> --outdir <dir> [--only id,id]

Needs `pip install playwright pillow` (not a project dependency); it drives the installed Google Chrome
(channel "chrome"), no browser download. spec.json is a list of shots:
    {"id": "x-before", "url": "...", "find": "text on the page", "serve": "<dir built by render_rev.py>",
     "port": 8801, "height": 520, "nth": 0, "scope": "h1,p,pre,li,...", "above": 140,
     "strict": true (match only inside scope), "js": "script run before marking"}
"serve" starts a local server for that dir on "port". "find" may be a list (all are outlined; the first one sets the
crop). Without "find" the top of the page is taken. Crops are 1280 px wide (desktop view).
"""
import argparse
import functools
import http.server
import json
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

MARK = """([texts, scope, nth, strict]) => {
  const hits = [];
  for (const t of texts) {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n, seen = 0;
    while ((n = w.nextNode())) {
      if (!n.nodeValue.includes(t)) continue;
      const e = n.parentElement.closest(scope) || (strict ? null : n.parentElement);
      if (!e) continue;
      if (seen++ < nth) continue;
      e.style.outline = '4px solid #e5383b'; e.style.outlineOffset = '3px';
      hits.push(e.getBoundingClientRect().top + window.scrollY); break;
    }
  }
  return hits;
}"""


def serve(root: str, port: int) -> http.server.ThreadingHTTPServer:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=root)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--prefix", default="", help="put before every file name (announcement: blog-health-and-recovery-)")
    ap.add_argument("--only")
    args = ap.parse_args()
    shots = json.loads(Path(args.spec).read_text())
    if args.only:
        keep = set(args.only.split(","))
        shots = [s for s in shots if s["id"] in keep]
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    servers = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        for s in shots:
            if s.get("serve") and s["port"] not in servers:
                servers[s["port"]] = serve(s["serve"], s["port"])
            page.goto(s["url"], wait_until="networkidle", timeout=60000)
            page.emulate_media(color_scheme="light")
            if s.get("js"):
                page.evaluate(s["js"])
            finds = s.get("find") or []
            finds = [finds] if isinstance(finds, str) else finds
            scope = s.get("scope", "h1,h2,h3,p,pre,li,td,a,div")
            hits = page.evaluate(MARK, [finds, scope, s.get("nth", 0), s.get("strict", False)])
            if finds and not hits:
                print(f"{s['id']}: text not found: {finds[0]!r}")
            height = s.get("height", 520)
            full = page.evaluate("document.documentElement.scrollHeight")
            y = max(0, min(int(hits[0]) - s.get("above", 140), full - height)) if hits else 0
            page.screenshot(path=str(out / f"{args.prefix}{s['id']}.png"), full_page=True,
                            clip={"x": 0, "y": y, "width": 1280, "height": height})
            print(f"{s['id']}: ok (y={y}, found {len(hits)}/{len(finds)})")
        browser.close()
    for srv in servers.values():
        srv.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
