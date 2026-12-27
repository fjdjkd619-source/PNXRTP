package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.world.biome.Biome;
import org.powernukkitx.registry.Registries;
/** Check the full private standalone configuration and every required named entry in the actual native registries. No world/player stub. */
public final class FullRichRegistrationProbe {
    public static void main(String[] args) throws Exception {
        var ids=Files.readAllLines(Path.of(args[0]));var scope=Files.readAllLines(Path.of(args[1]));
        if(ids.size()!=169||new HashSet<>(ids).size()!=169||scope.size()!=60)throw new IllegalArgumentException("expected complete 169 and 60 ID lists");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();
        if(packs.size()!=1)throw new AssertionError("pack count "+packs.size());var p=packs.iterator().next();
        if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("expected 13 stages and conservative reach");
        var st=p.getRegistry(Structure.class);for(String id:ids)st.getByID(id).orElseThrow(()->new AssertionError("missing structure "+id));
        var b=p.getRegistry(Biome.class);Set<String> declared=new TreeSet<>();for(var bio:p.getBiomeProvider().getBiomes())declared.add(bio.getID());
        for(String row:scope){String[] s=row.split("\t");if(s.length!=2||b.getByID(s[0]).isEmpty()||!declared.contains(s[0]))throw new AssertionError(row);}
        for(String id:List.of("BADLANDS","BADLANDS_RIVER","RED_DESERT_RIVER","RED_GALLERY_FOREST","ARID_PALE_GARDEN_COAST")){
            var bio=b.getByID(id).orElseThrow();System.out.println("ACTUAL LOADED TAGS "+id+" "+new TreeSet<>(bio.getTags()));}
        for(String id:List.of("BADLANDS","BADLANDS_RIVER"))if(!b.getByID(id).orElseThrow().getTags().contains("USE_RED_DESERT_RIVER"))throw new AssertionError("river-clobber precondition unconfirmed "+id);
        System.out.println("FULL RICH REGISTRIES PASS structures=169 targetBiomes=60 featureStages=13 writeReach=256; no eligibility or render claim");
    }
}
