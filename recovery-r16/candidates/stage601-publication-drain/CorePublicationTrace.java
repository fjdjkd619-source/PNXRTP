package org.powernukkitx.level.generator;

import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.format.Chunk;

/** Fixture-only monotonic observation. Original calls occur exactly once, same boolean result. */
public final class CorePublicationTrace {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.publicationDrainTrace");
    private static final int CAP=8192;
    private static final AtomicLong SEQ=new AtomicLong();
    private CorePublicationTrace(){}
    public static void event(String kind,int x,int z,int detail){
        if(!ENABLED)return;
        long now=System.nanoTime(),n=SEQ.incrementAndGet();
        if(n<=CAP)System.out.println("P121_PUBLICATION_EVENT n="+n+" kind="+kind+" x="+x+" z="+z+" at="+now+" detail="+detail);
        else if(n==CAP+1)System.out.println("P121_PUBLICATION_TRACE_DROPPED");
    }
    public static boolean begin(Chunk chunk){
        boolean success=chunk.beginGenerationPublication();
        if(success)event("STORAGE",chunk.getX(),chunk.getZ(),0);
        return success;
    }
    public static boolean confirm(Chunk chunk){
        boolean success=chunk.confirmGenerationPublication();
        if(success)event("CONFIRM",chunk.getX(),chunk.getZ(),0);
        return success;
    }
    public static void available(Chunk chunk,boolean requested){
        chunk.setAvailable(requested);
        if(requested&&chunk.isAvailable())event("AVAILABLE",chunk.getX(),chunk.getZ(),0);
    }
    public static boolean scheduled(int x,int z,boolean accepted,int depth){
        if(accepted)event("SCHEDULE",x,z,depth);
        return accepted;
    }
}
