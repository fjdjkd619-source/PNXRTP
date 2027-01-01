package org.powernukkitx.terra;

import com.dfsek.terra.api.Platform;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.util.vector.Vector3;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.dfsek.terra.api.world.biome.generation.CachingBiomeProvider;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.LevelLifecycleHooks;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

import java.lang.ref.WeakReference;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicIntegerArray;
import java.util.stream.Stream;

/**
 * Original exact BaseBiomeColumn.get(y) results only. Never rewrites noise,
 * extrusions, palettes, getBiome/getBaseBiome or provider/column resolution.
 * Only explicit receipt-bound generation receives this wrapper; exterior provider identity
 * remains the original. Unknown implementations, ranges, seed or returned identity fall back.
 */
final class OriginalColumnMemo implements BiomeProvider {
    static final String PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    static final String COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    static final String GENERATOR="com.dfsek.terra.addons.chunkgenerator.generation.NoiseChunkGenerator3D";
    static final String PROVIDER_SHA="45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63";
    static final String COLUMN_SHA="f3c26db1a3c0dcc0983a27b9016bb79d505df5e549772a1d6f8ec9a206a8d62f";
    static final String GENERATOR_SHA="12d8c540792efe044d5b2ea1c677b14787d28c78ef89b6124b8e8c397c10f2f1";
    static final String API_COLUMN_SHA="33ece596c82c5c99e31b8f84550672ebe572680e26418658c26fa9c4eabfbb90";
    static final String API_PROVIDER_SHA="4c08764aeb8a3cf522848994571a829b425b8bd994dc38015af25120028d5b71";
    static final int MIN=-64,MAX=319,H=MAX-MIN+1;
    static final int GROUP_CAP=256,DICTIONARY_CAP=4096;
    static final long BYTE_CAP=64L*1024*1024;
    private static final long GROUP_BYTES=512L+256L*H*2L; // includes conservative packed array/key/map overhead
    private static final long TRACE_MASK=1048575L, SAMPLED_SHADOW_MASK=65535L;
    private final BiomeProvider delegate;
    private final ConfigPack pack;
    private final boolean fullShadow;
    private final IdentityHashMap<Biome,Integer> codes;
    private final Biome[] dictionary;
    private final Store store=new Store();
    private volatile Class<?> verifiedColumn;
    private static final class Counts {
        long hits,misses,stored,shadowChecks,unknown,raceMismatch,shadowMismatch;
    }
    // Long-lived worker values contain only counters, never provider, column, world or group references.
    private final ThreadLocal<Counts> counts=ThreadLocal.withInitial(Counts::new);

