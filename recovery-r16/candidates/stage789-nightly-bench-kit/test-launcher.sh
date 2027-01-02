#!/usr/bin/env bash
# Build-only shell fixture: no Java, server, panel, host or real world.
set -euo pipefail
wrapper="$(realpath -e -- "$1")"
tmp="$(mktemp -d -t stage789-wrapper-XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
quota="$tmp/container"
root="$quota/pnx.fix/nexuz-bench-stage789-contract"
mkdir -p "$root"
cp -- "$wrapper" "$root/start-nightly-prewarm.sh"
printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$root/.pnxterra-nexuz-bench"
cat > "$root/start-immutable-new-world.sh" <<'STUB'
#!/usr/bin/env bash
set -eu
printf 'STAGE789_STUB mode=%s options=%s\n' "$1" "$JDK_JAVA_OPTIONS"
STUB
opts="-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=false -Dpnxrtp.nightly.enabled=true -Dpnxrtp.nightly.root=$quota -Dpnxrtp.nightly.softBytes=20000000000 -Dpnxrtp.nightly.reserveBytes=2000000000"
for mode in fresh resume; do
  result="$(bash "$root/start-nightly-prewarm.sh" "$mode" nightly-offline-no-players "$quota")"
  grep -Fx "STAGE789_STUB mode=$mode options=$opts" <<< "$result"
done
negatives=0
negative(){
  local out
  if out="$("$@" 2>&1)";then echo "unexpected success: $*" >&2;exit 1;fi
  [[ "$out" != *STAGE789_STUB* ]] || exit 1
  negatives=$((negatives+1))
}
negative bash "$root/start-nightly-prewarm.sh"
negative bash "$root/start-nightly-prewarm.sh" auto nightly-offline-no-players "$quota"
negative bash "$root/start-nightly-prewarm.sh" fresh automatic "$quota"
negative bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players /
negative bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$quota/."
negative bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$root"
negative env JDK_JAVA_OPTIONS=-Dfoo=true bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$quota"
negative env JAVA_TOOL_OPTIONS=-Dfoo=true bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$quota"
negative env _JAVA_OPTIONS=-Dfoo=true bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$quota"
ln -s "$quota" "$tmp/link"
negative bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$tmp/link"
printf 'wrong\n' > "$root/.pnxterra-nexuz-bench"
negative bash "$root/start-nightly-prewarm.sh" fresh nightly-offline-no-players "$quota"
rm -- "$root/.pnxterra-nexuz-bench"
printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$tmp/marker"
ln -s "$tmp/marker" "$root/.pnxterra-nexuz-bench"
negative bash "$root/start-nightly-prewarm.sh" resume nightly-offline-no-players "$quota"
old="$quota/pnx.time"
mkdir -p "$old";cp -- "$wrapper" "$old/start-nightly-prewarm.sh";cp -- "$root/start-immutable-new-world.sh" "$old/"
printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$old/.pnxterra-nexuz-bench"
negative bash "$old/start-nightly-prewarm.sh" resume nightly-offline-no-players "$quota"
[[ "$negatives" == 13 ]]
echo "STAGE789_WRAPPER_CONTRACT_PASS positives=2 negatives=13 isolatedCanonicalRoot=true explicitNightly=true defaultOff=true noJava=true"
