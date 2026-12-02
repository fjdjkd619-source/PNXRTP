package org.powernukkitx.entity.ai.executor.villager;

import org.junit.jupiter.api.Test;
import org.powernukkitx.math.Vector3;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class WorkExecutorTest {

    @Test
    void verticallySeparatedCropWithZeroHorizontalDistanceProducesFiniteTarget() {
        Vector3 entity = new Vector3(12, 64, 7);
        Vector3 crop = new Vector3(12, 66, 7);

        Vector3 target = WorkExecutor.calculateCropTarget(entity, crop);

        assertEquals(crop.x, target.x);
        assertEquals(crop.y, target.y);
        assertEquals(crop.z, target.z);
        assertTrue(Double.isFinite(target.x));
        assertTrue(Double.isFinite(target.y));
        assertTrue(Double.isFinite(target.z));
    }

    @Test
    void cropTargetPreservesOneBlockHorizontalApproachWhenFartherAway() {
        Vector3 entity = new Vector3(0, 64, 0);
        Vector3 crop = new Vector3(4, 65, 0);

        Vector3 target = WorkExecutor.calculateCropTarget(entity, crop);

        assertEquals(3.0d, target.x, 1.0e-9);
        assertEquals(65.0d, target.y, 1.0e-9);
        assertEquals(0.0d, target.z, 1.0e-9);
    }
}
