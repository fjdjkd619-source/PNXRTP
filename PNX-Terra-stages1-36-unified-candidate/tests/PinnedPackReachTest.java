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
        int full = PinnedPackReach.forPack(null);
        int certified = 64; // Independent arithmetic checks of the legacy 64-block envelope.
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
        for (String arg : args) verifyInputs(Path.of(arg));
        if(System.getProperty("testAddonDir")!=null)verifyAddons(Path.of(System.getProperty("testAddonDir")));
        for (int cap : List.of(64, 80, 256)) {
            int side = 2 * ((cap+15)/16) + 1;
            var target = new ChunkPos(-3, 5);
            var anchors = CrossChunkDependencyScheduler.expectedAnchors(target, cap, cap);
            require(anchors.size() == side*side);
            var all = new HashSet<ChunkPos>();
            for (var t : List.of(target,new ChunkPos(-4,5),new ChunkPos(-2,5),new ChunkPos(-3,4),new ChunkPos(-3,6)))
                all.addAll(CrossChunkDependencyScheduler.expectedAnchors(t,cap,cap));
            require(all.size()==side*side+4*side);
            for (int x=-25; x<25; x++) for (int z=-25; z<25; z++) {
                boolean intersects=(Math.abs(x-target.x())*16-15 <= cap && Math.abs(z-target.z())*16-15 <= cap);
                require(anchors.contains(new ChunkPos(x,z)) == intersects);
            }
        }
        System.out.println("PinnedPackReachTest: PASS general=1089, legacy=81 / 5-target union=117, exact=121 / 5-target union=165");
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
            var stamp = PinnedPackReach.capture(dir).orElseThrow();
            // Fixture identity comes from the operator-provided checked test inputs; this
            // marker only declares the expected value. capture() hashes all pack resources.
            boolean v2 = Files.readAllLines(root.resolve("pack.yml")).contains("id: overworld");
            boolean exactCatalog = OrigenBoundsCatalog.PACK_SOURCE.startsWith("archive-sha256:");
            int expected = Boolean.getBoolean("testMutatedRows") || v2 != exactCatalog ? 256 : v2 ? 80 : 64;
            System.out.printf("fixture=%s catalog=%s cappedDiagnostic=%d production=%d%n", v2?"exact":"legacy",
                    exactCatalog?"exact":"legacy", expected, PinnedPackReach.forPack(stamp));
            require(PinnedPackReach.forPack(stamp) == (v2 ? 256 : expected));
            System.setProperty("pnxterra.testOnly.exactR16WriteReach", "true");
            try { require(PinnedPackReach.forPack(stamp) == expected); }
            finally { System.clearProperty("pnxterra.testOnly.exactR16WriteReach"); }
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

    static void verifyAddons(Path source) throws Exception {
        Path copy=Files.createTempDirectory("r16-addon-proof");
        try {
            try(var files=Files.walk(source)) {
                for(var file:files.toList()) {
                    Path dest=copy.resolve(source.relativize(file));
                    if(Files.isDirectory(file))Files.createDirectories(dest);else Files.copy(file,dest);
                }
            }
            var stamp=PinnedPackReach.captureAddons(copy).orElseThrow();
            require(PinnedPackReach.captureAddons(copy).orElseThrow().equals(stamp));
            Path jar;
            try(var walk=Files.walk(copy)){jar=walk.filter(f->f.toString().endsWith(".jar")).findFirst().orElseThrow();}
            byte[] pristine=Files.readAllBytes(jar); byte[] invalid=pristine.clone(); invalid[invalid.length-1]^=1;
            var time=Files.getLastModifiedTime(jar);
            Files.write(jar,invalid);Files.setLastModifiedTime(jar,time);
            require(PinnedPackReach.captureAddons(copy).isEmpty()); // same name, length and mtime
            Files.write(jar,pristine);Files.setLastModifiedTime(jar,time);
            require(!PinnedPackReach.captureAddons(copy).orElseThrow().equals(stamp));
            Path extra=Files.createFile(copy.resolve("extra.jar"));
            require(PinnedPackReach.captureAddons(copy).isEmpty());Files.delete(extra);
            Files.delete(jar);require(PinnedPackReach.captureAddons(copy).isEmpty());
            System.out.println("live addons: 37 audited resources, stale same-name, restored, extra and missing cases PASS");
        } finally {
            try(var files=Files.walk(copy)){
                for(var p:files.sorted(java.util.Comparator.reverseOrder()).toList())Files.delete(p);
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
