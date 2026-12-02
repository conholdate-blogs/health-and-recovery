from core import theme

PAGE = """<!doctype html><html><head><style>
:root { --bg: #fff }
@media (prefers-color-scheme: dark) { :root { --bg: #111;
  --fg: #eee } }
@media (prefers-color-scheme: dark) { .card, .x b { color: red } }
</style></head><body><p>x</p></body></html>"""

REPORT = """<html><head><style>
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg: #111 } }
:root[data-theme="dark"] { --bg: #111 }
</style></head><body></body></html>"""


def test_media_blocks_follow_data_theme():
    out = theme.apply(PAGE)
    assert "prefers-color-scheme" not in out
    assert ':root[data-theme="dark"] { --bg: #111;' in out
    assert ':root[data-theme="dark"] .card, :root[data-theme="dark"] .x b { color: red }' in out
    assert ":root { --bg: #fff }" in out  # light stays the base


def test_default_dark_script_first_in_head_and_button_in_body():
    out = theme.apply(PAGE)
    head = out.split("<head>", 1)[1]
    assert head.startswith("<script>") and '||"dark"' in head.split("</script>")[0]
    assert '<body><button type="button" class="theme-switch" id="theme-switch"' in out
    assert out.count('id="theme-switch"') == 1


def test_page_without_head_and_body_tags():
    page = ('<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<title>x</title>\n<style>a{}</style>\n'
            "<h1>Hi</h1>\n</html>")
    out = theme.apply(page)
    assert out.index("<script>") < out.index("<meta charset")  # theme set before anything paints
    assert out.index('id="theme-switch"') > out.index("<h1>")  # button after the content: the head is not cut short
    assert out.rstrip().endswith("</html>")


def test_tag_names_inside_page_data_are_not_tags():
    page = ('<!doctype html><html><style>p{}</style><script type="application/json">{"t": "tags land in <body>",'
            ' "u": "<head> ends early </body>"}</script><h1>x</h1><script>var a=1</script></html>')
    out = theme.apply(page)
    data = out.split('type="application/json">', 1)[1].split("</script>", 1)[0]
    assert "theme-switch" not in data and data.count("<body>") == 1
    assert out.index('id="theme-switch"') > out.index("<h1>")


def test_idempotent_and_explicit_dark_block_kept_once():
    out = theme.apply(REPORT)
    assert theme.apply(out) == out
    assert ':not([data-theme="light"])' not in out
    assert out.count(':root[data-theme="dark"]') == 1
