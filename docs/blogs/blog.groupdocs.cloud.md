# blog.groupdocs.cloud

Third blog in the fix round (order: blog.conholdate.cloud ✓ → blog.conholdate.com ✓ → **blog.groupdocs.cloud** →
blog.aspose.cloud → blog.aspose.com; blog.groupdocs.com monitor only). Log started 19 Nov 2026, before the first
scan with all checks. Update in the same session as each step.

## Facts (checked 19 Nov 2026)

| What | Value |
|---|---|
| Repo | `/Users/Apple/Work/Aspose/GitHub/blog.groupdocs.cloud-PROD/groupdocs-cloud-blog`, branch **`master`** (not main); 584 English posts |
| Commit identity | repo-local `Shoaib Khan <shoaib.khan@aspose.com>` set 19 Nov (it was missing); check `git config --local user.email` each session |
| Hugo | 0.101.0 (deploy workflow); binary `/Users/Apple/Downloads/Softwares/Hugo/hugo_extended_0.101.0_darwin-amd64/hugo` |
| Deploy | `.github/workflows/deploy-production-aws.yml` (`aws s3 sync ./public/ s3://blog-groupdocs-cloud/`), cron 01:00 and 03:00 UTC Mon–Fri; Ceph production + staging workflows too. SK runs deploys by hand when needed; **Since 10–11 Dec 2026: served from Ceph; deploy = "Deploy Production - Ceph" (same cron; Bunny purge `/*` in the workflow); the AWS workflow is disabled and its schedule commented out.** |
| Redirects.json | **applies live** (confirmed 26 Nov: `/tag/.net-html-to-xps-conversion/` answers its entry's 301) |
| llms.txt | none (no `static/llms.txt`, no `layouts/index.llms.txt`): fix catalogue row 7 (generate at build) |
| Languages | 18 supported: ar, de, es, fa, fr, id, it, ja, ko, pl, pt, ru, th, tr, uk, vi, zh, zh-hant |
| GA4 / GSC | 252358764 / `https://blog.groupdocs.cloud/` |
| Who edits content (since May 2026) | mustafabutt-dev 58 commits (new posts), shoaibkhan-aspose 42 (translation agent), Blogs Translation Agent 11, Farhan Raza 7 ("Optimized Blog Posts"), igor.zubarev 2 |
| Health | 75 (7 Nov scan, before the new checks); **54** (19 Nov, all checks, before fixes) |

## Known before the scan (docs/identified-issues.md, dry runs 12–13 Nov)

Company menu bar missing on /zh-hant/ (`groupdocscloud-zh-hant`; `-zht` exists), descriptions/titles out of range
3,870 / 2,390, stale translations 234, translations keeping English text 117, junk redirect entries 63, section
`_index.md` English only 18, wrong language names 5, RTL off 2, a redirect target not https, 1 translated URL
mismatch, no-slash 302. Earlier link check (22 Oct): ~490 links to old WordPress `/category/<x>/`, 129 damaged links
from 2023 translations.

## Scan 1: full scan with all checks (19 Nov 2026, before any fix)

Runs: discovery 5, crawl audit 19, AI 20, speed 21, text 22, link + repo checks the same day (clone f13d6515);
8 min. Live page before it archived as 2026-11-19 (downloaded); snapshot 2026-11-19-2 "Full scan 19 Nov, all
checks (before fixes)". **Health 75 → 54** (crawl 88 → 74, on-page 94 → 92, languages 88 → 83, AI 95, UX 100);
issue types 15 → 39 (24 new, almost all from checks added since 7 Nov, not new damage); clicks 752 / impressions
72,476 (28 days to 16 Nov; 7 Nov: 717 / 62,338).

| Severity | Check | Items / pages | Note |
|---|---|---|---|
| broken | `link_broken` | 511 links, 509 pages | 42 targets; mostly old WordPress `/category/<x>/`; 476 copied from the English post |
| broken | `post_url_duplicate` **new** | 76 files | 2 English pairs × 19 files: compare-excel-files-via-rest-in-csharp (2026-09-21 / 2026-10-09), extract-text-from-pdf-in-nodejs (2025-06-18 / 2026-09-21) |
| broken | `post_body_cut_off` **new** | 4 posts | 3 unclosed code blocks (2026-07-08 json-to-html php, 2026-08-24 csv-to-jpg python, +1), 1 2015 maintenance post |
| broken | `link_damaged` / `link_missing_translation` | 5 / 2 pages | |
| incorrect | `canonical_elsewhere` **new** | sample 2/34 | `/page/2/` canonical → home (as blog.conholdate.com before B4); estimate 922 inflated (page 2 classed as post template; tenant fixed 19 Nov, `paginated` template, correct from the next crawl); fix = playbook row 25 |
| incorrect | `description_untranslated` **new** | sample 4 | translated home pages keep the English description (F13 on blog.conholdate.cloud) |
| incorrect | `post_front_matter_escaped` **new** | 544 files | `\"…\"` in cover alt/caption |
| incorrect | `post_cover_lost` **new** | 423 translations | English post has a cover |
| incorrect | `link_wrong_language` | 72 links, 18 pages | 4 targets |
| incorrect | `link_differs_from_original` **new** | 36 links | |
| incorrect | `section_index_untranslated` 18, `language_name_wrong` 5, `translated_url_mismatch` 1, `post_text_untranslated` 110, `menu_id_invalid` 1 (zh-hant), `content_needs_js` (/search/), `text_topic_mismatch` 5 | | all known from the dry runs |
| not optimized | `social_tags_in_body` **new** | 33/34 sampled | head order bug (fix catalogue row 1) |
| not optimized | `section_lists_home_posts` **new**, `dup_in_file` 38 | | |
| improvable | `hreflang_no_xdefault`, `llms_txt_missing`, `h1_missing` (sample), `h1_multiple`, `post_body_h1` 1,308, `title_length`/`description_length` (crawl), `post_title_length` 2,382, `post_description_length` 3,855, `translation_stale` 198, `tag_pages_thin`, `link_redirected` 157, `redirect_key_malformed` 74, `redirect_target_bad` 1, `slash_redirect_temporary`, `rtl_direction_missing` 2, `post_front_matter_markup` 39, `text_typo` 1 | | |

**Queue report** (`reports/groupdocs.cloud/queue-report-2026-11-19.md`): 552 queued translations in 31 posts
(354 after other English edits, 198 after the optimizer); 21 posts are fix-here candidates (TR-9); English issues
of fully queued posts 2 (a broken link; the duplicate URL above); optimizer cuts 0; by-hand items: half-translated
titles 68, extra keys 527, missing cover files 71, tag lists differ 531. English body check not run yet.

## Scan 2: quick scan after the retranslation batch (23 Nov 2026)

Clone f13d6515 → 580e4ba7: 30 commits (23 translation agent "Retranslate articles", 288 files in 17 posts; 2 new
viewer posts; 1 optimizer commit on 2023-08-28-zip-to-jpg-online). Quick cycle (links + repo, 8 min): link run 25,
repo run 26. **Open items 9,512; fixed since 19 Nov 456, all in retranslated posts; new 18** (all
`translation_stale` of zip-to-jpg after the optimizer edit).

| Check | Fixed by the retranslation |
|---|---|
| `post_cover_lost` | 199 (424 → 224 open) |
| `post_description_length` / `post_title_length` | 122 / 36 |
| `post_front_matter_escaped` | 64 |
| `link_differs_from_original` | 18 (36 → 18) |
| `post_text_untranslated` | 16 |
| `post_front_matter_markup` | 1 |

- **Retranslated files compared with their English post** (scratch script, code fences, code lines, headings,
  links, images, shortcodes, front matter keys, url, title/description = English): **288 of 288 match, no new item
  in any retranslated file**; YAML valid. The old versions had extra code blocks (e.g. pdf-to-jpg de: 12 fences / 58
  code lines vs English 10 / 29). Items still open in those posts are in files not retranslated yet.
- Not fixed by retranslation (English-side): `post_url_duplicate` extract-text-from-pdf-in-nodejs (19 files).
- **Optimizer 580e4ba7:** `seoTitle` "ZIP to JPG | Transform ZIP files to JPEG Images" → "ZIP to JPG Online Converter
  – Fast, Free, Secure" (fine; first read of the word-diff wrongly said the topic was dropped, SK corrected it 23
  Nov: read the full before/after line, never only the word-diff); writes U+2011 non-breaking hyphens ("picture‑perfect"): in 85 English
  posts and 1,148 translations repo-wide.
