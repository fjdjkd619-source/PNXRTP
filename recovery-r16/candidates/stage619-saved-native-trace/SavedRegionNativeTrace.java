package org.powernukkitx.level.generator;

import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.*;
import java.nio.charset.StandardCharsets;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.LevelProvider;
import org.powernukkitx.level.lighting.InitialLightingManager;

/** Native saved-region attribution only. No queue, state, future or readiness
 * changes. Coordinate file is from the stopped exact ACK audit, never authority
 * used by generation. No chunk references retained, no fresh-phase output. */
public final class SavedRegionNativeTrace {
    private static final Set<Long> prior = load();
    private static final AtomicInteger rows = new AtomicInteger();
    private static Set<Long> load() {
        var path = Path.of(".stage610-prior-acks");
        if (!Files.isRegularFile(path)) return Set.of();
        try {
            var lines = Files.readAllLines(path);
            if(lines.isEmpty() || lines.size()>8192) throw new IllegalStateException("bound");
            Set<Long> out = new HashSet<>();
            for(String line:lines){
                String[] pair=line.split(",",-1);
                if(pair.length!=2||!out.add(Level.chunkHash(Integer.parseInt(pair[0]),Integer.parseInt(pair[1]))))
                    throw new IllegalStateException("invalid coordinate");
            }
            return Set.copyOf(out);
        } catch(Exception failure) {
            System.out.println("P121_SAVED_NATIVE_TRACE_ERROR marker="+failure.getClass().getName());
            return Set.of();
        }
    }
    private static boolean selected(Chunk c){
        return !prior.isEmpty() && c.getProvider().getDimensionData().getDimensionId()==0
                && prior.contains(c.getIndex());
    }
    private static void row(String event,Chunk c,int stage,long created,long now,long elapsed,int value,int flags) {
        int n=rows.incrementAndGet();
        if(n>32768){if(n==32769)System.out.println("P121_SAVED_NATIVE_TRACE_ERROR capped");return;}
        String line="P121_SAVED_NATIVE_TRACE event="+event+" x="+c.getX()+" z="+c.getZ()
              +" id="+System.identityHashCode(c)+" stage="+stage+" created="+created+" ns="+now
              +" elapsed="+elapsed+" value="+value+" flags="+flags+"\n";
        // One write prevents JUL stdout/stderr interleaving within a record.
        byte[] bytes=line.getBytes(StandardCharsets.UTF_8);
        System.out.write(bytes,0,bytes.length);
    }
    private static int flags(Chunk c) {
        return (c.isStorageResolved()?1:0)|(c.isInitiated()?2:0)|(c.isLightingReady()?4:0)
                |(c.isGenerationPublicationPending()?8:0)|(c.hasPersistentGenerationPublicationHold()?16:0);
    }
    public static void entry(Chunk c,ChunkGenerationTask task,long created){
        if(!selected(c))return;
        long now=System.nanoTime();
        row("entry",c,task.stableState().getNativeId(),created,now,now-created,-1,flags(c));
    }
    public static void finish(Chunk c,ChunkGenerationTask task,long created,ChunkGenerationState state,Throwable failure,boolean suspended){
        if(!selected(c))return;
        long now=System.nanoTime();
        row("finish",c,task.stableState().getNativeId(),created,now,now-created,
                failure!=null?-2:state==null?-1:state.getNativeId(),flags(c)|(suspended?32:0));
    }
    public static boolean storage(LevelProvider provider,IChunk chunk){
        if(!(chunk instanceof Chunk c)||!selected(c))return provider.loadPersistentChunk(chunk);
        long begin=System.nanoTime();
        boolean loaded=provider.loadPersistentChunk(chunk);
        long now=System.nanoTime();
        row("storage",c,0,begin,now,now-begin,loaded?1:0,flags(c));
        return loaded;
    }
    public static boolean lighting(InitialLightingManager lighting,Chunk c){
        if(!selected(c))return lighting.process(c);
        long begin=System.nanoTime();
        boolean ready=lighting.process(c);
        long now=System.nanoTime();
        row("lighting",c,8,begin,now,now-begin,ready?1:0,flags(c));
        return ready;
    }
}
