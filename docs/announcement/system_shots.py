"""Dark-mode screenshots of our own report pages for the announcement (needs playwright, see README).

    <venv>/bin/python docs/announcement/system_shots.py <site built by build_site.py> <out dir> <chart.html>

Crop positions are for the 14 Dec 2026 pages: look at every picture after a rerun.
"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
root, out, chart = sys.argv[1:4]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8812), functools.partial(Q, directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
HIDE = """() => { for (const b of document.querySelectorAll('button,a')) if (/^\\W*(Light|Dark)$/.test(b.textContent.trim())) b.style.visibility='hidden'; }"""
def box(pg, sel):
    return pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top + scrollY, r.width, r.height]; }", sel)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2, color_scheme="dark")
    ctx.add_init_script("localStorage.setItem('theme','dark')")
    pg = ctx.new_page()
    def go(u):
        pg.goto("http://127.0.0.1:8812" + u); pg.wait_for_timeout(700); pg.evaluate(HIDE)
    def shot(name, x, y, w, h):
        pg.screenshot(path=f"{out}/blog-health-and-recovery-{name}.png", full_page=True, clip={"x": x, "y": y, "width": w, "height": h}); print(name)
    # 1 home cards (drop the "Read-only audits" line: the post is about fixes)
    go("/")
    pg.evaluate("() => { for (const e of document.querySelectorAll('p')) if (e.textContent.includes('Read-only audits')) e.remove(); }")
    pg.wait_for_timeout(200)
    shot("sys-1-home-cards", 120, 15, 1040, pg.evaluate("document.body.scrollHeight") - 70)
    # 2-4 blog.groupdocs.cloud page
    go("/blog.groupdocs.cloud/")
    shot("sys-2-gdc-overview", 96, 250, 1088, 272)
    shot("sys-3-gdc-progress-graphs", 96, 972, 1088, 290)  # below the 'N fixes' line
    shot("sys-4-gdc-fixes-by-check", 96, 1305, 1088, 500)
    # 5 issue log: summary bars + chart, then fixed rows
    go("/blog.groupdocs.cloud/issues/")
    shot("sys-5-issue-log-summary", 56, 160, 1168, 640)
    pg.click("button.srow.t-fixed"); pg.wait_for_timeout(400)
    # only rows found by a check: the hand-found ones have long titles
    pg.evaluate("""() => { for (const tr of document.querySelectorAll('table tbody tr'))
      if (tr.cells[1] && /^\\s*[–-]/.test(tr.cells[1].textContent)) tr.style.display = 'none'; }""")
    x, y, w, h = box(pg, "table")
    shot("sys-6-issue-log-fixed-rows", x - 4, y - 4, w + 8, 766)
    # 8-9 blog.conholdate.com: overview, then the visibility charts (16 months)
    go("/blog.conholdate.com/")
    shot("sys-8-chc-overview", 96, 250, 1088, 540)
    pg.evaluate("document.querySelector('#visibility').open = true")
    pg.click("#vis-range button:has-text('16 months')"); pg.wait_for_timeout(500)
    x, y, w, h = box(pg, "#visibility")
    shot("sys-9-chc-visibility", x - 8, y - 8, w + 16, h + 16)
    pg.goto(Path(chart).resolve().as_uri())
    pg.locator(".c").screenshot(path=f"{out}/blog-health-and-recovery-sys-7-issues-fixed-by-type.png")
    b.close()
