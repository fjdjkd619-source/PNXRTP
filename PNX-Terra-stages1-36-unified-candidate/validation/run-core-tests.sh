#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${BUILD_DIR:-$ROOT/validation/build}"
PNX_CLASSPATH="${PNX_CLASSPATH:-}"
PNX_RUNTIME_CLASSPATH="${PNX_RUNTIME_CLASSPATH:-}"
JAVA_RELEASE="${JAVA_RELEASE:-21}"
rm -rf "$BUILD"
mkdir -p "$BUILD"
SOURCE_LIST="$(mktemp)"
trap 'rm -f "$SOURCE_LIST"' EXIT
find "$ROOT/source" "$ROOT/tests" -name '*.java' \
  | grep -v '/TerraGenerator.java$' \
  | grep -v '/level/LevelLifecycleHooks.java$' \
  | grep -v '/level/LevelLifecycleHooksTest.java$' \
  | grep -v '/handles/PNXWorldHandle.java$' \
  | grep -v '/delegate/PNXServerWorld.java$' \
  | grep -v '/delegate/PNXBlockStateDelegate.java$' \
  | grep -v '/delegate/PNXChunkDelegate.java$' \
  | grep -v '/delegate/PNXBlockEntityDelegate.java$' \
  | grep -v '/finalize/PnxChunkHandle.java$' \
  | grep -v '/finalize/PnxDurableProjectionReadback.java$' \
  | grep -v '/finalize/PnxCrossChunkFinalizer.java$' \
  | grep -v '/journal/pnx/' \
  | grep -v '/runtime/PnxGenerationJournalRuntime.java$' \
  | grep -v '/runtime/PnxGenerationJournalRuntimeLifecycleTest.java$' \
  | grep -v '/runtime/PreparedGroupOwnershipTest.java$' \
  | grep -v '/runtime/PnxLevelExecutor.java$' \
  | grep -v '/runtime/PnxLevelExecutorLifecycleTest.java$' \
  | grep -v '/delegate/PNXStagedBlockEntityDelegate.java$' \
  | grep -v '/delegate/PNXStagedSignDelegate.java$' \
  | grep -v '/delegate/PNXStagedMobSpawnerDelegate.java$' \
  | grep -v '/delegate/PNXStagedContainerDelegate.java$' \
  | grep -v '/delegate/PNXStagedEntityDelegate.java$' \
  | grep -v '/delegate/PNXProtoChunk.java$' \
  | grep -v '/delegate/PNXStagedInventory.java$' \
  | grep -v '/terra/delegate/' \
  | grep -v '/terra/handles/' \
  | grep -v '/terra/PNXPlatform.java$' \
  | grep -v '/terra/PNXAdapter.java$' \
  | grep -v '/terra/SeasonalClimateController.java$' \
  | grep -v '/terra/TerraPlugin.java$' > "$SOURCE_LIST"
mapfile -t SOURCES < "$SOURCE_LIST"
if [[ -n "$PNX_CLASSPATH" ]]; then
  javac --release "$JAVA_RELEASE" -Xlint:all -Werror -classpath "$PNX_CLASSPATH" -d "$BUILD" "${SOURCES[@]}"
else
  javac --release "$JAVA_RELEASE" -Xlint:all -Werror -d "$BUILD" "${SOURCES[@]}"
fi
for test in $(find "$ROOT/tests" -name '*Test.java' | sort); do
  [[ "$test" == *"/level/LevelLifecycleHooksTest.java" || "$test" == *"/runtime/PnxGenerationJournalRuntimeLifecycleTest.java" || "$test" == *"/runtime/PreparedGroupOwnershipTest.java" || "$test" == *"/runtime/PnxLevelExecutorLifecycleTest.java" || "$test" == *"/terra/delegate/PNXProtoWorldBlockEntityDelegationTest.java" ]] && continue
  package="$(sed -n 's/^package \(.*\);/\1/p' "$test" | head -n 1)"
  class="$(basename "$test" .java)"
  RUNTIME_CLASSPATH="$BUILD"
  [[ -z "$PNX_RUNTIME_CLASSPATH" ]] || RUNTIME_CLASSPATH="$RUNTIME_CLASSPATH:$PNX_RUNTIME_CLASSPATH"
  [[ -z "$PNX_CLASSPATH" ]] || RUNTIME_CLASSPATH="$RUNTIME_CLASSPATH:$PNX_CLASSPATH"
  java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$RUNTIME_CLASSPATH" "$package.$class"
done
