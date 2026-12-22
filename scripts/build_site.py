"""Build the whole GitHub Pages site: one subfolder per tenant, a landing page, and redirects for old links.

    python scripts/build_site.py --out site

Every tenant with a committed findings export (reports/<tenant>/findings.json) gets its latest report at
<out>/<tenant>/ and its archive at <out>/<tenant>/archive/; each of its hosts a page at <out>/<host>/ (the
tenant report filtered to that host). The fix guide (every check: what it means, impact,
fix, verify) is one shared page at <out>/fix-guide/ that the reports link to, and so is the method ("How this
audit works") at <out>/method/. Renders only committed files:
no store, no Google calls.
The site once served the first tenant's report at the root; LEGACY_TENANT keeps those links working
(/#<anchor> and /archive/<date>/ redirect into its subfolder).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from core import brand, theme  # noqa: E402
from core.fix_guide import AREAS, GUIDE, guide_key, mark_terms  # noqa: E402
from core.paths import published_tenants, tenant_paths  # noqa: E402
from core.tenant import load_tenant  # noqa: E402
from scripts import build_archive, build_report, site_pages  # noqa: E402

LEGACY_TENANT = "aspose.app"  # its report was the site root until 2026-10-20

HEAD = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
""" + brand.FAVICON_LINK + "\n"

