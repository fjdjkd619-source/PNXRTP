#!/usr/bin/env bash
# Build the small optional registry companion separately. Never rewrite a server or any JAR.
set -euo pipefail
if [[ $# != 3 ]]; then echo "Usage: $0 CORE.jar MATCHED-ADAPTER.jar NEW-OUT-DIRECTORY" >&2; exit 2; fi
src=$(cd "$(dirname "$0")" && pwd); core=$(realpath -e -- "$1"); adapter=$(realpath -e -- "$2")
mkdir -m 700 -- "$3"; out=$(cd "$3" && pwd); mkdir "$out/classes"
javac --release 25 -proc:none -Xlint:all,-classfile -Werror -cp "$core:$adapter" -d "$out/classes" "$src"/RegistryPage.java "$src"/R16StructureRegistry.java
cp "$src/plugin.yml" "$out/classes/"
jar --create --no-manifest --date=2026-01-01T00:00:00Z --file "$out/R16StructureRegistry.jar" -C "$out/classes" .
sha256sum "$out/R16StructureRegistry.jar"
