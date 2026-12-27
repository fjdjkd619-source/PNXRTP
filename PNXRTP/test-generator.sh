#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p test-results
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
{
  javac --release 21 -Xlint:all -Werror -d "$OUT" \
    src/main/java/ru/leshaxarisha/pnxrtp/GenerationCursor.java \
    src/main/java/ru/leshaxarisha/pnxrtp/GenerationQueue.java \
    src/test/java/ru/leshaxarisha/pnxrtp/GenerationTest.java
  java -cp "$OUT" ru.leshaxarisha.pnxrtp.GenerationTest
  python3 -m unittest discover -s src/test/python -v
} 2>&1 | tee test-results/generator.log