    static String sha(Class<?> c)throws Exception {
        String path="/"+c.getName().replace('.','/')+".class";
        try(var in=c.getResourceAsStream(path)){
            if(in==null)throw new IllegalStateException("missing exact class resource");
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(in.readAllBytes()));
        }
    }

    static BiomeProvider wrap(BiomeProvider p,ChunkGenerator g,ConfigPack pack,boolean immutable){
        if(!immutable||!Boolean.getBoolean("pnxterra.originalColumnMemo"))return p;
        try{
            if(p==null||g==null||pack==null||pack.getBiomeProvider()!=p
                    ||!p.getClass().getName().equals(PROVIDER)||!sha(p.getClass()).equals(PROVIDER_SHA)
                    ||!g.getClass().getName().equals(GENERATOR)||!sha(g.getClass()).equals(GENERATOR_SHA)
                    ||!sha(Column.class).equals(API_COLUMN_SHA)||!sha(BiomeProvider.class).equals(API_PROVIDER_SHA)){
                System.out.println("P121_STAGE692_COLUMN_GATE admitted=false reason=exact_class_or_pack_identity");
                return p;
            }
            var list=new ArrayList<Biome>();list.add(null);
            var ids=new IdentityHashMap<Biome,Integer>();
            for(Biome b:p.getBiomes()){
                if(b==null||ids.containsKey(b))continue;
                if(list.size()>=DICTIONARY_CAP){
                    System.out.println("P121_STAGE692_COLUMN_GATE admitted=false reason=dictionary_cap");
                    return p;
                }
                ids.put(b,list.size());list.add(b);
            }
            if(ids.isEmpty())return p;
            OriginalColumnMemo memo=new OriginalColumnMemo(p,pack,ids,list.toArray(Biome[]::new),
                    Boolean.getBoolean("pnxterra.originalColumnMemo.shadow"));
            System.out.printf(Locale.ROOT,"P121_STAGE692_COLUMN_GATE admitted=true dictionary=%d groupCap=%d byteCap=%d fullShadow=%b%n",
                    ids.size(),GROUP_CAP,BYTE_CAP,memo.fullShadow);
            return memo;
        }catch(Exception unsupported){
            System.out.println("P121_STAGE692_COLUMN_GATE admitted=false reason="+unsupported.getClass().getSimpleName());
            return p;
        }
    }
    private OriginalColumnMemo(BiomeProvider p,ConfigPack pack,IdentityHashMap<Biome,Integer> ids,Biome[] dict,boolean fullShadow){
        this.delegate=p;this.pack=pack;this.codes=ids;this.dictionary=dict;this.fullShadow=fullShadow;
    }

    /** Called only after original primary immutable journal runtime open has succeeded. */
    void bind(Level level,PnxGenerationJournalRuntime runtime,ConfigPack expectedPack){
        if(expectedPack!=pack||pack.getBiomeProvider()!=delegate){store.retire();return;}
        store.bind(level,runtime);
    }

    public Biome getBiome(int x,int y,int z,long seed){return delegate.getBiome(x,y,z,seed);}
    public Biome getBiome(Vector3 p,long seed){return delegate.getBiome(p,seed);}
    public Biome getBiome(Vector3Int p,long seed){return delegate.getBiome(p,seed);}
    public Optional<Biome> getBaseBiome(int x,int z,long seed){return delegate.getBaseBiome(x,z,seed);}
    public Iterable<Biome> getBiomes(){return delegate.getBiomes();}
    public Stream<Biome> stream(){return delegate.stream();}
    public CachingBiomeProvider caching(Platform platform){return delegate.caching(platform);}
    public int resolution(){return delegate.resolution();}

    private boolean exactColumn(Column<Biome> src){
        Class<?> c=src.getClass(),known=verifiedColumn;
        if(c==known)return true;
        if(known!=null||!c.getName().equals(COLUMN)||c.getClassLoader()!=delegate.getClass().getClassLoader())return false;
        synchronized(this){
            if(verifiedColumn!=null)return c==verifiedColumn;
            try{
                if(!sha(c).equals(COLUMN_SHA))return false;
                verifiedColumn=c;
                System.out.println("P121_STAGE692_COLUMN_CLASS exact=true");
                return true;
            }catch(Exception e){return false;}
        }
    }

    @Override public Column<Biome> getColumn(int x,int z,long seed,int min,int max){
        // Original base lookup and native Column construction always run exactly once.
        Column<Biome> src=delegate.getColumn(x,z,seed,min,max);
        if(src==null||!store.activeFast())return src;
        if(pack.getBiomeProvider()!=delegate){store.retire();return src;}
        // Preserve the supplied signed coordinate bounds and exact range identity.
        if(min<MIN||max>MAX+1||max<=min||!exactColumn(src)||src.getX()!=x||src.getZ()!=z||src.getMinY()!=min||src.getMaxY()!=max)return src;
        Key key=new Key(seed,x>>4,z>>4,min,max);
        Group group=store.group(key);
        if(group==null)return src;
        return new MemoColumn(src,key,((x&15)*16+(z&15))*H,group);
    }

    /** The source is not retained by Store. Wrapper lifetime is just caller's Column lifetime. */
    private final class MemoColumn implements Column<Biome> {
        private final Column<Biome> source;
        private final Key key;
        private final int offset;
        private volatile WeakReference<Group> cached;
        MemoColumn(Column<Biome> source,Key key,int offset,Group group){
            this.source=source;this.key=key;this.offset=offset;this.cached=new WeakReference<>(group);
        }
        public int getMinY(){return source.getMinY();}
        public int getMaxY(){return source.getMaxY();}
        public int getX(){return source.getX();}
        public int getZ(){return source.getZ();}
        public Biome get(int y){
            if(y<MIN||y>MAX||y<key.min()||y>=key.max()||!store.activeFast())return source.get(y);
            Group group=cached.get();
            if(group==null){group=store.group(key);if(group==null)return source.get(y);cached=new WeakReference<>(group);}
            int index=offset+y-MIN;
            Counts c=counts.get();
            int code=group.code(index);
            if(code!=0){
                Biome value=dictionary[code];long n=++c.hits;
                if(fullShadow||n==1||(n&SAMPLED_SHADOW_MASK)==0){
                    Biome fresh=source.get(y);c.shadowChecks++;
                    if(fresh!=value){c.shadowMismatch++;trace("shadowMismatch",c);store.retire();return fresh;}
                }
                if(n==1||(n&TRACE_MASK)==0)trace("hit",c);
                return value;
            }
            // Only the original exact provider value is ever stored.
            Biome fresh=source.get(y);long n=++c.misses;
            Integer encoded=fresh==null?null:codes.get(fresh);
            if(encoded==null){c.unknown++;if(c.unknown==1)trace("unknown",c);return fresh;}
            int previous=group.install(index,encoded);
            if(previous!=0){
                if(dictionary[previous]!=fresh){c.raceMismatch++;trace("raceMismatch",c);store.retire();}
                return fresh;
            }
            c.stored++;if(n==1||(n&TRACE_MASK)==0)trace("miss",c);return fresh;
        }
    }

    record Key(long seed,int cx,int cz,int min,int max){}
    static final class Group {
        private final AtomicIntegerArray cells=new AtomicIntegerArray(256*H/2);
        int code(int index){return (cells.get(index>>>1)>>>((index&1)<<4))&0xffff;}
        /** Return the already installed code, or zero when this call installed its value. */
        int install(int index,int code){
            if(code<=0||code>0xffff)throw new IllegalArgumentException("native dictionary code");
            int slot=index>>>1,shift=(index&1)<<4,word=cells.get(slot);
            for(;;){
                int previous=(word>>>shift)&0xffff;
                if(previous!=0)return previous;
                if(cells.compareAndSet(slot,word,(word&~(0xffff<<shift))|(code<<shift)))return 0;
                word=cells.get(slot);
            }
        }
    }
    /** A cache hook holds only this store: integer arrays; weak Level/runtime; no provider/config/generator. */
    static final class Store {
        private final LinkedHashMap<Key,Group> groups=new LinkedHashMap<>(GROUP_CAP,.75f,true);
        private WeakReference<Level> boundLevel;
        private WeakReference<PnxGenerationJournalRuntime> boundRuntime;
        private long seed;
        private volatile boolean active;
        private boolean retired;
        private long evictions;
        synchronized void bind(Level level,PnxGenerationJournalRuntime runtime){
            if(retired||level==null||runtime==null||level.isClosing())return;
            long actualSeed=level.getSeed();
            if(boundLevel!=null){
                if(boundLevel.get()!=level||boundRuntime.get()!=runtime||seed!=actualSeed)retire();
                return;
            }
            if(!runtime.worldKey().equals(level.getName()+"|"+actualSeed+"|dimension=0")){retire();return;}
            try{LevelLifecycleHooks.register(level,ignored->retire());}
            catch(IllegalStateException closing){retire();return;}
            boundLevel=new WeakReference<>(level);boundRuntime=new WeakReference<>(runtime);seed=actualSeed;active=true;
            System.out.println("P121_STAGE692_COLUMN_BIND exact=true");
        }
        boolean activeFast(){return active;}
        synchronized boolean active(long seed){
            if(!active)return false;
            Level level=boundLevel.get();
            if(level==null||boundRuntime.get()==null||level.isClosing()||level.getSeed()!=this.seed){retire();return false;}
            return this.seed==seed;
        }
        synchronized Group group(Key key){
            if(!active(key.seed()))return null;
            return getOrCreate(key);
        }
        // Pure bounded LRU storage, separated for no-world contract checks.
        synchronized Group getOrCreate(Key key){
            Group g=groups.get(key);if(g!=null)return g;
            while(!groups.isEmpty()&&(groups.size()>=GROUP_CAP||bytes()+GROUP_BYTES>BYTE_CAP)){groups.pollFirstEntry();evictions++;}
            g=new Group();groups.put(key,g);return g;
        }
        synchronized long bytes(){return GROUP_BYTES*groups.size();}
        synchronized int size(){return groups.size();}
        synchronized long evictions(){return evictions;}
        synchronized void retire(){
            if(retired)return;
            retired=true;active=false;groups.clear();boundLevel=null;boundRuntime=null;
            System.out.printf(Locale.ROOT,"P121_STAGE692_COLUMN_CLOSE groups=%d bytes=%d%n",groups.size(),bytes());
        }
    }

    private void trace(String phase,Counts c){
        System.out.printf(Locale.ROOT,"P121_STAGE692_COLUMN phase=%s tid=%d hits=%d misses=%d stored=%d shadows=%d unknown=%d raceMismatch=%d shadowMismatch=%d groups=%d bytes=%d evictions=%d fullShadow=%b%n",
                phase,Thread.currentThread().threadId(),c.hits,c.misses,c.stored,c.shadowChecks,c.unknown,c.raceMismatch,c.shadowMismatch,
                store.size(),store.bytes(),store.evictions(),fullShadow);
    }
}
