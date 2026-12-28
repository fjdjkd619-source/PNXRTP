import com.dfsek.terra.addons.biome.extrusion.api.ReplaceableBiome;
import com.dfsek.terra.addons.biome.extrusion.extrusions.ReplaceExtrusion;
import com.dfsek.terra.addons.biome.query.BiomeQueryAPIAddon;
import com.dfsek.terra.addons.biome.query.impl.*;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.properties.Context;
import com.dfsek.terra.api.util.ConstantRange;
import com.dfsek.terra.api.util.collection.ProbabilityCollection;
import com.dfsek.terra.api.world.biome.Biome;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Native extrusion range semantics, with access counters and boundary negatives. */
public class BiomeExtrusionHeightGateTest {
    private static Biome biome(Set<String> tags, BiomeTagFlattener f, AtomicInteger reads) {
        Context c=new Context();
        Biome b=(Biome)Proxy.newProxyInstance(BiomeExtrusionHeightGateTest.class.getClassLoader(),new Class[]{Biome.class},(p,m,a)->switch(m.getName()){
            case "getTags" -> tags;
            case "getContext" -> { reads.incrementAndGet(); yield c; }
            case "hashCode" -> System.identityHashCode(p);
            case "equals" -> p==a[0];
            default -> throw new UnsupportedOperationException(m.getName());
        });
        c.put(BiomeQueryAPIAddon.BIOME_TAG_KEY,new BiomeTagHolder(b,f));
        return b;
    }
    static void check(boolean yes,String message){if(!yes)throw new AssertionError(message);}
    public static void main(String[] args) {
        var accesses=new AtomicInteger(); var samples=new AtomicInteger();
        var flattener=new BiomeTagFlattener(List.of("forest","wet"));
        var forest=biome(Set.of("forest"),flattener,accesses);
        var wet=biome(Set.of("wet"),flattener,accesses);
        var replacement=biome(Set.of("forest","wet"),flattener,accesses);
        var sampler=new NoiseSampler(){
            public double noise(long seed,double x,double z){throw new AssertionError("wrong dimension");}
            public double noise(long seed,double x,double y,double z){samples.incrementAndGet();return 0;}
        };
        var collection=new ProbabilityCollection<ReplaceableBiome>().add(ReplaceableBiome.of(replacement),1);
        var range=new ConstantRange(-16,32);
        var extrusion=new ReplaceExtrusion(sampler,range,collection,"forest");
        accesses.set(0);
        int expectedReads=0,expectedSamples=0;
        for(int i=0;i<1000;i++) for(int y=-64;y<320;y++){
            var orig=(i&1)==0?forest:wet;
            boolean in=y>=-16&&y<32;
            var expected=in&&orig==forest?replacement:orig;
            check(extrusion.extrude(orig,-i,y,i,20261228L)==expected,"range/tag mismatch at "+y);
            if(in)expectedReads++;if(in&&orig==forest)expectedSamples++;
        }
        check(samples.get()==expectedSamples,"noise sampling changed");
        check(accesses.get()==expectedReads,"context queries "+accesses.get()+" != "+expectedReads);
        var self=new ReplaceExtrusion(sampler, range,new ProbabilityCollection<ReplaceableBiome>().add(ReplaceableBiome.self(),1),"forest");
        check(self.extrude(forest,-1,-16,1,1)==forest,"self lower bound");
        check(self.extrude(forest,-1,31,1,1)==forest,"self upper inclusive -1");
        check(self.extrude(forest,-1,32,1,1)==forest,"self excluded upper bound");
        System.out.printf("EXTRUSION_HEIGHT_GATE_PASS positions=384000 context=%d sampled=%d%n",expectedReads,expectedSamples);
    }
}
