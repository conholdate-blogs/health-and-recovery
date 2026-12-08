# Ceph migration and QA noindex (noted 8 Dec 2026)

Shoaib Khan, 8 Dec 2026: "we gradually need to move everything on Ceph"; analysis only so far. **blog.groupdocs.com
goes last, and only when Shoaib Khan explicitly confirms.** QA noindex: "we will handle it after migration".

## How the blogs are served (checked 8 Dec, GET/HEAD only)

- **Production, all six:** BunnyCDN (pull zone per blog) → Dynabic nginx in Kubernetes (`x-cluster: prod-02`) →
  **AWS S3** (`x-amz-id-2`, 16-character request ids, `NoSuchKey` on 404). Redirects (`/feed/` etc.) already come
  from the nginx layer, not Lambda@Edge.
- **Ceph:** `s3.dynabic.com`, buckets `blog-aspose-com`, `blog-groupdocs-com`, `blog-conholdate-com`,
  `blog-aspose-cloud`, `blog-groupdocs-cloud`, `blog-conholdate-cloud`; filled by parallel deploy workflows; serve
  nothing live yet. Ceph answers `server: Ceph Object Gateway`, `tx000…-default` request ids.
- **QA hosts** (`blog-qa.*`): same Bunny pull zone as their production host; Ceph QA (`s3-qa.dynabic.com`,
  `qa-blog-*` buckets) except blog-qa.groupdocs.com (AWS S3).
- The switch itself = infra points the nginx layer at the Ceph bucket (plus nginx-redirector rules per host; see
  `Blog & Downloads Team/Change Requests/2026-07-Ceph-Redirection/lambda-edge-to-ceph-playbook.md`, whose
  "infra ticket not yet opened" for blog-qa.conholdate.cloud is outdated: its redirector runs).

## Status (8 Dec 2026)

| Blog | Production from | Prod Ceph deploy | Prod Ceph copy vs live | QA from | QA deploy (last run) | QA `/feed/` | QA missing page | QA kept out of Google |
|---|---|---|---|---|---|---|---|---|
| blog.conholdate.cloud | AWS S3 | active, 7 Dec ok | 6 of 6 files match | Ceph | 7 Dec | 301 | 403 | yes (header + meta) |
| blog.groupdocs.cloud | AWS S3 | active, 7 Dec ok | 6 of 6 match | Ceph | 7 Dec | 403 | 403 | **no**: `index, follow`, own canonical + sitemap |
| blog.aspose.cloud | AWS S3 | active, 7 Dec ok | Ceph newer (7 Dec) than AWS home (5 Dec) | Ceph | 7 Dec | 403 | 403 | partly: `index, follow`, canonical → production |
| blog.aspose.com | AWS S3 | active, 7 Dec ok | 5 of 6; sitemap.xml differs (`--size-only` skips same-size files) | Ceph | 6 Nov (staging schedule commented out) | 403 | 403 | yes (meta) |
| blog.conholdate.com | AWS S3 | **re-enabled 8 Dec** (was `disabled_inactivity` after 9 Nov) | stale since Nov | Ceph | 9 Nov (staging Ceph was `disabled_inactivity`, **re-enabled 8 Dec**) | 403 | 403 | **no**: `index, follow`, own canonical + sitemap |
| blog.groupdocs.com (last, waits for confirmation) | AWS S3 | manual only, last 12 Aug (cancelled); `cp`, no delete | Jan 2026 | AWS S3 | AWS-QA 23 Nov | 404 | 404 | yes (meta) |

The "files" compared: home, sitemap.xml, robots.txt, llms.txt, index.xml, /fr/.

## Before any production blog moves

1. **Missing page answers 403 on Ceph** (every Ceph QA host): nginx must return 404 with the site's 404 page.
2. **Bunny cache purge:** commented out in every Ceph workflow; enable with `curl -f` (CloudFront invalidation goes
   away with AWS).
3. **nginx-redirector rules per host** (QA first): only blog-qa.conholdate.cloud has them (301 `/feed/`, slash fix).
4. blog.aspose.com: one full Ceph sync without `--size-only`.
5. blog.conholdate.com: check the 9 Dec scheduled Ceph runs (staging 06:00 PKT, production 08:00 PKT; both
   re-enabled 8 Dec) brought both buckets up to date.
6. blog.aspose.cloud: find why the AWS copy is behind Ceph (7 Dec deploy).
7. GitHub disables scheduled workflows after 60 days without commits in a repo: check `gh workflow list -a -R <repo>`
   when a bucket goes stale.

**AWS deploys (Shoaib Khan, 8 Dec):** keep them running until a blog's traffic is switched to Ceph; pause that blog's
scheduled AWS production workflow right after its switch (pausing earlier freezes the live site). Workflows to pause
then (all `gh workflow disable <id> -R <repo>`; reversible with `enable`):

| Blog | Repo | Workflow (id) |
|---|---|---|
| blog.aspose.com | Aspose/aspose-blog-workflows | AWS Production - Pipeline (236161454); it calls AWS Prod-1/2/3 |
| blog.aspose.cloud | aspose-cloud/aspose-cloud-blog | Deploy Production - AWS (222102609) |
| blog.groupdocs.cloud | groupdocs-cloud/groupdocs-cloud-blog | Deploy Production - AWS (222118384) |
| blog.conholdate.com | conholdate/conholdate-blog-workflows | Deploy Production - AWS (222041345) |
| blog.conholdate.cloud | conholdate-cloud/blog.conholdate.cloud | Production - AWS (221995261) |

Manual-only AWS workflows (blog.aspose.com: Production - X, Production - Temp, Staging - X, AWS Staging-1/2/3;
blog.conholdate.cloud: Staging - AWS) run only by hand.

Suggested order: blog.conholdate.cloud → blog.groupdocs.cloud, blog.aspose.cloud → blog.aspose.com →
blog.conholdate.com → blog.groupdocs.com (only on confirmation).

## QA noindex, nofollow (after the migration)

Decided: QA must be `noindex, nofollow` (Shoaib Khan, 8 Dec). Not caused by our template fixes: head.html of
blog.conholdate.com and blog.aspose.cloud printed a fixed `index, follow` before our edits.

| QA host | Why indexable today |
|---|---|
| blog-qa.conholdate.com | `config-staging.yml` has `noIndex: true`; the template never reads it |
| blog-qa.aspose.cloud | no env rule in the template; QA builds with production `config.yml` |
| blog-qa.groupdocs.cloud | template has the rule; QA builds with `config.yml` (`env: production`) |

Plan:
1. **Header per host (main layer):** `X-Robots-Tag: noindex, nofollow` on every `blog-qa.*` answer, in the QA nginx
   (preferred: separate from production) or a Bunny edge rule matched on the exact QA hostname (pull zones are shared
   with production). Open: who sets it.
2. **Meta from the build (backup):** one template rule, `noindex, nofollow` unless env = production; QA builds pass a
   `config-staging.yml` with `env: staging` (conholdate.com: template; groupdocs.cloud and aspose.cloud: staging
   config + staging workflow). One commit per blog; production output byte-identical; push asks.
3. **Production guard:** deploy gate / commit check fails if production's home page or a sample post has `noindex`.
4. Keep QA robots.txt open (no `Disallow: /`, it would hide the noindex); drop its `Sitemap:` line.
5. Check whether QA pages are already indexed (`site:` searches; or verify the QA hosts in Search Console and request
   removal).
6. Later: basic auth or IP allowlist on QA (also stops scrapers and AI crawlers).
