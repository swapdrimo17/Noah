#!/bin/sh
# Runs every NOAH test suite with the standard library only. Usage: sh scripts/run_tests.sh
set -e
cd "$(dirname "$0")/../tests"
export PYTHONDONTWRITEBYTECODE=1
for t in test_memory.py test_router.py test_router_memory.py test_identity_migration.py; do
  echo "== $t"; python3 -B -W ignore "$t"
done
for d in guard guard_legacy; do
  for t in test_guard.py test_failure_modes.py; do
    echo "== $d/$t"; (cd "$d" && python3 -B -W ignore "$t")
  done
done
echo "== takeover regressions"; python3 -B -W ignore test_takeover.py
echo "== COMM-16 regression"; python3 -B -W ignore test_comm16.py
echo "== v1.5.1 regressions"; python3 -B -W ignore test_v151.py
echo "== v1.5.3 library"; python3 -B -W ignore test_v153.py
echo "== v1.5.4 index cache"; python3 -B -W ignore test_v154.py
echo "== v1.5.5 linear verify"; python3 -B -W ignore test_v155.py
echo "== v1.5.6 ranked role lessons"; python3 -B -W ignore test_v156.py
echo "== completion regressions"; python3 -B -W ignore test_completion.py
echo "== shared-memory bridge"; (cd .. && python3 -B -W ignore -m unittest discover -s tests -p test_bridge.py)
echo "== CLI and installer regressions"; (cd .. && python3 -B -m unittest discover -s tests -p test_cli.py)
echo "== retrieval baseline"; python3 -B eval_retrieval.py

echo "== brief retrieval diagnostic"; python3 -B eval_brief_retrieval.py
