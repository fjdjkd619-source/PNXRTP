package org.powernukkitx.terra;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.lang.ref.WeakReference;
import java.util.*;
import java.util.concurrent.atomic.AtomicIntegerArray;

/** Exact receipt-bound column memo shared by the compute workers. Cache never
 * owns a world, chunk, mutable sampler or thread. Full seed and signed address.
 * No coordinate rounding, approximation or reuse of getBiome direct queries.
 */
final class SharedColumnMemo implements BiomeProvider {
    private static final int MIN=-64,MAX=320,H=MAX-MIN+1,GROUP_CAP=256;
    private static final String PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    private static final String COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    private final BiomeProvider delegate;
    private final boolean shadow=Boolean.getBoolean("pnxterra.shared.column.shadow");
    private record Key(long seed,int cx,int cz){}
    private static final class Group { final AtomicIntegerArray cells=new AtomicIntegerArray((256*H+1)/2); }
    private final IdentityHashMap<Biome,Integer> codes=new IdentityHashMap<>();
    private final Biome[] dictionary;
    private static final class Counts {long hits,misses;}
    private final ThreadLocal<Counts> counters=ThreadLocal.withInitial(Counts::new);
    private final LinkedHashMap<Key,Group> groups=new LinkedHashMap<>(GROUP_CAP,.75f,true);
    static BiomeProvider wrap(BiomeProvider p,boolean immutable){
        return immutable&&Boolean.getBoolean("pnxterra.shared.column")&&p.getClass().getName().equals(PROVIDER)?new SharedColumnMemo(p):p;
    }
    private SharedColumnMemo(BiomeProvider p){
        delegate=p;
        var list=new ArrayList<Biome>();list.add(null);
        for(Biome biome:p.getBiomes())if(!codes.containsKey(biome)){
            if(list.size()>=65536)throw new IllegalStateException("Too many immutable biome codes");
            codes.put(biome,list.size());list.add(biome);
        }
        dictionary=list.toArray(Biome[]::new);
        System.out.println("P121_SHARED_COLUMN enabled=true shadow="+shadow+" packedGroupCap="+GROUP_CAP+" dictionary="+dictionary.length);
    }
    private synchronized Group getGroup(Key key){
        Group g=groups.get(key);
        if(g!=null)return g;
        if(groups.size()>=GROUP_CAP)groups.pollFirstEntry();
        g=new Group();groups.put(key,g);return g;
    }
    public Biome getBiome(int x,int y,int z,long seed){return delegate.getBiome(x,y,z,seed);}
    public Optional<Biome> getBaseBiome(int x,int z,long seed){return delegate.getBaseBiome(x,z,seed);}
    public Iterable<Biome> getBiomes(){return delegate.getBiomes();}
    public int resolution(){return delegate.resolution();}
    public Column<Biome> getColumn(int x,int z,long seed,int min,int max){
        Column<Biome> source=delegate.getColumn(x,z,seed,min,max);
        if(!source.getClass().getName().equals(COLUMN))return source;
        var key=new Key(seed,x>>4,z>>4);
        int offset=((x&15)*16+(z&15))*H;
        return new Column<>() {
            private volatile WeakReference<Group> cached=new WeakReference<>(getGroup(key));
            public int getMinY(){return source.getMinY();}
            public int getMaxY(){return source.getMaxY();}
            public int getX(){return source.getX();}
            public int getZ(){return source.getZ();}
            public Biome get(int y){
                if(y<MIN||y>MAX)return source.get(y);
                Group group=cached.get();if(group==null){group=getGroup(key);cached=new WeakReference<>(group);}
                int index=offset+y-MIN,slot=index>>>1,shift=(index&1)*16,mask=0xffff<<shift;
                int word=group.cells.get(slot),code=(word>>>shift)&0xffff;
                Counts stats=counters.get();
                if(code!=0){
                    Biome value=dictionary[code];
                    if(shadow&&source.get(y)!=value)throw new IllegalStateException("Shared immutable column mismatch");
                    long n=++stats.hits;
                    if(n==1||(n&1048575L)==0)System.out.printf("P121_SHARED_COLUMN_HITS %d shadow=%s misses=%d%n",n,shadow,stats.misses);
                    return value;
                }
                Biome fresh=source.get(y);stats.misses++;
                if(fresh==null)return null;
                Integer encoded=codes.get(fresh);
                if(encoded==null)return fresh;
                for(;;){
                    int previous=(word>>>shift)&0xffff;
                    if(previous!=0){
                        Biome raced=dictionary[previous];
                        if(raced!=fresh)throw new IllegalStateException("Shared immutable column race mismatch");
                        return raced;
                    }
                    if(group.cells.compareAndSet(slot,word,(word&~mask)|(encoded<<shift)))return fresh;
                    word=group.cells.get(slot);
                }
            }
        };
    }
}
