package org.powernukkitx.terra.delegate;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;
import org.powernukkitx.terra.crosschunk.journal.BlockWrite;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.PlacementRecord;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

/** Replay only committed point records from the failed native run, never a world. */
public final class SpawnBeeNestConflictTraceTest {
    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) throw new IllegalArgumentException("closed-primary-point-records.tsv required");
        Registries.BLOCK.init();
        Registries.BLOCKENTITY.init();
        String world = "world|20261220|dimension=0";
        var root = new PlacementKey(world, 20261220, new ChunkPos(0, 0),
                "FANTASY_SPAWN_VILLAGE", "fantasy_spawn_village", 0, 66, 0, 0, 328);
        var east = new PlacementKey(world, 20261220, new ChunkPos(2, 2),
                "AZALEA_TREE_MIX", "azalea_tree_procedural", 32, 66, 42, 0, 195);
        var west = new PlacementKey(world, 20261220, new ChunkPos(-2, 2),
                "AZALEA_TREE_MIX", "azalea_tree_procedural", -31, 66, 47, 0, 167);
        Map<String, PlacementKey> keys = Map.of(root.stableId(), root, east.stableId(), east, west.stableId(), west);
        var writes = new HashMap<String, List<BlockWrite>>();
        var actors = new HashMap<String, List<BlockEntityIntent>>();
        for (String line : Files.readAllLines(Path.of(args[0]))) {
            String[] cells = line.split("\t");
            if (!cells[0].equals("WRITE") && !cells[0].equals("ACTOR_INTENT")) continue;
            String id = cells[2];
            check(keys.containsKey(id), "Unexpected trace placement " + id);
            check(cells[3].equals(keys.get(id).toString()), "Recorded key does not match stable identity");
            int[] position = java.util.Arrays.stream(cells[4].split(",")).mapToInt(Integer::parseInt).toArray();
            if (cells[0].equals("WRITE")) {
                writes.computeIfAbsent(id, unused -> new ArrayList<>()).add(new BlockWrite(
                        position[0], position[1], position[2], position[3],
                        Base64.getDecoder().decode(cells[5].substring("stateBase64=".length()))));
            } else {
                actors.computeIfAbsent(id, unused -> new ArrayList<>()).add(new BlockEntityIntent(
                        position[0], position[1], position[2], cells[5].substring("type=".length()),
                        Base64.getDecoder().decode(cells[6].substring("payloadBase64=".length()))));
            }
        }
        var records = new ArrayList<PlacementRecord>();
        for (var key : keys.values()) records.add(new PlacementRecord(key,
                writes.getOrDefault(key.stableId(), List.of()), actors.getOrDefault(key.stableId(), List.of()), List.of()));
        check(writes.size() == 3 && actors.size() == 2, "Incomplete native point trace");
        int lostNestCells = 0;
        for (var key : List.of(east, west)) {
            var originalIntent = actors.get(key.stableId()).getFirst();
            byte[] originalPayload = originalIntent.payload().clone();
            var tag = PnxBlockEntityNbtCodec.fromIntent(originalIntent);
            check(originalIntent.type().equals("Beehive") && tag.getList("bees").size() == 2,
                    "Committed bee payload missing");
            var pos = new PlacementProjection.Position(originalIntent.x(), originalIntent.y(), originalIntent.z(), 0);
            var target = ChunkPos.fromBlock(pos.x(), pos.z());
            var winner = PlacementProjection.resolve(records, target).get(pos);
            check(winner != null && winner.placementId().equals(root.stableId())
                    && PnxBlockStateCodec.decode(winner.write().canonicalState()).getIdentifier().equals("minecraft:air"),
                    "Closed primary trace no longer resolves spawn AIR");
            check(!PlacementProjection.resolveBlockEntities(records, target).containsKey(pos),
                    "Losing coupled bee intent survived base arbitration");
            var nativeState = PnxBlockStateCodec.decode(writes.get(key.stableId()).getFirst().canonicalState());
            check(nativeState.getIdentifier().equals("minecraft:bee_nest")
                    && nativeState.toBlock() instanceof BlockEntityHolder<?>,
                    "Losing source is not the recorded native bee nest holder");
            var pending = new BlockManager(null);
            pending.setBlockStateAt(pos.x(), pos.y(), pos.z(), 0, nativeState);
            PNXServerWorld.deferJournaledBeds(pending, pending.getBlocks());
            check(pending.getBlocks().isEmpty(), "Losing native nest can still create an early actor");
            check(java.util.Arrays.equals(originalPayload, originalIntent.payload()),
                    "Committed bee NBT payload was changed");
            lostNestCells++;
        }
        System.out.println("SpawnBeeNestConflictTraceTest: PASS actual committed point trace; "
                + lostNestCells + " losing bee nests deferred, spawn AIR winners unchanged, no foreign tile deletion");
    }
}