LANDING = HEAD + """<title>Site health reports</title>
<style>
:root { --bg: #f6f7f9; --surface: #fff; --fg: #18202b; --muted: #5b6676; --line: #dde2e9; --accent: #1f5f8b;
  --broken: #b42318; --incorrect: #c2410c; --notopt: #a16207; --good: #15803d }
@media (prefers-color-scheme: dark) { :root { --bg: #11161d; --surface: #182029; --fg: #e4e9f0; --muted: #98a3b3;
  --line: #2a3542; --accent: #6fb0dc; --broken: #f2766b; --incorrect: #f59e5b; --notopt: #e3b341; --good: #4ade80;
  color-scheme: dark } }
* { box-sizing: border-box }
body { margin: 0; background: var(--bg); color: var(--fg);
  font: 15px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif }
main { max-width: 1000px; margin: 0 auto; padding: 32px 16px 64px; display: grid; gap: 20px }
h1 { margin: 0; font-size: 28px; display: flex; align-items: center; gap: 12px } p { margin: 0; color: var(--muted) }
a { color: var(--accent) }
/* Subdomains or Domains, never both (SK, 2026-11-06: the two lists repeated each other) */
.views { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; justify-self: start }
.views button { font: 600 14px system-ui, sans-serif; color: var(--muted); background: var(--surface); border: 0;
  padding: 7px 16px; cursor: pointer } .views button + button { border-left: 1px solid var(--line) }
.views button[aria-pressed="true"] { background: var(--accent); color: var(--surface) }
.views button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }
.coll { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 14px 16px; display: grid; gap: 8px }
.coll > div:first-child { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; margin-bottom: 2px }
.coll > div:first-child b { font-size: 18px } .coll > div:first-child span { color: var(--muted); font-size: 14px }
.pairs { display: grid; grid-template-columns: 1fr 1fr; gap: 8px }
.sub { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; padding: 8px 12px;
  border: 1px solid var(--line); border-left: 4px solid var(--gc, var(--line)); border-radius: 6px; text-decoration: none; color: var(--fg) }
.sub:hover { border-color: var(--gc) } .sub code { font-size: 14px; overflow-wrap: break-word }
.sub b { font-size: 20px; color: var(--gc); font-variant-numeric: tabular-nums }
.sub.alerted { flex-wrap: wrap; border-color: var(--broken); border-left-color: var(--broken) }
.sub .alert { flex-basis: 100%; color: var(--broken); font-size: 13px; font-weight: 600 }
#v-domains { display: grid; gap: 12px } #v-domains[hidden] { display: none } .subs { display: grid; gap: 8px }
.g-A, .g-B { --gc: var(--good) } .g-C { --gc: var(--notopt) } .g-D { --gc: var(--incorrect) } .g-F { --gc: var(--broken) }
@media (max-width: 520px) { .pairs { grid-template-columns: 1fr } }
/* squarish subdomain cards (SK, 2026-11-13): score, share of issues closed, open issues, items still affected;
   three per row (.com row, then .cloud row), two on tablets, one on phones */
.cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px }
.dgrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px } .dgrid .cards { grid-template-columns: 1fr }
@media (max-width: 760px) { .cards, .dgrid { grid-template-columns: 1fr 1fr } }
@media (max-width: 480px) { .cards, .dgrid { grid-template-columns: 1fr } }
.card { display: grid; gap: 6px; align-content: start; padding: 12px 14px; border: 1px solid var(--line);
  border-top: 4px solid var(--gc, var(--line)); border-radius: 8px; background: var(--surface); text-decoration: none; color: var(--fg) }
.card:hover { border-color: var(--gc); border-top-color: var(--gc) } .card code { font-size: 14px; overflow-wrap: break-word }
/* header band with the subdomain and its Ceph / AWS label in its own colour (Shoaib Khan, 22 Dec 2026) */
.card { --head-bg: #e9f0f7 }
@media (prefers-color-scheme: dark) { .card { --head-bg: #22303e } }
.card .head { display: flex; align-items: baseline; justify-content: space-between; gap: 8px;
  margin: -12px -14px 4px; padding: 9px 14px; background: var(--head-bg); border-bottom: 1px solid var(--line);
  border-radius: 4px 4px 0 0 }
.card .head .htag { flex: none }
""" + site_pages.HTAG_CSS + """
.card .score { display: flex; align-items: baseline; gap: 6px } .card .score b { font-size: 32px; line-height: 1.1; color: var(--gc); font-variant-numeric: tabular-nums }
.card small, .card .dim { color: var(--muted); font-size: 13px } .card .line { font-size: 14px }
.card .scan { color: var(--muted); font-size: 12px; margin-top: 2px } .card .scan.old { color: var(--notopt); font-weight: 600 }
.card .bar { height: 8px; border-radius: 4px; background: var(--line); overflow: hidden } .card .bar i { display: block; height: 100%; background: var(--good) }
.card .pct { font-weight: 700; color: var(--good) } .card .pct.zero { color: var(--muted) }
/* health red, closed green (SK, 2 Dec 2026); validated with the dataviz validator: light passes (CVD 8.6), dark is
   in the 6-8 band (7.9), so each line also has its own end mark (circle / square) shown in the legend */
.card { --sp-h: #d92d20; --sp-c: #15803d }
@media (prefers-color-scheme: dark) { .card { --sp-h: #f05252; --sp-c: #0e9f6e } }
.card .spark { display: grid; gap: 3px; margin: 2px 0; min-width: 0 }
.card .spark .keys { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 12px; color: var(--muted) }
.card .spark .k b { color: var(--fg); font-variant-numeric: tabular-nums }
.card .spark .k i { display: inline-block; position: relative; width: 14px; height: 2px; vertical-align: middle;
  margin-right: 6px } .card .spark .k.h i { background: var(--sp-h) } .card .spark .k.c i { background: var(--sp-c) }
.card .spark .k i::after { content: ""; position: absolute; left: 4px; top: -2px; width: 6px; height: 6px;
  background: inherit } .card .spark .k.h i::after { border-radius: 50% }
.card .spark .k.c i::after { border-radius: 1px }
.card .spark svg { width: 100%; height: auto; display: block; overflow: visible }
.card .spark .base { stroke: var(--line); stroke-width: 1 }
.card .spark .grid { stroke: var(--line); stroke-dasharray: 2 3 }
.card .spark polyline { fill: none; stroke-width: 2; stroke-linejoin: round; stroke-linecap: round }
.card .spark polyline.h { stroke: var(--sp-h) } .card .spark polyline.c { stroke: var(--sp-c) }
.card .spark .end { stroke: var(--surface); stroke-width: 2 } .card .spark .end.h { fill: var(--sp-h) }
.card .spark .end.c { fill: var(--sp-c) }
.card .spark .hit { fill: transparent } .card .spark .hit:hover { fill: var(--muted); fill-opacity: .12 }
.card.alerted { border-color: var(--broken); border-top-color: var(--broken) }
.card .alert { color: var(--broken); font-size: 13px; font-weight: 600 }
</style>
<script>
// Old links pointed at the first tenant's report on this page (e.g. /#findings): send them there.
if (location.hash.length > 1 && "__LEGACY__") location.replace("__LEGACY__/" + location.hash);
</script>
<main>
  <h1>""" + brand.logo(36) + """Site health reports</h1>
  <p>Read-only audits: nothing on any site is changed.
  How to fix each kind of problem: <a href="fix-guide/">fix guide</a>. How the audits and scores work:
  <a href="method/">method</a>.</p>
  <div class="views" role="group" aria-label="Show">
    <button type="button" data-v="subdomains" aria-pressed="true">Subdomains</button><button type="button" data-v="domains" aria-pressed="false">Domains</button>
  </div>
  <section id="v-subdomains">
__SUBDOMAINS__
  </section>
  <section id="v-domains" hidden>
__ITEMS__
  </section>
</main>
<script>
// the choice stays in the link (?view=domains) and in this browser
(() => {
  const VIEWS = ["subdomains", "domains"];
  const show = v => { for (const b of document.querySelectorAll(".views button")) {
    const on = b.dataset.v === v; b.setAttribute("aria-pressed", String(on)); document.getElementById("v-" + b.dataset.v).hidden = !on; } };
  const asked = new URLSearchParams(location.search).get("view");
  let saved = null; try { saved = localStorage.getItem("home-view"); } catch (e) {}
  show(VIEWS.includes(asked) ? asked : VIEWS.includes(saved) ? saved : "subdomains");
  document.querySelector(".views").addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    show(b.dataset.v);
    try { localStorage.setItem("home-view", b.dataset.v); } catch (e) {}
    const u = new URL(location.href);
    if (b.dataset.v === "domains") u.searchParams.set("view", "domains"); else u.searchParams.delete("view");
    history.replaceState(null, "", u);
  });
})();
</script>
</html>
"""


GUIDE_URL = "../fix-guide/"  # from a tenant report at <out>/<tenant>/
SEVERITY = {"broken": "Broken", "incorrect": "Incorrect", "not_optimized": "Not optimized", "improvable": "Improvable"}

