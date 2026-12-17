# ruff: noqa: E501  (inline CSS and HTML of the preview page)
"""Build post.html (preview of announcement-post.html with a Copy button) for the announcement artifact.

    .venv/bin/python docs/announcement/build_preview.py
"""
import html
from pathlib import Path

D = Path(__file__).parent
raw = (D / "announcement-post.html").read_text()
body = raw.split("-->", 1)[1].strip()
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Announcement draft</title>
<meta name="claude:search" content="Draft of an internal blog post announcing the Health and Recovery Agent: the problem, how it works, results, pictures and next steps, with a button that copies the post HTML.">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#1a1a19);--ink:light-dark(#141414,#ededea);--mut:light-dark(#5c5c58,#a9a9a3);--plane:light-dark(#efefec,#252523);--line:light-dark(#d8d8d4,#3a3a37)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Hanken Grotesk",system-ui,sans-serif;overflow-x:clip}}
.bar{{position:sticky;top:0;background:var(--plane);border-bottom:1px solid var(--line);padding:10px max(5vw,16px);display:flex;gap:12px;align-items:center;flex-wrap:wrap;z-index:2}}
.bar a,.bar button{{font:600 15px "Hanken Grotesk",sans-serif;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--ink);text-decoration:none;display:inline-flex;align-items:center;cursor:pointer}}
.bar span{{color:var(--mut);font-size:14px}}
article{{overflow-wrap:break-word;max-width:760px;margin:0 auto;padding:32px max(5vw,16px) 64px}}
h1{{font-size:clamp(30px,4vw,42px);line-height:1.08;text-wrap:balance}}h2{{font-size:26px;line-height:1.15;margin-top:40px}}
img{{width:100%;height:auto;border:1px solid var(--line);background:#fff}}figure{{margin:22px 0}}figcaption{{font-size:15px;color:var(--mut);margin-top:6px}}
table{{border-collapse:collapse;width:100%;font-size:15px;display:block;overflow-x:auto}}th,td{{border-bottom:1px solid var(--line);padding:7px 10px;text-align:left}}td:nth-child(n+3),th:nth-child(n+3){{text-align:right}}
code{{background:var(--plane);padding:1px 5px;border-radius:3px;font-size:.9em;overflow-wrap:anywhere}}
</style></head><body>
<div class="bar"><a href="index.html">← Screenshots</a><button type="button" id="cp">Copy post HTML</button><span id="msg">Draft for the internal WordPress blog. Upload the images from docs/announcement/pairs/ and system/, then replace the image paths.</span></div>
<article>{body}</article>
<textarea id="raw" hidden>{html.escape(raw)}</textarea>
<script>{{const b=document.getElementById("cp"),m=document.getElementById("msg");b.addEventListener("click",async()=>{{try{{await navigator.clipboard.writeText(document.getElementById("raw").value);m.textContent="Copied. Paste it into the WordPress Code editor.";}}catch(e){{m.textContent="Copy was blocked here. Open docs/announcement/announcement-post.html instead.";}}}});}}</script>
</body></html>
"""
(D / "post.html").write_text(page)
print("wrote", D / "post.html")
