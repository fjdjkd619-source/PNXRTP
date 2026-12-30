package com.dfsek.terra.addons.biome.extrusion;

import com.dfsek.terra.addons.biome.extrusion.api.Extrusion;
import com.dfsek.terra.addons.biome.extrusion.extrusions.ReplaceExtrusion;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Isolated exact-input memo candidate for the frozen 016961c19 provider.
 * Same original delegate and ordered extrusion calls; no interpolation, coordinate
 * rounding, noise approximation, biome IDs, mutable chunk data, or seed sharing.
 * Only known ReplaceExtrusion chains are admitted. Other provider chains unchanged.
 */
public class BiomeExtrusionProvider implements BiomeProvider {
    private final BiomeProvider delegate;
    private final Set<Biome> biomes;
    private final List<Extrusion> extrusions;
    private final int resolution;
    private final boolean memoEnabled;
    private final boolean verify = Boolean.getBoolean("pnxterra.extrusion.memo.verify");
    private final ThreadLocal<Memo> local = ThreadLocal.withInitial(Memo::new);
    private static final int SLOTS=1024, MIN=-64, MAX=320, HEIGHT=MAX-MIN+1;
    static final class Memo {
        final Slot[] slots=new Slot[SLOTS];
        long hits;
    }
    static final class Slot {
        int x,z;
        long seed;
        Biome base;
        final Biome[] byY=new Biome[HEIGHT];
        boolean matches(Biome b,int x,int z,long seed) { return base==b && this.x==x && this.z==z && this.seed==seed; }
        void reset(Biome b,int x,int z,long seed) {
            Arrays.fill(byY,null);
            this.base=b;this.x=x;this.z=z;this.seed=seed;
        }
    }
    public BiomeExtrusionProvider(BiomeProvider delegate,List<Extrusion> extrusions,int resolution) {
        this.delegate=delegate;
        this.biomes=delegate.stream().collect(Collectors.toSet());
        extrusions.forEach(e->this.biomes.addAll(e.getBiomes()));
        this.extrusions=extrusions;
        this.resolution=resolution;
        this.memoEnabled=Boolean.getBoolean("pnxterra.extrusion.memo") && !extrusions.isEmpty() &&
                extrusions.stream().allMatch(e->e.getClass()==ReplaceExtrusion.class);
        System.out.println("P121_EXTRUSION_MEMO enabled="+memoEnabled+" verify="+verify+" chain="+extrusions.stream().map(e->e.getClass().getSimpleName()).toList());
    }
    public Biome getBiome(int x,int y,int z,long seed) { return extrude(delegate.getBiome(x,y,z,seed),x,y,z,seed); }
    private Biome original(Biome base,int x,int y,int z,long seed) {
        for(Extrusion extrusion:extrusions) base=extrusion.extrude(base,x,y,z,seed);
        return base;
    }
    public Biome extrude(Biome base,int x,int y,int z,long seed) {
        if(!memoEnabled || base==null || y<MIN || y>MAX) return original(base,x,y,z,seed);
        Memo m=local.get();
        int h=x*0x9e3779b9 ^ Integer.rotateLeft(z*0x85ebca6b,13);
        h^=h>>>16;h*=0x7feb352d;h^=h>>>15;
        int index=h&(SLOTS-1);
        Slot s=m.slots[index];
        if(s==null) m.slots[index]=s=new Slot();
        if(!s.matches(base,x,z,seed)) s.reset(base,x,z,seed);
        int yy=y-MIN;Biome hit=s.byY[yy];
        if(hit!=null) {
            if(verify && original(base,x,y,z,seed)!=hit)
                throw new IllegalStateException("Exact extrusion memo identity mismatch x="+x+" y="+y+" z="+z+" seed="+seed);
            long n=++m.hits;
            if(n==1 || (n&1048575L)==0) System.out.println("P121_EXTRUSION_MEMO_HITS "+n+" verify="+verify+" thread="+Thread.currentThread().getName());
            return hit;
        }
        Biome result=original(base,x,y,z,seed);
        s.byY[yy]=result;
        return result;
    }
    public Column<Biome> getColumn(int x,int z,long seed,int min,int max) {
        return delegate.getBaseBiome(x,z,seed).<Column<Biome>>map(b->new BaseBiomeColumn(this,b,min,max,x,z,seed))
            .orElseGet(()->BiomeProvider.super.getColumn(x,z,seed,min,max));
    }
    public Optional<Biome> getBaseBiome(int x,int z,long seed){return delegate.getBaseBiome(x,z,seed);}
    public Iterable<Biome> getBiomes(){return biomes;}
    public int resolution(){return resolution;}
    public BiomeProvider getDelegate(){return delegate;}
}
