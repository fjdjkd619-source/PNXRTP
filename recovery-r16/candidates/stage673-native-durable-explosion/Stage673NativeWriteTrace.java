package org.powernukkitx.level.format;

import org.powernukkitx.block.BlockState;
import java.nio.file.*;
import java.util.concurrent.atomic.AtomicLong;

/** Bounded, exact fixture-only writer observation. Never changes the native write or reads another chunk. */
public final class Stage673NativeWriteTrace {
    private static final boolean ENABLED=fixture();
    private static final int TX=Integer.getInteger("pnxterra.fixture.stage673.x",1),TZ=Integer.getInteger("pnxterra.fixture.stage673.z",0);
    private static final AtomicLong SEQ=new AtomicLong();
    private static volatile Chunk target;
    private static volatile String phase="not_armed";
    private Stage673NativeWriteTrace(){}
    private static boolean fixture(){
        if(!Boolean.getBoolean("pnxterra.fixture.stage673.trace"))return false;
        try{
            Path root=Path.of(".").toRealPath();
            Path marker=root.resolve(".pnxterra-local-protocol-fixture");
            return Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n");
        }catch(Exception e){return false;}
    }
    public static boolean selected(int x,int z){return ENABLED&&x==TX&&z==TZ;}
    public static synchronized boolean arm(IChunk raw){
        if(!ENABLED||!(raw instanceof Chunk c)||!selected(c.getX(),c.getZ())||c.getLevel()==null||!c.getLevel().getName().equals("world"))return false;
        if(target!=null&&target!=c){System.out.println("P121_STAGE673_TRACE_INVALID identity_changed=true");return false;}
        if(target==null){target=c;phase="projection_complete";System.out.println("P121_STAGE673_ARM x="+TX+" z="+TZ+" identity="+System.identityHashCode(c));}
        return true;
    }
    public static void phase(IChunk c,String value){
        if(target==c&&ENABLED){phase=value;System.out.println("P121_STAGE673_PHASE x="+TX+" z="+TZ+" phase="+value+" identity="+System.identityHashCode(c));}
    }
    // Same package visibility as the original call. Exactly once, original parameters untouched.
    public static void write(ChunkSection s,int x,int ly,int z,BlockState next,int layer,BlockState old,Chunk c,int y,String kind){
        s.setBlockState(x,ly,z,next,layer,old);
        if(!ENABLED||target!=c||old==next)return;
        long n=SEQ.incrementAndGet();
        if(n==4097)System.out.println("P121_STAGE673_TRACE_INVALID cap_exhausted=true");
        if(n>4096)return;
        try{
            StringBuilder stack=new StringBuilder();
            int seen=0;
            for(var f:Thread.currentThread().getStackTrace()){
                String cl=f.getClassName();
                if(cl.equals("java.lang.Thread")||cl.equals(Stage673NativeWriteTrace.class.getName()))continue;
                if(seen++>=14)break;
                if(stack.length()>0)stack.append('|');
                stack.append(cl).append('#').append(f.getMethodName());
            }
            System.out.println("P121_STAGE673_WRITE seq="+n+" x="+TX+" z="+TZ+" lx="+x+" y="+y+" lz="+z+" layer="+layer+
                " old="+old.getIdentifier()+" oldHash="+old.blockStateHash()+" next="+next.getIdentifier()+" nextHash="+next.blockStateHash()+
                " phase="+phase+" kind="+kind+" identity="+System.identityHashCode(c)+" complete="+c.isGenerationComplete()+
                " pending="+c.isGenerationPublicationPending()+" available="+c.isAvailable()+" tid="+Thread.currentThread().threadId()+" stack="+stack);
        }catch(RuntimeException e){System.out.println("P121_STAGE673_TRACE_INVALID write_observation="+e.getClass().getSimpleName());}
    }
}
