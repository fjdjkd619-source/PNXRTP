#!/usr/bin/env bash
# Cloud-only exact Stage680 source overlay; no startup, deploy or package mutation.
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
P="$ROOT/recovery-r16/candidates/stage692-original-column-memo"
F="$(realpath "$1")"
O="$(realpath -m "$2")"
test ! -e "$O";mkdir -p "$O"/{sources,baseline,candidate,proof,contracts,probe}
C="$F/powernukkitx.jar";B="$F/plugins/PNX-Terra-1.0.0.jar"
echo "4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569  $C" | sha256sum -c
echo "0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74  $B" | sha256sum -c
python3 - "$F" <<'PY'
import sys,zipfile,hashlib
from pathlib import Path
root=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
addon=root/'plugins/PNX-Terra/addons/Terra-biome-provider-extrusion-1.0.0-BETA+016961c19-all.jar'
assert sha(addon)=='8b99c0ed889fee1156603e5911553a94acca14ed7c01813e5722b33969a34dc6'
with zipfile.ZipFile(addon) as z:
    expected={'com/dfsek/terra/addons/biome/extrusion/BiomeExtrusionProvider.class':'45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63',
              'com/dfsek/terra/addons/biome/extrusion/BaseBiomeColumn.class':'f3c26db1a3c0dcc0983a27b9016bb79d505df5e549772a1d6f8ec9a206a8d62f',
              'com/dfsek/terra/addons/biome/extrusion/extrusions/ReplaceExtrusion.class':'3c639f18b11053d3ea7ad4486a829e7f773495e2ff6955aea11c94f3d2c2dd07'}
    for n,h in expected.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
noise=root/'plugins/PNX-Terra/addons/Terra-chunk-generator-noise-3d-1.2.1-BETA+016961c19-all.jar'
with zipfile.ZipFile(noise) as z:
    n='com/dfsek/terra/addons/chunkgenerator/generation/NoiseChunkGenerator3D.class'
    b=z.read(n);assert hashlib.sha256(b).hexdigest()=='12d8c540792efe044d5b2ea1c677b14787d28c78ef89b6124b8e8c397c10f2f1'
    assert b'BiomeExtrusionProvider' not in b and b'BaseBiomeColumn' not in b
with zipfile.ZipFile(root/'plugins/PNX-Terra-1.0.0.jar') as z:
    for n,h in {'com/dfsek/terra/api/util/Column.class':'33ece596c82c5c99e31b8f84550672ebe572680e26418658c26fa9c4eabfbb90',
                'com/dfsek/terra/api/world/biome/generation/BiomeProvider.class':'4c08764aeb8a3cf522848994571a829b425b8bd994dc38015af25120028d5b71'}.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
pack=root/'plugins/PNX-Terra/packs/OVERWORLD'
assert sha(pack/'pack.yml')=='1e01f364508de65c43fae85479ef7050bc9acac6eafcb6c5277828cd106181c0'
assert sha(pack/'biome-distribution/presets/default.yml')=='866c90c03901db4d95dbb382de011e5514a7466c99c7398c70f8e930b52b1a1a'
print('P121_STAGE692_EXACT_SOURCE_PROVIDER_PINS')
PY
A=$(find "$F/plugins/PNX-Terra/addons" -name '*.jar' | paste -sd:)
test -n "$A"
CP="$C:$B:$A"
R="$ROOT/recovery-r16/candidates/stage688-detached-base-cache/reconstruct.py"
test "$(git hash-object "$R")" = 287990f13ba48e4abb81d4eedb504e55125ddc92
python3 "$R" "$ROOT" "$O/sources/TerraGenerator.java"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$CP" -d "$O/baseline" "$O/sources/TerraGenerator.java"
python3 "$P/transform.py" "$O/sources/TerraGenerator.java"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$CP" -d "$O/candidate" "$O/sources/TerraGenerator.java" "$P/OriginalColumnMemo.java"
javac --release 25 -proc:none -implicit:none -sourcepath '' -cp "$C" -d "$O/proof" "$P/ProveTerra692.java"
java -Xverify:all -cp "$O/proof:$C" ProveTerra692 "$B" "$O/baseline" "$O/candidate" | tee "$O/bytecode-proof.log"
python3 "$P/overlay.py" "$B" "$O/candidate" "$O/PNX-Terra-Stage692-COLUMN-TEST.jar"
B2="$O/PNX-Terra-Stage692-COLUMN-TEST.jar"
javac --release 21 -proc:none -implicit:none -sourcepath '' -cp "$C:$B2:$A" -d "$O/contracts" "$P/OriginalColumnMemoContracts.java"
java -Xmx512m -Xverify:all -cp "$O/contracts:$C:$B2:$A" org.powernukkitx.terra.OriginalColumnMemoContracts | tee "$O/contracts.log"
javac --release 25 -proc:none -implicit:none -sourcepath '' -cp "$C" -d "$O/probe" "$P/Stage692BiomeBench.java"
cp "$P/plugin.yml" "$O/probe/"
jar --create --file "$O/Stage692BiomeBench.jar" -C "$O/probe" .
sha256sum "$B2" "$O/Stage692BiomeBench.jar" | tee "$O/stage692-artifacts.sha256"