GUIDE_PAGE = HEAD + """<title>Fix guide</title>
<style>
:root { --bg: #f6f7f9; --surface: #fff; --fg: #18202b; --muted: #5b6676; --line: #dde2e9; --accent: #1f5f8b;
  --tint: #eef2f6; --hit: #fff4d6; --broken: #b42318; --incorrect: #b54708; --notopt: #a15c07; --improvable: #475467 }
@media (prefers-color-scheme: dark) { :root { --bg: #11161d; --surface: #182029; --fg: #e4e9f0; --muted: #98a3b3;
  --line: #2a3542; --accent: #6fb0dc; --tint: #1e2935; --hit: #3a3218; --broken: #f97066; --incorrect: #fd853a;
  --notopt: #fdb022; --improvable: #98a2b3; color-scheme: dark } }
* { box-sizing: border-box }
body { margin: 0; background: var(--bg); color: var(--fg);
  font: 15px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif }
main { max-width: 1180px; margin: 0 auto; padding: 32px 16px 64px; display: grid; gap: 18px }
/* the table fits the page width: long words wrap instead of widening the page (19 Nov) */
main { grid-template-columns: minmax(0, 1fr) } td { overflow-wrap: anywhere }
h1 { margin: 0; font-size: 28px; display: flex; align-items: center; gap: 12px }
p { margin: 0; color: var(--muted); max-width: 80ch }
a { color: var(--accent) }
.filters { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 14px }
select { font: inherit; padding: 4px 8px }
.tablewrap { overflow-x: auto; background: var(--surface); border: 1px solid var(--line); border-radius: 8px }
table { border-collapse: collapse; width: 100%; min-width: 860px; font-size: 14px }
th, td { text-align: left; vertical-align: top; padding: 9px 12px; border-bottom: 1px solid var(--line) }
thead th { font-size: 12px; letter-spacing: .05em; text-transform: uppercase; color: var(--muted);
  background: var(--tint) }
tr.area th { background: var(--tint); font-size: 15px; border-top: 2px solid var(--accent) }
/* column headers stay in view (SK, 2026-11-07): sticky on wide screens, where the table needs no sideways scroll
   (a scroll box would stop sticky); on phones the box scrolls and the headers repeat under each area */
tr.colhead th { font-size: 12px; letter-spacing: .05em; text-transform: uppercase; color: var(--muted);
  background: var(--surface); font-weight: 600 }
@media (min-width: 900px) {
  .tablewrap { overflow: visible }
  thead th { position: sticky; top: 0; z-index: 2; box-shadow: 0 1px 0 var(--line) }
  tr.colhead { display: none }
}
tr.area small { color: var(--muted); font-weight: 400; margin-left: 8px }
td.name { font-weight: 600; min-width: 160px }
td.sev { white-space: nowrap; font-weight: 600; color: var(--sev) }
.sev-broken { --sev: var(--broken) } .sev-incorrect { --sev: var(--incorrect) }
.sev-not_optimized { --sev: var(--notopt) } .sev-improvable { --sev: var(--improvable) }
.dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--sev); margin-right: 6px }
td.open { font-size: 13px; color: var(--muted); min-width: 120px }
tr:target td { background: var(--hit) }
tr[id] { scroll-margin-top: 80px }
.crumbs { font-size: 14px; color: var(--muted) } .crumbs b { color: var(--fg) }
abbr.term { text-decoration: underline dotted; cursor: help }
</style>
<main>
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../">All domains</a> › <b>Fix guide</b></nav>
__PNAV__
  <h1>""" + brand.logo(36) + """Fix guide</h1>
  <p>One row per check the audits run: what a finding means, why it matters, how to fix it and how to verify the
  fix. Every site health report links here. "Open findings" counts the open findings per report today.</p>
  <div class="filters"><label for="area">Area</label>
    <select id="area"><option value="">All areas</option>__OPTIONS__</select>
    <span>__COUNT__</span></div>
  <div class="tablewrap"><table>
    <thead><tr>__COLUMNS__</tr></thead>
__BODY__
  </table></div>
</main>
<script>
document.getElementById("area").addEventListener("change", e => {
  const area = e.target.value;
  for (const tb of document.querySelectorAll("tbody[data-area]")) tb.hidden = !!area && tb.dataset.area !== area;
});
</script>
</html>
"""


GUIDE_COLUMNS = "".join(f"<th>{c}</th>" for c in ("Check", "Severity", "What it means", "Impact", "How to fix",
                                                  "How to verify", "Open findings"))


def open_by_check(tenants: list[str]) -> dict:
    """guide key -> {tenant: open findings} from the committed exports."""
    out: dict = {}
    for t in tenants:
        for f in json.loads(tenant_paths(t).findings_export.read_text(encoding="utf-8")):
            k = guide_key(f.get("check"), f.get("source")) if f["status"] in ("open", "unverified") else None
            if k:
                out.setdefault(k, {}).setdefault(t, 0)
                out[k][t] += 1
    return out


