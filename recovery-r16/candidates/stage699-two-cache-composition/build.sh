#!/usr/bin/env bash
# Exact cloud build-only proof, no server startup or deployment.
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
Q="$ROOT/recovery-r16/candidates/stage699-two-cache-composition"
R="$ROOT/recovery-r16/candidates/stage688-detached-base-cache"
M="$ROOT/recovery-r16/candidates/stage692-original-column-memo"
F="$(realpath "$1")";NATIVE_R="$(realpath "$2")";NATIVE_M="$(realpath "$3")";O="$(realpath -m "$4")"
test ! -e "$O";mkdir -p "$O"/{sources,combined,proof,contracts}
cd "$ROOT"
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/build.sh')" = 204503044ab72513339b716ee6b812a707397ad4
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/reconstruct.py')" = 287990f13ba48e4abb81d4eedb504e55125ddc92
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/transform.py')" = 27d96ba0205a57a6f58094019a85677494afe0af
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/ProveTerra688.java')" = 46103d4f79e79b99d9019aeb5d931f59979dae03
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/overlay.py')" = 817f8c1a8f5040fd12bf2d0005a1047f21438010
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/RleDetachedCache.java')" = 1058bb2932b819b70a5c2bfd32a5cf20b1b08ed1
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/RleDetachedCacheContracts.java')" = 268a5764f262d64888d8add0f803925f49bb0265
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/Stage688TerrainBench.java')" = ebc6566f1fec88fb667522159312e662ef69b04c
test "$(git hash-object 'recovery-r16/candidates/stage688-detached-base-cache/plugin.yml')" = 2e95c9d3e6de3fcbd5997e6a32d9d53a9e03b7d4
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/build.sh')" = 80580de003158ae2d759f807dcd62b19bd661155
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/transform.py')" = 260aebd030d98d3178393e54971e8eb2bd547054
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/ProveTerra692.java')" = c7e1e7178f7b99b5300a6e158b316804b4018eae
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/overlay.py')" = 8e1cb9a3e2c169c4d5cc4f3130671ceb3b8708cd
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/OriginalColumnMemo.java')" = e500295a88d26af380f9b389f1df7ae3362670c7
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/OriginalColumnMemoContracts.java')" = bf1180748ac831c9ccdd67e238238c4c7d3570df
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/Stage692BiomeBench.java')" = 513e44a76d48f095ab635a71af60e3af8077c9e4
test "$(git hash-object 'recovery-r16/candidates/stage692-original-column-memo/plugin.yml')" = 907e8a91cea1c49f1db886550d443d5043292604
C="$F/powernukkitx.jar";B="$F/plugins/PNX-Terra-1.0.0.jar"
echo "4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569  $C" | sha256sum -c
echo "0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74  $B" | sha256sum -c
echo "d6509f7df9f9259403c4b41d85e9a4de34837ec12b3f3fa70b0458049009471f  $NATIVE_R" | sha256sum -c
echo "4a8deba92093abfe995026ad77cb0d777e28d70aa81c6d2430b6fc19f14b01f8  $NATIVE_M" | sha256sum -c
# Replay both independent exact native source, frozen-class and helper contracts.
bash "$R/build.sh" "$F" "$O/rebuild688" | tee "$O/rebuild688.log"
bash "$M/build.sh" "$F" "$O/rebuild692" | tee "$O/rebuild692.log"
python3 "$R/reconstruct.py" "$ROOT" "$O/sources/base/TerraGenerator.java"
python3 "$Q/merge-source.py" "$O/sources/base/TerraGenerator.java" "$O/rebuild688/sources/TerraGenerator.java" "$O/rebuild692/sources/TerraGenerator.java" "$O/sources/combined/TerraGenerator.java" | tee "$O/source-proof.log"
A=$(find "$F/plugins/PNX-Terra/addons" -name '*.jar' | paste -sd:)
test -n "$A";CP="$C:$B:$A"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$CP" -d "$O/combined" "$O/sources/combined/TerraGenerator.java" "$R/RleDetachedCache.java" "$M/OriginalColumnMemo.java"
javac --release 25 -proc:none -implicit:none -sourcepath '' -cp "$C" -d "$O/proof" "$R/ProveTerra688.java" "$Q/ProveTerra699.java"
java -Xverify:all -cp "$O/proof:$C" ProveTerra699 "$B" "$NATIVE_R" "$NATIVE_M" "$O/combined" | tee "$O/bytecode-proof.log"
OUT="$O/PNX-Terra-Stage699-TWO-CACHE-BUILD-ONLY.jar"
python3 "$Q/overlay.py" "$B" "$O/rebuild688/PNX-Terra-Stage688-RLE-TEST.jar" "$O/rebuild692/PNX-Terra-Stage692-COLUMN-TEST.jar" "$NATIVE_R" "$NATIVE_M" "$O/combined" "$OUT" "$Q/native-donor-pins.json"
# No runtime options enabled; existing isolated helper contracts run on combined artifact.
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$C:$OUT:$A" -d "$O/contracts" "$R/RleDetachedCacheContracts.java" "$M/OriginalColumnMemoContracts.java"
java -Xmx512m -Xverify:all -cp "$O/contracts:$C:$OUT:$A" org.powernukkitx.terra.RleDetachedCacheContracts | tee "$O/contracts.log"
java -Xmx512m -Xverify:all -cp "$O/contracts:$C:$OUT:$A" org.powernukkitx.terra.OriginalColumnMemoContracts | tee -a "$O/contracts.log"
sha256sum "$OUT" | tee "$O/stage699-artifact.sha256"
