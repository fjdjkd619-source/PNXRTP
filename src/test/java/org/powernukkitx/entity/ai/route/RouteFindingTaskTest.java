package org.powernukkitx.entity.ai.route;

import org.junit.jupiter.api.Test;
import org.powernukkitx.entity.ai.route.finder.impl.SimpleFlatAStarRouteFinder;
import org.powernukkitx.entity.ai.route.posevaluator.WalkingPosEvaluator;
import org.powernukkitx.math.Vector3;

import java.util.concurrent.atomic.AtomicBoolean;

import static org.junit.jupiter.api.Assertions.*;

class RouteFindingTaskTest {

    @Test
    void failedSearchFinishesTaskWithoutPublishingAStaleRoute() {
        AtomicBoolean callbackInvoked = new AtomicBoolean();
        var task = new RouteFindingManager.RouteFindingTask(
                new StubRouteFinder(false), ignored -> callbackInvoked.set(true));
        task.setStart(new Vector3(0, 64, 0)).setTarget(new Vector3(8, 64, 8));

        task.compute();

        assertTrue(task.getFinished());
        assertFalse(task.getSuccessful());
        assertFalse(callbackInvoked.get());
    }

    @Test
    void thrownSearchFinishesTaskWithoutPublishingAStaleRoute() {
        AtomicBoolean callbackInvoked = new AtomicBoolean();
        var task = new RouteFindingManager.RouteFindingTask(
                new ThrowingRouteFinder(), ignored -> callbackInvoked.set(true));
        task.setStart(new Vector3(0, 64, 0)).setTarget(new Vector3(8, 64, 8));

        assertThrows(IllegalStateException.class, task::compute);

        assertTrue(task.getFinished());
        assertFalse(task.getSuccessful());
        assertFalse(callbackInvoked.get());
    }

    @Test
    void successfulSearchPublishesItsResult() {
        AtomicBoolean callbackInvoked = new AtomicBoolean();
        var task = new RouteFindingManager.RouteFindingTask(
                new StubRouteFinder(true), ignored -> callbackInvoked.set(true));
        task.setStart(new Vector3(0, 64, 0)).setTarget(new Vector3(8, 64, 8));

        task.compute();

        assertTrue(task.getFinished());
        assertTrue(task.getSuccessful());
        assertTrue(callbackInvoked.get());
    }

    private static final class ThrowingRouteFinder extends SimpleFlatAStarRouteFinder {
        private ThrowingRouteFinder() {
            super(new WalkingPosEvaluator(), null);
        }

        @Override
        public boolean search() {
            throw new IllegalStateException("synthetic route search failure");
        }
    }

    private static final class StubRouteFinder extends SimpleFlatAStarRouteFinder {
        private final boolean result;

        private StubRouteFinder(boolean result) {
            super(new WalkingPosEvaluator(), null);
            this.result = result;
        }

        @Override
        public boolean search() {
            return result;
        }
    }
}