def guide_page(tenants: list[str]) -> str:
    """The shared fix guide: rows grouped by area, worst severity first; anchors #g-<check> as in the reports."""
    used = open_by_check(tenants)
    rules = site_pages.rules_by_check()
    order = list(SEVERITY)
    body = []
    for area in AREAS:
        rows = sorted(((k, g) for k, g in GUIDE.items() if g["area"] == area),
                      key=lambda kg: (order.index(kg[1]["severity"]) if kg[1]["severity"] in order else 9,
                                      kg[1]["name"]))
        if not rows:
            continue
        n_used = sum(1 for k, _ in rows if k in used)
        head = (f'<tr class="area"><th colspan="7" scope="colgroup">{html.escape(area)}<small>{len(rows)} checks'
                f'{f" · {n_used} with open findings" if n_used else ""}</small></th></tr>'
                f'<tr class="colhead" aria-hidden="true">{GUIDE_COLUMNS}</tr>')
        trs = []
        for k, g in rows:
            sev = g["severity"]
            opened = ", ".join(f'<a href="../{html.escape(t)}/">{html.escape(t)}</a> {n}'
                               for t, n in sorted(used.get(k, {}).items()))
            ruled = " ".join(f'<a href="../rules/#{html.escape(r)}">{html.escape(r)}</a>' for r in rules.get(k, []))
            trs.append(f'<tr id="g-{html.escape(k)}"><td class="name">{mark_terms(html.escape(g["name"]))}'
                       f'{f"<br><small>Rule {ruled}</small>" if ruled else ""}</td>'
                       f'<td class="sev sev-{html.escape(sev)}"><span class="dot"></span>{SEVERITY.get(sev, sev)}</td>'
                       + "".join(f"<td>{html.escape(g[c])}</td>" for c in ("means", "impact", "fix", "verify"))
                       + f'<td class="open">{opened or "–"}</td></tr>')
        body.append(f'  <tbody data-area="{html.escape(area)}">{head}{"".join(trs)}</tbody>')
    options = "".join(f'<option value="{html.escape(a)}">{html.escape(a)}</option>' for a in AREAS)
    count = f"{len(GUIDE)} checks · {len(used)} with open findings"
    return (GUIDE_PAGE.replace("__OPTIONS__", options).replace("__COUNT__", count)
            .replace("__COLUMNS__", GUIDE_COLUMNS).replace("__BODY__", "\n".join(body))
            .replace("__PNAV__", site_pages.pages_nav("../", "fix-guide")))


METHOD_URL = "../method/"  # from a tenant report at <out>/<tenant>/

METHOD_PAGE = HEAD + """<title>How this audit works</title>
<style>
:root { --bg: #f6f7f9; --surface: #fff; --fg: #18202b; --muted: #5b6676; --line: #dde2e9; --accent: #1f5f8b;
  --tint: #eef3f8 }
@media (prefers-color-scheme: dark) { :root { --bg: #11161d; --surface: #182029; --fg: #e4e9f0; --muted: #98a3b3;
  --line: #2a3542; --accent: #6fb0dc; --tint: #1d2834; color-scheme: dark } }
* { box-sizing: border-box }
body { margin: 0; background: var(--bg); color: var(--fg);
  font: 15px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif }
main { max-width: 1100px; margin: 0 auto; padding: 32px 16px 64px; display: grid; gap: 18px }
h1 { margin: 0; font-size: 28px; display: flex; align-items: center; gap: 12px }
p { margin: 0; color: var(--muted); max-width: 80ch }
a { color: var(--accent) }
.crumbs { font-size: 14px; color: var(--muted) } .crumbs b { color: var(--fg) }
</style>
<main id="method">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../">All domains</a> › <b>How this audit works</b></nav>
__PNAV__
  <h1>""" + brand.logo(36) + """How this audit works</h1>
  <p>What each audit checks, how health and the priority score are calculated, and the terms the reports use.
  Every site health report links here. See also the <a href="../fix-guide/">fix guide</a>.</p>
__METHOD__</main>
</html>
"""


def method_page() -> str:
    """The shared "How this audit works" page; the area-scores note is shown here because a report uses it."""
    body = build_report.method_html().replace(' id="method-areas" hidden', "")
    return METHOD_PAGE.replace("__METHOD__", body).replace("__PNAV__", site_pages.pages_nav("../", "method"))


def redirect_page(target: str) -> str:
    """A page that forwards to `target` (relative), keeping the #anchor."""
    t = html.escape(target, quote=True)
    return (HEAD + f"<title>Moved</title>\n<script>location.replace({json.dumps(target)} + location.hash);</script>\n"
            f'<meta http-equiv="refresh" content="0; url={t}">\n'
            f'<p>This page moved to <a href="{t}">{t}</a>.</p>\n</html>\n')


# Alerts on the home page: something broken right now, not an SEO issue (SK, 2026-11-06). Only these checks, only open.
ALERT_CHECKS = {"redirect_file_invalid", "redirect_not_working", "fetch_failed", "host_no_sitemap", "robots_unreachable"}
HOMEPAGE_CHECKS = {"http_error", "fetch_error"}  # an alert only when the home page itself fails


def run_date(tenant: str, run: str | None) -> str | None:
    """The date of a run label such as 'repo-audit-run7', from its file name (repo-audit-2026-11-03-run7.json)."""
    m = re.fullmatch(r"(.+)-run(\d+)", run or "")
    if not m:
        return None
    hit = next(iter(sorted(tenant_paths(tenant).reports.glob(f"{m[1]}-*-run{m[2]}.json"))), None)
    d = re.search(r"\d{4}-\d{2}-\d{2}", hit.name) if hit else None
    return d[0] if d else None


