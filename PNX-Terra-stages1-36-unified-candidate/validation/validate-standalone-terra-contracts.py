#!/usr/bin/env python3
"""Static contract checks for the standalone PNX / Terra generation boundary."""
from pathlib import Path
import re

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
    "runGenerationTaskAsync(chunk, task).join();",
    "public final @NotNull CompletableFuture<Void> runGenerationTaskAsync(",
    "completion = completion.thenCompose(ignored -> current.applyAsync(context));",
    "return CompletableFuture.failedFuture(new IllegalStateException(",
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


# Terra adapter boundaries must preserve the standalone Core contracts.
proto = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXProtoWorld.java",
    "return serverWorld.spawnEntity(x, y, z, entityType);",
)
proto_code = re.sub(r"(?m)^\s*//.*$", "", proto)
if "Entity.createEntity(" in proto_code or "new PNXEntity(" in proto_code:
    raise SystemExit("PNXProtoWorld bypasses the durable staged entity-spawn path")

server_world = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java",
    "new PNXStagedEntityDelegate(",
    "tx.entitySpawns.add(staged)",
    "transaction.entitySpawns.get(ordinal).toIntent(",
)

platform = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/PNXPlatform.java",
    'Registries.GENERATOR.register("terra", TerraGenerator.class)',
    "MappingRegistries.BIOME.get().inverse().get(identifier)",
    "Terra biome has no exact PNX registry mapping",
)
if "id != null ? id : 1" in platform:
    raise SystemExit("Terra biome loader still silently falls back to PNX biome ID 1")

item_handle = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/handles/PNXItemHandle.java",
    "Item.get(normalized, 0, 1)",
    "Unknown Terra item identifier in PNX registry",
    "Enchantment.getRegisteredEnchantments(true)",
)
item_stack = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXItemStack.java",
    "snapshot.getMaxDurability() > 0",
    "new PNXDamageableItemMeta(snapshot)",
)
if "implements ItemStack, Damageable" in item_stack:
    raise SystemExit("PNXItemStack incorrectly marks every item as damageable")

world_handle = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/handles/PNXWorldHandle.java",
    "Registries.BLOCK.findRegisteredIdentifier(mappedId)",
    "BLOCK_ALIASES.translate(terraState, propertyNames, allowedValues)",
    "properties.getDefaultState()",
    "Registries.ENTITY.getEntityClass(normalized)",
)
block_resolution = world_handle.split("    @Override\n    @NotNull\n    public BlockState air()", 1)[0]
if "return AIR;" in block_resolution:
    raise SystemExit("PNXWorldHandle still silently substitutes AIR for an unmapped block")

require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java",
    "toPnxProperty(",
    "toTerraProperty(",
    "hideProperty(",
)
block_delegate = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java",
    "BLOCK_ALIASES.toPnxProperty(",
    "BLOCK_ALIASES.toTerraProperty(",
    "registerSchemaAliases(",
)
enchantment_delegate = require(
    "PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXEnchantmentDelegate.java",
    "Enchantment.getEnchantment(innerEnchantment.getIdentifier())",
    "innerEnchantment.setLevel(level, false)",
)