- **Queue report** (`queue-report-2026-11-23.md`): 282 queued translations in 16 posts (was 552 in 31); 216 after the
  optimizer; 8 fix-here candidates; 1 English issue in fully queued posts (`/category/conversion/` 404 in
  2022-11-05-convert-csv-to-json…); by-hand: half-translated titles 65, extra keys 493, missing cover files 71, tag
  lists differ 485.
- **English body check** (16 queued posts, `english-body-check-2026-11-23.csv`): 18 findings, reviewed in context:
  **11 real** (typos "Cloud EST API", "wildly used", "supper-efficient", "where as"; sentence copied from a PDF post
  in mpp-to-excel-in-csharp 2024 ("export MS Project file to PDF format" in an Excel post); "editable DOC document" in
  html-to-word; broken "Swagger UI lets you…" in zip-to-jpg; 4 anchor ids from other posts: msg-to-pdf-in-ruby
  `#…-in-python`, csv-json 2× `#PDF-to-HTML-Online-Conversion-Tool` (also a duplicate id), word-in-php
  `#Excel-to-HTML-Viewer-…-Node-js-SDK`), **7 false** ("CSharp" in anchor ids, `[][6]` figure link, colon before a
  code block, `npm install MODULE_NAME` generic phrase, "instructions at [link]").

## Fix batch 1: English fixes in queued posts (TR-10), 23 Nov

- **1b509e71** (pushed to `master` 23 Nov with SK's approval; live after the next deploy, cron 01:00/03:00 UTC Mon–Fri): the 11 real English-body-check findings + the `/category/conversion/`
  404 in 8 posts, 12 lines (commit message lists each). All 8 posts have queued translations, so nothing extra is
  retranslated; the 72 h wait restarts for these 8 (trap).
- Build check (Hugo 0.101, `build_pair.sh` + `build_diff.py`): exactly the 8 English pages, their feeds/tag feeds and
  `index.json` changed. Also 9 translations of comparison/compare-excel-files-via-rest-in-csharp differ between
  two builds of the **same content**: the duplicate URL (`post_url_duplicate`) makes Hugo pick either post at random
  per build. Evidence for the blog developer (SK asked him 23 Nov which post keeps each URL).
- **Found by hand, not fixed (SK to decide):** one GroupDocs Cloud client_id + client_secret written out in a cURL
  example in 2 English posts (merger/2024-06-14-combine-pdf-files-using-pdf-file-merger,
  merger/2025-08-19-merge-pdf-files-using-csharp) and 36 translations. Proposed: rotate the key in the dashboard,
  replace with `{CLIENT_ID}` / `{CLIENT_SECRET}`; candidate check `post_secret_literal`.
- After deploy: live check of the 8 pages, agent-fixes row, rescan.

## Scan 3: full scan before batch 2 (26 Nov 2026, SK: "better to perform before fixes")

Clone 01fe452d (= live: batch 1 deployed and verified, 9 more retranslation commits, 3568e0a3 removed the duplicate
posts); batch 2 parked on branch `batch2-split` so the repo checks see only what is live. Runs: discovery 7, crawl 27,
AI 28, speed 29, text 30, links 31, repo 32. Snapshot **2026-11-26** "Full scan 26 Nov, before batch 2 (template
fixes)" (live page = 2026-11-23-2, already archived).

| | 19 Nov | 23 Nov | 26 Nov |
|---|---|---|---|
| Health | 54 | 54 | **55** (crawl 74 → 75) |
| Issue types | 39 | 39 | **37** |
| Open items | 9,950 | 9,512 | **9,116** |
| Clicks / impressions (28 days) | 752 / 72,476 | 794 / 79,794 | 834 / 83,487 |

Fixed since 23 Nov: 341 items, 0 new: `translation_stale` 126, `post_title_length` 61, `post_description_length` 41
(retranslations), `post_url_duplicate` 38 + `dup_in_file` 38 (duplicate posts removed by the blog developer; findings
crawl-261119-3 and crawl-0001 resolved), `post_cover_lost` 18, `post_front_matter_markup` 17, `link_broken` 1 (batch
1), `post_text_untranslated` 1.