def host_alerts(tenant: str) -> dict[str, list[dict]]:
    """Open findings that mean a subdomain is broken now, per subdomain: what, since when, last checked when."""
    out: dict = {}
    for f in json.loads(tenant_paths(tenant).findings_export.read_text(encoding="utf-8")):
        if f["status"] not in ("open", "unverified"):
            continue
        ev = f.get("evidence") or {}
        urls = list(ev.get("urls") or []) + [l.get("url") for l in ev.get("locations") or [] if l.get("url")]
        home = f["check"] in HOMEPAGE_CHECKS and any(urlsplit(u).path in ("", "/") for u in urls)
        if f["check"] not in ALERT_CHECKS and not home:
            continue
        name = "Home page fails to load" if home else GUIDE[f["check"]]["name"]
        if f["check"] == "redirect_not_working":  # a few dead entries are an issue, not an outage (1 of 40 on 6 Nov)
            m = re.search(r"(\d+) of (\d+) sampled", ev.get("observed") or "")
            if m and int(m[1]) * 2 < int(m[2]):
                continue
            name += f" ({m[1]} of {m[2]} sampled)" if m else ""
        out.setdefault(f["subdomain"], []).append({"name": name, "since": (f.get("detected_at") or "")[:10] or None,
                                                   "checked": run_date(tenant, f.get("last_seen_run"))})
    return out


def day(iso: str | None) -> str:
    return f"{int(iso[8:10])} {('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())[int(iso[5:7]) - 1]}" if iso else "?"


def host_html(host: str) -> str:
    """A host name that wraps only after its dots (blog.aspose.<wbr>cloud), never inside a word."""
    return html.escape(host).replace(".", ".<wbr>")


def sub_tile(host: str, scores: dict[str, tuple[int, str]], alerts: dict[str, list[dict]] | None = None,
             stats: dict[str, dict] | None = None) -> str:
    """A subdomain card, opening its page: health score, share of its issues closed (fixed, resolved or reviewed),
    open issues and items still affected (SK, 2026-11-13); since 16 Nov two lines: issues open of all · % closed,
    items open of all · % fixed; alerts, if any, under it."""
    health, grade = scores.get(host, ("–", ""))
    lines = "".join(f'<span class="alert">⚠ {html.escape(a["name"])} · since {day(a["since"])} · last checked '
                    f'{day(a["checked"])}</span>' for a in (alerts or {}).get(host, []))
    st = (stats or {}).get(host) or {}
    body = ""
    if st.get("total"):
        closed = st["total"] - st["open"]
        pct = round(100 * closed / st["total"])
        # one line each for issues and items, "open of all · share" (SK, 2026-11-16: four lines were too many)
        # the trend charts replace the single closed bar once there is a series (SK, 2026-12-02)
        graph = sparks(st.get("series") or []) or (f'<span class="bar" aria-hidden="true">'
                                                    f'<i style="width:{pct}%"></i></span>')
        body = (f'{graph}<span class="line">Issues: <b>{st["open"]:,}</b> open of {st["total"]:,} · '
                f'<span class="pct{"" if closed else " zero"}">{share(closed, st["total"])}</span> closed</span>')
    if st.get("items_total"):
        fx = st.get("items_fixed") or 0
        body += (f'<span class="dim">Items: {st["items_open"]:,} open of {st["items_total"]:,} · '
                 f'<span class="pct{"" if fx else " zero"}">{share(fx, st["items_total"])}</span> fixed</span>')
    if st.get("full_scan"):  # amber after two weeks, as the report pages' data age
        old = (date.today() - date.fromisoformat(st["full_scan"])).days > 14
        body += f'<span class="scan{" old" if old else ""}">Full scan: {day(st["full_scan"])}</span>'
    tag = site_pages.host_tag(host)  # Ceph / AWS label (Shoaib Khan, 11 Dec 2026); a span: the card is a link
    return (f'<a class="card g-{grade}{" alerted" if lines else ""}" href="{html.escape(host)}/"><span class="head"><code>{host_html(host)}</code>{tag}</span>'
            f'<span class="score"><b>{health}</b><small>out of 100</small></span>{body}{lines}</a>')


def share(part: int, whole: int) -> str:
    """A whole percentage that never reads 0% while something is fixed ('<1%'), nor 100% while something is open."""
    if not whole or not part:
        return "0%"
    p = 100 * part / whole
    return "&lt;1%" if p < 1 else "&gt;99%" if p > 99 and part < whole else f"{round(p)}%"  # HTML


def host_stats(tenant: str, host: str, items: dict | None) -> dict:
    """Issue log counts of a subdomain for its home page card, plus its items (open, all, fixed)."""
    s = build_report.issue_log_summary(tenant, host, tenant_paths(tenant).health_history)
    items = items or {}
    return {"total": s["total"], "open": s["open"], "items_open": items.get("open"),
            "items_total": items.get("issues"), "items_fixed": items.get("fixed"), "series": s["series"]}


