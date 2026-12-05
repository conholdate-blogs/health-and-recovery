# Announcement material (5 Dec 2026)

For announcing the Health and Recovery Agent on the internal WordPress blog (Shoaib Khan, 5 Dec 2026).

| File | What |
|---|---|
| `announcement-post.html` | Post draft (WordPress Code editor); figures as of 5 Dec, sources in `docs/impact.md` |
| `index.html`, `post.html` | Gallery and post preview, published privately: https://claude.ai/artifact/Y7ofrVKR5VyN69jdKKzeDe |
| `screenshots/`, `pairs/` | Before/after shots and side-by-side images (**not in git**: they show post bylines; regenerate below) |
| `shots-spec.json` | Shot list (page, text to outline, crop) |
| `builds.sh` | The "before" builds (`scripts/ops/render_rev.py`, one post at `<fix commit>^`) |

Regenerate: run `builds.sh` (writes to a scratch folder; edit `B=`), then
`<venv with playwright + pillow>/bin/python scripts/ops/shot.py docs/announcement/shots-spec.json --outdir docs/announcement/screenshots`,
crop to the text column (x 250–1030, except `cc-lang`, `gd-template`), `pair.py screenshots pairs`, and
`.venv/bin/python docs/announcement/build_preview.py`. Playwright drives the installed Chrome (`channel="chrome"`).

Left out: blog.groupdocs.com `/annotation/how-to-annotate-pdf-in-csharp/`, flagged by `post_body_cut_off`, ends with
a normal list item (likely a false positive of the check; to review).
