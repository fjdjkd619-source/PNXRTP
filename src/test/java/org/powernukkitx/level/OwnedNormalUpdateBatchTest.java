package org.powernukkitx.level;

import org.junit.jupiter.api.Test;
import org.powernukkitx.level.format.IChunk;

import java.io.IOException;
import java.lang.reflect.Proxy;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.*;

final class OwnedNormalUpdateBatchTest {
    private static IChunk chunk(){
        return (IChunk)Proxy.newProxyInstance(IChunk.class.getClassLoader(),new Class<?>[]{IChunk.class},
                (p,m,a)->{throw new AssertionError("batch must not call chunk: "+m.getName());});
    }
    @Test void callbackRunsOnceAndDrainCannotBeForged()throws Exception{
        var calls=new AtomicInteger();
        IChunk expected=chunk();
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,expected),2,calls::incrementAndGet);
        assertSame(expected,batch.expectedChunk(0));
        assertNull(batch.expectedChunk(1));
        assertFalse(batch.hasStarted());
        assertTrue(batch.drained().complete(99));
        assertFalse(batch.drained().isDone());
        assertTrue(batch.beginEffect());batch.processed();
        assertTrue(batch.beginEffect());batch.processed();
        assertEquals(1,calls.get());
        assertEquals(2,batch.drained().join());
        assertFalse(batch.beginEffect());
    }
    @Test void directDrainDoesNotFinishSynchronousCascades()throws Exception{
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),1,()->{});
        assertThrows(IllegalStateException.class,()->batch.reserveCausal(1));
        assertTrue(batch.beginEffect());
        assertThrows(IllegalStateException.class,()->batch.reserveCausal(24577));
        batch.reserveCausal(1);batch.processed();
        assertEquals(1,batch.drained().join());
        assertFalse(batch.synchronousCascadesDrained().isDone());
        assertTrue(batch.beginCausalEffect());
        batch.reserveCausal(2);batch.causalProcessed();
        assertTrue(batch.beginCausalEffect());batch.causalProcessed();
        assertTrue(batch.beginCausalEffect());batch.causalProcessed();
        assertEquals(3,batch.synchronousCascadesDrained().join());
        assertFalse(batch.beginCausalEffect());
        assertThrows(IllegalStateException.class,()->batch.reserveCausal(1));
    }
    @Test void lateActorDescendantsNeverReopenSynchronousDrainAndShareBound()throws Exception{
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),1,()->{});
        assertThrows(IllegalStateException.class,()->batch.reserveActorCausal(1));
        assertTrue(batch.beginEffect());
        batch.reserveCausal(2);batch.processed();
        assertTrue(batch.beginCausalEffect());batch.causalProcessed();
        assertTrue(batch.beginCausalEffect());batch.causalProcessed();
        assertEquals(2,batch.synchronousCascadesDrained().join());
        batch.reserveActorCausal(2);
        assertEquals(2,batch.actorCascadesPending());
        assertTrue(batch.beginActorCausalEffect());batch.actorCausalProcessed();
        batch.reserveActorCausal(1);
        assertTrue(batch.beginActorCausalEffect());batch.actorCausalProcessed();
        assertTrue(batch.beginActorCausalEffect());batch.actorCausalProcessed();
        assertEquals(0,batch.actorCascadesPending());assertEquals(3,batch.actorCascadesProcessed());
        assertEquals(2,batch.synchronousCascadesDrained().join());
        assertFalse(batch.beginActorCausalEffect());
        assertThrows(IllegalStateException.class,()->batch.reserveActorCausal(24572));
        batch.reserveActorCausal(24571);assertEquals(24571,batch.actorCascadesPending());
        batch.fail(new IllegalStateException("late actor failed"));
        assertFalse(batch.beginActorCausalEffect());assertTrue(batch.hasFailed());
        assertThrows(IllegalStateException.class,()->batch.reserveActorCausal(1));
    }
    @Test void asynchronousActorFailureRemainsObservableAfterBothDrains()throws Exception{
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),1,()->{});
        assertFalse(batch.mayContinueOwnedActor());
        assertFalse(batch.hasFailed());
        assertTrue(batch.beginEffect());batch.processed();
        assertEquals(1,batch.drained().join());
        assertEquals(0,batch.synchronousCascadesDrained().join());
        assertTrue(batch.mayContinueOwnedActor());
        batch.fail(new IllegalStateException("native actor escaped its admission"));
        assertTrue(batch.hasFailed());
        assertFalse(batch.mayContinueOwnedActor());
        assertEquals(1,batch.drained().join()); // past direct drain is still a historical fact
    }
    @Test void cancellationAfterDirectDrainPoisonsPendingCascades()throws Exception{
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),1,()->{});
        assertTrue(batch.beginEffect());batch.reserveCausal(1);batch.processed();
        batch.close();assertEquals(1,batch.drained().join());
        assertTrue(batch.synchronousCascadesDrained().isCompletedExceptionally());
        assertFalse(batch.beginCausalEffect());
    }
    @Test void cancellationBeforeFirstEffectDoesNotInvokeCallback()throws Exception{
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),1,()->fail("cancelled callback"));
        batch.close();assertFalse(batch.beginEffect());assertFalse(batch.hasStarted());
        assertTrue(batch.drained().isCompletedExceptionally());
    }
    @Test void cancellationDuringCallbackDoesNotDispatch(){
        var reference=new AtomicReference<OwnedNormalUpdateBatch>();
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),1,()->reference.get().close());reference.set(batch);
        assertDoesNotThrow(()->assertFalse(batch.beginEffect()));
        assertTrue(batch.hasStarted());
        assertTrue(batch.drained().isCompletedExceptionally());
    }
    @Test void callbackExceptionPoisonsWhenCallerReportsFailure(){
        var failure=new IOException("durability failed");
        var batch=new OwnedNormalUpdateBatch(Map.of(0L,chunk()),2,()->{throw failure;});
        assertSame(failure,assertThrows(IOException.class,batch::beginEffect));
        batch.fail(failure);
        assertFalse(batch.hasStarted());
        assertDoesNotThrow(()->assertFalse(batch.beginEffect()));
        assertTrue(batch.drained().isCompletedExceptionally());
    }
}
