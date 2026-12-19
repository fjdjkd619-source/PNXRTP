package org.powernukkitx.terra.crosschunk.bounds;

import java.util.List;

public final class Stage15AdapterGuardContractTest {
    public static void main(String[] args) {
        verifiedProfileReadEnvelopeIncludesWritePreflightReads();
        implicitWriteInspectionUsesWriteEnvelopeAndDoesNotConsumeScriptReadBudget();
        unknownProfilesUseStrictRuntimeEnvelope();
        runtimeBoundedEntityProfilesAreNotStaticallyVerified();
        nestedDependenciesAreExplicit();
        System.out.println("Stage15AdapterGuardContractTest: PASS");
    }

    private static ScriptBoundsProfile fixtureProfile() {
        return new ScriptBoundsProfile(
                "overworld", "fixture_root",
                new Bounds3i(-4, 0, -4, 4, 8, 4),
                new Bounds3i(-8, -2, -8, 8, 10, 8),
                8, 8, 0, List.of("fixture_root"), "unit-test fixture");
    }

    private static void verifiedProfileReadEnvelopeIncludesWritePreflightReads() {
        ScriptBoundsProfile profile = fixtureProfile();
        check(profile.readBounds().maxY() >= profile.writeBounds().maxY(),
                "BlockFunction pre-write read must fit inside read envelope");
        PlacementRuntimeGuard guard = new PlacementRuntimeGuard(profile, 0, 64, 0, Bounds3i.QuarterTurn.NONE);
        guard.beforeRead(5, 66, 5, true);
        guard.complete();
    }

    private static void implicitWriteInspectionUsesWriteEnvelopeAndDoesNotConsumeScriptReadBudget() {
        ScriptBoundsProfile profile = fixtureProfile();
        PlacementRuntimeGuard guard = new PlacementRuntimeGuard(profile, 0, 64, 0, Bounds3i.QuarterTurn.NONE);
        for (int i = 0; i < profile.maxBlockWrites(); i++) {
            guard.beforeWrite(0, 64, 0);
            guard.beforeImplicitWriteRead(0, 64, 0, true);
        }
        check(guard.snapshot().reads() == 0, "adapter inspection is accounted by write budget");
        expect(BoundsViolationException.class,
                () -> guard.beforeImplicitWriteRead(0, 64, 0, false));
        check(guard.snapshot().state() == PlacementRuntimeGuard.State.FAILED,
                "unloaded implicit read poisons the root placement");
    }

