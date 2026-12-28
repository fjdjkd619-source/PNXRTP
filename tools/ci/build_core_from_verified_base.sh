#!/usr/bin/env bash
# Incremental, source-compiled fallback for the pinned previously built standalone Core.
# Requires Java 25 and the exact unified CI Core JAR + declared Lombok version.
set -euo pipefail
if [[ $# != 3 ]]; then echo "usage: $0 base-core.jar lombok-1.18.48.jar output.jar" >&2; exit 2; fi
repo="$(cd "$(dirname "$0")/../.." && pwd)"
base="$(realpath "$1")"
lombok="$(realpath "$2")"
out="$(realpath -m "$3")"
[[ ! -e "$out" ]] || { echo "Refusing to overwrite $out" >&2; exit 2; }
echo "d29c43f6b49542c6e41809526f4f7754db6cf9ee8987b13806824aac0fcd0437  $base" | sha256sum -c -
echo "85477a4655ebb2c074a9099cfb749be454449fee564d4282610df1b85f7c508b  $lombok" | sha256sum -c -
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$repo"
mapfile -t sources < <(git diff --name-only 94366754702c88cdeea4a2f6316a6785c1099251 HEAD -- src/main/java | grep '\.java$')
[[ "${#sources[@]}" == 13 ]]
mkdir "$work/classes"
javac --release 25 -encoding UTF-8 -parameters -classpath "$base:$lombok" -processorpath "$lombok" -d "$work/classes" "${sources[@]}"
cp "$base" "$work/output.jar"
jar --update --file "$work/output.jar" -C "$work/classes" .
mkdir -p "$(dirname "$out")"
mv "$work/output.jar" "$out"
sha256sum "$out"
