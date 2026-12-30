#!/usr/bin/env bash
# Build only PNXRTP against a supplied, exact custom PowerNukkitX Java 25 core.
set -euo pipefail
cd "$(dirname "$0")"
: "${JAVA_HOME:?Set JAVA_HOME to Java 25}"
[[ $# == 1 ]] || { echo "Usage: JAVA_HOME=/path/jdk25 ./build-p121.sh /path/powernukkitx.jar" >&2; exit 2; }
core=$(realpath "$1")
[[ -f "$core" ]] || exit 2
"$JAVA_HOME/bin/java" -version 2>&1 | grep -Eq 'version "25([.]|")'
out=target-p121
mkdir -p "$out"
classes=$(realpath "$(mktemp -d "$out/classes.XXXXXX")")
tests=$(realpath "$(mktemp -d "$out/tests.XXXXXX")")
trap 'rm -rf -- "$classes" "$tests"' EXIT
mapfile -t sources < <(find src/main/java -name '*.java' -type f | LC_ALL=C sort)
mapfile -t specs < <(find src/test/java -name '*.java' -type f | LC_ALL=C sort)
"$JAVA_HOME/bin/javac" --release 25 -Xlint:all -cp "$core" -d "$classes" "${sources[@]}"
"$JAVA_HOME/bin/javac" --release 25 -cp "$classes:$core" -d "$tests" "${specs[@]}"
(cd "$tests"; "$JAVA_HOME/bin/java" -cp "$classes:$tests:$core" ru.leshaxarisha.pnxrtp.PrefetchContracts)
"$JAVA_HOME/bin/jar" --create --date=2026-12-30T00:00:00Z --file "$out/PNXRTP-1.2.0-P121.jar" -C "$classes" . -C src/main/resources plugin.yml
sha256sum "$out/PNXRTP-1.2.0-P121.jar"
