"""Chart page "Issues fixed on our blogs, by type" for the announcement: system_chart.py <out.html>

Counts come from reports/<tenant>/items.json. API keys are given in files from the fix commits (see agent-fixes.json):
the ledger counts every occurrence of a key (19,837), not files.
"""
import collections
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[2] / "reports"
KEY_FILES = "about 8,600"  # 6,820 on blog.aspose.cloud + 1,802 on blog.groupdocs.cloud
G = {
 "Internal links (broken, wrong language, old URLs)": "link_missing_translation link_wrong_language link_broken link_redirected link_damaged link_differs_from_original link_no_trailing_slash",
 "Titles and descriptions: copied, too long or too short": "post_description_length post_title_length post_seo_title_copied",
 "Escaped quotes and markup in titles": "post_front_matter_escaped post_front_matter_markup post_front_matter_broken",
 "Lost cover images and captions in translations": "post_cover_lost post_shortcode_param_broken",
 "Unsafe or duplicate URLs, junk redirects": "redirect_key_malformed redirect_target_bad redirect_self_loop redirect_file_invalid translated_url_mismatch post_url_duplicate post_url_no_trailing_slash url_part_unsafe lastmod_missing",
 "Broken code blocks, extra H1s, cut-off posts": "code_fence_misplaced post_body_h1 post_body_cut_off",
 "English or garbled text in translations": "post_text_untranslated translation_text_garbled section_index_untranslated language_name_wrong menu_id_missing menu_id_invalid",
 "Wrong or translated tags and categories": "translation_taxonomy_differs",
 "Other (missing languages, right-to-left)": "translation_partial rtl_direction_missing language_unsupported",
}
c = collections.Counter()
for t in ["aspose.cloud","groupdocs.cloud","conholdate.com","conholdate.cloud","aspose.com"]:
    it = json.load(open(f"{R}/{t}/items.json"))["items"]
    for i in (it if isinstance(it, list) else it.values()):
        if i.get("fixed"): c[i["check"]] += 1
rows = [(k, sum(c[x] for x in v.split())) for k, v in G.items()]
rows = sorted(rows[:-1], key=lambda r: -r[1]) + rows[-1:]
used = {x for v in G.values() for x in v.split()}
left = {k: n for k, n in c.items() if k not in used}
print(rows, left, file=sys.stderr)
stale = c["translation_stale"]
shown = sum(n for _, n in rows)
mx = max(n for _, n in rows)
bars = "".join(f'<div class="r"><div class="l">{k}</div><div class="t"><i style="width:{n/mx*88:.2f}%"></i><b>{n:,}</b></div></div>' for k, n in rows)
html = f"""<!doctype html><meta charset=utf-8><style>
body{{margin:0;background:#11161d;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;color:#e4e9f0}}
.c{{width:1040px;padding:28px 32px 24px;background:#182029;border:1px solid #2a3542;border-radius:12px;margin:16px}}
h2{{margin:0 0 6px;font-size:24px}} .s{{color:#98a3b3;font-size:15px;margin:0 0 22px;line-height:1.45}} .s strong{{color:#e4e9f0}}
.r{{display:grid;grid-template-columns:410px 1fr;align-items:center;margin:0 0 2px;height:38px}}
.l{{font-size:15.5px;color:#e4e9f0;padding-right:14px;text-align:right}}
.t{{display:flex;align-items:center;height:26px;border-left:1px solid #3a4655}}
.t i{{display:block;flex:none;height:26px;background:#17a865;border-radius:0 4px 4px 0}}
.t b{{font-weight:600;font-size:15px;margin-left:8px;font-variant-numeric:tabular-nums}}
.f{{color:#98a3b3;font-size:13px;margin:18px 0 0;line-height:1.5}}
</style><div class=c>
<h2>Issues fixed on our blogs, by type</h2>
<p class=s><strong>{shown:,}</strong> broken or wrong items fixed in posts, translations and templates, plus API keys replaced by placeholders in <strong>{KEY_FILES}</strong> post files.</p>
{bars}
<p class=f>One item = one link, one title or one code block, for example. Some were closed when the translation agent retranslated a post. Counted by the agent's scans, 22 Oct – 16 Dec 2026, on blog.aspose.cloud, blog.groupdocs.cloud, blog.conholdate.com, blog.conholdate.cloud and blog.aspose.com. Not counted: {stale:,} outdated translations refreshed by the translation agent, and template fixes counted per page (SEO tags back in &lt;head&gt;, duplicate feeds removed).</p>
</div>"""
Path(sys.argv[1]).write_text(html)
