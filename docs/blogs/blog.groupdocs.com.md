# blog.groupdocs.com

**Monitor only** (`fix_channel: none`, SK 2026-10-30): we find and track its issues; SK's team does not fix them and
no longer translates its posts. Tenant `groupdocs.com`, repo `/Users/Apple/Work/Aspose/GitHub/blog.groupdocs.com-PROD`.

## Scan 1 with all checks (19 Nov 2026, SK: "scan blog.groupdocs.com as well")

- Full `run_cycle.py` (26 min, link check 22 min); clone pulled to 4726a3d0. Runs: discovery 3, crawl audit 14 + 21,
  speed 16, AI 15, text 17, link 18, repo 19. Snapshot 2026-11-19-2 "Full scan 19 Nov, all checks (monitor only)";
  live page before it downloaded as 2026-11-19.
- **Health 69 → 50**, issue types 15 → 39 (24 new, all from checks added since 7 Nov; none of the 15 old ones
  resolved), open items 5,579 → 19,141. Areas: crawl 89 → 75, on-page 92, languages 83 → 78, AI 95, speed 100.
  Search: 8,511 clicks / 515k impressions (28 days to 16 Nov).
- Items fixed since the 3 Nov baseline: 241 (120 missing translations, 56 links to missing translations, 55 old-URL
  links, 10 broken links), by whoever edits the blog.

| Biggest open | Size |
|---|---|
| `<head>` ends early (Open Graph, Twitter, JSON-LD in `<body>`; same theme bug as blog.conholdate.cloud/.com) | 32 of 37 sampled pages; 6,122 clicks |
| Links to another language although a translation exists | 6,213 links |
| Post title / description length (repo) | 5,014 / 5,112 posts |
| Junk Redirects.json entries | 1,191 |
| Post bodies with their own H1 | 664 |
| Translations not a translation (garbled) | 137 |
| hreflang without x-default, no llms.txt | site-wide |
| Posts cut off mid-sentence | 37 |

## Audit correction (19 Nov)

- `/page/N/` matched the `post` URL template (`/<category>/<slug>/`), so the 2 sampled page-2 listings (tenant
  `audit.extra_urls`) were counted as posts and "Sitemap URLs canonicalize to a different URL" was scaled to 1,101
  pages. Real issue: page 2+ canonical → home page (2 pages, in no sitemap). Tenant gained a `paginated` template;
  crawl re-run as run 21 (2 pages). Health unchanged (25% minimum share).
- Same miscount on blog.groupdocs.cloud (922) and blog.aspose.cloud (1,125): the `paginated` template was added to
  all other tenants the same day (blog.aspose.com `/p/N/`); their counts correct at the next crawl. The blog fix
  (playbook row 25) is documented for every blog except this one: **SK, 19 Nov: "we won't fix blog.groupdocs.com"**.

## Scan 22 Dec 2026 (monitor only)

Five blogs scanned in parallel 22 Dec (`scripts/ops/scan_parallel.sh`; blog.aspose.com left out, Shoaib Khan); live pages archived first (`scripts/ops/archive_live.py`), snapshot "Full scan 22 Dec (five blogs in parallel)".

- Health 50 → **36**; issue types 39 → 45; open items 19,141 → 28,891 (first scan since 19 Nov; all checks since then count).
- New: `taxonomy_feeds_built` 40,724, `url_part_unsafe` 5,179, `post_tag_untidy` 1,713, `link_date_url` 201,
  `link_no_trailing_slash` 149, `code_fence_misplaced` 15, `translation_mixed_script` 2, `llms_txt_outdated` 1.
  Resolved: `llms_txt_missing` (the blog has an llms.txt now), `section_lists_home_posts`.
- **`url_part_unsafe` overstated here:** the 2,966 `.NET` tags link to `/tag/.net/`, which this host answers with 301 to
  `/tag/net/` (200); on Ceph blogs such a URL is a 404. Tags with `#` inside (`c#-image-annotation`) are really cut at
  the `#`. Audit fix to make: test the dot rule live per host (open item).
- **Audit bug found and fixed:** `post_cover_file_missing` flagged 4,023 covers written as a site path
  (`/annotation/<post>/images/x.png`, the bundle's own published copy, 200 live). `cover_file_missing` now resolves a path
  that starts with the post's URL in the post's folder (test added); the finding and its 4,023 ledger items were deleted
  (`scripts/ops/drop_false_items.py groupdocs.com post_cover_file_missing --go`), never published.
