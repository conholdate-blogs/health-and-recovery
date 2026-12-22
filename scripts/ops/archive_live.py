"""Archive the live domain page of each tenant before a scan replaces it (archive rule, CLAUDE.md Working rules).

    .venv/bin/python scripts/ops/archive_live.py "22 Dec" aspose.cloud groupdocs.cloud ...

Downloads https://conholdate-blogs.github.io/health-and-recovery/<tenant>/ with curl -f (Python's urllib has no CA
certificates here) into reports/<tenant>/archive/<date>[-n].html and lists it in index.json as
"Live version before the <when> scan (downloaded)", downloaded: true, with the runs of the newest entry (what was live).
Stops at the first failed download, so a scan never starts over an unarchived live page.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = "https://conholdate-blogs.github.io/health-and-recovery/"


def archive(tenant: str, when: str) -> Path:
    folder = REPO / "reports" / tenant / "archive"
    index_path = folder / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    day = date.today().isoformat()
    name, n = f"{day}.html", 1
    while (folder / name).exists():
        n += 1
        name = f"{day}-{n}.html"
    target = folder / name
    r = subprocess.run(["curl", "-fsS", "--max-time", "120", "-o", str(target), f"{BASE}{tenant}/"],
                       capture_output=True, text=True)
    if r.returncode != 0 or not target.is_file() or target.stat().st_size < 10_000:
        target.unlink(missing_ok=True)
        raise SystemExit(f"{tenant}: download failed ({r.stderr.strip()[:200]}); nothing archived, stop")
    index.append({"file": name, "date": day if n == 1 else f"{day} ({n})",
                  "label": f"Live version before the {when} scan (downloaded)",
                  "runs": index[-1].get("runs", "") if index else "", "downloaded": True})
    index_path.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    return target


def main() -> int:
    when, tenants = sys.argv[1], sys.argv[2:]
    for t in tenants:
        p = archive(t, when)
        print(t, p.relative_to(REPO), p.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
