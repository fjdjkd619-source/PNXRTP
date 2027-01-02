#!/usr/bin/env bash
set -euo pipefail
P=recovery-r16/candidates/stage744-range-envelope-diagnostic
OLD=recovery-r16/candidates/stage735-attempted-route-trail
X=recovery-r16/candidates/stage679-integrated-nexuz-test/ExactClassComposition.java
test "$(git hash-object "$OLD/run.py")" = 72e292510c33f50f7f8a6acc178da0b66497e42d
test "$(git hash-object "$OLD/analyze.py")" = 201f90e51cd1820a979a7f44d114c7e075e71485
test "$(git hash-object "$OLD/fixture_config.py")" = befaa53cb1a9e20c76391e6935b03d6c0f88da69
test "$(git hash-object "$X")" = b808101bf07e753938a69921fcf2b199bf9d9496
mkdir -p build705/{744-classes,744-tools,744-contracts,744-driver,744-overlay,744-contract-root/build705/paired-on,744-contract-root/build705/paired-off,744-contract-root/build705/paired-other} stage724c
curl --fail --silent --show-error --location --retry 4 -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" "$GITHUB_API_URL/repos/$GITHUB_REPOSITORY/actions/artifacts/18430628340/zip" -o stage724c.zip
echo 'e88c9253d966866c69f243e8ac400cd99a6cae7d3c6ccce3a391ca0e15a8d863  stage724c.zip' | sha256sum -c
unzip -tq stage724c.zip
unzip -q stage724c.zip -d stage724c
A=stage703/plugins/PNX-Terra-1.0.0.jar
E=stage703/plugins/PNX-Terra/addons/Terra-biome-provider-extrusion-1.0.0-BETA+016961c19-all.jar
B=stage703/plugins/PNX-Terra/addons/Terra-biome-query-api-1.0.0-BETA+016961c19-all.jar
M=stage703/plugins/PNX-Terra/addons/bootstrap/Terra-manifest-addon-loader-1.0.0-BETA+016961c19-all.jar
python3 "$P/source-audit744.py" archived705/kit.zip > build705/source-audit744.json
cmp "$P/source-audit744.json" build705/source-audit744.json
curl -fsSL --retry 4 https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.40.0/ecj-3.40.0.jar -o build705/ecj744.jar
echo '05cc22a24e7982970f63a405fc6c820bc80b806f27f3c5a6236fc475f8f7152b  build705/ecj744.jar' | sha256sum -c
java -jar build705/ecj744.jar -21 -proc:none -cp "$A:$E:$B" -d build705/744-classes "$P/RangeEnvelope744.java"
java -jar build705/ecj744.jar -21 -proc:none -cp build705/production-core.jar -d build705/744-tools "$P/Inject744.java" "$X"
java -Xverify:all -cp "build705/744-tools:build705/744-classes:build705/production-core.jar:$A:$E:$B" Inject744 "$E" build705/744-classes | tee build705/744-inject.log
python3 "$P/prove744.py" "$E:$A" "build705/744-classes:$E:$A" | tee build705/744-inverse.log
python3 "$P/build744.py" "$E" build705/744-classes stage724c/build724b/PNX-Terra-Stage724B-CLOUD-TEST-ONLY.jar stage724c/pair-evidence/stage724b-identity-proof.json build705/712-adapter.jar build705/744-overlay | tee build705/744-build.log
for rejected in eb05adb47c8ba77993a36bb8dc488a22f0eea9ccf96ab0f5f1c85306afd542e4 964efcd4b74ffdbffbde4b345896f906ad270004e9bac0083ccf9b459fe5a062; do
 java -Xverify:all -cp build705/744-overlay/adapter744.jar org.powernukkitx.terra.crosschunk.bounds.Stage724bAddonIdentity "$rejected"
done | tee build705/744-certificate.log
sha256sum build705/744-overlay/adapter744.jar | cut -d' ' -f1 > build705/744-adapter-sha.txt
java -jar build705/ecj744.jar -21 -proc:none -cp "$A:$E:$B" -d build705/744-contracts "$P/Contract744.java"
base="$PWD"
frozen="$base/build705/744-contracts:$base/$E:$base/$A:$base/$B:$base/$M"
candidate="$base/build705/744-contracts:$base/build705/744-overlay/addon744.jar:$base/build705/744-overlay/adapter744.jar:$base/$B:$base/$M"
for mode in on off other; do
 (cd "build705/744-contract-root/build705/paired-$mode"
  printf 'P121-STAGE744-RANGE-DIAGNOSTIC-v1\n%s\n' "$(pwd -P)" > .stage744-envelope
  printf 'PNXRTP-STAGE695-CLOUD-TEST-v1\n%s\n' "$(pwd -P)" > .pnxterra-stage695-cloud-test)
done
(cd build705/744-contract-root/build705/paired-on && java -Xverify:all -cp "$frozen" Contract744) | tee build705/744-contract-frozen.log
(cd build705/744-contract-root/build705/paired-off && java -Xverify:all -Dpnxterra.stage744.rangeDiagnostic=false -cp "$candidate" Contract744) | tee build705/744-contract-off.log
(cd build705/744-contract-root/build705/paired-on && java -Xverify:all -Dpnxterra.stage744.rangeDiagnostic=true -cp "$candidate" Contract744) | tee build705/744-contract-on.log
(cd build705/744-contract-root/build705/paired-other && java -Xverify:all -Dpnxterra.stage744.rangeDiagnostic=true -cp "$candidate" Contract744) | tee build705/744-contract-wrong.log
for mode in frozen off on wrong; do grep -qx 'CONTRACT PASS calls=61440 originalLoopOrder=true mutableRange=true mutableList=true' "build705/744-contract-$mode.log"; done
for mode in frozen off wrong; do if grep -q '^P121_STAGE744_' "build705/744-contract-$mode.log"; then exit 1; fi; done
test "$(grep -c '^P121_STAGE744_RANGE .* stage=startup ' build705/744-contract-on.log)" = 7
test "$(grep -c '^P121_STAGE744_REFUSE .* stage=startup ' build705/744-contract-on.log)" = 1
python3 "$P/check-contract744.py" build705/744-contract-on.log
grep -q 'y=100 count=2 active=1 min=-64 max=120 bounds=-64,120;-20,42 same=false' build705/744-contract-on.log
grep -q 'y=100 count=3 active=1 min=-64 max=110 bounds=-64,20;-20,42;90,110 same=false' build705/744-contract-on.log
python3 "$P/analyze744.py" --self-test
python3 "$P/derive744.py" "$OLD" build705/744-driver
