#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
: "${PNX_JAR:?set PNX_JAR to the patched standalone server jar}"
cache=${GRADLE_USER_HOME:-$HOME/.gradle}/caches/modules-2/files-2.1
cp="$PNX_JAR"
for spec in org.mockito/mockito-core net.bytebuddy/byte-buddy net.bytebuddy/byte-buddy-agent org.objenesis/objenesis; do
  path=$(find "$cache/$spec" -name '*.jar' ! -name '*-sources.jar' ! -name '*-javadoc.jar' | sort -V | tail -1)
  [[ -s "$path" ]] || { echo "Missing cached $spec" >&2; exit 1; }
  cp+=":$path"
  if [[ $spec == org.mockito/mockito-core ]];then agent=$path;fi
done
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
javac -proc:none -classpath "$cp" -d "$out" "$root/BoundedGenerationDemandTest.java"
(cd "$out"; java -Xmx512m -XX:ActiveProcessorCount=2 -javaagent:"$agent" -cp "$out:$cp" org.powernukkitx.level.generator.BoundedGenerationDemandTest)
