"""Light/dark switch for every published page (SK, 2026-12-02: "default theme can be dark, theme switch is not
available"). Applied to the built HTML, so each page template keeps writing its dark colours the usual way:

- every `@media (prefers-color-scheme: dark) { <rule> }` block becomes the same rule under
  `:root[data-theme="dark"]` (a `:root:not([data-theme="light"])` block is dropped where the page already has an
  explicit `:root[data-theme="dark"]` copy, as the report template does);
- a script at the top of <head> sets `data-theme` before the first paint: the viewer's saved choice, else dark;
- a small fixed button (top right) switches and remembers the choice (localStorage, wrapped in try/catch; without it
  the page still opens dark).

Without JavaScript the page shows its light colours.
"""

from __future__ import annotations

import re

KEY = "theme"
_MEDIA = re.compile(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*([^{}]+?)\s*\{([^{}]*)\}\s*\}", re.S)
HEAD = ('<script>(function(){var t="dark";try{t=localStorage.getItem("' + KEY + '")||"dark"}catch(e){}'
        'document.documentElement.setAttribute("data-theme",t)})()</script>')
STYLE = """<style>
.theme-switch { position: fixed; top: 10px; right: 12px; z-index: 50; display: inline-flex; align-items: center;
  gap: 6px; font: 600 13px system-ui, sans-serif; color: var(--fg, #18202b); background: var(--surface, #fff);
  border: 1px solid var(--line, #dde2e9); border-radius: 999px; padding: 5px 11px; cursor: pointer;
  box-shadow: 0 1px 3px rgba(0,0,0,.12) }
.theme-switch:hover { border-color: var(--accent, #1f5f8b) }
.theme-switch:focus-visible { outline: 2px solid var(--accent, #1f5f8b); outline-offset: 2px }
@media print { .theme-switch { display: none } }
</style>"""
BUTTON = ('<button type="button" class="theme-switch" id="theme-switch" aria-label="Switch to light theme">'
          '<span aria-hidden="true">☀</span><span class="tl">Light</span></button>')
SCRIPT = """<script>(function(){var b=document.getElementById("theme-switch"),r=document.documentElement;
function show(){var d=r.getAttribute("data-theme")==="dark";b.querySelector("span").textContent=d?"\\u2600":"\\u263E";
b.querySelector(".tl").textContent=d?"Light":"Dark";
b.setAttribute("aria-label","Switch to "+(d?"light":"dark")+" theme")}
b.addEventListener("click",function(){var t=r.getAttribute("data-theme")==="dark"?"light":"dark";
r.setAttribute("data-theme",t);try{localStorage.setItem("KEY",t)}catch(e){}show()});show()})()</script>""".replace(
    "KEY", KEY)


def _scope(selectors: str) -> str:
    out = []
    for s in selectors.split(","):
        s = s.strip()
        if s.startswith(":root"):
            out.append(':root[data-theme="dark"]' + s[len(":root"):])
        else:
            out.append(f':root[data-theme="dark"] {s}')
    return ", ".join(out)


def css(text: str) -> str:
    """The page's CSS with every dark media block keyed to data-theme instead of the device setting."""
    explicit = ':root[data-theme="dark"]' in text

    def repl(m: re.Match) -> str:
        sel, body = m.group(1).strip(), m.group(2)
        if ':not([data-theme="light"])' in sel:
            if explicit:
                return ""
            sel = sel.replace(':not([data-theme="light"])', "")
        return f"{_scope(sel)} {{{body}}}"

    return _MEDIA.sub(repl, text)


_RAW = re.compile(r"(<(script|style|textarea|template)\b[^>]*>)(.*?)(</\2\s*>)", re.S | re.I)


def _find(page: str, pattern: str, last: bool = False) -> re.Match | None:
    """The first (or last) real tag matching pattern: text inside <script>/<style> blocks does not count, so a
    finding title such as "tags land in <body>" in a report's page data is never taken for the tag (2 Dec 2026)."""
    masked = _RAW.sub(lambda m: m.group(1) + " " * len(m.group(3)) + m.group(4), page)
    found = list(re.finditer(pattern, masked, flags=re.I))
    return (found[-1] if last else found[0]) if found else None


def apply(page: str) -> str:
    """A built page with the theme switch; idempotent."""
    if 'id="theme-switch"' in page:
        return page
    page = css(page)
    # script + style first in the head; pages may omit the optional <head>/<body> tags, then right after <html>
    # (still the head: <script> and <style> do not end it)
    for tag in (r"<head(?:\s[^>]*)?>", r"<html(?:\s[^>]*)?>", r"<!doctype[^>]*>"):
        m = _find(page, tag)
        if m:
            page = page[:m.end()] + HEAD + STYLE + page[m.end():]
            break
    else:
        page = HEAD + STYLE + page
    body = _find(page, r"<body(?:\s[^>]*)?>")
    if body:
        page = page[:body.end()] + BUTTON + page[body.end():]
        tail = SCRIPT
    else:  # no <body> tag: anything placed early would end the head too soon, so the button goes last
        tail = BUTTON + SCRIPT
    end = _find(page, r"</body\s*>|</html\s*>", last=True)
    return page[:end.start()] + tail + page[end.start():] if end else page + tail
