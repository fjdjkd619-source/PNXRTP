package org.powernukkitx.level.format.leveldb;

import org.iq80.leveldb.Options;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.api.extension.ExtendWith;
import org.powernukkitx.GameMockExtension;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;

import java.io.IOException;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

@ExtendWith(GameMockExtension.class)
class LevelDBStorageDurableWriteTest {
    @TempDir
    Path directory;

    @Test
    void durableWriteRejectsChunksBeforeCompleteGeneration() throws Exception {
        LevelDBStorage storage = new LevelDBStorage(1, directory.toString(), new Options().createIfMissing(true));
        try {
            IChunk chunk = mock(IChunk.class);
            when(chunk.getX()).thenReturn(4);
            when(chunk.getZ()).thenReturn(-3);
            when(chunk.getGenerationState()).thenReturn(ChunkGenerationState.NEEDS_COMPLETION);

            assertThrows(IOException.class, () -> storage.writeChunkDurable(chunk));
        } finally {
            storage.close();
        }
    }

    @Test
    void ordinaryWriteStillSkipsChunksBeforeCompleteGeneration() throws Exception {
        LevelDBStorage storage = new LevelDBStorage(1, directory.toString(), new Options().createIfMissing(true));
        try {
            IChunk chunk = mock(IChunk.class);
            when(chunk.getGenerationState()).thenReturn(ChunkGenerationState.POPULATING);

            assertDoesNotThrow(() -> storage.writeChunk(chunk));
        } finally {
            storage.close();
        }
    }
}
