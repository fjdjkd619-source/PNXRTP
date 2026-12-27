#!/usr/bin/env bash
# The normal public PlacementJournal constructor remains unchanged; only the
# package-private test path uses grouped forces in a never-before-published tree.
set -euo pipefail
[[ $# == 5 ]] || { echo "Usage: $0 JDK_HOME CORE.jar CANDIDATE_ADAPTER.jar STOPPED_VALIDATED.wal NEW_OUTPUT" >&2; exit 2; }
j=$(realpath "$1");c=$(realpath "$2");a=$(realpath "$3");w=$(realpath "$4");o=$(realpath -m "$5")
[[ ! -e "$o" ]] || { echo "Use a NEW isolated output directory" >&2;exit 2; }
mkdir "$o"
here=$(cd "$(dirname "$0")" && pwd)
python3 "$here/verify-copied-wal-prefixes.py" "$w" "$o/default" --java "$j/bin/java" --core "$c" --adapter "$a" --profile-force | tee "$o/default.log"
python3 "$here/verify-copied-wal-prefixes.py" "$w" "$o/grouped" --java "$j/bin/java" --core "$c" --adapter "$a" --profile-force --group-derived --crash-during-replay | tee "$o/grouped.log"
for case in clean three-magic-bytes torn-payload torn-checksum;do
  left=("$o/default"/copied-wal-"$case"-*/fixture.pnxterra.wal.indexes)
  right=("$o/grouped"/copied-wal-"$case"-*/fixture.pnxterra.wal.indexes/.ready)
  [[ ${#left[@]} == 1 && ${#right[@]} == 1 ]] || exit 1
  python3 "$here/compare-derived-index-files.py" "${left[0]}" "${right[0]}" >"$o/$case-equal.json"
done
mkdir "$o/classes"
"$j/bin/javac" --release 25 -proc:none -cp "$a:$c" -d "$o/classes" "$here/RecoveryPublicationFaultProbe.java"
"$j/bin/java" -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Xmx2560m -XX:ActiveProcessorCount=1 -cp "$o/classes:$a:$c" org.powernukkitx.terra.crosschunk.journal.RecoveryPublicationFaultProbe "$w" "$o/adjacent-faults" | tee "$o/adjacent-faults.log"
