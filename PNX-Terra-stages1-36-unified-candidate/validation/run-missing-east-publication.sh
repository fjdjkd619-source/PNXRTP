#!/usr/bin/env bash
# Historical mode uses the actual archived missing-East-ACK world.
# --fresh-prefix is explicitly a controlled truncation of the exact newly proven clean fixture.
# New disposable local fixture; no production host access. Exact artifact identities.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")"&&pwd)
core=$(realpath "${PNX_JAR:?core jar}");adapter=$(realpath "${ADAPTER_JAR:?diagnostic V9 jar}")
mode=historical
if [[ "${1:-}" == --fresh-prefix ]];then
 mode=fresh-prefix
 source_run=$(realpath "${2:?exact successful Stage69 smoke evidence directory}")
 out=$(realpath -m "${3:?fresh output directory}")
 src=$(realpath "$(cat "$source_run/runtime-workdir.txt")")
 [[ ! -e "$out" && "$out/" != "$src/"* ]]
 old=("$src"/plugins/PNX-Terra/journal/*.wal)
 [[ ${#old[@]} == 1 && $(sha256sum "${old[0]}"|cut -d' ' -f1) == 1f4b17872d37cf6ee3bd5299728916faa700de0862790d20d511b0e194c720df ]]
 grep -Fxq 'child_exit=0' "$source_run/runner-status.txt"
 python3 - "$source_run/runtime-smoke.json" <<'PYF'
import json,sys
j=json.load(open(sys.argv[1]));assert j['result']=='FUNCTIONAL_ONLY_PASS' and j['cross_chunk_targets_durably_persisted']==5 and j['actual_wal_winner_block_states_checked']
PYF
 first="$src";expected_old_frames=328144;expected_old_acks=4
elif [[ "${1:-}" == --crashed-prefix ]];then
 mode=crashed-prefix
 src=$(realpath "${2:?actual boundary crash fixture}")
 source_run=$(realpath "${3:?original strict clean Stage69 smoke evidence directory}")
 out=$(realpath -m "${4:?fresh output directory}")
 [[ ! -e "$out" && "$out/" != "$src/"* ]]
 grep -Fxq 'child_exit=137' "$src/crash-status.txt"
 grep -Fxq 'crash_boundary=after_durable_save_before_ack' "$src/crash-status.txt"
 grep -Fq 'PAUSE_AFTER_DURABLE_EAST_SAVE_BEFORE_ACK 646dd0204933925edff2fe7808f6c889f2e028dc71bac5de9cdd4fd3d125cb5f' "$src/server.log"
 ! grep -Eq 'PUBLICATION_READY 1,0|Anchor population durably completed' "$src/server.log"
 old=("$src"/plugins/PNX-Terra/journal/*.wal)
 [[ ${#old[@]} == 1 && $(sha256sum "${old[0]}"|cut -d' ' -f1) == a48b71842a7c9801f6f9c010dbf2b062f0f6a529d46539b4079d85ef5da2977e ]]
 orig=$(realpath "$(cat "$source_run/runtime-workdir.txt")")
 full=("$orig"/plugins/PNX-Terra/journal/*.wal)
 [[ ${#full[@]} == 1 && $(sha256sum "${full[0]}"|cut -d' ' -f1) == 1f4b17872d37cf6ee3bd5299728916faa700de0862790d20d511b0e194c720df ]]
 full="${full[0]}";first="$src";expected_old_frames=328144;expected_old_acks=4
else
 source=$(realpath "${1:?extracted verified crash source archive}")
 resume=$(realpath "${2:?extracted verified resume evidence archive}")
 out=$(realpath -m "${3:?fresh output directory}")
 [[ ! -e "$out" && "$out/" != "$source/"* && "$out/" != "$resume/"* ]]
 (cd "$source" && sha256sum -c SHA256SUMS.txt >/dev/null)
 (cd "$resume" && sha256sum -c SHA256SUMS.txt >/dev/null)
 src="$source/crash-fixture";first="$resume/first-early-complete"
 old=("$first"/journal/*.wal)
 [[ ${#old[@]} == 1 && $(sha256sum "${old[0]}"|cut -d' ' -f1) == 694bc5017fa74350ed57bb53f48b9b3d2bdc06120cfbc8b5c8404c0ca11a8c40 ]]
 expected_old_frames=340887;expected_old_acks=7
fi
[[ $(sha256sum "$core"|cut -d' ' -f1) == 84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a ]]
[[ $(sha256sum "$adapter"|cut -d' ' -f1) == cdcce80d01ba3802066bf994a42fbc6ea5ddab95fc848cec0a8ee9014716f5f3 ]]
[[ -z "${JAVA_TOOL_OPTIONS:-}${JDK_JAVA_OPTIONS:-}${_JAVA_OPTIONS:-}" ]]
mkdir "$out";cd "$out"
mkdir -p plugins/PNX-Terra/journal classes verify-classes inspect
cp -a "$first/worlds" .
cp "$src"/{pnx.yml,server.properties} .
cp -a "$src/plugins/PNX-Terra/"{packs,config.yml} plugins/PNX-Terra/
cp "$adapter" plugins/PNX-Terra-1.0.0.jar
wal="$out/plugins/PNX-Terra/journal/$(basename "${old[0]}")"
if [[ "$mode" == fresh-prefix ]];then
 # A controlled pre-ACK prefix of a separately proven clean world. NOT an observed crash.
 full="${old[0]}"
 python3 - "$full" "$out/original-prefix.wal" <<'PYC'
import mmap,struct,sys
from pathlib import Path
p=Path(sys.argv[1])
with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
    i=seq=0
    while i<len(m):
        last=i;magic,n=struct.unpack_from('>II',m,i);v,t,s=struct.unpack_from('>BBQ',m,i+8)
        seq+=1;assert magic==0x50584a31 and v==4 and s==seq and 10<=n<=64*1024*1024
        i+=8+n+4
    assert i==len(m) and seq==328145 and t==4
    k=last+18;size=struct.unpack_from('>i',m,k)[0];k+=4+size
    assert struct.unpack_from('>ii',m,k)==(1,0) # exact terminal East ACK
    with open(sys.argv[2],'xb') as dst:
        for i in range(0,last,1024*1024):dst.write(m[i:min(last,i+1024*1024)])
PYC
 old=("$out/original-prefix.wal")
fi
cp "${old[0]}" "$wal"
printf 'pnxterra-fresh-test-v1\n%s\n' "$(pwd -P)" > .pnxterra-fresh-world-diagnostic
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" > .pnxterra-grouped-native-derived-fixture
# Pin loopback server port, leave world identity, seed, pack and other settings exact.
sed -i 's/^server-port=.*/server-port=19148/;s/^server-portv6=.*/server-portv6=19149/;s/^server-ip=.*/server-ip=127.0.0.1/' server.properties
javac -proc:none --release 21 -cp "$core" -d classes "$here/SmokePublicationProbe.java"
javac -proc:none -cp "$core:$adapter" -d verify-classes "$here/VerifySmokePersistence.java"
javac -proc:none -d inspect "$here/InspectCrashWalPrefix.java"
java -Xmx256m -cp inspect InspectCrashWalPrefix "${old[0]}" > original-prefix.txt
grep -Fxq "frames=$expected_old_frames" original-prefix.txt;grep -Fxq "acks=$expected_old_acks" original-prefix.txt;grep -Fxq 'torn_tail_bytes=0' original-prefix.txt
cat > classes/plugin.yml <<'YAML'
name: PublicationProbe
version: '1.0.0'
main: org.powernukkitx.terra.validation.SmokePublicationProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YAML
jar cf plugins/PublicationProbe.jar -C classes .
mkfifo console.in;exec 3<>console.in
java -Xms512m -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true \
 -Dpnx.terra.smoke.generate-neighbors=true -Dpnx.terra.smoke.target-chunk-x=0 -Dpnx.terra.smoke.target-chunk-z=0 \
 -Dpnxterra.testOnly.stableAnchorTerrain=true -Dpnxterra.testOnly.groupedAnchorPlacement=true \
 -Dpnxterra.testOnly.groupedNativeDerivedFixture=true -Dpnxterra.testOnly.groupedNativeColdRecovery=true \
 -Dpnxterra.testOnly.groupedNativeColdPlan=true -Dpnxterra.testOnly.bufferedNativeColdRead=true \
 -Dpnxterra.testOnly.groupedNativeColdBorrow=true -Dpnxterra.testOnly.verifyDurableProjection=true \
 -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!;echo "$pid" >server.pid
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$pid" 2>/dev/null;then printf 'stop\n' >&3;for i in {1..20};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";fi;wait "$pid"||true;fi;exit "$rc";}
trap cleanup EXIT
start=$SECONDS
until grep -Fq 'PUBLICATION COMPLETE 5/5' server.log;do
 kill -0 "$pid"&&((SECONDS-start<420))||{ tail -30 server.log;exit 1; }
 ! grep -Eq 'PUBLICATION FAILED|PermanentGenerationException|Cannot open durable Terra|Durable target persistence failed' server.log||{ tail -40 server.log;exit 1; }
 sleep 1
