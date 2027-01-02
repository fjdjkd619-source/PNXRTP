#!/usr/bin/env bash
# Build-only wrapper argument/env contract: no Java/live server ever started.
set -euo pipefail
D="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
unset JDK_JAVA_OPTIONS JAVA_TOOL_OPTIONS _JAVA_OPTIONS
dir="$tmp/pnx.fix/nexuz-bench-stage774-contract"
mkdir -p "$dir"
cp "$D/start-offline-prewarm-bench.sh" "$dir/"
printf 'PNXRTP-NEXUZ-BENCH-v1\n' > "$dir/.pnxterra-nexuz-bench"
cat > "$dir/start-immutable-new-world.sh" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
printf '%s|%s|%s|%s\n' "$#" "$1" "$JDK_JAVA_OPTIONS" "${JAVA_TOOL_OPTIONS:-}${_JAVA_OPTIONS:-}" > called
STUB
reject() {
  if bash "$dir/start-offline-prewarm-bench.sh" "$@" >/dev/null 2>&1; then
    echo "Expected rejection: $*" >&2
    exit 1
  fi
  test ! -e "$dir/called"
}
reject
reject fresh
reject resume cold-on
reject auto cold-on offline-only-no-players
reject fresh cold-on offline-only-no-players
reject fresh on offline-only-no-players
reject fresh off offline-only-no-players
reject resume on offline-only-no-players
reject resume cold-on arbitrary
reject resume cold-on offline-only-no-players extra
(JDK_JAVA_OPTIONS=-Dpnxrtp.stage762.offlinePersistedBatchPipeline=true reject fresh cold-off offline-only-no-players)
(JAVA_TOOL_OPTIONS=-Dpnxrtp.stage738.offlineProbePipeline=false reject resume cold-off offline-only-no-players)
(_JAVA_OPTIONS=-Dpnxrtp.stage686.autoTravel=true reject resume cold-on offline-only-no-players)
mv "$dir/.pnxterra-nexuz-bench" "$dir/wrong"
reject resume cold-on offline-only-no-players
ln -s wrong "$dir/.pnxterra-nexuz-bench"
reject resume cold-on offline-only-no-players
rm "$dir/.pnxterra-nexuz-bench"
printf 'wrong\n' > "$dir/.pnxterra-nexuz-bench"
reject resume cold-on offline-only-no-players
mv "$dir/wrong" "$dir/.pnxterra-nexuz-bench"
mkdir "$tmp/incorrect"
cp -R "$dir" "$tmp/incorrect/"
if bash "$tmp/incorrect/nexuz-bench-stage774-contract/start-offline-prewarm-bench.sh" resume cold-on offline-only-no-players >/dev/null 2>&1; then
  echo 'Wrong parent path unexpectedly passed' >&2
  exit 1
fi
test ! -e "$tmp/incorrect/nexuz-bench-stage774-contract/called"
cp -R "$dir" "$tmp/pnx.fix/nexuz-bench-stage757-contract"
if bash "$tmp/pnx.fix/nexuz-bench-stage757-contract/start-offline-prewarm-bench.sh" resume cold-on offline-only-no-players >/dev/null 2>&1; then
  echo 'Stage757 directory unexpectedly passed' >&2
  exit 1
fi
test ! -e "$tmp/pnx.fix/nexuz-bench-stage757-contract/called"
for pair in 'fresh cold-off' 'resume cold-off' 'resume cold-on'; do
  read -r phase arm <<< "$pair"
  expected=false
  [[ "$arm" == cold-off ]] || expected=true
  bash "$dir/start-offline-prewarm-bench.sh" "$phase" "$arm" offline-only-no-players >/dev/null
  printf '1|%s|-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=%s|\n' "$phase" "$expected" | cmp - "$dir/called"
  rm "$dir/called"
done
# Explicitly prove no invocation without opt-in can turn on the cold property.
reject resume offline-only-no-players
echo 'STAGE774_WRAPPER_CONTRACT_PASS freshColdOnRejected=true resumeExplicitOnly=true baseOverlapBoth=true inheritedOverridesRejected=true isolatedPath=true noJava=true'
