package org.powernukkitx.terra;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.util.Arrays;
import java.util.Optional;

/** Exact column read memo for the receipt-bound immutable P121 generator only.
 * The certified addon stays byte-for-byte unchanged. Original column/getBiome
 * APIs and ranges are retained. Column value reuse crosses only the exact
 * BaseBiomeColumn implementation whose get(y) ignores min/max bounds.
 */
final class ExactColumnMemo implements BiomeProvider {
    private static final String CERTIFIED_PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    private static final String CERTIFIED_COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    private static final int SLOTS=1024, MIN=-64, MAX=320;
    private final BiomeProvider delegate;
    private final boolean verify=Boolean.getBoolean("pnxterra.extrusion.memo.verify");
    private final ThreadLocal<Memo> local=ThreadLocal.withInitial(Memo::new);
    private static final class Memo {
        final Slot[] slots=new Slot[SLOTS];
        long hits;
    }
    private static final class Slot {
        int x,z;
        long seed;
        boolean valid;
        final Biome[] byY=new Biome[MAX-MIN+1];
        boolean matches(int x,int z,long seed){return valid&&this.x==x&&this.z==z&&this.seed==seed;}
        void reset(int x,int z,long seed){
            Arrays.fill(byY,null);
            this.x=x;this.z=z;this.seed=seed;valid=true;
        }
    }
    static BiomeProvider maybeWrap(BiomeProvider provider,boolean immutable) {
        if(!immutable || !Boolean.getBoolean("pnxterra.extrusion.memo") ||
          !provider.getClass().getName().equals(CERTIFIED_PROVIDER))return provider;
        return new ExactColumnMemo(provider);
    }
    private ExactColumnMemo(BiomeProvider provider){
        delegate=provider;
        System.out.println("P121_EXTRUSION_MEMO enabled=true verify="+verify+" certifiedAdapterColumn=true");
    }
    public Biome getBiome(int x,int y,int z,long seed){return delegate.getBiome(x,y,z,seed);}
    public Optional<Biome> getBaseBiome(int x,int z,long seed){return delegate.getBaseBiome(x,z,seed);}
    public Iterable<Biome> getBiomes(){return delegate.getBiomes();}
    public int resolution(){return delegate.resolution();}
    public Column<Biome> getColumn(int x,int z,long seed,int min,int max) {
        Column<Biome> source=delegate.getColumn(x,z,seed,min,max);
        if(!source.getClass().getName().equals(CERTIFIED_COLUMN))return source;
        return new Column<>() {
            public int getMinY(){return source.getMinY();}
            public int getMaxY(){return source.getMaxY();}
            public int getX(){return source.getX();}
            public int getZ(){return source.getZ();}
            public Biome get(int y){
                if(y<MIN||y>MAX)return source.get(y);
                Memo m=local.get();
                int h=x*0x9e3779b9 ^ Integer.rotateLeft(z*0x85ebca6b,13);
                h^=h>>>16;h*=0x7feb352d;h^=h>>>15;
                int index=h&(SLOTS-1);
                Slot s=m.slots[index];
                if(s==null)m.slots[index]=s=new Slot();
                if(!s.matches(x,z,seed))s.reset(x,z,seed);
                int yy=y-MIN;Biome hit=s.byY[yy];
                if(hit!=null){
                    if(verify && source.get(y)!=hit)
                        throw new IllegalStateException("Exact extrusion memo identity mismatch x="+x+" y="+y+" z="+z+" seed="+seed);
                    long n=++m.hits;
                    if(n==1||(n&1048575L)==0)System.out.println("P121_EXTRUSION_MEMO_HITS "+n+" verify="+verify+" thread="+Thread.currentThread().getName());
                    return hit;
                }
                Biome result=source.get(y);
                s.byY[yy]=result;
                return result;
            }
        };
    }
}
