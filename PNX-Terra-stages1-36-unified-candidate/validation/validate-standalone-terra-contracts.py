#!/usr/bin/env python3
"""Static contract checks for the standalone PNX / Terra generation boundary."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def require(path: str, *needles: str) -> str:
    source = (ROOT / path).read_text(encoding="utf-8")
    missing = [needle for needle in needles if needle not in source]
    if missing:
        raise SystemExit(f"{path}: missing required contract(s): {missing}")
    return source

require(
    "src/main/java/org/powernukkitx/level/generator/GenerateStage.java",
    "CompletableFuture<Void> applyAsync(ChunkGenerateContext context)",
)
require(
    "src/main/java/org/powernukkitx/level/generator/Generator.java",
    "completion = completion.thenCompose(ignored -> current.applyAsync(context))",
    "completion.join();",
)
manager = require(
    "src/main/java/org/powernukkitx/level/generator/ChunkGenerationManager.java",
    "public CompletableFuture<IChunk> requestToState(",
    "CompletableFuture<IChunk> targetFuture = demand.futureFor(targetState);",
    "demand.stateFutures.forEach((target, future)",
    "demand.stateFutures.values().forEach(future -> future.completeExceptionally(throwable));",
    "private CompletableFuture<IChunk> futureFor(ChunkGenerationState targetState)",
)
require(
    "src/main/java/org/powernukkitx/level/Level.java",
    "requestChunkGenerationToState(",
    "chunkGenerationManager.requestToState(x, z, targetState, false)",
)
storage = require(
    "src/main/java/org/powernukkitx/level/format/leveldb/LevelDBStorage.java",
    "public void writeChunkDurable(IChunk chunk)",
    "writeBatch(writeBatch, synchronous)",
    "writeOptions.sync(synchronous)",
)
terra = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java",
    '"Terra Terrain"',
    '"Terra Anchor Population"',
    '"Terra Cross-Chunk Finalization"',
    "ChunkGenerationState.NEEDS_POPULATION",
    '"terra_populate"',
    '"terra_cross_chunk_apply"',
)
if "setChunkState(ChunkState.POPULATED)" in terra or "import org.powernukkitx.level.format.ChunkState;" in terra:
    raise SystemExit("TerraGenerator still publishes the chunk before cross-chunk finalization")

runtime = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.java",
    "requestChunkGenerationToState(anchor.x(), anchor.z(), ChunkGenerationState.NEEDS_POPULATION)",
)
if "generateChunkToStage(" in runtime:
    raise SystemExit("Legacy generateChunkToStage API remains in Terra runtime")
require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/PnxChunkHandle.java",
    "provider.getStorage().writeChunkDurable(chunk)",
)
require(
    "src/main/java/org/powernukkitx/entity/Entity.java",
    "createEntityForGeneration(",
    "registerForGenerationSave()",
    "activateAfterGenerationCommit()",
    "closeForGenerationRollback()",
    "isGenerationActivationPending()",
    "isGenerationRegisteredForSave()",
)
require(
    "src/main/java/org/powernukkitx/level/LevelLifecycleHooks.java",
    "public static AutoCloseable register(Level level, CloseHook hook)",
    "public static void fire(Level level)",
)
require(
    "src/main/java/org/powernukkitx/level/Level.java",
    "LevelLifecycleHooks.fire(this)",
)
print("STANDALONE_TERRA_CONTRACTS=PASS")
