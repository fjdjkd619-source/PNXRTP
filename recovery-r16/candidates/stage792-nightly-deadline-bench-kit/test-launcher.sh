#!/usr/bin/env bash
# Build-only shell fixture: no Java, server, panel, host or real world.
set -euo pipefail
wrapper="$(realpath -e -- "$1")"
tmp="$(mktemp -d -t stage792-wrapper-XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
quota="$tmp/container"
root="$quota/pnx.fix/nexuz-bench-stage792-contract"
mkdir -p "$root"
cp -- "$wrapper" "$root/start-nightly-deadline-bench.sh"
printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$root/.pnxterra-nexuz-bench"
cat > "$root/start-immutable-new-world.sh" <<'STUB'
#!/usr/bin/env bash
set -eu
printf 'STAGE792_STUB mode=%s options=%s\n' "$1" "$JDK_JAVA_OPTIONS"
STUB
opts="-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=false -Dpnxrtp.nightly.enabled=true -Dpnxrtp.nightly.root=$quota -Dpnxrtp.nightly.softBytes=20000000000 -Dpnxrtp.nightly.reserveBytes=2000000000"
for pair in 'fresh 1' 'fresh 28800' 'resume 86400'; do
  read -r mode seconds <<< "$pair"
  result="$(bash "$root/start-nightly-deadline-bench.sh" "$mode" nightly-offline-no-players "$quota" "$seconds")"
  grep -Fx "STAGE792_STUB mode=$mode options=$opts -Dpnxrtp.nightly.maxSeconds=$seconds" <<< "$result"
done
negatives=0
negative(){
  local out
  if out="$("$@" 2>&1)";then echo "unexpected success: $*" >&2;exit 1;fi
  [[ "$out" != *STAGE792_STUB* ]] || exit 1
  negatives=$((negatives+1))
}
negative bash "$root/start-nightly-deadline-bench.sh"
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota"
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota" 28800 extra
negative bash "$root/start-nightly-deadline-bench.sh" auto nightly-offline-no-players "$quota" 28800
negative bash "$root/start-nightly-deadline-bench.sh" fresh automatic "$quota" 28800
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players / 28800
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota/." 28800
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$root" 28800
negative env JDK_JAVA_OPTIONS=-Dfoo=true bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota" 28800
negative env JAVA_TOOL_OPTIONS=-Dfoo=true bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota" 28800
negative env _JAVA_OPTIONS=-Dfoo=true bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota" 28800
for bad in '' 0 -1 +1 01 1.0 ' 1' '1 ' 86401 999999999999999999999999 '1; echo bad' '1 -Dfoo=true';do
  negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota" "$bad"
done
ln -s "$quota" "$tmp/link"
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$tmp/link" 28800
printf 'wrong\n' > "$root/.pnxterra-nexuz-bench"
negative bash "$root/start-nightly-deadline-bench.sh" fresh nightly-offline-no-players "$quota" 28800
rm -- "$root/.pnxterra-nexuz-bench"
printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$tmp/marker"
ln -s "$tmp/marker" "$root/.pnxterra-nexuz-bench"
negative bash "$root/start-nightly-deadline-bench.sh" resume nightly-offline-no-players "$quota" 28800
for old in "$quota/pnx.time" "$quota/pnx.fix/nexuz-bench-stage789-old";do
  mkdir -p "$old";cp -- "$wrapper" "$old/start-nightly-deadline-bench.sh";cp -- "$root/start-immutable-new-world.sh" "$old/"
  printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$old/.pnxterra-nexuz-bench"
  negative bash "$old/start-nightly-deadline-bench.sh" resume nightly-offline-no-players "$quota" 28800
done
[[ "$negatives" == 28 ]]
echo "STAGE792_WRAPPER_CONTRACT_PASS positives=3 negatives=28 isolatedCanonicalRoot=true explicitBoundedDeadline=true defaultOff=true noJava=true"
