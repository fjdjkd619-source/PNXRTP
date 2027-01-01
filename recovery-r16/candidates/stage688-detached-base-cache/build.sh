#!/usr/bin/env bash
# Cloud-only exact Stage680 source overlay; no startup, deploy or package mutation.
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
P="$ROOT/recovery-r16/candidates/stage688-detached-base-cache"
F="$(realpath "$1")"
O="$(realpath -m "$2")"
test ! -e "$O";mkdir -p "$O"/{sources,baseline,candidate,proof,contracts,probe}
C="$F/powernukkitx.jar";B="$F/plugins/PNX-Terra-1.0.0.jar"
echo "4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569  $C" | sha256sum -c
echo "0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74  $B" | sha256sum -c
python3 - "$C" <<'PY'
import sys,zipfile,hashlib
with zipfile.ZipFile(sys.argv[1]) as z:
    assert hashlib.sha256(z.read('org/powernukkitx/block/BlockStateImpl.class')).hexdigest()=='dbca32a7fadf379c64e138d959310cc8136a2fad380b66a91535517d195e5b50'
PY
A=$(find "$F/plugins/PNX-Terra/addons" -name '*.jar' | paste -sd:)
test -n "$A"
CP="$C:$B:$A"
python3 "$P/reconstruct.py" "$ROOT" "$O/sources/TerraGenerator.java"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$CP" -d "$O/baseline" "$O/sources/TerraGenerator.java"
python3 "$P/transform.py" "$O/sources/TerraGenerator.java"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$CP" -d "$O/candidate" "$O/sources/TerraGenerator.java" "$P/RleDetachedCache.java"
javac --release 25 -proc:none -implicit:none -sourcepath '' -cp "$C" -d "$O/proof" "$P/ProveTerra688.java"
java -Xverify:all -cp "$O/proof:$C" ProveTerra688 "$B" "$O/baseline" "$O/candidate" | tee "$O/bytecode-proof.log"
python3 "$P/overlay.py" "$B" "$O/candidate" "$O/PNX-Terra-Stage688-RLE-TEST.jar"
B2="$O/PNX-Terra-Stage688-RLE-TEST.jar"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$C:$B2:$A" -d "$O/contracts" "$P/RleDetachedCacheContracts.java"
java -Xverify:all -cp "$O/contracts:$C:$B2:$A" org.powernukkitx.terra.RleDetachedCacheContracts | tee "$O/contracts.log"
javac --release 25 -proc:none -implicit:none -sourcepath '' -cp "$C" -d "$O/probe" "$P/Stage688TerrainBench.java"
cp "$P/plugin.yml" "$O/probe/"
jar --create --file "$O/Stage688TerrainBench.jar" -C "$O/probe" .
sha256sum "$B2" "$O/Stage688TerrainBench.jar" | tee "$O/stage688-artifacts.sha256"
