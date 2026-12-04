#!/usr/bin/env bash
set -euo pipefail

ADAPTER="\${1:?Usage: run-adapter-main-tests.sh <adapter-root> <pnx-jar> <terra-jar>}"
PNX_JAR="\${2:?Missing PNX runnable JAR}"
TERRA_JAR="\${3:?Missing Terra shaded JAR}"
TEST_ROOT="$ADAPTER/src/test/java"

[[ -d "$TEST_ROOT" ]] || { echo "Missing adapter test source directory: $TEST_ROOT" >&2; exit 2; }
[[ -s "$PNX_JAR" ]] || { echo "Missing PNX runtime JAR: $PNX_JAR" >&2; exit 2; }
[[ -s "$TERRA_JAR" ]] || { echo "Missing Terra runtime JAR: $TERRA_JAR" >&2; exit 2; }

mapfile -t TEST_SOURCES < <(find "$TEST_ROOT" -type f -name '*Test.java' -print | sort)
if [[ "\${#TEST_SOURCES[@]}" -eq 0 ]]; then
  echo "No adapter *Test.java sources found; refusing an empty test pass" >&2
  exit 1
fi

CLASSPATH="$ADAPTER/build/classes/java/main:$ADAPTER/build/classes/java/test:$ADAPTER/build/resources/main:$ADAPTER/build/resources/test:$ADAPTER/build/libs/PNX-Terra-1.0.0.jar:$PNX_JAR:$TERRA_JAR"
TEST_CLASSES=()

for source in "\${TEST_SOURCES[@]}"; do
  if ! grep -Eq 'public[[:space:]]+static[[:space:]]+void[[:space:]]+main[[:space:]]*\(' "$source"; then
    echo "Adapter test source is not a main-based executable test: $source" >&2
    exit 1
  fi

  package="$(sed -n 's/^[[:space:]]*package[[:space:]]\+\([^;]*\);.*/\1/p' "$source" | head -n 1)"
  if [[ -z "$package" ]]; then
    echo "Adapter test source has no package declaration: $source" >&2
    exit 1
  fi

  class="$(basename "$source" .java)"
  class_file="$ADAPTER/build/classes/java/test/\${package//./\/}/$class.class"
  if [[ ! -s "$class_file" ]]; then
    echo "Compiled adapter test class is missing: $class_file" >&2
    exit 1
  fi
  TEST_CLASSES+=("$package.$class")
done

printf '[PNX-Terra] Executing %d main-based adapter tests\n' "\${#TEST_CLASSES[@]}"
for test_class in "\${TEST_CLASSES[@]}"; do
  echo "[PNX-Terra] TEST $test_class"
  java -ea -cp "$CLASSPATH" "$test_class"
done

echo "ADAPTER_MAIN_TESTS=PASS (\${#TEST_CLASSES[@]} tests)"
