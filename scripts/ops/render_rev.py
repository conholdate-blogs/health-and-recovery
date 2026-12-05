"""Render one blog post (with all its translations) as it was at a git revision, for "before" screenshots of issues
that are already fixed live (2026-12-05, announcement gallery).

    .venv/bin/python scripts/ops/render_rev.py <blog repo> <post folder> --rev <rev> --out <dir> [--port 8801]

Takes layouts, themes, static, assets, data, i18n, config and the post folder (plus its section _index files) from
<rev> with `git archive`, so template bugs of that time show too, and builds them with the blog's deploy Hugo
(0.101) and baseURL http://127.0.0.1:<port>/. Serve <dir> on that port (scripts/ops/shot.py does it) to view.
Read-only on the repo. Use <fix commit>^ for "before", the fix commit (or HEAD) for "after".
"""
import argparse
import io
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

HUGO = "/Users/Apple/Downloads/Softwares/Hugo/hugo_extended_0.101.0_darwin-amd64/hugo"
SITE = ["layouts", "themes", "static", "assets", "data", "i18n", "config.yml", "config-production.yml"]


def git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("post")
    ap.add_argument("--rev", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8801)
    ap.add_argument("--hugo", default=HUGO)
    args = ap.parse_args()
    repo = Path(args.repo)
    top = set(git(repo, "ls-tree", "--name-only", args.rev).decode().split())
    section = "/".join(args.post.split("/")[:2])
    extra = [p for p in git(repo, "ls-tree", "--name-only", args.rev, section + "/").decode().split()
             if Path(p).name.startswith("_index")]
    paths = [p for p in SITE if p in top] + [args.post] + extra
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        tarfile.open(fileobj=io.BytesIO(git(repo, "archive", args.rev, "--", *paths))).extractall(work, filter="data")
        cfg = ",".join(c for c in ("config.yml", "config-production.yml") if (work / c).is_file())
        out = Path(args.out).resolve()
        shutil.rmtree(out, ignore_errors=True)
        r = subprocess.run([args.hugo, "--quiet", "--environment", "production", "--config", cfg,
                            "--baseURL", f"http://127.0.0.1:{args.port}/", "-d", str(out)],
                           cwd=work, capture_output=True, text=True)
        if r.returncode:
            print("BUILD FAILED:", r.stderr[-1500:])
            return 1
    print(f"built {len(list(out.rglob('index.html')))} pages into {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