def sparks(series: list[dict]) -> str:
    """One small chart for a home card (SK, 2026-12-02: health and closed % together, both are 0-100): two lines on
    one fixed 0-100 axis (same scale, so no second axis), dates spaced by time, a faint 50 line, the last points
    marked; a legend with each line's first -> last value, so identity is never colour alone; each point names its
    date and both values on hover."""
    rows = [(s["date"], s.get("health"),
             100 * (s["total"] - s.get("not_closed", s["open"])) / s["total"] if s.get("total") else None)
            for s in series]
    rows = [r for r in rows if r[1] is not None or r[2] is not None]
    if not rows:
        return ""
    w, h, pad = 240, 44, 4
    ds = [date.fromisoformat(d) for d, *_ in rows]
    span = max((ds[-1] - ds[0]).days, 1)
    xs = [pad + (w - 2 * pad) * ((d - ds[0]).days / span if len(rows) > 1 else 1) for d in ds]
    y = lambda v: pad + (h - 2 * pad) * (1 - max(0, min(100, v)) / 100)  # noqa: E731
    parts, legend = [], []
    for i, (cls, name, unit) in enumerate((("h", "Health", ""), ("c", "Closed", "%")), 1):
        pts = [(x, y(r[i]), r[i]) for x, r in zip(xs, rows, strict=True) if r[i] is not None]
        if not pts:
            continue
        parts.append(f'<polyline class="{cls}" points="{" ".join(f"{x:.1f},{yy:.1f}" for x, yy, _ in pts)}"/>'
                     + (f'<circle class="end h" cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.5"/>' if cls == "h"
                        else f'<rect class="end c" x="{pts[-1][0] - 3.5:.1f}" y="{pts[-1][1] - 3.5:.1f}" '
                             f'width="7" height="7" rx="1"/>'))
        a, b = pts[0][2], pts[-1][2]
        legend.append(f'<span class="k {cls}"><i></i>{name} <b>{f"{a:.0f} → " if len(pts) > 1 else ""}'
                      f'{b:.0f}{unit}</b></span>')
    band = (w - 2 * pad) / max(len(rows) - 1, 1) / 2 if len(rows) > 1 else w / 2
    hits = "".join(
        f'<rect class="hit" x="{x - band:.1f}" y="0" width="{2 * band:.1f}" height="{h}"><title>{day(d)}: '
        + " · ".join(t for t in (f"health {hv:.0f}" if hv is not None else "",
                                 f"closed {cv:.0f}%" if cv is not None else "") if t)
        + "</title></rect>" for x, (d, hv, cv) in zip(xs, rows, strict=True))
    first, last = rows[0], rows[-1]
    n = lambda v: "–" if v is None else f"{v:.0f}"  # noqa: E731
    label = (f"Health and issues closed from {day(first[0])} to {day(last[0])}: health {n(first[1])} to "
             f"{n(last[1])}, closed {n(first[2])}% to {n(last[2])}%")
    return (f'<span class="spark"><span class="keys">{"".join(legend)}</span>'
            f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">'
            f'<line class="grid" x1="{pad}" y1="{y(50):.1f}" x2="{w - pad}" y2="{y(50):.1f}"/>'
            f'<line class="base" x1="{pad}" y1="{h - pad}" x2="{w - pad}" y2="{h - pad}"/>'
            f'{"".join(parts)}{hits}</svg></span>')


def host_scores(tenant: str, hosts: list[str]) -> dict[str, tuple[int, str]]:
    """Health and grade of each host, as on its own page."""
    out = {}
    for h in hosts:
        prepared = build_report.prepare(build_report.parser().parse_args(
            ["--tenant", tenant, "--findings", str(tenant_paths(tenant).findings_export), "--host", h]))
        if isinstance(prepared, int):
            raise SystemExit(f"Score for {h} of {tenant} failed")
        card = prepared[0]["_hosts"][0]
        out[h] = (card["health"], card["grade"])
    return out


def tenant_item(tenant: str, scores: dict[str, tuple[int, str]], alerts: dict[str, list[dict]] | None = None,
                stats: dict[str, dict] | None = None) -> str:
    """A domain: its name as the heading (opens the domain page), then each of its subdomains with its health
    (SK, 2026-11-06: no counts and no archive link on the home page; the report pages link the archive)."""
    name = html.escape(tenant)
    tiles = "".join(sub_tile(h, scores, alerts, stats) for h in load_tenant(tenant).host_names)
    return f'<div class="coll"><div><a href="{name}/"><b>{name}</b></a></div><div class="cards">{tiles}</div></div>'


def domain_block(tenants: list[str], scores: dict[str, tuple[int, str]], alerts: dict[str, list[dict]] | None = None,
                 stats: dict[str, dict] | None = None) -> str:
    """The home page's Domains view: each domain with its subdomain cards; the .com domains first (aspose, groupdocs,
    conholdate), then the .cloud ones, as in the subdomain switch (SK, 2026-11-13)."""
    order = sorted(tenants, key=lambda t: (not t.endswith(".com"), brand_rank(t), t))
    return '    <div class="dgrid">' + "".join(tenant_item(t, scores, alerts, stats) for t in order) + "</div>"


# pages across domains: slug -> name; members come from each tenant's YAML `collections` (SK, 2026-10-27)
COLLECTIONS = {"blogs": "Blogs"}
RESERVED = {"fix-guide", "method", "archive", "rules", "check-sheet", *COLLECTIONS}  # site folders that are neither tenants nor hosts


