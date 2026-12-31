package org.powernukkitx.terra;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.lang.ref.WeakReference;
import java.util.*;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.concurrent.atomic.LongAdder;

/** Exact receipt-bound column memo shared by the compute workers. Cache never
 * owns a world, chunk, mutable sampler or thread. Full seed and signed address.
 * No coordinate rounding, approximation or reuse of getBiome direct queries.
 */
final class SharedColumnMemo implements BiomeProvider {
    private static final int MIN=-64,MAX=320,H=MAX-MIN+1,GROUP_CAP=64;
    private static final String PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    private static final String COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    private final BiomeProvider delegate;
    private final boolean shadow=Boolean.getBoolean("pnxterra.shared.column.shadow");
    private record Key(long seed,int cx,int cz){}
    private static final class Group { final AtomicReferenceArray<Biome> cells=new AtomicReferenceArray<>(256*H); }
    private final LinkedHashMap<Key,Group> groups=new LinkedHashMap<>(GROUP_CAP,.75f,true);
    private final LongAdder hits=new LongAdder(),misses=new LongAdder();
    static BiomeProvider wrap(BiomeProvider p,boolean immutable){
        return immutable&&Boolean.getBoolean("pnxterra.shared.column")&&p.getClass().getName().equals(PROVIDER)?new SharedColumnMemo(p):p;
    }
    private SharedColumnMemo(BiomeProvider p){delegate=p;System.out.println("P121_SHARED_COLUMN enabled=true shadow="+shadow);}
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
                int index=offset+y-MIN;
                Biome value=group.cells.get(index);
                if(value!=null){
                    if(shadow&&source.get(y)!=value)throw new IllegalStateException("Shared immutable column mismatch");
                    hits.increment();if((hits.sum()&1048575L)==1)System.out.printf("P121_SHARED_COLUMN_HITS %d shadow=%s misses=%d%n",hits.sum(),shadow,misses.sum());
                    return value;
                }
                Biome fresh=source.get(y);misses.increment();
                if(fresh==null)return null;
                if(group.cells.compareAndSet(index,null,fresh))return fresh;
                Biome raced=group.cells.get(index);
                if(raced!=fresh)throw new IllegalStateException("Shared immutable column race mismatch");
                return raced;
            }
        };
    }
}
