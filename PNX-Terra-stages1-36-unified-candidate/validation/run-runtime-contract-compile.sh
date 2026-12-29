#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${BUILD_DIR:-$ROOT/validation/runtime-contract-build}"
STUB="$BUILD/stubs"
rm -rf "$BUILD"
mkdir -p "$STUB/org/powernukkitx/level/format" "$STUB/org/powernukkitx/level/generator" "$STUB/org/powernukkitx/level"
cat > "$STUB/org/powernukkitx/level/generator/ChunkGenerationState.java" <<'JAVA'
package org.powernukkitx.level.generator;
public enum ChunkGenerationState { NEEDS_POPULATION; public boolean isActive(){return false;} }
JAVA
cat > "$STUB/org/powernukkitx/level/format/ChunkState.java" <<'JAVA'
package org.powernukkitx.level.format;
public enum ChunkState { NEW, STARTED, GENERATED, POPULATED, FINISHED; public boolean canSend(){return this==FINISHED;} }
JAVA
cat > "$STUB/org/powernukkitx/level/format/IChunk.java" <<'JAVA'
package org.powernukkitx.level.format;
public interface IChunk { int getX(); int getZ(); ChunkState getChunkState(); org.powernukkitx.level.generator.ChunkGenerationState getGenerationState(); void setChunkState(ChunkState state); void setChanged(); }
JAVA
cat > "$STUB/org/powernukkitx/level/Level.java" <<'JAVA'
package org.powernukkitx.level;
import org.powernukkitx.level.format.IChunk;
public class Level {
  private boolean closing;
  private final Scheduler scheduler = new Scheduler();
  public record GenerationDiagnostic(org.powernukkitx.level.generator.ChunkGenerationState chunkState,
      org.powernukkitx.level.generator.ChunkGenerationState demandTarget,
      org.powernukkitx.level.generator.ChunkGenerationState requestState,
      boolean queued, int pendingCount, int inFlightCount) { }
  public void haltChunkGeneration(org.powernukkitx.level.generator.PermanentGenerationException failure){}
  public String getName(){return "test";} public long getSeed(){return 1L;}
  public boolean isClosing(){return closing;} public void beginClosing(){closing=true;}
  public record Server(boolean isRunning) {}
  public Server getServer(){return new Server(!closing);}
  public Scheduler getScheduler(){return scheduler;}
  public static final class Scheduler {
    private final java.util.List<Runnable> tasks = new java.util.ArrayList<>();
    private boolean rejecting;
    public void reject(boolean value){rejecting=value;}
    public void scheduleTask(Runnable task){
      if(rejecting)throw new java.util.concurrent.RejectedExecutionException();
      tasks.add(task);
    }
    public void scheduleDelayedTask(Runnable task,int delay){
      if(delay!=1)throw new AssertionError("not a next tick");
      scheduleTask(task);
    }
    public int queuedTasks(){return tasks.size();}
    public void runScheduledTasks(){var batch=java.util.List.copyOf(tasks);tasks.clear();for(Runnable task:batch)task.run();}
  }
  public IChunk getChunkIfLoaded(int x,int z){return null;}
  public boolean isChunkGenerating(int x,int z){return false;}
  public GenerationDiagnostic getChunkGenerationDiagnostic(int x,int z){return new GenerationDiagnostic(null,null,null,false,0,0);}
  public boolean generateChunkToStage(int x,int z,String stage,boolean recover){return true;}
  public java.util.concurrent.CompletableFuture<IChunk> requestChunkGenerationToState(int x,int z,org.powernukkitx.level.generator.ChunkGenerationState state){return java.util.concurrent.CompletableFuture.completedFuture(null);}
}
JAVA

# This is a platform-neutral lifecycle/journal harness. Production PNX/Terra
# bindings require real upstream dependencies and are compiled by the integration build.
SOURCE_LIST="$(mktemp)"
trap 'rm -f "$SOURCE_LIST"' EXIT
find "$ROOT/source" "$ROOT/tests" "$STUB" -name '*.java' \
  | grep -vE '/(TerraGenerator|SeasonalClimateController)\.java$' \
  | grep -v '/handles/PNXWorldHandle.java$' \
  | grep -v '/delegate/PNXServerWorld.java$' \
  | grep -v '/delegate/PNXBlockStateDelegate.java$' \
  | grep -v '/delegate/PNXChunkDelegate.java$' \
  | grep -v '/delegate/PNXBlockEntityDelegate.java$' \
  | grep -v '/finalize/PnxChunkHandle.java$' \
  | grep -v '/finalize/PnxDurableProjectionReadback.java$' \
  | grep -v '/finalize/PnxCrossChunkFinalizer.java$' \
  | grep -v '/finalize/FixtureWarmGroupPublication.java$' \
  | grep -v '/journal/pnx/' \
  | grep -vE '/physics/(ColdPendingNativePreflight|NativeFrontierCheckpoint|NativeFrozenTickCheckpoint|WalBoundColdPendingPreflight|WarmPreparedNativeCheckpoint)\.java$' \
  | grep -v '/state/SpongeSnbtParser.java$' \
  | grep -v '/state/SpongeSnbtParserTest.java$' \
  | grep -v '/delegate/PNXBlockEntityState.java$' \
  | grep -v '/terra/delegate/PNXProtoWorldBlockEntityDelegationTest.java$' \
  | grep -v '/delegate/PNXStagedBlockEntityDelegate.java$' \
  | grep -v '/delegate/PNXStagedSignDelegate.java$' \
  | grep -v '/delegate/PNXStagedMobSpawnerDelegate.java$' \
  | grep -v '/delegate/PNXStagedContainerDelegate.java$' \
  | grep -v '/delegate/PNXStagedEntityDelegate.java$' \
  | grep -v '/delegate/PNXProtoChunk.java$' \
  | grep -v '/delegate/PNXStagedInventory.java$' \
  | grep -vE '/(PNXItemHandle|PNXBlockType|PNXProtoWorld|PNXEntityType|PNXItemDelegate|PNXBiomeDelegate|PNXItemMeta|PNXEnchantmentDelegate|PNXDamageableItemMeta|PNXItemStack|PNXPlatform|TerraPlugin|PNXAdapter)\.java$' > "$SOURCE_LIST"
mapfile -t SOURCES < "$SOURCE_LIST"
mkdir -p "$BUILD/classes"
javac --release 21 -Xlint:all -Werror -d "$BUILD/classes" "${SOURCES[@]}"
java -cp "$BUILD/classes" org.powernukkitx.level.LevelLifecycleHooksTest
java -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.PnxLevelExecutorLifecycleTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntimeLifecycleTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.PreparedGroupOwnershipTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.PreparedBoundaryOwnershipTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.physics.ColdBoundaryWalEvidenceTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.journal.DeterministicStructureLootTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.PendingGroupShutdownOwnershipTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.FixtureGroupReadinessOwnershipTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Xmx2560m -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.journal.PolicyBoundJournalTest
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Xmx2560m -cp "$BUILD/classes" org.powernukkitx.terra.crosschunk.runtime.PolicyBoundRuntimeLifecycleTest
echo "PnxGenerationJournalRuntime Java 21 contract compile: PASS (Level.isChunkGenerating API)"
