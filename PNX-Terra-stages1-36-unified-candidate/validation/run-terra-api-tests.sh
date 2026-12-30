#!/usr/bin/env bash
# Exercise the actual, embedded Terra classes without starting a PNX server.
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
adapter=$(realpath "${ADAPTER_JAR:?supply a built PNX-Terra jar}")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
jar xf "$adapter" addons/
query=(addons/Terra-biome-query-api-*.jar)
[[ ${#query[@]} == 1 && -s ${query[0]} ]]
cp="$adapter:${query[0]}:addons/bootstrap/*"
javac -J-XX:ActiveProcessorCount=2 -proc:none --release 21 -cp "$cp" -d . "$root/TerraContextTagTest.java" "$root/TerraRegistryTest.java"
java -XX:ActiveProcessorCount=2 -Xmx192m -cp ".:$cp" TerraContextTagTest
java -XX:ActiveProcessorCount=2 -Xmx192m -cp ".:$cp" TerraRegistryTest
