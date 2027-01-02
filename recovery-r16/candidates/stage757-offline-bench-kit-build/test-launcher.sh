#!/usr/bin/env bash
# Build-only wrapper argument/env contract: no Java or server is ever started.
set -euo pipefail
D="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
unset JDK_JAVA_OPTIONS JAVA_TOOL_OPTIONS _JAVA_OPTIONS
dir="$tmp/pnx.fix/nexuz-bench-stage757-contract"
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
reject fresh on
reject auto on offline-only-no-players
reject fresh true offline-only-no-players
reject fresh on arbitrary
reject fresh on offline-only-no-players extra
(JDK_JAVA_OPTIONS=-Xmx4g reject fresh on offline-only-no-players)
(JAVA_TOOL_OPTIONS=-Dpnxrtp.stage738.offlineProbePipeline=true reject fresh off offline-only-no-players)
(_JAVA_OPTIONS=-Dpnxrtp.stage686.autoTravel=true reject fresh on offline-only-no-players)
mv "$dir/.pnxterra-nexuz-bench" "$dir/wrong"
reject fresh on offline-only-no-players
ln -s wrong "$dir/.pnxterra-nexuz-bench"
reject fresh on offline-only-no-players
rm "$dir/.pnxterra-nexuz-bench"
printf 'wrong\n' > "$dir/.pnxterra-nexuz-bench"
reject fresh on offline-only-no-players
mv "$dir/wrong" "$dir/.pnxterra-nexuz-bench"
mkdir "$tmp/incorrect"
cp -R "$dir" "$tmp/incorrect/"
if bash "$tmp/incorrect/nexuz-bench-stage757-contract/start-offline-prewarm-bench.sh" fresh on offline-only-no-players >/dev/null 2>&1; then
  echo 'Wrong parent path unexpectedly passed' >&2
  exit 1
fi
test ! -e "$tmp/incorrect/nexuz-bench-stage757-contract/called"
for phase in fresh resume; do
  for arm in off on; do
    expected=false
    [[ "$arm" == off ]] || expected=true
    bash "$dir/start-offline-prewarm-bench.sh" "$phase" "$arm" offline-only-no-players >/dev/null
    printf '1|%s|-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=%s|\n' "$phase" "$expected" | cmp - "$dir/called"
    rm "$dir/called"
  done
done
echo 'STAGE757_WRAPPER_CONTRACT_PASS explicitOptIn=true noInheritedOverrides=true noJava=true'
