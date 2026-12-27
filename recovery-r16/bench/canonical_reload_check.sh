#!/bin/bash
set -euo pipefail
cd /workspace
for phase in canonical-before canonical-after; do
  JOPT='-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true' bash try.sh 6
  printf 'psnap %s 0 0 1\npmap 0 0 1\n' "$phase" > srv/in
  for i in $(seq 40); do sleep 1; [ -f "srv/snapshots/$phase.tsv" ] && break; done
  test -f "srv/snapshots/$phase.tsv"
  sleep 1
  cp srv/out.log "bench-results/$phase.log"
  if [ "$phase" = canonical-before ]; then
    cp srv/map_world_0_0_1.png bench-results/map-canonical-before.png
  else
    cp srv/map_world_0_0_1.png bench-results/map-after-restart.png
  fi
  printf 'stop\n' > srv/in
  for i in $(seq 40); do sleep 1; ! ps -eo stat,comm | grep -qE '^[^Z ]+ +java$' && break; done
  ! ps -eo stat,comm | grep -qE '^[^Z ]+ +java$'
  pkill -x tail || true
done
cp -r srv/snapshots bench-results/
cp srv/out.log bench-results/final-stop.log
tar -czf bench-results/world-final.tar.gz -C srv/worlds world
python bench-results/verify_snapshots.py
echo 'CANONICAL_RELOAD_CHECK_FINISHED; server stopped.'
