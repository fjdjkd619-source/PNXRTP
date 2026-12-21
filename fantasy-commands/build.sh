#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PNX_JAR:?Set absolute path to stock PowerNukkitX jar}"
: "${TERRA_JAR:?Set absolute path to stock PNX-Terra jar}"
mkdir -p build/classes
javac --release 21 -proc:none -cp "$PNX_JAR:$TERRA_JAR" -d build/classes src/fantasy/commands/FantasyCommands.java
cp plugin.yml build/classes/
jar --create --file build/FantasyCommands.jar -C build/classes .
