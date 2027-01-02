package org.powernukkitx.level.generator.object;
import java.util.concurrent.atomic.AtomicInteger;

/** Bounded, opt-in mechanism witness, no throughput inference or per-call counters. */
public final class Stage764CoordinateTrace {
 private static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.stage764.primitiveCoordinates")&&Boolean.getBoolean("pnxterra.fixture.stage764.coordinateTrace");
 private static final AtomicInteger SEEN=new AtomicInteger();
 private Stage764CoordinateTrace(){}
 public static void observed(boolean hit){
    if(!TRACE)return;
    try{
       String thread=Thread.currentThread().getName();
       int worker=thread.equals("ComputeThreadPool-thread-0")?0:thread.equals("ComputeThreadPool-thread-1")?1:-1;
       if(worker<0)return;
       int bit=1<<(worker*2+(hit?1:0));
       int old=SEEN.get();
       if((old&bit)==0&&SEEN.compareAndSet(old,old|bit))System.out.println("P121_STAGE764_COORDINATE_LOOKUP hit="+hit+" worker="+worker+" wallMs="+System.currentTimeMillis());
    }catch(RuntimeException ignored){/* optional diagnostics cannot change native return */}
 }
}
