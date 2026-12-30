package org.powernukkitx.terra.crosschunk.bounds;

import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.structure.IdentifiedStructure;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.structure.feature.Distributor;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.util.collection.ProbabilityCollection;
import java.lang.reflect.Field;
import java.security.MessageDigest;
import java.util.*;

/** Read-only diagnostic of actual loaded feature choices, never changes a barrier. */
public final class P121FeatureReachProbe {
    private static String id(Structure s) {
        if(s instanceof IdentifiedStructure i) return i.getID();
        if(s instanceof StringIdentifiable i) return i.getID();
        return s.getClass().getName();
    }
    private static int horiz(Bounds3i b) {
        return Math.max(Math.max(Math.abs(b.minX()),Math.abs(b.maxX())),Math.max(Math.abs(b.minZ()),Math.abs(b.maxZ())));
    }
    private static int radius(String f, Structure s) {
        var key=id(s);
        var p=OrigenBoundsCatalog.resolveRuntimeProfile(f,key);
        if (!p.evidence().contains("RUNTIME_BOUNDED_FALLBACK")) return horiz(p.writeBounds());
        // Stage278 reviewed every actual finite catalog dynamic root. The unknown
        // fallback is not covered; treat as maximum until its identity is proved.
        if (p == OrigenBoundsCatalog.boundedFallbackProfile()) return 128;
        if (key.equalsIgnoreCase("fantasy_floating_island_giant") || p.structureId().equalsIgnoreCase("fantasy_floating_island_giant")) return 108;
        if (key.equalsIgnoreCase("fantasy_elder_tree") || p.structureId().equalsIgnoreCase("fantasy_elder_tree")) return 28;
        return 62;
    }
    private static boolean exactClass(Object x,String name,String sha) throws Exception {
        if(!x.getClass().getName().equals(name))return false;
        try(var in=x.getClass().getResourceAsStream(x.getClass().getSimpleName()+".class")){
            return in!=null && HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(in.readAllBytes())).equals(sha);
        }
    }
    public static void inspect(ConfigPack pack) {
        try {
            var features=pack.getCheckedRegistry(Feature.class).entries();
            int leafChoices=0,longFeatures=0,unknown=0,nonGrid=0;
            var grids=new ArrayList<Distributor>();
            var names=new TreeSet<String>();
            for(var f:features){
                if(!exactClass(f,"com.dfsek.terra.addons.feature.ConfiguredFeature","6b784398f54410b5a58b9b96712a471f0092829e3f372ef11e6145bb8c9d1e3a"))throw new IllegalStateException("unknown configured feature "+f.getID());
                Field choices=f.getClass().getDeclaredField("structures");choices.setAccessible(true);
                var collection=(ProbabilityCollection<?>)choices.get(f);
                if(collection.getContents().isEmpty())throw new IllegalStateException("empty choices "+f.getID());
                int max=0;var largeRoots=new ArrayList<String>();
                for(Object x:collection.getContents()){
                    var root=(Structure)x;int r=radius(f.getID(),root);max=Math.max(max,r);leafChoices++;
                    if(r>64)largeRoots.add(id(root)+":"+r);
                    if(r==128&&OrigenBoundsCatalog.resolveRuntimeProfile(f.getID(),id(root))==OrigenBoundsCatalog.boundedFallbackProfile()) {unknown++; System.out.println("P121_UNKNOWN_ROOT "+f.getID()+" "+id(root));}
                }
                if(max>64){
                    longFeatures++;var d=f.getDistributor();boolean grid=exactClass(d,"com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor","8d4c58822c7dc65b7ed2cdda115998cf2dd1621775788f6e366631613ab17e0b");
                    if(grid){grids.add(d);names.add(f.getID());}else nonGrid++;
                    System.out.printf("P121_LONG_FEATURE %s max=%d distributor=%s grid=%s roots=%s%n",f.getID(),max,d.getClass().getName(),grid,largeRoots);
                }
            }
            System.out.printf("P121_FEATURE_INVENTORY features=%d choices=%d long=%d grid=%d unknown=%d nonGrid=%d%n",features.size(),leafChoices,longFeatures,grids.size(),unknown,nonGrid);
            for(long seed:new long[]{20261228L,20261227L,0L,-1L,Long.MIN_VALUE,Long.MAX_VALUE}){
                long comparisons=0;int potential=0;
                for(int x=-128;x<=143;x++)for(int z=-128;z<=143;z++){
                    for(var d:grids){comparisons++;if(d.matches(x,z,seed)){potential++;System.out.printf("P121_LONG_ORIGIN seed=%d x=%d z=%d%n",seed,x,z);}}
                }
                System.out.printf("P121_GRID_PANEL seed=%d comparisons=%d hits=%d potentialOnly=true%n",seed,comparisons,potential);
            }
            System.out.println("P121_FEATURE_INVENTORY_DONE");
        }catch(Exception e){throw new IllegalStateException("P121 diagnostic failed",e);}
    }
}
