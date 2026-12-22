"""Delete false items from a tenant's item ledger (reports/<tenant>/items.json), so a corrected check does not count
them as "fixed" (rule: a false positive that was published is deleted, never resolved).

    .venv/bin/python scripts/ops/drop_false_items.py <tenant> <check> [--go]

Which items are false is decided by the current check code. Supported:
- redirect_key_malformed: items whose key core.audit.repo.key_problem() no longer flags (2026-11-11: a double slash
  was wrongly counted as malformed; such keys answer 301 on every blog).
- post_cover_file_missing: items whose post file the corrected core.audit.repo.cover_file_missing() no longer flags
  (2026-12-22: blog.groupdocs.com writes covers as /<post url>/images/x.png, the bundle's own published copy).
Dry run without --go. The ledger is in git, so the old version stays recoverable.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from core.audit.repo import cover_file_missing, cover_image, key_problem  # noqa: E402
from core.tenant import load_tenant  # noqa: E402


def cover_ok(tenant: str):
    import yaml
    repos = {h["host"]: Path(h["local_path"]) for h in load_tenant(tenant).hosts if h.get("local_path")}

    def ok(item: dict) -> bool:
        repo = repos.get(item.get("host"))
        f = repo / item["file"] if repo else None
        if not f or not f.is_file():
            return False
        head = f.read_text(encoding="utf-8", errors="ignore").replace("\r", "").lstrip("-\n").split("\n---", 1)[0]
        data = yaml.safe_load(head) or {}
        lang = f.name[len("index."):-len(".md")] if f.name != "index.md" else ""
        return not cover_file_missing(repo, f.parent, cover_image(data), data.get("url"), lang)
    return ok


FALSE = {"redirect_key_malformed": lambda tenant: lambda item: key_problem(item.get("link") or "") is None,
         "post_cover_file_missing": cover_ok}


def main() -> int:
    tenant, check = sys.argv[1], sys.argv[2]
    go = "--go" in sys.argv
    path = REPO / "reports" / tenant / "items.json"
    ledger = json.loads(path.read_text())
    is_false = FALSE[check](tenant)
    false = [k for k, v in ledger["items"].items() if v.get("check") == check and is_false(v)]
    for k in false[:5]:
        print("  ", k)
    print(f"{tenant}: {len(false)} false {check} items{'' if go else ' (dry run)'}")
    if go and false:
        for k in false:
            del ledger["items"][k]
        path.write_text(json.dumps(ledger, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
