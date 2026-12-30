package org.powernukkitx.terra.delegate;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.powernukkitx.block.Block;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockBed;
import org.powernukkitx.block.BlockChest;
import org.powernukkitx.block.BlockFurnace;
import org.powernukkitx.block.BlockStone;
import org.powernukkitx.blockentity.BlockEntity;
import org.powernukkitx.blockentity.BlockEntityBed;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.Bounds3i;
import org.powernukkitx.terra.crosschunk.bounds.PlacementRuntimeGuard;
import org.powernukkitx.terra.crosschunk.bounds.ScriptBoundsProfile;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;

/** Actual native classes, inert cache/chunk doubles. Not a server-world acceptance test. */
public final class NativeAnchorTileStagingProof {
    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }

    private static Field field(Class<?> type, String name) throws Exception {
        Field field = type.getDeclaredField(name);
        field.setAccessible(true);
        return field;
    }

    private static BlockEntityBed foreignTile() throws Exception {
        Class<?> unsafe = Class.forName("sun.misc.Unsafe");
        Object allocator = field(unsafe, "theUnsafe").get(null);
        var tile = (BlockEntityBed) unsafe.getMethod("allocateInstance", Class.class)
                .invoke(allocator, BlockEntityBed.class);
        tile.x = 35; tile.y = 68; tile.z = 41;
        field(BlockEntity.class, "nbt").set(tile,
                new CompoundTag().putString("id", "Bed").putString("ForeignSentinel", "unchanged"));
        return tile;
    }

    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Registries.BLOCK.init();
        Registries.BLOCKENTITY.init();
        var manager = new BlockManager(null);
        manager.setBlockStateAt(32, 68, 41, 0, BlockBed.PROPERTIES.getDefaultState());
        manager.setBlockStateAt(33, 68, 41, 0, BlockChest.PROPERTIES.getDefaultState());
        manager.setBlockStateAt(34, 68, 41, 0, BlockFurnace.PROPERTIES.getDefaultState());
        manager.setBlockStateAt(36, 68, 41, 0, BlockStone.PROPERTIES.getDefaultState());
        manager.setBlockStateAt(33, 68, 41, 1, BlockAir.STATE);
        List<Block> finalWrites = manager.getBlocks();
        PNXServerWorld.deferJournaledBeds(manager, finalWrites);
        check(manager.getBlocks().size() == 2
                && manager.getBlocks().stream().noneMatch(b -> b.layer == 0
                && b instanceof org.powernukkitx.block.BlockEntityHolder<?>),
                "An anchor-local non-bed holder can reach native early actor creation");
        check(manager.isCached(new BlockVector3(36, 68, 41), 0), "Unrelated inert block was lost");
        check(manager.isCached(new BlockVector3(33, 68, 41), 1), "Independent layer was lost");

        var foreign = foreignTile();
        CompoundTag foreignNbt = foreign.getNbt().copy();
        manager.setBlockStateAt(35, 68, 41, 0, BlockAir.STATE);
        IChunk chunk = (IChunk) Proxy.newProxyInstance(IChunk.class.getClassLoader(),
                new Class<?>[]{IChunk.class}, (proxy, method, arguments) -> {
                    if ("getTile".equals(method.getName()))
                        return ((Integer) arguments[0] == 3 && (Integer) arguments[1] == 68
                                && (Integer) arguments[2] == 9) ? foreign : null;
                    throw new AssertionError("Unexpected world access: " + method.getName());
                });
        Method defer = PNXServerWorld.class.getDeclaredMethod("deferJournaledBlockEntities",
                BlockManager.class, Iterable.class, IChunk.class);
        defer.setAccessible(true);
        defer.invoke(null, manager, manager.getBlocks(), chunk);
        check(!manager.isCached(new BlockVector3(35, 68, 41), 0),
                "Early inert write can invalidate a pre-existing foreign actor");
        check(!foreign.closed && foreign.getNbt().equals(foreignNbt),
                "Deferral changed foreign actor or NBT");

        // Exercise the real root default-intent capture, including anchor-local non-beds.
        var staged = new BlockManager(null);
        staged.setBlockStateAt(32, 68, 41, 0, BlockBed.PROPERTIES.getDefaultState());
        staged.setBlockStateAt(33, 68, 41, 0, BlockChest.PROPERTIES.getDefaultState());
        staged.setBlockStateAt(34, 68, 41, 0, BlockFurnace.PROPERTIES.getDefaultState());
        staged.setBlockStateAt(64, 68, 41, 0, BlockChest.PROPERTIES.getDefaultState());
        var envelope = new Bounds3i(-64, -64, -64, 64, 64, 64);
        var guard = new PlacementRuntimeGuard(new ScriptBoundsProfile("fixture", "root",
                envelope, envelope, 64, 64, 0, List.of("root"), "native inert fixture"),
                32, 66, 32, Bounds3i.QuarterTurn.NONE);
        Class<?> tilesClass = Class.forName("org.powernukkitx.terra.delegate.PNXServerWorld$StagedTiles");
        Constructor<?> tilesConstructor = tilesClass.getDeclaredConstructor(tilesClass);
        tilesConstructor.setAccessible(true);
        Object tiles = tilesConstructor.newInstance((Object) null);
        Map<BlockVector3, BlockEntityIntent> local =
                (Map<BlockVector3, BlockEntityIntent>) field(tilesClass, "local").get(tiles);
        var explicit = PnxBlockEntityNbtCodec.toIntent(33, 68, 41, "Chest",
                new CompoundTag().putString("CustomName", "explicit-authored-payload"));
        local.put(new BlockVector3(33, 68, 41), explicit);
        Class<?> txClass = Class.forName("org.powernukkitx.terra.delegate.PNXServerWorld$PlacementTransaction");
        Constructor<?> txConstructor = txClass.getDeclaredConstructors()[0];
        txConstructor.setAccessible(true);
        Object tx = txConstructor.newInstance("fixture", "root", 32, 66, 32, guard, staged, null,
                tiles, new ArrayList<>(), new ArrayList<>(), null, Thread.currentThread(), null, null);
        Method capture = PNXServerWorld.class.getDeclaredMethod("captureDefaultBlockEntityIntents",
                txClass, List.class);
        capture.setAccessible(true);
        capture.invoke(null, tx, staged.getBlocks());
        check(local.size() == 4, "Default actor intent missing, including an anchor-local non-bed");
        check(local.get(new BlockVector3(33, 68, 41)) == explicit,
                "Default capture replaced explicit authored NBT");
        var types = new HashMap<Integer, String>();
        for (var intent : local.values()) {
            PnxBlockEntityNbtCodec.fromIntent(intent);
            types.put(intent.x(), intent.type());
        }
        check(types.equals(Map.of(32, "Bed", 33, "Chest", 34, "Furnace", 64, "Chest")),
                "Unexpected captured native actor types: " + types);
        check(guard.snapshot().state() == PlacementRuntimeGuard.State.OPEN,
                "Default capture bypassed or failed shared guard");
        System.out.println("NativeAnchorTileStagingProof: PASS all anchor holders deferred; foreign tile/NBT untouched; defaults+explicit payload retained; layers preserved");
    }
}