## Fix batch 2: template and config fixes, one commit per fix (SK, 26 Nov)

**Pushed 26 Nov (01fe452d..8fc184e4), waits for deploy.** SK: one commit per fix type, easier to review (and to revert, and one agent-fixes row each). First built as one
commit 7d317afe (local), split into 12 by a script; final tree byte-identical to 7d317afe; each commit builds alone
with Hugo 0.101 (100,281 pages each).

| Commit | Fix (catalogue row) |
|---|---|
| f8990763 | head order: language switcher last, OG/Twitter/JSON-LD in `<head>` (1) |
| fd626511 | x-default in head and sitemaps (2) |
| 934d5bf5 | tag pages `noindex, follow` (3) |
| b7e81cac | /search/, /archives/ `noindex, follow`, out of sitemaps (4) |
| cf61fe76 | /GroupDocs.Cloud/ section page `noindex, follow`, out of sitemaps (16) |
| be79bc86 | 18 section `_index.<lang>.md` |
| acebd752 | listing pages 2+ `noindex, follow` + self canonical (25) |
| cc974a5d | llms.txt at build (7) |
| cc9ca113 | language names ja, ko, zh-hant, id, th (11) |
| f042fb05 | RTL ar, fa (14) |
| fce32e65 | zh-hant menu id `groupdocscloud-zht` (15) |
| 8fc184e4 | home description per language, English 353 → 148 characters (12) |

Build diff (whole batch vs 01fe452d): only robots of tag pages, /tags/, /search/, /archives/, the section page and
page 2+ (5,915 rows, all expected kinds); 19 llms.txt files added; sitemaps change by x-default lines and the dropped
utility/section URLs; **SEO tags in `<body>` 56,079 → none**; x-default on 55,955 pages (the 44,345 without have no
hreflang at all, except 765 tag/category pages whose term exists only in translations: no English page to point to).
Seen in passing: tag slugs with backslashes (`/tag/\add-image-to-word\/`, from `\"…\"` in tag lists) on 1 language
each: candidate check.

### Batch 2 live (26 Nov): verified, rescan

SK deployed 26 Nov. Live check (scratch `live_b2.py`): **28 of 28 pass** (head order, x-default in pages and
sitemaps, robots of tag/search/archives/section/page 2+, self canonical on page 2+, home/posts still `index, follow`,
fr section title, llms.txt en/de text/plain, language names, `dir=rtl` ar/fa, zh-hant `-zht`, home descriptions);
screenshots of /zh-hant/ (company bar in Traditional Chinese) and /ar/ (right to left). 12 agent-fixes rows.

Rescan (runs: crawl, AI, speed, text, links, repo, structure on 8fc184e4), snapshot **2026-11-26-2** "After batch 2":

| | Before (26 Nov) | After (26 Nov) |
|---|---|---|
| Health | 55 | **82** (crawl 75 → 90, languages 83 → 90, AI 95 → 100) |
| Issue types | 37 | **26** |
| Open items | 9,116 | 9,091 |

Resolved: social tags in body, x-default, canonical to page 1, section page list, section `_index` English only,
language names, RTL, company menu, description untranslated, text needs JavaScript (/search/), llms.txt missing,
tag pages thin. New: `llms_txt_charset` (llms.txt served as `text/plain` without `charset=utf-8`: same as F22 on
blog.conholdate.cloud; `hugo deploy` matcher `*.txt` → `text/plain; charset=utf-8` in `deployment.matchers`).

**Our audit corrected (26 Nov):** the structure step read the first tag pages alphabetically: `/tag/.net-…/` (404, and
a Redirects.json 301 to a post) and kept `tag_pages_thin` open. Now it reads on until two tag pages answer 200 and
treats a redirected URL as not the page (`core/audit/structure.py tag_robots`, `scripts/audit_structure.py get`,
test added). The first snapshot of this rescan carried the false finding; dropped before publishing, redone.

**Found by Shoaib Khan and the agent (26 Nov): tag URLs starting with a dot 404 live.** 3 tags (`.NET rewriter SDK`,
`.NET HTML to XPS conversion`, `.NET HTML to PDF converter`, 1 post × 19 files each) → 57 tag pages in the Hugo
build answer 404 (`/tag/.net-html-to-xps-conversion/` has a Redirects.json entry to the post); 64 post pages link to
them. Likely cause: the deploy upload skips folders whose name starts with a dot (to confirm on the bucket). Also
confirms **Redirects.json applies live on this blog** (Facts table "to confirm" settled).

## Fix batch 3a: tags, categories, small fixes (26 Nov 2026; pushed 8fc184e4..bb1da4d8, waits for deploy)

Shoaib Khan: merge dot tags into existing tags where possible ("dotnet" otherwise); then found `c#` tags
(`/tag/c#-ai-summarization/` cut at `#`) and asked to check other characters; tags are never translated (confirmed:
translation agent `translatable_fields`). One commit per fix type; each English change ships with all its
translations (checked per commit: no English file changed without all its translations, so nothing is queued).

| Commit | Fix | Files |
|---|---|---|
| 4fca7cac | `.NET rewriter SDK` → existing `document rewriting` (shared with the other rewriter post) | 19 |
| 2ce59c6d | `.NET HTML to XPS conversion` removed (the post already has `html to xps conversion`) | 19 |
| 8864154b | `.NET html to pdf converter` → existing `html to pdf converter` | 19 |
| bef704c7 | llms.txt / robots.txt served `text/plain; charset=utf-8` (`deployment.matchers`, as F22 on blog.conholdate.cloud) | config |
| bd47f594 | "Home" label in each language (`params.label.text`, words as blog.conholdate.com + uk, zh-hant) | config |
| 385873d2 | translated keys → `tags` / `categories` (`теги`, `категории`, `etiketler`, `برچسب‌ها`, `دسته‌ها`, `catégories :`, `categorias`) | 25 |
| f8649f45 | escaped `\"…\"` in tags and categories (also mismatched `\"x"`, curly `\"x\”`, run-together `x\" - \"y` split) | 162 |
| 8b0ec070 | `c#` → `csharp` in tags (59 tags, 17 posts; no existing `csharp`/`c-sharp` tag to merge into) | 323 |
| 93ea772d | translation tags = English tags (29 posts: translated or partly translated by the 2025 pipeline) | 485 |
| bb1da4d8 | translation categories = English (translated or missing) | 93 |

