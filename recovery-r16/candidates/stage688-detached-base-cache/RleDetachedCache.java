package org.powernukkitx.terra;

import org.powernukkitx.block.BlockState;
import org.powernukkitx.block.BlockStateImpl;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.LevelLifecycleHooks;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

import java.lang.ref.WeakReference;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Objects;

/**
 * Generator-owned exact immutable terrain read cache. The authority is ONLY the
 * same detached full generateChunkData() output the original adapter used.
 * Never capture a mutable physical world chunk, never replay/write to any chunk,
 * never await another generation worker. All refusals retain the original path.
 */
final class RleDetachedCache {
    static final long BYTE_CAP=64L*1024*1024;
    static final int ENTRY_CAP=2048;
    private final boolean enabled;
    private final boolean shadow;
    private final Store store=new Store();
    private WeakReference<Level> boundLevel;
    private WeakReference<PnxGenerationJournalRuntime> boundRuntime;
    private long boundSeed;
    private boolean retired;
    private long hits,captures,refusals,shadowCells,shadowMismatches;

    RleDetachedCache(boolean enabled,boolean shadow){this.enabled=enabled;this.shadow=shadow;}
    boolean enabled(){return enabled;}

    /** Call under this monitor. No static owner/Level reference. */
    private boolean admit(Level level,PnxGenerationJournalRuntime runtime){
        if(!enabled||retired||level==null||runtime==null||level.isClosing())return false;
        long seed=level.getSeed();
        if(boundLevel!=null){
            if(boundLevel.get()!=level||boundRuntime.get()!=runtime||boundSeed!=seed){retire();return false;}
            return true;
        }
        if(!runtime.worldKey().equals(level.getName()+"|"+seed+"|dimension=0")){retire();return false;}
        try {
            // The hook contains only this cache, which owns weak references to its world and runtime.
            LevelLifecycleHooks.register(level,ignored->retire());
        } catch(IllegalStateException closing){
            retire();return false;
        }
        boundLevel=new WeakReference<>(level);boundRuntime=new WeakReference<>(runtime);boundSeed=seed;
        return true;
    }

    private synchronized void retire(){
        if(retired)return;
        retired=true;store.clear();
        boundLevel=null;boundRuntime=null;
        if(enabled)trace("close");
    }

    synchronized TerraGenerator.BaseTerrain lookup(Level level,PnxGenerationJournalRuntime runtime,long key){
        if(!admit(level,runtime))return null;
        Snapshot s=store.get(key);
        if(s!=null){long n=++hits;if(n==1||(n&65535L)==0)trace("hit");}
        return s;
    }

    TerraGenerator.BaseTerrain rememberDetached(Level level,PnxGenerationJournalRuntime runtime,long key,IChunk chunk){
        synchronized(this){if(!admit(level,runtime))return null;}
        // This is an assertion-of-scope guard, not a way to acquire or generate world chunks.
        int cx=(int)(key>>32),cz=(int)key;
        try {
            if(chunk==null||chunk.getX()!=cx||chunk.getZ()!=cz||level.getPhysicalChunkIfLoaded(cx,cz)==chunk){
                refuse();return null;
            }
        } catch(RuntimeException closing){refuse();return null;}
        Snapshot captured;
        try {
            int min=chunk.getDimensionData().getMinHeight(),max=chunk.getDimensionData().getMaxHeight();
            captured=chunk.readBlockStates(reader->Snapshot.capture(min,max,reader::getBlockState));
            if(captured==null){refuse();return null;}
            if(shadow){
                try {
                    long n=chunk.readBlockStates(reader->captured.verify(reader::getBlockState));
                    synchronized(this){shadowCells+=n;if(shadowCells==n)trace("shadow");}
                } catch(RuntimeException mismatch){
                    synchronized(this){shadowMismatches++;trace("shadowMismatch");}
                    refuse();return null;
                }
            }
        } catch(RuntimeException unsupported){
            refuse();return null;
        }
        synchronized(this){
            if(!admit(level,runtime))return null;
            Snapshot prior=store.get(key);
            if(prior!=null)return prior;
            Snapshot result=store.put(key,captured);
            if(result==null){refuse();return null;}
            long n=++captures;
            if(n==1||(n&63L)==0)trace("capture");
            return result;
        }
    }

