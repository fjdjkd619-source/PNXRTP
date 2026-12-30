package org.powernukkitx.terra.crosschunk.finalize;

import java.io.IOException;
import java.lang.reflect.Field;
import java.lang.reflect.Proxy;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.atomic.AtomicInteger;
import org.powernukkitx.block.BlockBed;
import org.powernukkitx.block.BlockStone;
import org.powernukkitx.blockentity.BlockEntity;
import org.powernukkitx.blockentity.BlockEntityBed;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.BlockWrite;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

/** Native class/codec preflight against an inert chunk double, not a generated world. */
public final class ProjectionConflictDiagnosticsTest {
    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }

    public static void main(String[] args) throws Exception {
        Registries.BLOCK.init();
        Registries.BLOCKENTITY.init();
        // Construct only an inert fixture identity; no server, native constructor,
        // tile registration or world write is permitted by this test.
        Class<?> unsafeType = Class.forName("sun.misc.Unsafe");
        Field singleton = unsafeType.getDeclaredField("theUnsafe");
        singleton.setAccessible(true);
        Object allocator = singleton.get(null);
        BlockEntityBed foreign = (BlockEntityBed) unsafeType.getMethod("allocateInstance", Class.class)
                .invoke(allocator, BlockEntityBed.class);
        foreign.x = 32; foreign.y = 68; foreign.z = 41;
        CompoundTag original = new CompoundTag().putString("id", "Bed")
                .putString("ForeignSentinel", "must-remain-untouched").putByte("color", (byte) 11);
        Field nbt = BlockEntity.class.getDeclaredField("nbt");
        nbt.setAccessible(true);
        nbt.set(foreign, original.copy());
        var bed = BlockBed.PROPERTIES.getDefaultState();
        var stone = BlockStone.PROPERTIES.getDefaultState();
        AtomicInteger writes = new AtomicInteger();
        IChunk chunk = (IChunk) Proxy.newProxyInstance(IChunk.class.getClassLoader(),
                new Class<?>[]{IChunk.class}, (proxy, method, arguments) -> switch (method.getName()) {
                    case "getX", "getZ" -> 2;
                    case "getDimensionData" -> DimensionEnum.OVERWORLD.getDimensionData();
                    case "getBlockEntities" -> Map.of(1L, foreign);
                    case "getBlockState" -> bed;
                    case "batchProcess", "setBlockState" -> {
                        writes.incrementAndGet();
                        throw new AssertionError("Mutation preceded conflict rejection");
                    }
                    default -> throw new AssertionError("Unexpected native access: " + method.getName());
                });
        var projection = new TreeMap<PlacementProjection.Position, PlacementProjection.Winner>();
        projection.put(new PlacementProjection.Position(32, 68, 41, 0),
                new PlacementProjection.Winner("fixture-winning-placement",
                        new BlockWrite(32, 68, 41, 0, PnxBlockStateCodec.encode(stone))));
        String message;
        try {
            new PnxChunkHandle(chunk).applyProjection(projection);
            throw new AssertionError("Foreign tile was not protected");
        } catch (IOException expected) {
            message = expected.getMessage();
        }
        check(writes.get() == 0 && !foreign.closed, "Foreign tile/base changed");
        check(foreign.getNbt().equals(original), "Foreign NBT changed");
        for (String detail : new String[]{
                "32,68,41", "refusing mutation/ack",
                "existingTileClass=org.powernukkitx.blockentity.BlockEntityBed",
                "existingTileType=Bed", "existingIntentHash=",
                "currentBase=minecraft:bed", "winningBase=minecraft:stone",
                "winningPlacementId=fixture-winning-placement"}) {
            check(message.contains(detail), "Missing diagnostic field: " + detail + "; actual=" + message);
        }
        check(!message.contains("ForeignSentinel") && !message.contains("must-remain-untouched"),
                "Diagnostic leaked arbitrary NBT contents");
        System.out.println("ProjectionConflictDiagnosticsTest: PASS foreign NBT/base untouched; zero writes; bounded identity fields");
    }
}