Tool: `scripts/ops/taxonomy_fix.py` (modes `--keys`, `--escaped`, `--hash`, `--tags`, `--categories`; dry run by
default; only the tags/categories lines change, each file re-parsed and compared; queued translations skipped and
listed). Its first runs had three bugs, all caught by its own re-parse checks or by Shoaib Khan before any push:
block-list detection ran into the next key (refused 58 files), mismatched/curly escapes left `"\"word to html
csharp\""` (seen by Shoaib Khan), a translated-only `categorias:` got a second `categories:` key (now renamed first;
French `catégories :` has a space before the colon). Commits rebuilt from bd47f594 each time (all local).

**New checks (AUD-3), so every blog is scanned for these:** `url_part_unsafe` (tag, category or post url with a leading
dot, `#`, backslash or quotes) and `translation_taxonomy_differs` (translation tags/categories not the English ones,
translated key names); structure step fixed to skip tag pages that 404 or redirect. Dry run: blog.groupdocs.cloud 0
after the commits; blog.conholdate.cloud 0; **blog.conholdate.com 3,691** (2,821 `#` tags, 837 tag lists, 33 escaped;
register, not fixed now). The waiting blogs get them at their scans. Check sheet F15 updated, F16 added; playbook
rows 26, 27.

Build check before the push (Hugo 0.101, 8fc184e4 vs bb1da4d8): each of the 10 commits builds; post pages 11,155 before and after; removed only tag (3,732) and category (108) pages with broken or translated slugs; added 4,392 tag pages (each language's version of the English tags, noindex); no tag slug with a leading dot, # or backslash. Pushed with Shoaib Khan's approval 26 Nov. After deploy: live check (dot/# tag links gone, /tag/document-rewriting/, llms.txt charset, Home label), agent-fixes rows, rescan.

**Deployed and verified live 26 Nov:** 15 of 16 checks pass (scratch `live_b3.py`): no `.net-` tag link on the posts (en, fr, ja), /tag/document-rewriting/ lists both rewriter posts, /tag/csharp-ai-summarization/ 200 and no tag link with `#`, no tag/category link with a backslash or quote on ru/id/fr/zh-hant translations, zh-hant Parser category page lists its posts, Home label ホーム/Accueil/Головна/首頁. **Open:** llms.txt still `text/plain` without charset: `hugo deploy` re-uploads only changed files and llms.txt did not change; it takes the header with the next post (or one `hugo deploy --force`). 8 agent-fixes rows. Quick rescan (links, repo, structure): new checks 0, health 82, 26 issue types; snapshot 2026-11-26-3.

## llms.txt: most read first (26 Nov 2026, suggested by Shoaib Khan)

Search Console: the 30 most-clicked pages earn 52% of clicks and none was among the newest 100 that llms.txt listed. 3 months (25 Aug - 23 Nov, 2,129 clicks): blog-wide post #10 34 clicks, #30 9, #50 5, #100 3; posts with >= 3 clicks per language fa 29, ru 20, en 13, others 0-11. Shoaib Khan chose **30 most read + 70 newest** (50/50 considered: slots 31-50 would be 1-2 click posts). Blog commit 7a311dc1 (deployed and verified live 26 Nov: 30 + 70 on en, ru, fa; llms.txt now `text/plain; charset=utf-8`): `data/llms_popular.json` (scripts/ops/llms_popular.py --top 30) + template. Build check: 30 + 70 in every language, no URL twice, fallback to 100 newest without the data file, no other file changes. **Monthly refresh as an approved commit (Shoaib Khan).** Next refresh: around 26 Dec 2026.

## Fix batch 3: content in current translations (26 Nov 2026; pushed 27 Nov c8b0065c..4b6eda6a, waits for deploy)

Before the push the translation agent had already retranslated 5 of the 6 ISSUE rows (ods-to-xlsx, csv-to-pdf, three Korean files; 98469792..aa380e42) plus the new PowerPoint post: our 12 commits were rebased on them (one conflict, pdf-to-html-in-csharp ko: kept the retranslation). The 36 new translation files pass all our checks (fences, escapes, covers, tags, categories). Rebased HEAD builds (100,923 pages). Commit ids below are before the rebase.

**Deployed and verified live 27 Nov:** 9 of 9 (scratch `live_b3c.py`): llms.txt Last updated 2026-11-26, ar cover shown, ja title without `\"`, category links, ja html-to-pdf sentence ends without the remainder, csv-to-jpg text no longer in code blocks, 2018 post caption outside / sample inside code, de word-to-pdf sentence outside code. 12 agent-fixes rows. Quick rescan, snapshot **2026-11-27**: health 82 → **83**, issue types 26 → **22**, open items 9,091 → **7,729** (1,423 fixed). Left: `code_fence_misplaced` 61 (translations waiting for retranslation: csv-to-jpg, json-to-html), `link_broken` 17 (queued csv-json translations). **Our audit corrected:** `llms_txt_outdated` counted all links; with "Most read" first it now checks only the "## Newest" section (29 false items, dropped before publishing). **Translation agent bug (for Shoaib Khan):** the new ko retranslation of convert-doc-to-pdf-with-nodejs links the home page `https://blog.groupdocs.cloud/` unlocalized (should be `/ko/`); the agent localizes post links but not the home URL.

One commit per fix type; queued translations skipped (they get the fix with their retranslation); every English change
ships with all its current translations.

| Commit | Fix | Files |
|---|---|---|
| 56f7f115 | llms.txt "Last updated" = later of newest post and most-read list (`_updated` in the data file; asked by Shoaib Khan) | 2 |
| adf8ba24 | `\"…\"` values unwrapped (title, seoTitle, description, summary, cover alt/caption; `capa:` blocks too) | 488 |
| ece18216 | cover image restored (flat cover block indented; `capa:` → `cover:`; キャプション, légende, legenda → caption) | 220 |
| 2fec2a06 | `/category/conversion/` (404; /ja/ via a Redirects.json entry) → `/categories/groupdocs.conversion-cloud-product-family/` | 494 links |
| b5d1269a | dated `/2023/02/10/convert-html-to-markdown-…` → current URL | 19 links |
| 26bf6994 | damaged, mistyped (`-in-Java-`, `-USE-rest-api-`), doubled-language (`/ar/ar/`) links | 16 links |
| dbad1988 | wrong-language links in extract-images-from-word-using-csharp translations | 72 links |
| 57e7080f | broken-off URL remainders after links (` -API/)`, ` -파이썬/)`, `/)`; found by Shoaib Khan in review of 26bf6994) | 13 lines |
| 42747fa4 | generator's stray fence before `<!--[CODE_SNIPPET_END]-->` (json-to-html-php, csv-to-jpg-python, ods-to-xlsx translations) | 32 |
| 0ffba0cb | 2018 Viewer Cloud release post: closing fence glued to a caption + a stray fence | 19 |
| 720532a3 | closing fences that swallowed the next sentence (``` Bitte befolgen…) | 20 |
| 1f27615d | empty extra code block in convert-excel-to-csv-in-csharp translations | 18 |

Findings while fixing (all now checks or rules):
- **Snippet markers** `<!--[CODE_SNIPPET_START/END]-->` (post generator; another generator writes `COMPLETE_CODE_SNIPPET`)
  are HTML comments, invisible on the page; they stay. The generator also writes a bare ``` before the END marker, which
  opened a new block: live, the marker and the explanation after every snippet showed inside a code block (csv-to-jpg:
  5 times). Report to the generator's developer. The translation agent knows the markers and keeps fence counts on purpose
  (`_code_fence_count_mismatched`), so it copies the stray fence into every language.
- **Old translation pipeline damage:** fences added or merged in translations: closing fence joined to the next sentence (78),
  empty extra blocks (18), extra fences that put a real ```` ```python ```` in closing position. Gist embeds inlined as code
  are a separate, harmless convention (6,424 translations with more fences than English for that reason only).
- **Split URLs:** an older translation run split links; the tail landed after the sentence (some tails translated: -파이썬, -piton).
- **Our mistakes, caught:** the damaged-link fix left the remainders (Shoaib Khan); the first remainder clean-up swallowed
  sentence endings (caught before commit); `fm_cover_repair.py` false alarms (leading spaces, `legenda`, `capa:` in escaped
  mode) fixed in the tool; the cut-off check flagged a 2015 letter ending "Kind regards, The GroupDocs Team" (sign-offs now ok).
- **Not fixed here:** French link to convert-jpg-to-pdf (waits for that post's own-slug URL, `translated_url_mismatch`);
  Turkish caption `C#"da` (should be an apostrophe, minor); the API secret (waits for key rotation).

**Retranslation (Shoaib Khan offered):** `reports/groupdocs.cloud/retranslate-candidates.csv`: 32 current translations in 6 posts
ISSUE rows added by Shoaib Khan 26 Nov (code blocks damaged: csv-to-pdf-java 11, csv-to-jpg-python 14, ods-to-xlsx-php 4, three Korean files);
7 more (json-to-html-php fa/id/zh-hant, csv-to-jpg-python fa/it/ja/ru) are queued by the 42747fa4 English change.

**New checks:** `code_fence_misplaced` (stray / glued / empty-block fences, unclosed block in a translation),
`link_split_remainder`; `post_body_cut_off` accepts sign-offs. Dry run: blog.groupdocs.cloud 0 left except the 39 translations
for retranslation; blog.conholdate.cloud 0; blog.conholdate.com 23 (22 translations with an unclosed block, 1 stray).

## Fix batch 3b: small fixes and the API key (27 Nov 2026; pushed ec990f7b..0ab25512, deployed and verified live)

**Live 27 Nov:** old French URL (with and without slash) 301 → new French URL 200, French watermark post links it; /feed and /feed/ 301 → /index.xml; removed junk keys 404 (/wp-admin/post.php, /profile); kept newsletter key 301 → its post; combine-pdf shows YOUR_CLIENT_SECRET, no literal; de excel-to-pdf without clientSecret1 value; ko home link /ko/; tr caption C#'da. 5 agent-fixes rows (39). Quick rescan, snapshot 2026-11-27-2: health 83, issue types 22 → **18** (redirect junk, URL mismatch, wrong-language, missing-translation links closed), open items 7,747 (new check post_secret_literal counts the 90 lines in the 36 queued translations; code_fence_misplaced 65 waits for retranslation).

| Commit | Fix |
|---|---|
| b9868988 | API client id/secret → `YOUR_CLIENT_ID` / `YOUR_CLIENT_SECRET` (Shoaib Khan: "replace it everywhere"): 2 English cURL examples + their translations, 1,494 translation files with inlined gist code (1,496 files, 84 posts) |
| 6ec2ca43 | the same secret under `clientSecret1` (found by Shoaib Khan; my first pattern needed the name to end right before the value): 270 translation files, 16 posts |
| d1248dcf | French convert-jpg-to-pdf-csharp moved to the English slug; Redirects.json 301 from the old French URL (with and without slash) |
| 5e9fd1d1 | Turkish caption `C#"da` → `C#'da` |
| 37e50596 | Korean doc-to-pdf-nodejs: home link → `/ko/` (translation agent localizes post links but not the home URL) |

- **The key is also in the public gists** the English posts embed (account `groupdocs-cloud-gists`): only rotating the key and
  editing the gists (their owner) removes it. One client id, 4 secret values. 36 queued translations of
  display-word-document-in-html-page-using-php and combine-pdf-files-using-pdf-file-merger still hold it until their retranslation.
- **New check `post_secret_literal`** (credential-like name + 32-hex or UUID): blog.groupdocs.cloud 90 items in the 36 queued files;
  blog.conholdate.cloud and blog.conholdate.com 0.
- **Redirects.json junk (list for Shoaib Khan, `reports/groupdocs.cloud/redirects-junk-2026-11-27.csv`):** remove 45 keys with
  the host (never match), 9 home-page soft 404s, 6 double-slash/spam; retarget `/feed`, `/feed/` → `/index.xml`; keep 12 real 2017
  newsletter URLs (en dash in the slug, targets 200), added to the tenant keep-list. Approved by Shoaib Khan, commit 0ab25512 (507 -> 447 entries). Build check: all 6 commits build; only the French page moved.
- **Notes sent material:** generator stray fence (3 URLs + fix commit dee72c63); U+2011 from both the optimizer (zip-to-jpg,
  excel-to-pdf-ruby, jpg-to-svg-java, gif-to-pdf-java) and the post generator (rewriter ASP.NET Core 26, modify-txt-java 23).

## Fix batch 4: copied search titles (27 Nov 2026; 6eb6ea7e and 12d5c853 deployed and verified live)

**Live 27 Nov:** 10 of 10 titles right (6 tutorials in en/fr/de/ja/zh-hant, December 2014 and Nov 2018 newsletters with their own titles, merge-pdf-files-using-csharp kept its own). 2 agent-fixes rows (41). Full rescan, snapshot 2026-11-27-3: `text_topic_mismatch` (onpage-0004) **resolved**: the copied-title pages are gone from it; the one page left, convert-word-to-pdf-online-for-free ("DOC" in the title, "Word" in the H1: DOC is the Word format), is a reviewed false positive now in the tenant `audit.text.ignore`. **Health 83 → 87** (on-page 93 → 97), issue types 17, open items 7,660. Left: `link_broken` 10 points (17 links in the queued csv-json translations, weighted at the 25% floor).

- **12d5c853 (Shoaib Khan: "you just removed seo title, no fixes"):** the 49 posts had 0 clicks / 293 impressions in 3 months; ~43 are 2013-2019 newsletters and announcements (own title kept), 6 tutorials with impressions got a written seoTitle in English and all 18 languages (114 files, keyword first, ≤ 70 wide, each language using its own title's terms): sign-documents-node.js, rearrange-pdf-pages-node.js, parse-word-node.js, merge-different-types-python, edit-word-excel-ppt, parse-documents-extract-data. Build checked; rendered <title> confirmed in en/de/ja/ar.

- **6eb6ea7e:** 49 English posts carried another post's seoTitle (24 duplicate groups; the post whose own title is closest
  kept it). Removed in English and all 18 translations each (931 files, one commit, nothing queued); the theme's <title>
  falls back to the page's own title (already translated). Examples: merge-documents-of-different-types-python as "Sign PDF
  with Stamp … Node.js", rearrange-pdf-pages as "Edit Documents using REST API in PHP", 2014-15 newsletters as "Enhance Your
  C# / ASP.NET App with the Electronic Signature…", Node.js SDK posts as "…for Ruby", May/June 2017 newsletters as "March
  2017". 12 of the 49 own titles are longer than 70 characters (minor). Resolves `text_topic_mismatch` (5 points) at the next
  crawl and text check.
- **New check `post_seo_title_copied`:** 49 on the commit before the fix, 0 after; blog.conholdate.cloud and
  blog.conholdate.com 0.
- **Translation agent:** home-link fix verified (4886783, tests pass); handoff for the code-block bug:
  `docs/handoffs/translation-agent-code-blocks.md`.

## Fix batch 5: conflict markers and the last key copies (27 Nov 2026; deployed and verified live)

**Live 27 Nov:** no conflict markers on the de, id, tr, uk csv-to-jpg pages; placeholders and no key on en/fr combine-pdf, ja display-word-in-php, de excel-to-pdf. 2 agent-fixes rows (43). Quick rescan, snapshot 2026-11-27-4: health 87, issue types 16, open items 7,550; `post_secret_literal` resolved.

- **18b29302:** the translation agent's retranslation ec990f7b committed unresolved stash conflicts into 4 csv-to-jpg translations (de, id, tr, uk), shown as text on the live pages; each hunk resolved to the side matching the English. New check `post_merge_conflict`; second agent bug in `docs/handoffs/translation-agent-code-blocks.md`.
- **cef75257:** API key replaced in the last 36 queued translation files (display-word-document-in-php, combine-pdf); no file in the repo holds it. 2 ISSUE rows for Shoaib Khan (clipboard) keep their retranslation queued.
- csv-to-jpg (18 translations) and json-to-html (3) keep agent-split code blocks (and translated code comments) until the agent fix and a retranslation; a rebuild from the English is not safe because the comments were translated.
- Score after these: ~87 (both fixes in the 0.4-point "post files" group); 10 points left = 17 broken links in the queued csv-json translations (→ ~97 after its retranslation).

## Retranslation on the fixed agent (28 Nov 2026; Shoaib Khan: "urgent ones are translated")

- **Translation agent fixed (27 Nov):** a22f921 "Keep code blocks out of the LLM and check them before writing" (bug 1)
  and 6a9002c "Sync translations with reset and write-back; never commit conflict markers" (bug 2); then ad8c191
  (queue_add lists all languages, queue_edit.py), a2578f1 (open items note).
- **Retranslations (27 Nov 22:59, run on the fixed agent):** cb0be8db csv-to-jpg (18 files), 08b4d91f json-to-html
  (fa, id, zh-hant), fbaec3b8 combine-pdf (15). Checked file by file against the English: identical fence lines and
  identical code in every block, no conflict markers, no key (the 2 ISSUE rows were done).
- **Quick rescan 28 Nov (link run 57, repo run 58), snapshot 2026-11-28:** health **87 → 88**, issue types 16 → 15
  (`code_fence_misplaced` resolved), open items 7,550 → 7,410.
- **Left:** `link_broken` 17 = convert-csv-to-json-or-json-to-csv-programmatically-in-csharp, one link in each of 17
  translations (still queued, not among the urgent ones); its retranslation closes the finding (~10 points, health
  ~98). 61 superseded run files pruned (page unchanged apart from the new history entry). Not deployed yet: the 36
  files go live with the next deploy (repo checks read the repo).

## csv-json retranslated: broken links gone (28 Nov 2026, afternoon)

- Translation agent 08:36 (pushed after the morning scan pulled): 17cd3cf0 csv-json (18), 12de5e7a combine-pdf (3),
  2d9c2719 display-word-in-php (15): all 36 clean (code identical to the English, no markers, no key); live with
  the feed deploy.
- Quick rescan (link run 59, repo run 60), snapshot 2026-11-28-3 (live page archived first as 2026-11-28-2):
  health **88 → 93**, issue types 15 → 14 (`link_broken` resolved), open items 7,410 → 7,353.
- Left: 5.0 points = `link_differs_from_original`, one line: the related-article list of
  add-watermark-to-word-in-java in all 18 translations still names the C# watermark post (English changed it to
  "Convert Text to Image in Java" later). Valid links, low value; the 25% minimum share of link findings makes it
  weigh 5. Rest ~2.4 = lengths, H1, typo (improvable).
- **Fix c7ed9524 (deployed, verified live 28 Nov; agent-fixes row 46):** the list line and its reference in the 18 translations now use
  the target post's own translated title and localized link (all 18 answer 200); 2 lines per file, English unchanged
  (no retranslation queued). Live: de, ja, ar, zh-hant link the new post, old link gone. Rescan, snapshot 2026-11-28-5 (live archived as -4): **health 97**, 13 issue types, 7,335 open items; all areas 98–100. Left ~3 points: lengths, missing H1, one typo, 84 untranslated titles (improvable or tiny).

## Tag feeds and junk URLs (28 Nov 2026; Shoaib Khan: "cover such dumb urls … from earlier translations")

- **Shoaib Khan's example** `/ar/tag/استخراج-النص-من-ملف-xml/index.xml`: a real URL once, built by Hugo's default
  (every tag page gets an RSS feed) from a tag the 2023 translations translated into Arabic. Batch 3a removed the
  translated tags, so the tag page and its feed answer 404 now. Not in Search Console (no impressions).
- **Search Console, 16 months:** 398 junk URLs (219 tag names with `\`/`"`, 179 translated tag names; 113 clicks,
  6,087 impressions): **all 404** live. No redirects (RED-1; tag pages are noindex anyway). 18 more matches were real
  2017 newsletter posts with an en dash (`–`) in the slug: listed in the sitemap, not junk (the check skips them).
- **Fix 9ba456d8 + 0f95b95d (section feed, a copy of the home feed), deployed and verified live 28 Nov:** `config.yml` outputs `section: [HTML, RSS]`,
  `taxonomy: [HTML]`, `term: [HTML]` (`section` was written as `[HTML, RSS]`, the default). Build diff (Hugo 0.101): 172,523 → 129,301 files, `index.xml` 43,260 → 38
  (home + section feeds), **0 pages added**, HTML changes only the removed `<link rel=alternate … rss>` on tag pages
  (2 post pages differ only in the minified form of an SVG icon path, same drawing). Deploy has
  `--maxDeletes -1`, so S3 drops the old feeds. Live check after deploy: `/tag/merge-pdf/index.xml` 404,
  `/index.xml` 200, no rss `<link>` on a tag page. Correction 28 Nov: there are no per-product feeds (`/conversion/index.xml` is 404); the only section feed `/groupdocs.cloud/index.xml` copies the home feed.
- **New checks (structure step):** `taxonomy_feeds_built` (config outputs) and `url_junk_served` (Search Console junk
  URLs, minus sitemap URLs, fetched live; 200 = finding). First run here: 0 / 0 (repo already has the fix; all junk
  404). A first version flagged the 18 newsletter posts: deleted from the store unpublished, check fixed.
  Dry run on fixed blogs: blog.conholdate.com 22 translated tag pages answer 200 + feeds built (fix b4e1cf38, verified live 28 Nov);
  blog.conholdate.cloud flagged wrongly (its pre-0.73 `taxonomyTerm` config already had no tag feeds; check fixed).

## Health 83: what is left (27 Nov 2026, Shoaib Khan asked)

Points lost (scorecard on the open findings): `link_broken` 10.0 (only 17 links, all in the queued csv-json translations,
but link findings weigh at least 25% of the site), `text_topic_mismatch` 5.0 (seoTitles copied from other posts, e.g.
rearrange-pdf-pages-node-js titled "Edit Documents using REST API in PHP", merge-documents-of-different-types-python titled
"Sign PDF with Stamp … Node.js" in every language: real, fix next), description/title length and missing H1 on sampled pages
1.7 together (improvable, capped), code fences 0.4, untranslated title 0.2. Queue tab: 7 open rows, all OUTDATED Low (the
batch 1 posts and zip-to-jpg); the 6 ISSUE rows are done. **Translation agent bug found:** the csv-to-jpg retranslation
(ec990f7b) split code blocks at blank lines (register).

## Post generator review (24 Nov 2026, SK: suggestions for the generator's developer)

63 English posts added by the post generator in 2026 (58 still present at 58f52465; 5 removed: 3 copies in a
`barcode/` folder, and the 2 duplicate-URL copies, removed 24 Nov by 3568e0a3 "removed duplicate posts"). Most
are "Auto-merge" commits (no human review). Scratch scripts: `gen_items.py`, `gen_content.py`, `overlap.py`.

| Finding | Posts |
|---|---|
| Unclosed code block cuts the post off (`post_body_cut_off`) | 2 (2026-07-08 json-to-html php, 2026-08-24 csv-to-jpg python; the second also has an H1 in the body) |
| Same topic and language as an older post (cannibalization) | word/docx-to-html python ×3 (2022, 2026-07-15, 2026-10-30); compare-excel C# (2025-09-19 / 2026-09-21); extract-images-from-pdf C# (2025-09-24 / 2026-10-12) and Java (2023 / 2026-10-02) |
| `seoTitle` = `title` (no separate search title) | 58 of 58 |
| One-post tags (thin tag pages ×19 languages) | 122 of 172 tags |
| U+2011 hyphens | 57 of 58 posts, 558 chars (70 in front matter, 19 in code comments): the generator writes them too, not only the optimizer |
| Template fill bug "learn how to perform how to convert…" | 1 (2026-11-23 powerpoint-to-images) |
| "pricing page" link goes to the temporary-license page | 4 |
| Squashed slug words (`stepbystep`, `groupdocsrewriter`, `groupdocseditor`, `aspnet`); titles 65/72 chars | 2 (2026-11-11 posts) |
| Boilerplate note paragraph identical in 56 posts | 56 |
| `faqs` / `steps` front matter not used by the theme (no FAQPage/HowTo JSON-LD; FAQs render as body text) | all |

Fine: descriptions 120–160 in all, cover files present, 600–1,200 words, URL = `/<section>/<slug>/`, no literal keys.

## Traffic decline analysis (24 Nov 2026, SK: "check the June drop first", "check bulk changes")

Search Console, both .cloud blogs (blog.aspose.cloud in brackets):

| Question | Answer |
|---|---|
| When was the June drop? | **27 May 2026**, the same day on both blogs: daily clicks ~85 → ~30 (≈50 → ~22), impressions about flat. blog.groupdocs.com did not drop (holiday dip, back on 1 June) |
| Cause | **Iran**: 838 of 1,285 clicks (65%) in 13–26 May came from Iran (aspose.cloud 367 of 647, 57%), mostly Persian "free online" posts. Iran clicks 1,501 (May) → 352 (June) → ~100/month since; also 2 clicks in March 2026. External (likely Iranian internet restrictions), not a site change |
| Repo changes 15–30 May | groupdocs.cloud: **none**; aspose.cloud: only generated posts added/removed |
| Long decline (Sep 2025 → Jan 2026) | non-Iran clicks 3,378 → 1,306 (−61%), all countries. English pages Sep 2025 819 clicks / 73,036 impr → Oct 2026 84 / 16,916. Top page `/conversion/zip-to-jpg-online/` 486 → 45 clicks (Sep → Jan), position 4.9 → 8.8, CTR halved at the same position: gradual, no single event |
| Bulk changes since Jul 2025 | hi + cs removed from config (72ef0aea, 10 Oct 2025): 7 clicks in Sep 2025, not the cause; aspose.cloud `env: staging` in config.yml (d3ab50758b, 13 Feb 2026) reverted next commit, live robots `index, follow`; Redirects.json invalid 31 Oct 2025 – 6 Jan 2026 (85091a17 fixed): overlaps the decline, **unproven** (whether this blog reads Redirects.json live is still to confirm); no bulk English edits (max 31 files/month, Nayyer link fixes, Farhan optimizer Oct–Nov 2026) |
| Generated posts | 58 posts × ~19 languages: **31 clicks, 2,803 impressions** (1 Aug – 20 Nov 2026) |

Strategy given to SK for the generator's developer: slow generation, refresh what earned traffic (online-tool intent, translated pages), check indexing of generated posts, measure per batch.

## Plan (same order as blog.conholdate.com; SK's rules apply)

1. **Full scan with all checks** (`caffeinate -i .venv/bin/python scripts/run_cycle.py groupdocs.cloud`, ~8 min; it
   pulls the clone first): first run of the 18–19 Nov checks here (`post_front_matter_markup`,
   `translation_text_garbled`, `post_cover_lost`, `post_front_matter_escaped`, `post_body_cut_off`,
   `post_raw_html_dropped`, `link_differs_from_original`, shortcodes). Archive the live report page before the
   snapshot. Record every number here.
2. **Queue report** (`scripts/ops/translation_queue_report.py --tenant groupdocs.cloud`, 15 s): queued
   translations by English change size and author, English issues of fully queued posts, optimizer cuts mid-post,
   check-sheet by-hand items (half-translated titles, translated keys, missing cover files, tag lists).
   **English body check** on posts with queued translations (`scripts/ops/english_body_check.py --tenant
   groupdocs.cloud`), review every finding in context (CSV `review` column).
3. Show SK the findings by type with samples; propose fixes per batch, **English first** for queued posts (TR-10),
   current translations only otherwise (TR-9), ISSUE rows where a fix drops a needed retranslation; every item a
   fix leaves to retranslation goes to `reports/groupdocs.cloud/after-retranslation.csv` (TR-11).
4. Carry over the proven fixes: playbook "Fix catalogue" rows 1–24 (template: head order, x-default, tag/search/
   archives noindex, section page noindex, llms.txt at build, menu ids, language names, RTL; content: links,
   front matter, titles, covers, cut posts). Check sheet: `docs/check-sheet.md` (also `/check-sheet/` on the site).
5. Each blog push needs SK's approval; build-diff template changes with Hugo 0.101; verify live after SK's deploy;
   agent-fixes rows; rescan and snapshot.

## QA host noindex (11 Dec 2026)

blog-qa.groupdocs.cloud answered `index, follow` (found by the Hosting check; Shoaib Khan: fix urgently). Fixed in the blog repo
(QA build reads params `env: staging`, `noIndex: true` from config-staging.yml; head.html writes `noindex, nofollow`
for them), pushed by Shoaib Khan, QA workflow run by the agent; **verified 11 Dec: 64 of 64 sampled QA pages noindex,
nofollow**, production unchanged. Infra asked for an `X-Robots-Tag: noindex, nofollow` header on every QA host as well.

## Scan 14 Dec 2026 (first after the Ceph move)

- Health 97 → **97**; issue types 12 → 16; open items 7,251 → 9,404; 0 fixed. Snapshot 2026-12-14-2.
- Counted for the first time (old problems, not new damage): `post_url_no_trailing_slash` 2,013, `link_date_url` 114,
  `link_no_trailing_slash` 19, `post_url_not_english` 7.
- **No-slash URLs** (`slash_redirect_temporary`): since the Ceph move they answer 200 without a redirect (AWS: 302).
  The check first closed the issue by mistake; it now counts a plain 200 too (3834d48) and the issue is open again.
  Canonical checked on one page: correct. Fix = server 301 (infra message, point 4).

## Scan 22 Dec 2026

Five blogs scanned in parallel 22 Dec (`scripts/ops/scan_parallel.sh`; blog.aspose.com left out, Shoaib Khan); live pages archived first (`scripts/ops/archive_live.py`), snapshot "Full scan 22 Dec (five blogs in parallel)".

- Health 97 → **91**; issue types 16 → 21; open items 9,404 → 10,897. No regression: the drop is the six checks of 16 Dec
  counting here for the first time: `social_image_broken` 2,522 pages, `post_tag_untidy` 1,197, `post_faq_damaged` 256,
  `post_front_matter_key_twice` 38, `translation_mixed_script` 1.
- `social_image_broken` is real: og:image / twitter:image point to `/images/<file>` at the site root (404), the theme fault fixed on blog.aspose.cloud 16 Dec (d5d5404ad2, layouts/partials/cover_url.html): same fix here, in its round.
- Speed: Google's test failed twice on /ar/archives/ and /fr/page/2/ (FAILED_DOCUMENT_REQUEST, both `noindex`), which
  cost about 10 points as `lab_load_failed`. Both answered 200 in 1–2 s; a rerun of the speed audit passed. The finding
  was deleted from the store (temporary glitch, not a fix) and the superseded runs removed before the snapshot.
