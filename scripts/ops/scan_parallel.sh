#!/bin/bash
# Full scans of several blog tenants at once (each tenant has its own data/ and reports/ folders, so no shared output).
#   bash scripts/ops/scan_parallel.sh aspose.cloud groupdocs.cloud conholdate.com conholdate.cloud groupdocs.com
# Archive the live pages first (scripts/ops/archive_live.py). Logs: data/<tenant>/cycle-<date>.log (run_cycle) and
# data/scan-parallel-<tenant>.out. Exit code = number of failed scans.
cd "$(dirname "$0")/../.." || exit 99
pids=()
for t in "$@"; do
  caffeinate -i .venv/bin/python scripts/run_cycle.py "$t" > "data/scan-parallel-$t.out" 2>&1 &
  pids+=("$!:$t")
done
failed=0
for p in "${pids[@]}"; do
  pid=${p%%:*}; t=${p#*:}
  if wait "$pid"; then echo "$t OK"; else echo "$t FAILED (data/scan-parallel-$t.out)"; failed=$((failed + 1)); fi
done
exit $failed
