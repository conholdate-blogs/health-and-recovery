# Announcement material (5–12 Dec 2026)

For announcing the Health and Recovery Agent on the internal WordPress blog (Big Brother theme). Asked by Shoaib Khan,
5 Dec 2026: screenshots of issues found and fixed / not fixed, especially in translations, and a post announcing the
agent (problem, why and how it is used, major stats, next plan).

## Files

| File | What |
|---|---|
| `announcement-post.html` | The post as announced Fri 18 Dec (text synced with the live post 21 Dec; @-mentions left out); figures as of 16 Dec (sources: `docs/impact.md`, `reports/<tenant>/agent-fixes.json`) |
| `index.html`, `post.html` | Gallery and post preview (with a "Copy post HTML" button), published privately: https://claude.ai/artifact/Y7ofrVKR5VyN69jdKKzeDe (slug fbfe85bd-23fd-4afd-aaac-53d4175cc459, version 1797059010-e1fd, read: owner) |
| `screenshots/`, `pairs/` | 28 shots and 12 side-by-side BEFORE/AFTER images (**gitignored**: they show post bylines; regenerate below) |
| `shots-spec.json` | Shot list: page, text to outline, crop |
| `builds.sh` | The "before" builds (one post at `<fix commit>^`); writes to a scratch folder, edit `B=` |
| `pair.py` | Side-by-side images; `build_preview.py` writes `post.html` from the draft |

