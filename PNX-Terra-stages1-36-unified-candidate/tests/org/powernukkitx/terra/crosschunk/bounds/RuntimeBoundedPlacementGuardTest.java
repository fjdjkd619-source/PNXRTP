package org.powernukkitx.terra.crosschunk.bounds;

import java.util.List;

public final class RuntimeBoundedPlacementGuardTest {
    public static void main(String[] args) {
        var profile = new ScriptBoundsProfile("overworld", "runtime_root",
                new Bounds3i(-2, -2, -2, 2, 2, 2),
                new Bounds3i(-3, -4, -3, 3, 4, 3),
                2, 2, 1, List.of("*"),
                "RUNTIME_BOUNDED_FALLBACK; test envelope");
        var guard = new PlacementRuntimeGuard(profile, 100, 64, -100, Bounds3i.QuarterTurn.NONE);
        guard.beforeWrite(100, 64, -100);
        guard.beforeRead(100, 64, -100, true);
        guard.beforeEntitySpawn(100, 64, -100);
        var snapshot = guard.complete();
        if (snapshot.writes() != 1 || snapshot.reads() != 1 || snapshot.entitySpawns() != 1)
            throw new AssertionError("runtime guard did not account for bounded operations");

        var entityGuard = new PlacementRuntimeGuard(profile, 0, 0, 0, Bounds3i.QuarterTurn.NONE);
        entityGuard.beforeWrite(0, 0, 0);
        entityGuard.beforeBlockEntityIntent(0, 0, 0);
        entityGuard.beforeBlockEntityIntent(1, 0, 0);
        boolean entityRejected = false;
        try { entityGuard.beforeBlockEntityIntent(2, 0, 0); }
        catch (BoundsViolationException expected) { entityRejected = true; }
        if (!entityRejected) throw new AssertionError("block entity intents escaped their independent bounded budget");

        var outOfBounds = new PlacementRuntimeGuard(profile, 0, 0, 0, Bounds3i.QuarterTurn.NONE);
        boolean rejected = false;
        try { outOfBounds.beforeWrite(3, 0, 0); }
        catch (BoundsViolationException expected) { rejected = true; }
        if (!rejected) throw new AssertionError("runtime guard accepted a write outside the envelope");
        try {
            outOfBounds.beforeWrite(0, 0, 0);
            throw new AssertionError("failed guard unexpectedly accepted a later write");
        } catch (IllegalStateException expected) {
            if (!expected.getMessage().contains("write outside declared bounds: 3,0,0"))
                throw new AssertionError("failed guard did not preserve the original violation reason", expected);
        }

        var forcedRead = new PlacementRuntimeGuard(profile, 0, 0, 0, Bounds3i.QuarterTurn.NONE);
        rejected = false;
        try { forcedRead.beforeRead(0, 0, 0, false); }
        catch (BoundsViolationException expected) { rejected = true; }
        if (!rejected) throw new AssertionError("runtime guard allowed an unavailable forced read");
        try {
            forcedRead.beforeRead(0, 0, 0, true);
            throw new AssertionError("failed read guard unexpectedly reopened");
        } catch (IllegalStateException expected) {
            if (!expected.getMessage().contains("read would force-load an unavailable chunk at 0,0,0"))
                throw new AssertionError("failed read guard lost its original failure reason", expected);
        }

        var overBudget = new PlacementRuntimeGuard(profile, 0, 0, 0, Bounds3i.QuarterTurn.NONE);
        overBudget.beforeWrite(0, 0, 0);
        overBudget.beforeWrite(1, 0, 0);
        rejected = false;
        try { overBudget.beforeWrite(2, 0, 0); }
        catch (BoundsViolationException expected) { rejected = true; }
        if (!rejected) throw new AssertionError("runtime guard accepted a write beyond its budget");

        var deferredWriteInspection = new PlacementRuntimeGuard(profile, 0, 0, 0, Bounds3i.QuarterTurn.NONE);
        deferredWriteInspection.beforeWrite(2, 0, 0);
        deferredWriteInspection.beforeDeferredWriteInspection(2, 0, 0);
        var deferredSnapshot = deferredWriteInspection.snapshot();
        if (deferredSnapshot.state() != PlacementRuntimeGuard.State.OPEN
                || deferredSnapshot.writes() != 1 || deferredSnapshot.reads() != 0
                || deferredSnapshot.observedReads() == null) {
            throw new AssertionError("deferred cross-chunk write inspection must stay bounded without forcing a read");
        }
        rejected = false;
        try { deferredWriteInspection.beforeDeferredWriteInspection(3, 0, 0); }
        catch (BoundsViolationException expected) { rejected = true; }
        if (!rejected) throw new AssertionError("deferred write inspection escaped the write envelope");
        deferredWriteInspection.abort();

        var unavailableRead = new PlacementRuntimeGuard(profile, 0, 0, 0, Bounds3i.QuarterTurn.NONE);
        unavailableRead.beforeUnavailableRead(3, 0, 0);
        var unavailableSnapshot = unavailableRead.snapshot();
        if (unavailableSnapshot.state() != PlacementRuntimeGuard.State.OPEN || unavailableSnapshot.reads() != 1)
            throw new AssertionError("bounded unavailable read must be counted without failing placement");
        rejected = false;
        try { unavailableRead.beforeUnavailableRead(4, 0, 0); }
        catch (BoundsViolationException expected) { rejected = true; }
        if (!rejected) throw new AssertionError("unavailable read escaped the declared read envelope");
        unavailableRead.abort();

        System.out.println("RuntimeBoundedPlacementGuardTest: PASS");
    }
}