done
echo "complete_seconds=$((SECONDS-start))" >runner-status.txt
# Immediately stop after public readiness, unlike the old harness workaround.
printf 'stop\n' >&3;for i in {1..45};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;! kill -0 "$pid" 2>/dev/null;wait "$pid";trap - EXIT
printf 'child_exit=0\n' >>runner-status.txt
! grep -Eq 'Anchor population durably completed|PUBLICATION FAILED|Durable target persistence failed' server.log
cmp -n "$(stat -c%s "${old[0]}")" "${old[0]}" "$wal"
java -Xmx256m -cp inspect InspectCrashWalPrefix "$wal" > recovered-prefix.txt
grep -Fxq "frames=$((expected_old_frames+1))" recovered-prefix.txt;grep -Fxq "acks=$((expected_old_acks+1))" recovered-prefix.txt;grep -Fxq 'torn_tail_bytes=0' recovered-prefix.txt
python3 - "$here/compare-stopped-wal-projections.py" "${old[0]}" "$wal" server.log <<'PY'
import importlib.util,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('wal',sys.argv[1]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a,b=m.scan(sys.argv[2],256),m.scan(sys.argv[3],256)
assert a[0]==b[0] and a[2]==b[2] and a[4]==b[4]==0
assert all(b[3].get(k)==v for k,v in a[3].items())
assert set(b[3])-set(a[3])=={(1,0)}
lines=Path(sys.argv[4]).read_text(errors='replace').splitlines()
persist=[i for i,l in enumerate(lines) if 'Cross-chunk target persisted chunk=ChunkPos[x=1, z=0]' in l]
ready=[i for i,l in enumerate(lines) if 'PUBLICATION_READY 1,0 ' in l]
assert len(persist)==len(ready)==1 and persist[0]<ready[0]
import re
receipts={}
for line in lines:
    match=re.search(r'PUBLICATION_READY (-?\d+),(-?\d+) ([0-9a-f]{64})',line)
    if match:
        p=(int(match[1]),int(match[2]));assert p not in receipts;receipts[p]=match[3].encode()
assert set(receipts)=={(0,0),(-1,0),(1,0),(0,-1),(0,1)}
assert all(b[3][p]==digest for p,digest in receipts.items())
print(f'EAST_PUBLICATION_PASS original{len(a[3])} ACK preserved, exactly East appended, durable log before availability, five exact receipt digests, no repeated anchor')
PY
if [[ "$mode" == fresh-prefix || "$mode" == crashed-prefix ]];then cmp "$full" "$wal";echo "CLEAN_PREFIX_RESTORED_EXACT_ORIGINAL_WAL";fi
# Strict physical post-stop verification is a separate verdict, not waived.
world=$(sed -n 's/.*Placement journal recovered world=\([^ ]*\) walBytes=.*/\1/p' server.log|sort -u)
reach=$(sed -n 's/.*ConfigPack ready: id=overworld generationStages=[0-9][0-9]* dependencyReach=\([0-9][0-9]*\).*/\1/p' server.log|sort -u)
[[ "$reach" == 256 && "$world" == "world|20261228|dimension=0" ]]
set +e
java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnx.verify.physicalBlocks=true -Dpnx.verify.legacyWithoutProjection=false -Dpnx.verify.verbosePhysicalFailures=true -cp "$out/verify-classes:$core:$adapter" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "$wal" "$world" 0 0 "$reach" "$out/worlds/world/db" > physical.txt 2>&1
rc=$?
set -e
echo "strict_physical_exit=$rc" >> runner-status.txt
cat runner-status.txt
exit "$rc"
}
