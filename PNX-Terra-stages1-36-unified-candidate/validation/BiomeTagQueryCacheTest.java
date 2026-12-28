import com.dfsek.terra.addons.biome.query.BiomeQueryAPIAddon;
import com.dfsek.terra.addons.biome.query.impl.*;
import com.dfsek.terra.api.properties.Context;
import com.dfsek.terra.api.world.biome.Biome;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Production addon classes, one shared query across differently ordered pack tag dictionaries. */
public final class BiomeTagQueryCacheTest {
    private static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    private static final class Counting extends BiomeTagFlattener {
        final AtomicInteger lookups=new AtomicInteger();
        Counting(List<String> tags){super(tags);}
        @Override public int index(String tag){lookups.incrementAndGet();return super.index(tag);}
    }
    private static Biome biome(Set<String> tags,BiomeTagFlattener flattener){
        Context c=new Context();
        Biome b=(Biome)Proxy.newProxyInstance(BiomeTagQueryCacheTest.class.getClassLoader(),new Class[]{Biome.class},(p,m,a)->switch(m.getName()){
            case "getTags" -> tags; case "getContext" -> c; case "getID" -> "test";
            default -> throw new UnsupportedOperationException(m.getName());});
        c.put(BiomeQueryAPIAddon.BIOME_TAG_KEY,new BiomeTagHolder(b,flattener));return b;
    }
    public static void main(String[] args)throws Exception {
        var a=new Counting(List.of("forest","wet","forest"));var b=new Counting(List.of("wet","forest"));var c=new Counting(List.of("wet"));
        var ay=biome(Set.of("forest"),a);var an=biome(Set.of("wet"),a);
        var by=biome(Set.of("forest"),b);var bn=biome(Set.of("wet"),b);var cn=biome(Set.of("wet"),c);
        var q=new SingleTagQuery("forest");a.lookups.set(0);
        for(int i=0;i<100_000;i++){check(q.test(ay),"within pack positive");check(!q.test(an),"within pack negative");}
        int hit=a.lookups.get();check(hit==1,"same-pack lookup count "+hit+" != 1");
        c.lookups.set(0);for(int i=0;i<100_000;i++)check(!q.test(cn),"missing tag");int missing=c.lookups.get();check(missing==1,"missing tag was not cached");
        for(int i=0;i<1000;i++){check(q.test(ay)&&!q.test(bn)&&q.test(by)&&!q.test(an)&&!q.test(cn),"cross-pack stale index");}
        var pool=Executors.newFixedThreadPool(2);
        try {
            var jobs=List.of((Callable<Void>)()->{for(int i=0;i<50_000;i++){check(q.test(ay),"thread A positive");check(!q.test(an),"thread A negative");}return null;},
                    (Callable<Void>)()->{for(int i=0;i<50_000;i++){check(q.test(by),"thread B positive");check(!q.test(bn),"thread B negative");check(!q.test(cn),"thread B absent tag");}return null;});
            for(var f:pool.invokeAll(jobs))f.get();
        }finally{pool.shutdown();}
        System.out.printf("BIOME_TAG_CACHE_PASS same_pack_queries=200000 map_lookups=%d missing_queries=100000 missing_lookups=%d cross_and_concurrent_queries=255000%n",hit,missing);
    }
}