def collection_members(tenants: list[str]) -> dict[str, list[tuple[str, str]]]:
    """slug -> [(tenant, host)] from the tenants' `collections`, in site order; a host must belong to its tenant."""
    out: dict = {slug: [] for slug in COLLECTIONS}
    for t in tenants:
        tenant = load_tenant(t)
        for slug, hosts in (tenant.raw.get("collections") or {}).items():
            if slug not in COLLECTIONS:
                raise SystemExit(f"tenants/{t}.yaml: unknown collection {slug!r} (known: {', '.join(COLLECTIONS)})")
            for h in hosts:
                if h not in tenant.host_names:
                    raise SystemExit(f"tenants/{t}.yaml: collection {slug} lists {h}, which is not one of its hosts")
                out[slug].append((t, h))
    # SK, 2026-11-13: the .com blogs first (aspose, groupdocs, conholdate), then the .cloud ones in the same brand order
    for members in out.values():
        members.sort(key=lambda m: (not m[1].endswith(".com"), brand_rank(m[1]), m[1]))
    return {slug: members for slug, members in out.items() if members}


def brand_rank(host: str) -> int:
    parts = host.split(".")
    brand = parts[1] if len(parts) > 2 else parts[0]
    return BRANDS.index(brand) if brand in BRANDS else len(BRANDS)


BRANDS = ("aspose", "groupdocs", "conholdate")  # row order of the home page's subdomain pairs (SK, 2026-11-06)


def collection_block(slug: str, members: list[tuple[str, str]], scores: dict[str, tuple[int, str]],
                     alerts: dict[str, list[dict]] | None = None, stats: dict[str, dict] | None = None) -> str:
    """The home page's Subdomains view: the collection's name (opens its page) and a card per subdomain in site order
    (the .com ones, then the .cloud ones; collection_members sorts them)."""
    order = sorted((h for _, h in members), key=lambda h: (not h.endswith(".com"), brand_rank(h), h))
    pairs = '      <div class="cards">' + "".join(sub_tile(h, scores, alerts, stats) for h in order) + "</div>"
    return (f'    <div class="coll"><div><a href="{slug}/"><b>{html.escape(COLLECTIONS[slug])}</b></a>'
            f'<span>{len(members)} subdomains · health out of 100 · <a href="{slug}/">compare all →</a> · '
            f'<a href="{slug}/issues/">issues across blogs →</a></span></div>\n{pairs}\n    </div>')


def site_hosts(tenants: list[str]) -> dict[str, list[str]]:
    """Each tenant's hosts. Host pages sit at the site root next to the tenant reports (SK chose flat URLs), so a
    host may not share its name with a tenant or a site folder."""
    hosts = {t: load_tenant(t).host_names for t in tenants}
    taken = set(tenants) | RESERVED
    for t, hs in hosts.items():
        for h in hs:
            if h in taken:
                raise SystemExit(f"Host {h} of {t} clashes with a tenant or site folder of the same name")
            taken.add(h)
    return hosts


