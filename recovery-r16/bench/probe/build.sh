#!/usr/bin/env bash
# Compile only for a new isolated bench. Never writes a production plugins folder.
set -euo pipefail
: "${JAVA_HOME:?Set JAVA_HOME to JDK 25}"
: "${CORE_JAR:?Set CORE_JAR to the pinned PowerNukkitX JAR}"
: "${OUTPUT_DIR:?Set OUTPUT_DIR to a NEW scratch directory}"
test -f "$CORE_JAR"
test ! -e "$OUTPUT_DIR"
HERE="$(cd -- "$(dirname -- "$0")" && pwd)"
mkdir -p "$OUTPUT_DIR/classes"
"$JAVA_HOME/bin/javac" -proc:none -cp "$CORE_JAR" \
  -d "$OUTPUT_DIR/classes" "$HERE/Probe.java"
cp "$HERE/plugin.yml" "$OUTPUT_DIR/classes/"
"$JAVA_HOME/bin/jar" cf "$OUTPUT_DIR/Probe.jar" -C "$OUTPUT_DIR/classes" .
echo "Built isolated diagnostic $OUTPUT_DIR/Probe.jar (not for deployment)"
