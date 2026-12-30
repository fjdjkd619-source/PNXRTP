package org.powernukkitx.level.generator;

import org.junit.jupiter.api.Test;
import org.powernukkitx.Server;
import org.powernukkitx.config.ServerSettings;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.LevelProvider;
import org.powernukkitx.level.lighting.InitialLightingManager;

import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import static org.powernukkitx.level.generator.ChunkGenerationState.*;

/** Real Chunk fence + real patched manager, one actual worker, controlled async durable receipt. */
public final class DurableChunkPublicationTest {
    private static final class Fixture implements AutoCloseable {
        final ForkJoinPool pool = new ForkJoinPool(1);
        final Level level = mock(Level.class);
        final Generator generator = mock(Generator.class);
        final LevelProvider provider = mock(LevelProvider.class);
        final Map<Long,Chunk> chunks = new ConcurrentHashMap<>();
        final Map<Long,AtomicInteger> holds = new ConcurrentHashMap<>();
        final CompletableFuture<Void> entered = new CompletableFuture<>();
        final CompletableFuture<Void> receipt = new CompletableFuture<>();
        final AtomicInteger calls = new AtomicInteger();
        final java.util.concurrent.atomic.AtomicBoolean closing = new java.util.concurrent.atomic.AtomicBoolean();
        final ChunkGenerationManager manager;
        final Chunk target;
        Fixture() {
            var server=mock(Server.class);var settings=mock(ServerSettings.class,RETURNS_DEEP_STUBS);
            when(level.isClosing()).thenAnswer(a->closing.get());when(level.getServer()).thenReturn(server);when(server.getSettings()).thenReturn(settings);
            when(settings.chunkSettings().generationQueueSize()).thenReturn(1);
            when(server.getComputeThreadPool()).thenReturn(pool);when(server.isRunning()).thenReturn(true);
            when(level.getPlayers()).thenReturn(Map.of());when(provider.getDimensionData()).thenReturn(DimensionEnum.OVERWORLD.getDimensionData());
            when(provider.getLevel()).thenReturn(level);
            var lighting=mock(InitialLightingManager.class);when(level.getInitialLightingManager()).thenReturn(lighting);when(lighting.process(any())).thenReturn(true);
            when(level.getPhysicalChunkIfLoaded(anyInt(),anyInt())).thenAnswer(a->chunks.get(Level.chunkHash(a.getArgument(0),a.getArgument(1))));
            when(level.acquireGenerationChunk(anyInt(),anyInt())).thenAnswer(a->chunk(a.getArgument(0),a.getArgument(1)));
            when(level.isChunkViewRetained(anyLong())).thenAnswer(a->(long)a.getArgument(0)==Level.chunkHash(0,0));
            doAnswer(a->{holds.computeIfAbsent(a.getArgument(0),k->new AtomicInteger()).incrementAndGet();return null;}).when(level).retainGenerationTask(anyLong());
            doAnswer(a->{assertTrue(holds.get((long)a.getArgument(0)).decrementAndGet()>=0,"retain underflow");return null;}).when(level).releaseGenerationTask(anyLong());
            when(generator.usesBoundedGenerationDemand()).thenReturn(true);when(generator.requiresDurableChunkPublication()).thenReturn(true);
            when(generator.getGenerationTasks()).thenReturn(List.of(new ChunkGenerationTask("terrain",NEEDS_GENERATION,GENERATING,NEEDS_LIGHTING,NEEDS_GENERATION,"first","last",ChunkGenerationDependency.NONE)));
            when(generator.runGenerationTaskAsync(any(),any())).thenReturn(CompletableFuture.completedFuture(null));
            when(generator.afterInitialLighting(any())).thenReturn(CompletableFuture.completedFuture(null));
            target=chunk(0,0);for(int x=-1;x<=1;x++)for(int z=-1;z<=1;z++)chunk(x,z);
            when(generator.afterChunkStorageComplete(any())).thenAnswer(a->{
                // Only target has a pending public COMPLETE demand. Other chunks
                // remain passive lighting neighbours in this controlled fixture.
                Chunk c=a.getArgument(0);assertSame(target,c);assertEquals(COMPLETE,c.getGenerationState());
                assertTrue(c.isGenerationPublicationPending());assertFalse(c.isAvailable());calls.incrementAndGet();entered.complete(null);return receipt;
            });
            manager=new ChunkGenerationManager(level,generator);
        }
        Chunk chunk(int x,int z){return chunks.computeIfAbsent(Level.chunkHash(x,z),key->{
            Chunk c=spy(Chunk.builder().levelProvider(provider).emptyChunk(x,z));
            doReturn(true).when(c).isInitiated();assertTrue(c.compareAndSetGenerationState(NEEDS_GENERATION,NEEDS_LIGHTING));return c;
        });}
        void drained()throws Exception{assertTrue(pool.awaitQuiescence(10,TimeUnit.SECONDS));for(var n:holds.values())assertEquals(0,n.get(),"leaked generation retain");}
        @Override public void close(){if(!receipt.isDone())receipt.completeExceptionally(new IOException("test cleanup"));pool.shutdownNow();}
    }
    @Test void delayedReceiptFencesEveryCompleteWaiterAndAvailability()throws Exception{
        try(var f=new Fixture()){
            var first=f.manager.requestToState(0,0,COMPLETE,false);f.entered.get(10,TimeUnit.SECONDS);
            assertFalse(first.isDone());assertTrue(f.target.isGenerationComplete());assertFalse(f.target.isAvailable());
            assertTrue(f.holds.get(f.target.getIndex()).get()>0,"publication must retain physical target");
            var late=f.manager.requestToState(0,0,COMPLETE,false);assertFalse(late.isDone());
            assertSame(f.target,f.manager.requestToState(0,0,NEEDS_LIGHTING,false).get(5,TimeUnit.SECONDS));
            f.manager.requestView(0,0);f.manager.onChunkLoaded(f.target);f.manager.onChunkViewAcquired(f.target);f.target.setAvailable(true);
            assertFalse(f.target.isAvailable(),"loaded/view/prewarm attempt bypassed fence");assertFalse(late.isDone());assertEquals(1,f.calls.get());
            assertTrue(f.pool.awaitQuiescence(5,TimeUnit.SECONDS),"async receipt blocked generation worker");
            f.receipt.complete(null);assertSame(f.target,first.get(5,TimeUnit.SECONDS));assertSame(f.target,late.get(5,TimeUnit.SECONDS));
            f.drained();assertFalse(f.target.isGenerationPublicationPending());assertTrue(f.target.isAvailable());assertEquals(1,f.calls.get());
        }
    }
    @Test void permanentFailureDoesNotPublishAndReleasesRetain()throws Exception{
        try(var f=new Fixture()){
            var first=f.manager.requestToState(0,0,COMPLETE,false);f.entered.get(10,TimeUnit.SECONDS);
            var late=f.manager.requestToState(0,0,COMPLETE,false);IOException disk=new IOException("controlled force failure");
            f.receipt.completeExceptionally(disk);assertThrows(ExecutionException.class,()->first.get(5,TimeUnit.SECONDS));
            assertThrows(ExecutionException.class,()->late.get(5,TimeUnit.SECONDS));f.drained();
            assertNotNull(f.manager.getPermanentFailure());assertSame(disk,f.manager.getPermanentFailure().getCause());
            assertTrue(f.target.isGenerationPublicationPending());f.target.setAvailable(true);assertFalse(f.target.isAvailable());
            assertThrows(ExecutionException.class,()->f.manager.requestToState(0,0,COMPLETE,false).get(5,TimeUnit.SECONDS));assertEquals(1,f.calls.get());
        }
    }
    @Test void closingDuringReceiptCancelsWaitersAndReleasesRetain()throws Exception{
        try(var f=new Fixture()){
            var first=f.manager.requestToState(0,0,COMPLETE,false);f.entered.get(10,TimeUnit.SECONDS);
            var late=f.manager.requestToState(0,0,COMPLETE,false);
            f.closing.set(true);
            f.receipt.complete(null);
            assertInstanceOf(CancellationException.class,assertThrows(ExecutionException.class,()->first.get(5,TimeUnit.SECONDS)).getCause());
            assertInstanceOf(CancellationException.class,assertThrows(ExecutionException.class,()->late.get(5,TimeUnit.SECONDS)).getCause());
            f.drained();assertNull(f.manager.getPermanentFailure());
            assertTrue(f.target.isGenerationPublicationPending());assertFalse(f.target.isAvailable());
        }
    }

}