def build(out: Path, tenants: list[str]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    hosts = site_hosts(tenants)
    members = collection_members(tenants)
    site_collections = ",".join(f"{slug}:{COLLECTIONS[slug]}:{'|'.join(h for _, h in mem)}" for slug, mem in members.items())
    section_hosts = [h for _, h in members.get("blogs", [])]
    for t in tenants:
        paths = tenant_paths(t)
        common = ["--tenant", t, "--findings", str(paths.findings_export), "--standalone", "--guide-url", GUIDE_URL,
                  "--method-url", METHOD_URL, "--site-tenants", ",".join(tenants), "--site-hosts", ",".join(hosts[t]),
                  "--site-collections", site_collections]
        if build_report.main(common + ["--out", str(out / t / "index.html")]):
            raise SystemExit(f"Report for {t} failed")
        for h in hosts[t]:  # one page per host: the tenant report filtered to that host
            if build_report.main(common + ["--host", h, "--out", str(out / h / "index.html")]):
                raise SystemExit(f"Host page {h} failed")
        n = build_archive.build(out / t / "archive", paths.archive, t)
        print(f"Archive: {n} snapshots for {t}")
    blocks, scores, stats = [], {}, {}
    alerts = {h: a for t in tenants for h, a in host_alerts(t).items()}
    for slug, mem in members.items():  # pages across domains, e.g. /blogs/
        report = build_report.collection_report(COLLECTIONS[slug], slug, mem)
        scores.update({c["host"]: (c["health"], c["grade"]) for c in report["_hosts"]})
        items = {c["host"]: c.get("items") for c in report["_hosts"]}
        stats.update({h: host_stats(t, h, items.get(h)) for t, h in mem})
        for c in report["_hosts"]:  # the home card shows when it was last fully scanned (SK, 19 Nov)
            stats[c["host"]]["full_scan"] = c.get("full_scan")
        by_check = {c["host"]: (c.get("items") or {}).get("by_check") or {} for c in report["_hosts"]}
        css_m = GUIDE_PAGE.split("<style>", 1)[1].split("</style>", 1)[0]
        (out / slug / "issues").mkdir(parents=True, exist_ok=True)  # issue matrix across the collection (SK, 2026-11-13)
        (out / slug / "issues" / "index.html").write_text(
            site_pages.matrix_page(mem, by_check, css_m, HEAD, brand.logo(36)), encoding="utf-8")
        blocks.append(collection_block(slug, mem, scores, alerts, stats))
        page = build_report.build(report, [], None,
                                  standalone=True, guide_url=GUIDE_URL, site_tenants=tenants,
                                  site_hosts=[h for _, h in mem], method_url=METHOD_URL,
                                  collections=build_report.parse_collections(site_collections))
        (out / slug).mkdir(exist_ok=True)
        (out / slug / "index.html").write_text(page, encoding="utf-8")
        print(f"{COLLECTIONS[slug]}: {len(mem)} subdomains")
    (out / "fix-guide").mkdir(exist_ok=True)
    (out / "fix-guide" / "index.html").write_text(guide_page(tenants), encoding="utf-8")
    css = GUIDE_PAGE.split("<style>", 1)[1].split("</style>", 1)[0]
    (out / "rules").mkdir(exist_ok=True)
    (out / "rules" / "index.html").write_text(site_pages.rules_page(css, HEAD, brand.logo(36)), encoding="utf-8")
    (out / "check-sheet").mkdir(exist_ok=True)  # what we check on English and translated posts (SK, 2026-11-19)
    (out / "check-sheet" / "index.html").write_text(site_pages.check_sheet_page(css, HEAD, brand.logo(36)),
                                                   encoding="utf-8")
    for t in tenants:  # issue log per subdomain (SK, 2026-11-12)
        for h in hosts[t]:
            (out / h / "issues").mkdir(parents=True, exist_ok=True)
            (out / h / "issues" / "index.html").write_text(
                site_pages.issue_log_page(t, h, css, HEAD, brand.logo(36), section_hosts), encoding="utf-8")
    (out / "hosting").mkdir(exist_ok=True)  # Ceph / AWS per blog and QA host (Shoaib Khan, 11 Dec 2026)
    (out / "hosting" / "index.html").write_text(site_pages.hosting_page(css, HEAD, brand.logo(36)), encoding="utf-8")
    (out / "method").mkdir(exist_ok=True)
    (out / "method" / "index.html").write_text(method_page(), encoding="utf-8")
    legacy = LEGACY_TENANT if LEGACY_TENANT in tenants else ""  # its old links lead nowhere while it is not published
    for t in tenants:  # subdomains outside any collection get their score here
        scores.update(host_scores(t, [h for h in hosts[t] if h not in scores]))
    items = domain_block(tenants, scores, alerts, stats)
    (out / "index.html").write_text(LANDING.replace("__LEGACY__", legacy).replace("__ITEMS__", items)
                                    .replace("__SUBDOMAINS__", "\n".join(blocks)), encoding="utf-8")
    hosting_js = (f"<script>window.HOSTING={json.dumps(site_pages.hosting_map())}</script>"
                  f"<style>{site_pages.HTAG_CSS}</style>\n")
    for p in out.rglob("index.html"):  # report pages (the template) read the labels from window.HOSTING
        rel = p.relative_to(out).parts
        if len(rel) > 2 and rel[-3] == "archive":
            continue
        page = p.read_text(encoding="utf-8")
        if "const hostH = " in page and "window.HOSTING=" not in page:
            p.write_text(page.replace("<title>", hosting_js + "<title>", 1), encoding="utf-8")
    themed = 0  # light/dark switch, dark by default, on every page but the frozen snapshots (SK, 2026-12-02)
    for p in out.rglob("*.html"):
        rel = p.relative_to(out).parts
        if len(rel) > 2 and rel[-3] == "archive":
            continue  # a snapshot under /<tenant>/archive/<date>/ stays as it was published
        p.write_text(theme.apply(p.read_text(encoding="utf-8")), encoding="utf-8")
        themed += 1
    print(f"Theme switch: {themed} pages")
    if legacy:  # /archive/ and /archive/<date>/ from before the subfolders
        (out / "archive").mkdir(exist_ok=True)
        (out / "archive" / "index.html").write_text(redirect_page(f"../{legacy}/archive/"), encoding="utf-8")
        for e in build_archive.entries(tenant_paths(legacy).archive):
            slug = Path(e["file"]).stem
            (out / "archive" / slug).mkdir(exist_ok=True)
            (out / "archive" / slug / "index.html").write_text(
                redirect_page(f"../../{legacy}/archive/{slug}/"), encoding="utf-8")


def site_tenants() -> list[str]:
    """Tenants with a report, less those whose YAML says `published: false` (SK, 2026-11-06: only the blogs)."""
    return [t for t in published_tenants() if load_tenant(t).raw.get("published", True) is not False]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="site", help="Pages output folder")
    ap.add_argument("--tenants", help="comma-separated tenants "
                    "(default: every tenant with reports/<tenant>/findings.json, except `published: false`)")
    args = ap.parse_args(argv)
    tenants = args.tenants.split(",") if args.tenants else site_tenants()
    if not tenants:
        print("No reports/<tenant>/findings.json found.", file=sys.stderr)
        return 1
    build(Path(args.out), tenants)
    print(f"Site: {', '.join(tenants)} in {args.out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
