package org.powernukkitx.level.generator;

import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.IChunk;
import org.junit.jupiter.api.Test;

import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.atomic.AtomicInteger;

import static org.mockito.Mockito.mock;

import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class GenerateStageAsyncTest {
    @Test
    void defaultStageRunsOnCallingGenerationWorker() {
        Thread callingThread = Thread.currentThread();
        Thread[] applyingThread = new Thread[1];
        GenerateStage stage = new GenerateStage() {
            @Override
            public void apply(ChunkGenerateContext context) {
                applyingThread[0] = Thread.currentThread();
            }

            @Override
            public String name() {
                return "test";
            }
        };

        var completion = stage.applyAsync(new ChunkGenerateContext(null, null, null));

        assertTrue(completion.isDone());
        completion.join();
        assertSame(callingThread, applyingThread[0]);
    }

    @Test
    void defaultStageReturnsExceptionalCompletionWhenApplyFails() {
        IllegalStateException failure = new IllegalStateException("stage failed");
        GenerateStage stage = new GenerateStage() {
            @Override
            public void apply(ChunkGenerateContext context) {
                throw failure;
            }

            @Override
            public String name() {
                return "test";
            }
        };

        var completion = stage.applyAsync(new ChunkGenerateContext(null, null, null));

        CompletionException thrown = assertThrows(CompletionException.class, completion::join);
        assertSame(failure, thrown.getCause());
    }

    @Test
    void generatorContinuesAfterAsyncStageWithoutBlockingTheCaller() {
        CompletableFuture<Void> barrier = new CompletableFuture<>();
        AtomicInteger nextStageRuns = new AtomicInteger();
        GenerateStage first = new GenerateStage() {
            @Override
            public void apply(ChunkGenerateContext context) {
                throw new AssertionError("async stage must not use synchronous apply");
            }

            @Override
            public CompletableFuture<Void> applyAsync(ChunkGenerateContext context) {
                return barrier;
            }

            @Override
            public String name() {
                return "async";
            }
        };
        GenerateStage second = new GenerateStage() {
            @Override
            public void apply(ChunkGenerateContext context) {
                nextStageRuns.incrementAndGet();
            }

            @Override
            public String name() {
                return "after_async";
            }
        };
        Generator generator = new Generator(DimensionEnum.OVERWORLD.getDimensionData(), Map.of()) {
            @Override
            public void stages(GenerateStage.Builder ignored) {
                ignored.start(first).next(second);
            }

            @Override
            public String getName() {
                return "async-test";
            }
        };
        ChunkGenerationTask task = new ChunkGenerationTask("async-test", ChunkGenerationState.NEEDS_GENERATION,
                ChunkGenerationState.GENERATING, ChunkGenerationState.NEEDS_LIGHTING,
                ChunkGenerationState.NEEDS_GENERATION, first.name(), second.name(), ChunkGenerationDependency.NONE);

        CompletableFuture<Void> completion = generator.runGenerationTaskAsync(mock(IChunk.class), task);

        assertFalse(completion.isDone());
        assertTrue(nextStageRuns.get() == 0);
        barrier.complete(null);
        completion.join();
        assertTrue(nextStageRuns.get() == 1);
    }
}
