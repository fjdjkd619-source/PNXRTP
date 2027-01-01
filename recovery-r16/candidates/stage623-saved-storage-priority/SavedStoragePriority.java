package org.powernukkitx.level.generator;

import java.util.*;
import java.util.concurrent.atomic.*;
import java.nio.charset.StandardCharsets;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.util.LevelDBKeyUtil;

/** Native storage VERSION key presence is solely a disposable scheduling hint.
 * The existing full serializer read remains authoritative for every task. */
final class SavedStoragePriority {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.savedStoragePriority");
    static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.savedStoragePriorityTrace");
    static final long SAMPLE_NS=100_000_000L, BUDGET_NS=4_000_000L;
    static final int CAP=16;
    record Hint(int score,int identity,long sampledAt,long probeNs){}
    private record Sample(long at,Map<Long,Hint> hints){}
    // Weak level keys, primitive evidence only. No chunk, provider or DB retained.
    private static final Map<Level,Sample> samples=new WeakHashMap<>();
    private static final AtomicLong ROWS=new AtomicLong();
    private static final AtomicLong SAMPLES=new AtomicLong();
    // Log the first sixteen actual reserved samples and logarithmic check-ins.
    // These are reason counts from the existing scan, not new reads or candidates.
    private static void admission(int roots,int ordered,int scanned,int missing,int discarded,int resolved,
            int state,int unretained,int provider,int attempted,boolean budget){
        if(!TRACE)return;
        long n=SAMPLES.incrementAndGet();
        if(n<=16||(n&(n-1))==0)emit("P121_SAVED_STORAGE_ADMISSION n="+n+" roots="+roots+
            " ordered="+ordered+" scanned="+scanned+" missing="+missing+" discarded="+discarded+
            " resolved="+resolved+" state="+state+" unretained="+unretained+
            " provider="+provider+" attempted="+attempted+" budget="+budget);
    }
    private static final int ROW_CAP=4096;
    static void emit(String line){
        byte[] record=(line+"\n").getBytes(StandardCharsets.UTF_8);
        System.out.write(record,0,record.length);
    }
    static int tier(ScopedViewReadinessPriority.Snapshot s,long key){
        if(!s.roots().contains(key))return -1;
        if(s.closure().contains(key))return 3;
        if(s.login().contains(key))return 4;
        return -1;
    }
    static List<Long> ordered(ScopedViewReadinessPriority.Snapshot snap,Set<Long> centers){
        var selected=new ArrayList<Long>();
        for(long k:snap.roots())if(tier(snap,k)>=0)selected.add(k);
        selected.sort(Comparator.comparingInt((Long k)->tier(snap,k))
                .thenComparingLong(k->ScopedViewReadinessPriority.nearest(k,centers))
                .thenComparingLong(Long::longValue));
        return selected;
    }
    static boolean fresh(Hint h,long now){
        long age=now-h.sampledAt();return age>=0&&age<=SAMPLE_NS*2;
    }
    static Map<Long,Hint> sample(Level level,ScopedViewReadinessPriority.Snapshot snap,Set<Long> centers){
        if(!TRACE&&!ENABLED||level.isClosing()||centers.isEmpty()||snap.empty())return Map.of();
        long now=System.nanoTime();Sample previous;
        synchronized(samples){
            previous=samples.get(level);
            if(previous==null||now-previous.at()>=SAMPLE_NS){
                // Reserve interval before I/O, publish only after probes; no native
                // lock held by this helper. Concurrent readers get no false hint.
                samples.put(level,new Sample(now,Map.of()));
                previous=null;
            }
        }
        if(previous!=null){
            var live=new HashMap<Long,Hint>();
            for(var e:previous.hints().entrySet()){
                if(tier(snap,e.getKey())==e.getValue().score()&&fresh(e.getValue(),now))
                    live.put(e.getKey(),e.getValue());
            }
            return Map.copyOf(live);
        }
        var result=new HashMap<Long,Hint>();
        int attempted=0,errors=0,scanned=0,missing=0,discarded=0,resolved=0,wrongState=0,unretained=0,wrongProvider=0;
        boolean budget=false;
        var times=new ArrayList<Long>(CAP);
        var selected=ordered(snap,centers);
        for(long k:selected){
            if(attempted>=CAP||System.nanoTime()-now>=BUDGET_NS||level.isClosing()){
                budget=System.nanoTime()-now>=BUDGET_NS;
                break;
            }
            scanned++;
            int x=(int)(k>>32),z=(int)k;
            var raw=level.getPhysicalChunkIfLoaded(x,z);
            if(!(raw instanceof Chunk c)){missing++;continue;}
            if(c.isDiscarded()){discarded++;continue;}
            if(c.isStorageResolved()){resolved++;continue;}
            if(c.getGenerationState().getNativeId()!=0){wrongState++;continue;}
            if(!level.isChunkViewRetained(k)){unretained++;continue;}
            if(!(c.getProvider() instanceof LevelDBProvider provider)){wrongProvider++;continue;}
            // Precisely the first read in LevelDBChunkSerializer.deserialize.
            // A present key is NOT proof that the rest of the chunk is valid.
            // No provider lock, acquisition, deserialize, or database write here.
            attempted++;
            long start=System.nanoTime();boolean positive=false;
            try { positive=provider.getStorage().getDb().get(LevelDBKeyUtil.VERSION.getKey(x,z,provider.getDimensionData()))!=null; }
            catch(RuntimeException closingOrTransient){errors++;}
            long end=System.nanoTime(),elapsed=end-start;
            times.add(elapsed);
            if(positive&&!level.isClosing()&&!c.isDiscarded()&&!c.isStorageResolved()
                    &&c.getGenerationState().getNativeId()==0&&level.isChunkViewRetained(k)
                    &&level.getPhysicalChunkIfLoaded(x,z)==c){
                result.put(k,new Hint(tier(snap,k),System.identityHashCode(c),end,elapsed));
            }
        }
        admission(snap.roots().size(),selected.size(),scanned,missing,discarded,resolved,
                wrongState,unretained,wrongProvider,attempted,budget);
        var published=Map.copyOf(result);
        synchronized(samples){
            var current=samples.get(level);
            if(current!=null&&current.at()==now)samples.put(level,new Sample(now,published));
        }
        if(TRACE&&attempted>0){
            long row=ROWS.incrementAndGet();
            if(row<=ROW_CAP){
                var ns=new StringJoiner(",");for(long elapsed:times)ns.add(Long.toString(elapsed));
                emit("P121_SAVED_STORAGE_PROBE n="+row+" enabled="+ENABLED+" attempts="+attempted+
                        " positive="+result.size()+" errors="+errors+" ns="+ns);
            }else if(row==ROW_CAP+1)emit("P121_SAVED_STORAGE_PROBE_CAPPED");
        }
        return published;
    }
}
