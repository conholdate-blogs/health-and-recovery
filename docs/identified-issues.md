# Identified issues (register)

Everything found and not yet fixed or not yet in a report, per blog, so nothing is lost (SK, 2026-11-12: "note all
identified issues"). Counts from the 12 Nov dry runs of the repo checks (exact, every file) unless a date says
otherwise. When a blog is scanned, its report and Issue log take over; tick the row here with the scan date.

## All blogs: old date-based URLs (SK, 13 Nov 2026: "these are bugs, replace all date-based URLs"; plan, start Monday)

Old WordPress URLs look like `/2021/12/16/slug/` (sometimes with a language prefix). Counted 13 Nov (repo, every file):

| Where | blog.aspose.com | blog.groupdocs.com | blog.conholdate.com | blog.aspose.cloud | blog.groupdocs.cloud | blog.conholdate.cloud | Action |
|---|---|---|---|---|---|---|---|
| 1. Links inside posts to a date URL | 18,120 in 9,692 files | 156 in 21 | 0 | 391 in 254 | 272 in 119 | 0 | **Replace** each with the post's current URL (localized when the translation exists) |
| 2. Posts whose own `url:` is a date URL | 41 | 0 | 0 | 4 | 0 | 0 | **Change** to the English slug URL; translations follow; one redirect old → new each (rule RED-1) |
| 3. Redirects.json keys for old date URLs | 15,934 | 2,638 | 1,311 | 943 | 344 | 0 | **Keep** (they catch old links from other sites and search results); only fix keys whose target 404s or chains |

Recount 4 Dec 2026 (repo): links to dated URLs: blog.aspose.com 20,986 in 11,139 files, blog.groupdocs.com 314,
blog.groupdocs.cloud 114, blog.aspose.cloud 0 (fixed 4 Dec); posts with a dated `url:` blog.aspose.com 2,
blog.aspose.cloud 4 (2 with Hugo aliases). Internal links without a trailing slash (302 first): blog.aspose.com 510,
blog.conholdate.com 416, blog.groupdocs.com 149, blog.groupdocs.cloud 67, blog.aspose.cloud 0 (fixed 4 Dec).
`url:` without a trailing slash: blog.conholdate.com 215, blog.groupdocs.cloud 105, blog.aspose.com 34,
blog.aspose.cloud 31: harmless (Hugo writes the slash in canonical, hreflang, sitemaps; checked live 4 Dec), tidy only.

Plan:
1. New exact checks so every fix counts: `link_date_url` (item per link, with the current URL as `fix`) and
   `post_url_dated` (item per post). Today such links count only as `link_redirected` / `link_broken`.
2. Fix list per blog from Redirects.json (date key → target) plus post `url`/aliases; links with no match listed
   for review (garbled slugs).
3. Scripted replacement, batch by batch with SK's approval, build diff + commit check per batch; blog.aspose.com
   last (18k links, live Redirects.json).
4. Translation agent: never write a date URL (it copies links from English, so fixing English first stops most).
5. Order with the rest: after B5/B10 on blog.conholdate.com (which has none of these), then blog.groupdocs.cloud →
   blog.aspose.cloud → blog.aspose.com; blog.groupdocs.com monitor only (report, no fix).

## blog.conholdate.cloud (health 100, 12 Nov)

| Issue | Count | State |
|---|---|---|
| Company menu bar missing on /zh-hant/ (`menu_id_invalid`) | 1 language | F17 fix 39f62ad: ✓ verified live 12 Nov |
| Java post translations: titles/descriptions too long (`post_title_length`, `post_description_length`) | 9 + 9 | F18 fix 98431b5: ✓ verified live 12 Nov |
| llms.txt calls the Java post "English only" | 1 | F19 fix 50ce0eb: ✓ verified live 12 Nov |
| No-slash URLs without a 301 (`slash_redirect_temporary`) | host, all five Ceph blogs | F16: AWS answered 302; on Ceph they answer 200 without a redirect (checked 14 Dec 2026). Fix at the server: infra message, point 4 |
| Translation agent writes over-long titles/descriptions | tool | agent commit 423a608 (length limits), pushed to GitHub |
| Tags: 27 tags, all with one post | 27 | SK: retag later (tag pages noindex meanwhile) |
| English H2s in translated post bodies (e.g. "Convert HTML to DOCX" on /ar/) | seen by hand | not a check yet (body text); for the translation agent |
| Header label "Home" in English on every language | site-wide | small config change (`params.label.text` per language); **still open 12 Dec** (config.yml has one `text: "Home"`; e.g. /ja/; fixed on the other three blogs) |
| llms.txt without charset=utf-8 (garbled in browsers) | header | F22: ✓ verified live 12 Nov (32f3330 + f83b80c) |
| llms.txt maintained by hand (goes stale as posts and translations land daily) | file | F20: ✓ verified live 12 Nov (generated at build); next: the other blogs |
| Translations without cover image / `\"…\"` values (`post_cover_lost`, `post_front_matter_escaped`) | 62 + 7 files | F23 fix 69e4ab9: ✓ verified live 19 Nov |

## blog.conholdate.com (next blog; plan B1–B6 in its log)

| Issue | Count |
|---|---|
| Junk URLs Google knows still answer 200 (`url_junk_served`, dry run 28 Nov): translated tag names in ru/vi/zh (e.g. `/ru/tag/обрезка-png-онлайн/`, 525 impressions, 0 clicks); 3 more redirect, 1 escaped 404 | 22 |
| Tag and category pages build RSS feeds (`taxonomy_feeds_built`, dry run 28 Nov; playbook row 30) | 43,783 tag/category + 18 section feeds; fix b4e1cf38: ✓ verified live 28 Nov |
| Stale translations: English rewritten by the Blog Optimization Agent (Mar 2026), translations kept old titles (`translation_stale`) | 3,638 |
| Post descriptions / titles out of range | 5,070 / 1,802 |
| Translations keeping English text (`post_text_untranslated`) | 198 |
| Section `_index.md` English only (`section_index_untranslated`) | 17 |
| Translated URLs not `/<lang>/<English url>/` (`translated_url_mismatch`, all French) | 15 |
| Junk redirect entries (`redirect_key_malformed`) | 15 |
| Wrong language names (`language_name_wrong`: ja 日本, ko 한국인, nl "Dutch", …) | 5 |
| RTL off (ar, fa) | 2 |
| Company menu in English on vi, th, tr (`menu_id_missing`) | 3 |
| No-slash 302 | host |
| Head bug: OG/Twitter/JSON-LD in `<body>`; no x-default; tag pages in sitemaps | template (B3, B4) |
| Links: wrong language 374, broken 81, damaged 54, missing translations 20 (11 Nov scan) | B5 |
| **Two URLs claimed by two posts each** (`/total/add-barcode-to-pdf-in-java/`, `/total/convert-html-to-image-java/`; 18 languages; one post of each pair never published) — found by hand 16 Nov | 2 URLs; the blog developer checks which post stays (SK, 16 Nov); check `post_url_duplicate` built 16 Nov |
| Body `# Title` H1 (2 posts × 18) + Arabic `# التثبيت #:`; tag typo "Image Extration API"; "Home" label and wrong menu names | S1–S3 ✓ verified live 16 Nov (f34e3da0); check `post_body_h1` built |
| Categories / Tags menu link to English `/categories/`, `/tags/` from every language | site-wide; small, not planned |
| Post-page label "Table of Contents" in English on translated posts (e.g. /ko/total/convert-html-to-bmp-in-java/; the theme has no `toc` string for these languages; seen 5 Dec in the announcement screenshots, still live 12 Dec) | site-wide; small theme i18n change; not a check yet |
| **Left for retranslation, per post:** `reports/conholdate.com/after-retranslation.csv` (122 posts, 982 items; checked by `translation_queue_report.py` after each translation run, rule TR-11) | waiting |
| **State 19 Nov (scan after deploy, health 87):** links wrong language 731 → 119 (rest in queued translations), broken 81 → 17 → 0 (638cf070 ✓ verified live 19 Nov, health 92), damaged 54 → 0; untranslated 198 → 71 (queued); garbled 11 → 4 (queued) | see log 19 Nov |
| Translations without cover image / `\"…\"` values | 424 / ~490: 238 + 306 files fixed in 3832d94d (✓ verified live 19 Nov); 186 / 187 queued left to retranslation |
| English posts with `**` in the description | 78 (not queued); `**` in 326 translations (nl, id in all 78), 1,000 without: fixing English + the 326 marks the 1,000 OUTDATED; waits for SK |
| English body check findings left (uncertain / minor) | 40 of 109 (CSV `review` column); for a later pass |
| Optimizer cut English posts (TD-5) | 3 restored in adc1337b (waits for push); tell the optimizer's owner |
| Translation tag lists differ from the English post (62 posts per language, 36 current; tag pages noindex) | low; fix with the tag clean-up (retag later) |
| **Dry run of the 26 Nov body checks:** `code_fence_misplaced` 23 (22 translations with an unclosed code block, 1 generator stray fence) | not fixed (one blog at a time); playbook row 28 |
| **Dry run of the 26 Nov checks (found on blog.groupdocs.cloud):** `url_part_unsafe` 2,821 tags with `#` (`c# …`: link cut at `#`, 404) + 33 with escaped quotes; `translation_taxonomy_differs` 837 translations (tags differ) | not fixed (one blog at a time); fix with `scripts/ops/taxonomy_fix.py` (`--escaped`, `--hash`, `--tags`, `--categories`) in a later round |
| Half-translated titles ("Convert LaTeX zu PDF in Java", "Convert PUB ke Word…", pl "Convert LaTeX do PDF") | not counted yet; candidate check, fix here |
| 26 posts (442 translations) behind small English changes (≤ 5 body lines or front matter) | fix here by translating the changed lines (rule TR-9); after the queue reset |
| 2 posts with outdated references (extract-text, webp; `link_differs_from_original` 34) | queued by 3f942379; or fix here (translate the missing headings / "See also") |

### Checks added 18–19 Nov, not yet run on the waiting blogs (rule: dry run only on the blog in work and fixed blogs)

`post_front_matter_markup`, `translation_text_garbled`, `post_cover_lost`, `post_front_matter_escaped`: the 2025 translation
pipeline also translated the other blogs, so expect the flat cover block and `\"…\"` values there; counted at each blog's next scan.
Also seen on blog.conholdate.com, no check yet: half-translated titles ("Convert LaTeX zu PDF in Java", id "Convert PUB ke Word…").

## blog.aspose.cloud (scan 16 Dec 2026, health 86; hand-found items added 22 Dec)

| Issue | Count |
|---|---|
| Two posts with the same URL (= 7 pairs × 22 × 2; authors asked 17 Dec, reply by 24 Dec; log "Duplicate URL pairs") | 308 |
| Code block marks in the wrong place | 214 |
| Links to the Merge JPEG post's old `/imaging/` address (moved to /pdf/ 16 Dec; work via 301) | 88 |
| Old Merge JPEG address in `data/llms_popular.json` (seed-ai-01) | 9 |
| Compress Excel post: new code only in tr (seed-content-02; ask the optimizer) | 21 files |
| fa PDF annotation post: English model line in the body (seed-content-01) | 1 |
| ru watermark post: "каждой листа" in two code comments (seed-onpage-01) | 1 |
| **Fixed locally 22 Dec (batch 8, waits for push):** the 7 pairs, 88 links, llms list, ru comments, fa line, French url | — |
| Share images 404 on conholdate.com / groupdocs.cloud / conholdate.cloud (fixed here 16 Dec) | 6,460 / 2,522 / 115 pages |
| Cover image never uploaded ("Turn Spreadsheets into Smart Work with AI"; Cells team) | 1 post, 22 files |
| French merge-excel post with its url under `/fa/` | 1 |
| Descriptions of replace-text-in-excel-csharp: most name "data conversion", the Arabic one TSV to CSV | 19 |
| Posts on the same subject sharing a search title | 10 |
| Translation tags that differ from English | 15 (queued) |
| Post descriptions / titles out of range | 5,430 / 2,476 |
| More than one H1 in the post body | 1,075 |
| URL without a slash answers 200 (infra message, point 4) | host |

## blog.groupdocs.cloud (next blog, 19 Nov; log: docs/blogs/blog.groupdocs.cloud.md)

| Issue | Count |
|---|---|
| **Company menu bar missing on /zh-hant/** (`groupdocscloud-zh-hant`; `groupdocscloud-zht` exists) | 1 language |
| Post descriptions / titles out of range | 3,870 / 2,390 |
| Stale translations | 234 |
| Translations keeping English text | 117 |
| Junk redirect entries | 63 |
| Section `_index.md` English only | 18 |
| Wrong language names | 5 |
| RTL off | 2 |
| Redirect target not https | 1 |
| Translated URL mismatch | 1 |
| No-slash 302 | host |
| Listing page 2+ `index, follow` with canonical → page 1 (playbook row 25; live 19 Nov; scan 1 showed it as `canonical_elsewhere` est. 922, real: page 2+ only) | all listings |
| **State 26 Nov:** the rows above (menu, section `_index`, language names, RTL, page 2+) fixed in batch 2 (✓ verified live 26 Nov, health 55 → 82) | done |
| **Found 26 Nov (Shoaib Khan + agent), deployed and verified live 26 Nov (llms.txt charset verified with 7a311dc1):** tag slugs starting with a dot (3 tags × 19 languages, 404 live), tags with `#` (`c# …`, 59 tags, 17 posts), escaped `\"…\"` tags and categories (10 posts), translated tags (29 posts) / categories (10 posts) / translated keys (`теги:`, `catégories :`, 25 files), llms.txt without `charset=utf-8`, "Home" label in English | 10 commits 4fca7cac … bb1da4d8; new checks `url_part_unsafe`, `translation_taxonomy_differs` |
| **Translation agent splits code blocks that contain blank lines** (27 Nov: ec990f7b retranslated csv-to-jpg-python; de line 95 got a closing ``` after the first code line, the rest of the code renders as text and a later fence puts prose into code; 32 fences vs English 28 in ar, de, es, fa, fr, id, it …). The English is correct. Retranslating code-heavy generator posts does not fix them until the agent handles blank lines inside code blocks | for Shoaib Khan (agent owner); csv-to-jpg translations: fix here or retranslate after the agent fix ✓ **Fixed in the agent (a22f921, 27 Nov); csv-to-jpg (18) and json-to-html (3) retranslated and clean 28 Nov.** |
| **Translation agent: home link not localized** (ko convert-doc-to-pdf-with-nodejs linked `https://blog.groupdocs.cloud/`) | ✓ fixed in the agent 4886783 (27 Nov), verified |
| Seen in passing, not fixed: `cover` sub-keys translated in some translations (`légende :`), part of `post_cover_lost` / batch 3 (`fm_cover_repair.py`) | batch 3 |
| **State 28 Nov: health 97.** Left (low value, fix only when a post is touched): lengths 3,637 / 2,194, body H1 1,156, stale translations 72, English titles in 84 translations, missing H1 on 19 sampled pages, 1 typo. Conflict markers, API key, broken links, related-article links: fixed and verified | open, low |

## blog.aspose.com

| Issue | Count |
|---|---|
| Company menu: Simplified Chinese bar on /zh-hant/ (`aspose-zh`; `aspose-zht` exists) | 1 language |
| Post titles / descriptions out of range | 12,288 / 11,788 |
| Stale translations | 7,391 |
| Translated URLs not `/<lang>/<English url>/` (375 own slug, 168 `zh-tw/` on zh-hant, …) | 608 |
| Translations keeping English text | 251 |
| Junk redirect entries (incl. 74 non-ASCII keys that do not redirect) | 121 |
| Post urls without a leading slash | 48 |
| Broken front matter | 32 |
| Section `_index.md` English only | 21 |
| Wrong language names | 8 |
| Redirects pointing at themselves | 4 |
| RTL off | 3 |
| Redirect targets not https | 2 |
| No-slash 302 | host |
| Listing page 2+ (`/p/N/`) `index, follow` with canonical → page 1 (playbook row 25; live 19 Nov) | all listings |
| Gist footer fix not ported (`{{ revealButtonHref }}` URLs); commit check not deployed | open from 3–10 Nov |

## blog.groupdocs.com (monitor only)

Not in the 12 Nov dry run (its repo has no `config.yml` at the expected place). Full scan 19 Nov (health 50, 39 issue
types): log [docs/blogs/blog.groupdocs.com.md](blogs/blog.groupdocs.com.md). **Tracked, never fixed by us** (SK, 19 Nov:
"we won't fix blog.groupdocs.com"), incl. the listing page 2+ canonical (playbook row 25).

## Our audit and site

- `url_part_unsafe` dot rule overstated on blog.groupdocs.com: `/tag/.net/` answers 301 → `/tag/net/` 200 there (22 Dec);
  test the rule live per host.

| Item | State |
|---|---|
| Indexed % via URL Inspection | later plan (SK) |
| English-H2-in-body check (translated bodies) | idea, not built |
| `/page/N/` classed as `post`, inflating sampled findings (19 Nov) | fixed in all six tenants (`paginated` template); counts correct from each blog's next crawl (groupdocs.com re-run 19 Nov: 2 pages) |
| Crawl sample English bias | addressed for small hosts (full crawl); big hosts use the rotating sample from the next scan |
| `post_body_cut_off` likely false positive: blog.groupdocs.com /annotation/how-to-annotate-pdf-in-csharp/ ends with a normal "Where to go next" list item (seen 5 Dec) | to review: allow a final list item that is a link line |
