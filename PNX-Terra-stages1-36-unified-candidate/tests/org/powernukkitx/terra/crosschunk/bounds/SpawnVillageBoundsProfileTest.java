package org.powernukkitx.terra.crosschunk.bounds;

import java.util.List;
import org.powernukkitx.terra.crosschunk.validation.BoundsCatalogValidator;

/** Regression for the exact candidate scripts, not a claim of world generation. */
public final class SpawnVillageBoundsProfileTest {
    public static void main(String[] args) {
        var village = OrigenBoundsCatalog.resolveRuntimeProfile("fantasy_village");
        require(village != OrigenBoundsCatalog.boundedFallbackProfile(), "village rejected");
        require(village.writeBounds().equals(new Bounds3i(-43, -5, -43, 43, 16, 43)),
                "original village bounds are stale");
        require(village.readBounds().equals(village.writeBounds()), "village read bounds");
        require(village.maxBlockWrites() == 22_666 && village.maxBlockReads() == 22_666,
                "village must account for every inclusive cuboid and forced-write read");
        var root = OrigenBoundsCatalog.resolveRuntimeProfile("FANTASY_SPAWN_VILLAGE", "fantasy_spawn_village");
        require(root != OrigenBoundsCatalog.boundedFallbackProfile(), "wrapper rejected");
        require(root == OrigenBoundsCatalog.find("overworld:fantasy_spawn_village").orElseThrow(),
                "namespaced lookup");
        require(root == OrigenBoundsCatalog.allVerified().get("fantasy_spawn_village"), "not audited");
        require(root.writeBounds().equals(new Bounds3i(-47, -8, -47, 47, 253, 47)),
                "wrapper bounds are not exact");
        require(root.readBounds().equals(root.writeBounds()), "wrapper read bounds");
        require(root.maxBlockWrites() == 2_396_241 && root.maxBlockReads() == 4_896_166,
                "wrapper budgets must include conditional probes, native reads, and child");
        require(root.maxEntitySpawns() == 0 && village.maxEntitySpawns() == 0, "no entity budget");
        require(root.transitiveDependencies().equals(List.of("fantasy_spawn_village", "fantasy_village")),
                "exact child closure");
        require(root.allowsNestedStructure("fantasy_village"), "child denied");
        require(!root.allowsNestedStructure("fantasy_castle_keep")
                && !root.allowsNestedStructure("*"), "unrelated nested structure admitted");
        require(OrigenBoundsCatalog.resolveRuntimeProfile("FANTASY_SPAWN_VILLAGE", "unknown_spawn")
                == OrigenBoundsCatalog.boundedFallbackProfile(), "unknown root not fail-closed");
        require(BoundsCatalogValidator.validateEnabled(List.of("fantasy_spawn_village", "fantasy_village"),
                List.of(root, village)).valid(), "audited profiles invalid");

        for (var rotation : Bounds3i.QuarterTurn.values()) {
            var guard = new PlacementRuntimeGuard(root, 0, 66, 0, rotation);
            for (int x : new int[]{-47, 47}) for (int y : new int[]{58, 319})
                for (int z : new int[]{-47, 47}) {
                    guard.beforeWrite(x, y, z);
                    guard.beforeRead(x, y, z, true);
                }
            require(guard.complete().state() == PlacementRuntimeGuard.State.COMPLETED, "corners rejected");
        }
        int[][] outside = {{-48,66,0},{48,66,0},{0,57,0},{0,320,0},{0,66,-48},{0,66,48}};
        for (int[] p : outside) {
            reject(() -> new PlacementRuntimeGuard(root, 0, 66, 0, Bounds3i.QuarterTurn.NONE)
                    .beforeWrite(p[0], p[1], p[2]));
            reject(() -> new PlacementRuntimeGuard(root, 0, 66, 0, Bounds3i.QuarterTurn.NONE)
                    .beforeRead(p[0], p[1], p[2], true));
        }
        reject(() -> new PlacementRuntimeGuard(root, 0, 66, 0, Bounds3i.QuarterTurn.NONE)
                .beforeRead(0, 66, 0, false));
        reject(() -> new PlacementRuntimeGuard(root, 0, 66, 0, Bounds3i.QuarterTurn.NONE)
                .beforeEntitySpawn(0, 66, 0));
        var writes = new PlacementRuntimeGuard(root, 0, 66, 0, Bounds3i.QuarterTurn.NONE);
        for (int i = 0; i < root.maxBlockWrites(); i++) writes.beforeWrite(0, 66, 0);
        reject(() -> writes.beforeWrite(0, 66, 0));
        var reads = new PlacementRuntimeGuard(root, 0, 66, 0, Bounds3i.QuarterTurn.NONE);
        for (int i = 0; i < root.maxBlockReads(); i++) reads.beforeRead(0, 66, 0, true);
        reject(() -> reads.beforeRead(0, 66, 0, true));
        System.out.println("SpawnVillageBoundsProfileTest: PASS");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private static void reject(Runnable action) {
        try { action.run(); }
        catch (BoundsViolationException expected) { return; }
        throw new AssertionError("Guard unexpectedly accepted an invalid operation");
    }
}
