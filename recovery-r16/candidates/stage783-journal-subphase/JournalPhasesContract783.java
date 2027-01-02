package org.powernukkitx.terra.crosschunk.finalize;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Synthetic helper/marker contract only. Never starts Server, Level, PlacementJournal or a world. */
public final class JournalPhasesContract783 {
    static volatile long sink;
    static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
    static void work(){long x=sink;for(int i=0;i<200;i++)x=x*33+i;sink=x;}
    static void digest(boolean ack,boolean malformed) {
        if(ack)JournalPhases783.ackDigest();else JournalPhases783.preDigest();
        JournalPhases783.digestCount();work();if(!malformed)JournalPhases783.digestCountEnd();
        JournalPhases783.digestCompute();JournalPhases783.digestIterate();work();
        JournalPhases783.digestIterateEnd();JournalPhases783.digestComputeEnd();
        if(ack)JournalPhases783.ackDigestEnd();else JournalPhases783.preDigestEnd();
    }
    static void one(int mode,boolean malformed,boolean foreign) throws Exception {
        OwnerPersistence779.Sample p=OwnerPersistence779.begin(false);req(p!=null,"synthetic outer sample");
        OwnerPersistence779.coordinatorEntry();
        if(foreign){
            Thread t=new Thread(()->{JournalPhases783.preLock();JournalPhases783.preLocked();JournalPhases783.flush();},"foreign-contract");
            t.start();t.join();
        }
        JournalPhases783.preLock();work();JournalPhases783.preLocked();
        digest(false,malformed);JournalPhases783.preUnlock();work();JournalPhases783.preUnlocked();JournalPhases783.preReturn();
        JournalPhases783.readLock();work();JournalPhases783.readLocked();
        JournalPhases783.readApplied();work();JournalPhases783.readAppliedEnd();
        JournalPhases783.readUnlock();JournalPhases783.readUnlocked();JournalPhases783.readReturn();
        if(mode==0){OwnerPersistence779.returnEarly();OwnerPersistence779.finish(p,true);return;}
        OwnerPersistence779.save();OwnerPersistence779.entity();OwnerPersistence779.blockEntity();
        OwnerPersistence779.physics();OwnerPersistence779.ack();
        JournalPhases783.ackLock();work();JournalPhases783.ackLocked();
        digest(true,false);JournalPhases783.ackApplied();work();JournalPhases783.ackAppliedEnd();
        if(mode==2){
            JournalPhases783.ackIndex();work();JournalPhases783.ackIndexEnd();
            JournalPhases783.ackAppend();work();JournalPhases783.ackAppendEnd();
            JournalPhases783.ackHistory();work();JournalPhases783.ackHistoryEnd();
            JournalPhases783.ackWrite();work();JournalPhases783.ackWriteEnd();
        }
        JournalPhases783.ackUnlock();JournalPhases783.ackUnlocked();
        if(mode==1)JournalPhases783.ackExisting();else JournalPhases783.ackNew();
        OwnerPersistence779.ackReturned();OwnerPersistence779.returnAck();OwnerPersistence779.finish(p,true);
    }
    static void failed(){
        OwnerPersistence779.Sample p=OwnerPersistence779.begin(false);req(p!=null,"synthetic failure outer");
        OwnerPersistence779.coordinatorEntry();JournalPhases783.preLock();JournalPhases783.preLocked();
        JournalPhases783.preDigest(); // original digest throws: no end/return; original finally unlock still represented
        JournalPhases783.preUnlock();JournalPhases783.preUnlocked();
        OwnerPersistence779.finish(p,false); // actual helper flush must mark invalid, not manufacture success
    }
    static List<String> rows(String data){return data.lines().filter(l->l.startsWith("P121_STAGE783_JOURNAL ")).toList();}
    static void row(String line,int id,int ret,String returns,boolean valid){
        req(line.startsWith("P121_STAGE783_JOURNAL id="+id+" outerReturn="+ret+" returns="+returns+" "),line);
        req(line.endsWith(" valid="+valid),line);
        String[] parts=line.split(" ");for(String key:List.of("counts","wallNs","cpuNs")){
           String v=java.util.Arrays.stream(parts).filter(x->x.startsWith(key+"=")).findFirst().orElseThrow().substring(key.length()+1);
           String[] a=v.split(",");req(a.length==36,"metric shape "+key);for(String x:a)req(Long.parseLong(x)>=0,"negative "+key);
        }
    }
    public static void main(String[] args)throws Exception{
        req(args.length==1 && OwnerPersistence779.ENABLED,"outer profile enabled for contract");
        req(!JournalPhases783.selected(0)&&JournalPhases783.selected(1)&&!JournalPhases783.selected(2)&&
            JournalPhases783.selected(509)&&!JournalPhases783.selected(512)&&!JournalPhases783.selected(513),"fixed chronology");
        String mode=args[0];req(List.of("off","unarmed","on").contains(mode),"mode");
        if(mode.equals("off"))req(!JournalPhases783.ENABLED&&!JournalPhases783.armForContract(),"OFF");
        if(mode.equals("unarmed"))req(JournalPhases783.ENABLED,"unarmed ON");
        if(mode.equals("on"))req(JournalPhases783.ENABLED&&JournalPhases783.armForContract()&&!JournalPhases783.armForContract(),"single explicit synthetic arm");
        ByteArrayOutputStream buffer=new ByteArrayOutputStream();PrintStream original=System.out;
        long start=System.nanoTime();
        try(var capture=new PrintStream(buffer,true,StandardCharsets.UTF_8)){
            System.setOut(capture);
            for(int i=1;i<=16;i++)one(i==5?0:i==9?1:2,i==13,i==1);
            failed();
        }finally{System.setOut(original);}
        long elapsed=System.nanoTime()-start;String all=buffer.toString(StandardCharsets.UTF_8);List<String> r=rows(all);
        req(all.lines().filter(l->l.startsWith("P121_STAGE779_PERSIST ")).count()==17,"outer rows retained");
        if(!mode.equals("on"))req(r.isEmpty(),"unarmed/OFF journal rows");
        else{
            req(r.size()==5,"fixed selected rows "+r.size());
            row(r.get(0),1,2,"1,1,2",true);row(r.get(1),5,1,"1,1,0",true);
            row(r.get(2),9,2,"1,1,1",true);row(r.get(3),13,2,"1,1,2",false);
            row(r.get(4),17,0,"0,0,0",false);
            for(String l:r)System.out.println(l);
        }
        var b=ManagementFactory.getThreadMXBean();req(b.isCurrentThreadCpuTimeSupported()&&b.isThreadCpuTimeEnabled(),"CPU clock actual");
        int loops=100000;long w=System.nanoTime(),c=b.getCurrentThreadCpuTime();
        for(int i=0;i<loops;i++){sink^=System.nanoTime();sink^=b.getCurrentThreadCpuTime();}
        long dc=b.getCurrentThreadCpuTime()-c,dw=System.nanoTime()-w;
        req(dc>=0&&dw>0,"clock observed");
        System.out.println("P121_STAGE783_CONTRACT mode="+mode+" rows="+r.size()+" outerRows=17 syntheticElapsedNs="+elapsed+
             " clockPairs="+loops+" clockLoopWallNs="+dw+" clockLoopCpuNs="+dc+" native=false");
    }
}
