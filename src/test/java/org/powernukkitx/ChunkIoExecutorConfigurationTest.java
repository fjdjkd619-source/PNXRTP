package org.powernukkitx;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ChunkIoExecutorConfigurationTest {

    @Test
    void queueCapacityScalesWithWorkerCountWithinSafeBounds() {
        assertEquals(64, Server.chunkIoQueueCapacity(1));
        assertEquals(256, Server.chunkIoQueueCapacity(4));
        assertEquals(4096, Server.chunkIoQueueCapacity(128));
    }

    @Test
    void queueCapacityRejectsInvalidWorkerCount() {
        assertThrows(IllegalArgumentException.class, () -> Server.chunkIoQueueCapacity(0));
        assertThrows(IllegalArgumentException.class, () -> Server.chunkIoQueueCapacity(-1));
    }
}