    private static void unknownProfilesUseStrictRuntimeEnvelope() {
        check(OrigenBoundsCatalog.find("castle").isEmpty(),
                "unknown structures are not misreported as statically certified");

        ScriptBoundsProfile fallback = OrigenBoundsCatalog.resolveRuntimeProfile("castle");
        check(fallback == OrigenBoundsCatalog.boundedFallbackProfile(),
                "unknown structures resolve to the shared fallback");

        ScriptBoundsProfile singleton = OrigenBoundsCatalog.resolveRuntimeProfile(
                "LAVA_FLOOR", "com.dfsek.terra.addons.palette.shortcut.block.SingletonStructure");
        check(singleton.maxBlockWrites() == 1 && singleton.maxBlockReads() == 0
                        && singleton.maxEntitySpawns() == 0
                        && singleton.writeBounds().minX() == 0 && singleton.writeBounds().maxX() == 0,
                "pinned singleton structure has one origin-only read/write and no entity budget");
        PlacementRuntimeGuard singletonGuard = new PlacementRuntimeGuard(
                singleton, 0, 64, 0, Bounds3i.QuarterTurn.NONE);
        singletonGuard.beforeWrite(0, 64, 0);
        singletonGuard.beforeImplicitWriteRead(0, 64, 0, true);
        check(singletonGuard.snapshot().writes() == 1 && singletonGuard.snapshot().reads() == 0,
                "singleton wrapper remains within its exact operation budget");
        check(OrigenBoundsCatalog.resolveRuntimeProfile("UNKNOWN_FEATURE",
                        "com.dfsek.terra.addons.ore.ores.VanillaOre")
                        == OrigenBoundsCatalog.boundedFallbackProfile(),
                "unknown vanilla ore feature remains deny-all");
        check(OrigenBoundsCatalog.resolveRuntimeProfile("IRON_ORE_HIGH",
                        "com.dfsek.terra.addons.ore.ores.VanillaOre")
                        == OrigenBoundsCatalog.find("IRON_ORE").orElseThrow(),
                "known high iron ore feature uses its underlying audited structure profile");
        check(OrigenBoundsCatalog.resolveRuntimeProfile("GRAVEL_DEPOSITS",
                        "com.dfsek.terra.addons.ore.ores.VanillaOre")
                        == OrigenBoundsCatalog.find("GRAVEL_DEPOSIT").orElseThrow(),
                "known deposit feature uses its underlying audited structure profile");
        check(OrigenBoundsCatalog.resolveRuntimeProfile("MOUNTAIN_RIVER_DRIPSTONE_DEPOSITS",
                        "com.dfsek.terra.addons.ore.ores.VanillaOre")
                        == OrigenBoundsCatalog.find("DRIPSTONE_DEPOSIT").orElseThrow(),
                "mountain river dripstone feature uses its audited deposit profile");

        if (fallback.evidence().contains("UNVERIFIED_DENY_ALL")) {
            check(fallback.writeBounds().minX() == 0 && fallback.writeBounds().maxX() == 0
                            && fallback.writeBounds().minY() == 0 && fallback.writeBounds().maxY() == 0
                            && fallback.writeBounds().minZ() == 0 && fallback.writeBounds().maxZ() == 0,
                    "source-only placeholder has a zero-sized write envelope");
            check(fallback.maxBlockWrites() == 0 && fallback.maxBlockReads() == 0
                            && fallback.maxEntitySpawns() == 0,
                    "source-only placeholder has no operation budget");
            PlacementRuntimeGuard denyAll = new PlacementRuntimeGuard(
                    fallback, 0, 64, 0, Bounds3i.QuarterTurn.NONE);
            expect(BoundsViolationException.class, () -> denyAll.beforeWrite(0, 64, 0));
            check(denyAll.snapshot().state() == PlacementRuntimeGuard.State.FAILED,
                    "source-only placeholder fails closed on the first write");
            return;
        }

        check(fallback.writeBounds().minX() == -32 && fallback.writeBounds().maxX() == 32
                        && fallback.writeBounds().minY() == -128 && fallback.writeBounds().maxY() == 128
                        && fallback.writeBounds().minZ() == -32 && fallback.writeBounds().maxZ() == 32,
                "runtime fallback enforces the finite X/Z ±32 and Y ±128 write envelope");
        check(fallback.readBounds().minX() == -32 && fallback.readBounds().maxX() == 32
                        && fallback.readBounds().minY() == -128 && fallback.readBounds().maxY() == 128
                        && fallback.readBounds().minZ() == -32 && fallback.readBounds().maxZ() == 32,
                "runtime fallback enforces the same finite read envelope");
        check(fallback.maxBlockWrites() == 65_536 && fallback.maxBlockReads() == 65_536
                        && fallback.maxEntitySpawns() == 0,
                "runtime fallback has finite operation budgets and disables entity spawning");
        check(fallback.allowsNestedStructure("dynamic_nested_structure"),
                "nested scripts share the same bounded root guard");
        int admittedReach = OrigenBoundsCatalog.allProfiles().values().stream()
                .mapToInt(profile -> Math.max(
                        Math.max(Math.abs(profile.writeBounds().minX()), Math.abs(profile.writeBounds().maxX())),
                        Math.max(Math.abs(profile.writeBounds().minZ()), Math.abs(profile.writeBounds().maxZ()))))
                .max().orElse(0);
        check(OrigenBoundsCatalog.maxHorizontalReach() == admittedReach,
                "dependency barrier covers every admitted catalog profile");
        if (OrigenBoundsCatalog.allProfiles().values().stream()
                .anyMatch(profile -> profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK"))) {
            check(OrigenBoundsCatalog.maxHorizontalReach() >= 256,
                    "dependency barrier includes the admitted 256-block runtime-bounded envelope");
            check(org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler
                            .expectedAnchors(new org.powernukkitx.terra.crosschunk.journal.ChunkPos(0, 0), 256, 256)
                            .size() == 1089,
                    "256-block envelope includes every source anchor that can overlap a target");
        }

        PlacementRuntimeGuard guard = new PlacementRuntimeGuard(fallback, 0, 64, 0, Bounds3i.QuarterTurn.NONE);
        guard.beforeWrite(32, 64, -32);
        expect(BoundsViolationException.class, () -> guard.beforeWrite(33, 64, 0));
        check(guard.snapshot().state() == PlacementRuntimeGuard.State.FAILED,
                "one out-of-envelope nested write fails the entire root placement");
    }

    private static void runtimeBoundedEntityProfilesAreNotStaticallyVerified() {
        // The required source-only suite intentionally uses the empty generated-catalog
        // placeholder. Full-report/integration generate the inventory before compiling.
        ScriptBoundsProfile profile = OrigenBoundsCatalog.find("mangrove_tree_procedural").orElse(null);
        if (profile == null) return;
        check(profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK"),
                "mangrove profile must remain explicitly runtime-bounded");
        check(profile.maxEntitySpawns() > 0,
                "entity-bearing runtime-bounded profile must retain its finite entity budget");
        expect(IllegalStateException.class,
                () -> OrigenBoundsCatalog.requireVerified("mangrove_tree_procedural"));
    }

    private static void nestedDependenciesAreExplicit() {
        ScriptBoundsProfile profile = fixtureProfile();
        check(profile.transitiveDependencies().contains("fixture_root"),
                "test fixture records its audited root reference");
        check(profile.allowsNestedStructure("fixture_root"),
                "only the recorded root dependency is allow-listed");
        check(!profile.allowsNestedStructure("unlisted_structure"),
                "unlisted nested structures are rejected");
    }

    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }

    private static void expect(Class<? extends Throwable> type, Runnable action) {
        try { action.run(); }
        catch (Throwable t) { if (type.isInstance(t)) return; throw new AssertionError(t); }
        throw new AssertionError("Expected " + type.getSimpleName());
    }
}