Tools: `scripts/ops/render_rev.py` (one post + its translations at any revision, with the blog's Hugo 0.101 and theme)
and `scripts/ops/shot.py` (Playwright driving the installed Chrome, `channel="chrome"`; outlines the problem text, crops).

## Regenerate

1. `bash docs/announcement/builds.sh` (after setting `B=`).
2. A venv with `pip install playwright pillow` (Shoaib Khan allows installing it; no browser download needed), then
   `<venv>/bin/python scripts/ops/shot.py docs/announcement/shots-spec.json --outdir docs/announcement/screenshots --prefix blog-health-and-recovery-`.
3. Crop to the text column: x 250–1030 for every shot except `cc-lang-*` and `gd-template-*` (header cases).
4. `<venv>/bin/python docs/announcement/pair.py docs/announcement/screenshots docs/announcement/pairs`, then
   `.venv/bin/python docs/announcement/build_preview.py`, then republish the artifact (publish_files with the slug).

## Cases

| Group | id | Blog, language | Issue | Fix commit |
|---|---|---|---|---|
| Translations | ch-garbled | conholdate.com, ko | Title = the model's answer with steps and Java code | 1f806a91 |
| | ch-cover | conholdate.com, ja | Cover image lost (flattened cover block, translated keys) | 3832d94d |
| | gd-cover | groupdocs.cloud, ar | Same cover bug | e581ca80 |
| | gd-conflict | groupdocs.cloud, de | Git conflict markers on the live page | 18b29302 |
| | gd-escape | groupdocs.cloud, ja | `\"…\"` around titles | 8c78679f |
| | ch-untrans | conholdate.com, de | Title left in English | c49b7358 |
| | cc-lang | conholdate.cloud, all | Language menu names (日本, 한국인, 中國傳統的) | 6217d42 |
| | gd-template | groupdocs.cloud, ar | "Home" in English | bd47f594 |
| | ac-cr | aspose.cloud, ja | Whole article one paragraph (bare CR) | 689588f1a0 (verified live 5 Dec; after shot retaken live 12 Dec) |
| English posts | gd-fence | groupdocs.cloud, en | Text inside code blocks (generator's stray fence) | dee72c63 |
| | ch-shortcode | conholdate.com, en | `{{ figure }}` printed as text | 5707bb85 |
| | ch-cut | conholdate.com, en | Post cut off by the optimizer | adc1337b |
| Not fixed (live) | nf-heading | aspose.cloud, de | Heading left in English (translation agent, handoff 1 Dec) | — |
| | nf-garbled-ko | conholdate.com, ko | Model answer as title (queued for retranslation) | — |
| | nf-english-zh | conholdate.com, zh | English title | — |
| | nf-gdcom-vi | groupdocs.com, vi | Title "This is the title field for a technical blog post" (monitor only) | — |

## Done

- 5 Dec: shots, gallery, post draft; figures checked against the sources (several corrected before publishing).
- 5 Dec: problem section extended with the history of translation methods (Shoaib Khan: authors used different tools
  and techniques over the years). Evidence from the repos' commit styles: by hand by different authors 2022–2025
  ("added translations", "published translations"), "Daily Blogs Translation" pipeline 2025–2026, translation agent
  2026 ("Translate/Retranslate articles for"), blog.groupdocs.com's own automated tool ("chore: translate blog posts").
  Blame cannot attribute issues to a method (most files were last moved by "Restructured category" etc.), so the post
  links methods to their signature issues instead of giving counts per method.
- 12 Dec: ac-cr marked verified live, after shot retaken from the live page; artifact republished.
- Pushed: origin, shoaibkhan, gitlab (gitlab needs the internal network; login in macOS Keychain since 5 Dec).

**File names (18 Dec, Shoaib Khan):** every picture starts with `blog-health-and-recovery-` so it is recognisable in the WordPress media library; the scripts write that prefix.

## System pictures (15 Dec 2026, dark mode: Shoaib Khan)

In `system/` (committed: no bylines), retaken 17 Dec after blog.aspose.cloud's 16 Dec scan (health 86). Those marked
"in the post" were added to the draft on 17 Dec (sys-8 and sys-9 later that day), and all its figures refreshed (as of 16 Dec).

| File | Use |
|---|---|
| `blog-health-and-recovery-sys-1-home-cards.png` | In the post: after "Short version" (line "Read-only audits: nothing is changed" left out) |
| `blog-health-and-recovery-sys-7-issues-fixed-by-type.png` | In the post: "Results so far" (our own chart, not a page of the site) |
| `blog-health-and-recovery-sys-3-gdc-progress-graphs.png` | In the post: blog.groupdocs.cloud, 54 to 97 (the November drop = new checks) |
| `blog-health-and-recovery-sys-6-issue-log-fixed-rows.png` | In the post: beside the Verify step (rows found by hand left out) |
| `blog-health-and-recovery-sys-8-chc-overview.png` | In the post: blog.conholdate.com up close (14 Dec scan); its 4,159 fixed items = the table's 2,850 + 1,273 outdated translations + 36 sitemap duplicates. The post's table has no "Fixes verified live" column since 18 Dec (Shoaib Khan): beside items it read as a contradiction (11 items, 23 fixes) |
| `blog-health-and-recovery-sys-9-chc-visibility.png` | In the post: 16 months of visibility. The rise began in September, before the first fixes: never present it as a result |
| `blog-health-and-recovery-sys-4-gdc-fixes-by-check.png`, `blog-health-and-recovery-sys-5-issue-log-summary.png` | Spare |
| `blog-health-and-recovery-sys-2-gdc-overview.png` | Spare; shows search clicks -54% vs six months ago |

Regenerate: `build_site.py --out <site>`, `system_chart.py <chart.html>`, `<venv>/bin/python system_shots.py <site>
docs/announcement/system <chart.html>`; crops are fixed positions, so look at each picture.

**Counting trap:** the ledger counts every occurrence of an API key (19,837), not files (about 8,600). The first
draft's "more than 28,000 broken items" included those occurrences. The post now uses the chart's basis: 14,070 items on
five blogs, without API keys, outdated translations (2,224, the translation agent's work) and sitemap duplicates counted
twice (74). Other totals, 16 Dec: 216 pushed agent commits, 161 agent-fixes rows (156 verified live), 146 checks.

## Announced (Friday 18 Dec 2026; WordPress dates the post 19 Dec)

On the team's **private** WordPress.com blog (readers must be signed in and invited; not a public page, so the link
opens only for its members and cannot be fetched by our scripts).

https://professionalizeagents.wordpress.com/2026/12/19/blog-health-recovery-agent-problems-found-fixed-and-checked-live/
(title "Blog Health & Recovery Agent – Problems found, fixed, and checked live"). Shoaib Khan's edits before posting,
copied into the draft 21 Dec: "Summary:" for "Short version:", API keys left out of the summary, "hundreds of posts"
for "545 posts", translation history 2022–2026, "built with Claude Code (Anthropic)" removed, notes under
blog.aspose.com ("Not a complete round 1") and blog.groupdocs.com ("Managed by GroupDocs Team"), "Outage fixed" without
"in one day", "What it found and fixed in translations", shorter hosting and GitLab lines, closing contact line and
signature removed, colleagues @-mentioned (not kept here: public repo).

## Left over (after publishing)

1. ~~Style, refresh figures, WordPress images~~ done with publishing (figures as of 16 Dec).
3. **Consider adding** (in a later post) the week of 7–11 Dec (five blogs moved AWS → Ceph with deploy fixes, QA hosts noindex,
   `/hosting/` page) as a highlight, if Shoaib Khan wants it in the post.
4. ~~Images in WordPress~~ uploaded by Shoaib Khan. Was: upload the 4 `pairs/` pictures in the post (blog-health-and-recovery-ch-garbled, -ch-cover, -gd-conflict, -ac-cr; the other pairs stay in the gallery only) and the six `system/*.png`, and replace each `src` in the draft.
5. **Sharing:** the gallery is private (owner); it shows post bylines (public pages). Shoaib Khan shares it from claude.ai.
6. Optional: pictures for fixes that are not visible on a page (SEO tags in `<body>`, the Redirects.json outage).
7. Found while making the shots (in `docs/identified-issues.md`): conholdate.cloud "Home" label in English (already
   listed), conholdate.com "Table of Contents" in English on translated posts (new), and a likely false positive of
   `post_body_cut_off` on blog.groupdocs.com (to review).
