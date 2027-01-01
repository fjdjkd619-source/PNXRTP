package org.powernukkitx.level.generator;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.ReentrantLock;

/** Same transplanted donor poll body tested on isolated fake queue objects only;
 * production overlay retains native manager and every native nested class byte. */
public final class Stage691DonorContracts {
    static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
    static void set(Object m,String n,Object value)throws Exception{
        Field f=m.getClass().getDeclaredField(n);f.setAccessible(true);f.set(m,value);
    }
    static boolean queued(Object req)throws Exception{
        Field f=req.getClass().getDeclaredField("queued");f.setAccessible(true);return f.getBoolean(req);
    }
    static Object request(Class<?> type,long key,ChunkGenerationState state,boolean queued)throws Exception{
        Constructor<?> c=type.getDeclaredConstructor(long.class,int.class,int.class,ChunkGenerationState.class);c.setAccessible(true);
        Object out=c.newInstance(key,(int)(key>>32),(int)key,state);set(out,"queued",queued);return out;
    }
    public static void main(String[] args)throws Exception{
        Class<?> m=Class.forName("org.powernukkitx.level.generator.ChunkGenerationManager");
        Object owner=m.getDeclaredConstructor().newInstance(); // isolated donor stub only, not the native manager
        Class<?> r=Class.forName(m.getName()+"$GenerationRequest");
        Method poll=m.getDeclaredMethod("pollReservedLighting",long.class);poll.setAccessible(true);
        var lock=new ReentrantLock();var count=new AtomicInteger(3);var failure=new AtomicReference<Object>();
        var deque=new ArrayDeque<Object>();var by=new Long2ObjectOpenHashMap<Object>();
        var registry=new EnumMap<ChunkGenerationState,Long2ObjectOpenHashMap<Object>>(ChunkGenerationState.class);
        registry.put(ChunkGenerationState.NEEDS_LIGHTING,by);
        set(owner,"generationQueueLock",lock);set(owner,"pendingCount",count);set(owner,"permanentFailure",failure);
        set(owner,"requestsByState",registry);set(owner,"pending",deque);
        Object a=request(r,10,ChunkGenerationState.NEEDS_LIGHTING,true);
        Object wanted=request(r,11,ChunkGenerationState.NEEDS_LIGHTING,true);
        Object z=request(r,12,ChunkGenerationState.NEEDS_LIGHTING,true);
        deque.add(a);deque.add(wanted);deque.add(z);by.put(10,a);by.put(11,wanted);by.put(12,z);
        req(poll.invoke(owner,11L)==wanted,"exact native candidate identity");
        req(count.get()==2&&deque.peekFirst()==a&&deque.peekLast()==z&&deque.size()==2,"only selected existing queue entry removed, original order retained");
        req(!queued(wanted)&&queued(a)&&queued(z)&&by.get(11L)==wanted,"selected flag false map ownership retained");
        req(poll.invoke(owner,11L)==null&&count.get()==2,"idempotent no double decrement");
        Object missing=request(r,20,ChunkGenerationState.NEEDS_LIGHTING,true);by.put(20,missing);
        req(poll.invoke(owner,20L)==null&&count.get()==2&&queued(missing),"missing deque entry unchanged");
        Object replaced=request(r,10,ChunkGenerationState.NEEDS_LIGHTING,false);by.put(10,replaced);
        req(poll.invoke(owner,10L)==null&&count.get()==2&&deque.peekFirst()==a,"replaced registration untouched");
        Object wrong=request(r,12,ChunkGenerationState.NEEDS_GENERATION,true);by.put(12,wrong);
        req(poll.invoke(owner,12L)==null&&count.get()==2&&deque.peekLast()==z,"wrong stage refused");
        by.put(12,z);failure.set(new Object());
        req(poll.invoke(owner,12L)==null&&count.get()==2&&deque.peekLast()==z,"halted manager refuses");
        failure.set(null);count.set(0);
        req(poll.invoke(owner,12L)==null&&count.get()==0&&deque.peekLast()==z,"no count underflow");
        req(!lock.isHeldByCurrentThread(),"lock released on every outcome");
        System.out.println("P121_STAGE691_DONOR_POLL_CONTRACT_PASS selected identity order count registry duplicate stale state halt");
    }
}
