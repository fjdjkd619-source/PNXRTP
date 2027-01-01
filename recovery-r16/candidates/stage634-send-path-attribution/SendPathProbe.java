package org.powernukkitx.level;

import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import org.powernukkitx.Player;
import org.powernukkitx.level.format.Chunk;
import org.cloudburstmc.protocol.bedrock.packet.BedrockPacket;
import org.cloudburstmc.protocol.bedrock.packet.LevelChunkPacket;

/** Fixture-only measurements. No retained live chunk/player/buffer, no native readiness decision. */
public final class SendPathProbe {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.sendPathProfile");
    private static final int PHASES=6;
    private static final class State {
        final long[] starts=new long[PHASES], nanos=new long[PHASES];
        final int[] counts=new int[PHASES];
        final boolean[] open=new boolean[PHASES];
        long begin, seq, ok, denied, emitted;
        int x,z,bytes;
        String player;
        boolean active;
    }
    private static final ThreadLocal<State> LOCAL=ThreadLocal.withInitial(State::new);
    private static void emit(String value){
        byte[] line=(value+"\n").getBytes(StandardCharsets.UTF_8);
        System.out.write(line,0,line.length);
    }
    private static void error(State s,String why){
        s.active=false;
        emit("P121_SEND_PATH_ERROR thread="+Thread.currentThread().threadId()+" reason="+why);
    }
    public static void begin(Chunk chunk,Player player){
        if(!ENABLED)return;
        State s=LOCAL.get();
        if(s.active)error(s,"unfinished-attempt");
        String name=player.getName();
        if(!"R16FixtureA".equals(name)&&!"R16FixtureB".equals(name))return;
        Arrays.fill(s.open,false);
        Arrays.fill(s.counts,0);
        Arrays.fill(s.nanos,0);
        s.x=chunk.getX();s.z=chunk.getZ();s.player=name;s.bytes=0;
        s.seq++;s.active=true;s.begin=System.nanoTime();
    }
    public static void enter(int phase){
        if(!ENABLED)return;
        State s=LOCAL.get();
        if(!s.active)return;
        if(s.open[phase]){error(s,"nested-phase-"+phase);return;}
        s.starts[phase]=System.nanoTime();s.open[phase]=true;
    }
    public static void exit(int phase){
        if(!ENABLED)return;
        State s=LOCAL.get();
        if(!s.active)return;
        if(!s.open[phase]){error(s,"missing-phase-"+phase);return;}
        s.nanos[phase]+=System.nanoTime()-s.starts[phase];
        s.counts[phase]++;s.open[phase]=false;
    }
    public static void encodedPacket(BedrockPacket packet){
        if(!ENABLED)return;
        State s=LOCAL.get();
        if(!s.active)return;
        if(!(packet instanceof LevelChunkPacket p)||p.getChunkX()!=s.x||p.getChunkZ()!=s.z){
            error(s,"unexpected-packet");return;
        }
        var data=p.getSerializedChunkData();
        s.bytes=data==null?0:data.readableBytes();
    }
    public static void exceptional(){
        if(!ENABLED)return;
        State s=LOCAL.get();
        if(s.active)error(s,"native-throw");
    }
    private static String csv(int[] a){
        StringBuilder b=new StringBuilder();for(int n:a){if(!b.isEmpty())b.append(',');b.append(n);}return b.toString();
    }
    private static String csv(long[] a){
        StringBuilder b=new StringBuilder();for(long n:a){if(!b.isEmpty())b.append(',');b.append(n);}return b.toString();
    }
    public static void finish(boolean success){
        if(!ENABLED)return;
        State s=LOCAL.get();
        if(!s.active)return;
        long total=System.nanoTime()-s.begin;
        for(boolean b:s.open)if(b){error(s,"unclosed-phase");return;}
        s.active=false;
        long ordinal=success?++s.ok:++s.denied;
        // Exact per-attempt instrumentation, bounded stratified output: independent
        // success and denial streams so abundant retries cannot hide packet timings.
        if(ordinal>64 && ordinal%(success?8:128)!=0)return;
        long row=++s.emitted;
        if(row>4096){if(row==4097)emit("P121_SEND_PATH_CAPPED thread="+Thread.currentThread().threadId());return;}
        emit("P121_SEND_PATH thread="+Thread.currentThread().threadId()+" seq="+s.seq+
             " ordinal="+ordinal+" success="+success+" player="+s.player+" chunk="+s.x+","+s.z+
             " bytes="+s.bytes+" totalNs="+total+" counts="+csv(s.counts)+" ns="+csv(s.nanos));
    }
}
