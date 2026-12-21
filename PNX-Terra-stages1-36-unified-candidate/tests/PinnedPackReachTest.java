package org.powernukkitx.terra.crosschunk.bounds;

import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;

/** Run against a disposable copy of the migrated pack under packs/OVERWORLD. */
public final class PinnedPackReachTest {
    public static void main(String[] args) throws Exception {
        int full = PinnedPackReach.forPack(false);
        int certified = PinnedPackReach.forPack(true);
        require(full == 256 && certified == 64);
        var union = new HashSet<ChunkPos>();
        for (var target : List.of(new ChunkPos(0, 0), new ChunkPos(-1, 0),
                new ChunkPos(1, 0), new ChunkPos(0, -1), new ChunkPos(0, 1))) {
            var sources = CrossChunkDependencyScheduler.expectedAnchors(target, certified, certified);
            require(sources.size() == 81);
            require(CrossChunkDependencyScheduler.expectedAnchors(target, full, full).containsAll(sources));
            union.addAll(sources);
            for (int x = -18; x <= 18; x++) {
                for (int z = -18; z <= 18; z++) {
                    boolean intersects = Math.abs(x - target.x()) * 16 - 15 <= certified
                            && Math.abs(z - target.z()) * 16 - 15 <= certified;
                    require(intersects == sources.contains(new ChunkPos(x, z)));
                }
            }
        }
        require(union.size() == 117);
        var key = new PlacementKey("w", 12, new ChunkPos(-1, 0), "f", "s", -1, 64, 0, 0, 1);
        new PlacementRecord(key, List.of(block(-65), block(63))).verifyDependencyReach(certified);
        reject(new PlacementRecord(key, List.of(block(-66))));
        reject(new PlacementRecord(key, List.of(block(64))));
        reject(new PlacementRecord(key, List.of(block(Integer.MAX_VALUE))));
        reject(new PlacementRecord(key, List.of(), List.of(new BlockEntityIntent(0, 64, -65, "x", new byte[]{1})), List.of()));
        reject(new PlacementRecord(key, List.of(), List.of(), List.of(new PhysicsIntent(0, 0, 65, true))));
        reject(new PlacementRecord(key, List.of(), List.of(), List.of(), List.of(
                new EntitySpawnIntent(UUID.randomUUID(), "minecraft:cow", -65.1, 70, 0, 0, 0, new byte[]{1}))));
        var misplaced = new PlacementKey("w", 12, new ChunkPos(0, 0), "f", "s", -1, 64, 0, 0, 1);
        reject(new PlacementRecord(misplaced, List.of(block(-1))));
        if (args.length > 0) verifyInputs(Path.of(args[0]));
        System.out.println("PinnedPackReachTest: PASS 1089 -> 81, union=117");
    }

    private static void verifyInputs(Path pack) throws Exception {
        Path dir = Files.createTempDirectory("proof-test");
        Path root = dir.resolve("OVERWORLD");
        try {
            try (var files = Files.walk(pack)) {
                for (Path from : files.toList()) {
                    var to = root.resolve(pack.relativize(from));
                    if (Files.isDirectory(from)) Files.createDirectories(to);
                    else if (from.toString().matches(".*\\.(tesf|schem|ya?ml)$")) Files.copy(from, to);
                }
            }
            String stamp = PinnedPackReach.capture(dir).orElseThrow();
            require(PinnedPackReach.capture(dir).orElseThrow().equals(stamp));
            var sampler = root.resolve("math/samplers/simplex.yml");
            var original = Files.readAllBytes(sampler);
            var time = Files.getLastModifiedTime(sampler);
            Files.writeString(sampler, "different sampler");
            require(PinnedPackReach.capture(dir).isEmpty());
            Files.write(sampler, original);
            Files.setLastModifiedTime(sampler, time);
            require(!PinnedPackReach.capture(dir).orElseThrow().equals(stamp));
            var other = Files.createFile(dir.resolve("another.terra"));
            require(PinnedPackReach.capture(dir).isEmpty());
            Files.delete(other);
            Files.writeString(root.resolve("structures/unknown.tesf"), "block(255,0,0,\"minecraft:stone\");");
            require(PinnedPackReach.capture(dir).isEmpty());
        } finally {
            try (var files = Files.walk(dir)) {
                for (var path : files.sorted(java.util.Comparator.reverseOrder()).toList()) Files.delete(path);
            }
        }
    }

    private static BlockWrite block(int x) { return new BlockWrite(x, 0, 0, 0, new byte[]{1}); }
    private static void reject(PlacementRecord record) {
        try {
            record.verifyDependencyReach(64);
            throw new AssertionError("accepted out-of-envelope placement");
        } catch (IllegalArgumentException | IllegalStateException expected) { }
    }
    private static void require(boolean value) {
        if (!value) throw new AssertionError();
    }
}