    private synchronized void refuse(){long n=++refusals;if(n==1||(n&63L)==0)trace("refuse");}
    /** One complete line, counters per generator. Byte accounting is conservative retained arrays/entries. */
    private void trace(String phase){
        System.out.printf(Locale.ROOT,"P121_STAGE688_RLE phase=%s hits=%d captures=%d refusals=%d shadowCells=%d shadowMismatches=%d entries=%d bytes=%d evictions=%d%n",
                phase,hits,captures,refusals,shadowCells,shadowMismatches,store.size(),store.bytes,store.evictions);
    }

    @FunctionalInterface interface Reader {BlockState get(int x,int y,int z,int layer);}

    /** Immutable native state references, exact two-layer vertical runs. No live chunk/palette retained. */
    static final class Snapshot implements TerraGenerator.BaseTerrain {
        final int min,max;
        private final int[] starts;
        private final short[] ends;
        private final BlockState[] states;
        private Snapshot(int min,int max,int[] starts,short[] ends,BlockState[] states){
            this.min=min;this.max=max;this.starts=starts;this.ends=ends;this.states=states;
        }
        static Snapshot capture(int min,int max,Reader reader){
            if(max<min||(long)max-min>=512||(min&15)!=0||(max&15)!=15)return null;
            int[] starts=new int[513];
            short[] ends=new short[4096];
            BlockState[] states=new BlockState[4096];
            int n=0,column=0;
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int layer=0;layer<2;layer++){
                starts[column++]=n;
                BlockState state=reader.get(x,min,z,layer);
                if(state==null||state.getClass()!=BlockStateImpl.class)return null;
                // Bound checked relative y, including final sentinel, without overflow at extreme heights.
                int height=max-min+1;
                for(int rel=1;rel<=height;rel++){
                    BlockState next=rel<height?reader.get(x,min+rel,z,layer):null;
                    if(rel<height){
                        if(next==null||next.getClass()!=BlockStateImpl.class)return null;
                        if(next==state)continue;
                    }
                    if(n==states.length){ends=Arrays.copyOf(ends,n*2);states=Arrays.copyOf(states,n*2);}
                    ends[n]=(short)(rel-1);states[n++]=state;state=next;
                }
            }
            starts[column]=n;
            return new Snapshot(min,max,starts,Arrays.copyOf(ends,n),Arrays.copyOf(states,n));
        }
        long retainedBytes(){return 768L+4L*starts.length+2L*ends.length+8L*states.length;}
        @Override public BlockState get(int x,int y,int z,int layer){
            // Only exact native local coordinates and declared dimension height reach this immutable policy.
            if(x<0||x>15||z<0||z>15||layer<0||layer>1||y<min||y>max)throw new IndexOutOfBoundsException("immutable native base coordinate");
            int col=(x*16+z)*2+layer,rel=y-min;
            int lo=starts[col],hi=starts[col+1]-1;
            while(lo<hi){int mid=(lo+hi)>>>1;if(ends[mid]>=rel)hi=mid;else lo=mid+1;}
            return states[lo];
        }
        long verify(Reader reader){
            long n=0;
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;;y++) {
                for(int layer=0;layer<2;layer++){
                    if(get(x,y,z,layer)!=reader.get(x,y,z,layer))throw new IllegalStateException("RLE exact native state identity mismatch");
                    n++;
                }
                if(y==max)break;
            }
            return n;
        }
    }

    /** Access-ordered bounded store; owner synchronizes access. No future, no work under store lock. */
    static final class Store{
        private final LinkedHashMap<Long,Snapshot> entries=new LinkedHashMap<>(16,0.75f,true);
        long bytes,evictions;
        Snapshot get(long key){return entries.get(key);}
        int size(){return entries.size();}
        Snapshot put(long key,Snapshot value){
            Objects.requireNonNull(value);
            Snapshot existing=entries.get(key);if(existing!=null)return existing;
            long weight=value.retainedBytes();if(weight>BYTE_CAP)return null;
            while(!entries.isEmpty()&&(bytes+weight>BYTE_CAP||entries.size()>=ENTRY_CAP)){
                var iterator=entries.entrySet().iterator();
                bytes-=iterator.next().getValue().retainedBytes();iterator.remove();evictions++;
            }
            entries.put(key,value);bytes+=weight;return value;
        }
        void clear(){entries.clear();bytes=0;}
    }
}
