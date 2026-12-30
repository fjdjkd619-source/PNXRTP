package org.powernukkitx.level.generator.object.structures.utils;
import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.AtomicInteger;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.utils.random.Xoroshiro128;
public final class NativeStatelessStartCacheContracts {
 static void require(boolean x,String m){if(!x)throw new AssertionError(m);}
 static final class Fake extends StructureStart {
  Fake(int cx,int cz,int weight){super(new BlockManager(null),cx,cz,new Xoroshiro128(1));pieces.addAll(Collections.nCopies(weight,(StructurePiece)null));}
  @Override public void generatePieces(BlockManager l,int cx,int cz){}
  @Override public String getType(){return "synthetic-geometry-slots-only";}
 }
 public static void main(String[] args)throws Exception{
  var cache=new StructureStartCache();var calls=new AtomicInteger();
  var first=cache.getOrCreateStateless(Fake.class,-2,7,()->{calls.incrementAndGet();return new Fake(-2,7,377);});
  require(first==cache.getOrCreateStateless(Fake.class,-2,7,()->{throw new AssertionError("cache hit rebuilt");}),"same origin identity");
  for(int n=0;n<2000;n++)cache.getOrCreateStateless(Fake.class,n,n-100,()->new Fake(0,0,377));
  require(cache.statelessRetainedWeightForTest()<=StructureStartCache.MAX_STATELESS_WEIGHT&&cache.statelessRetainedOriginsForTest()<=85,"bounded weighted cache");
  var oversize=cache.getOrCreateStateless(Fake.class,1,-1,()->new Fake(1,-1,StructureStartCache.MAX_STATELESS_WEIGHT+1));require(oversize.getPieces().size()==StructureStartCache.MAX_STATELESS_WEIGHT+1,"oversized plan truncated");
  require(cache.statelessRetainedWeightForTest()<=StructureStartCache.MAX_STATELESS_WEIGHT,"oversize retained");
  var pool=Executors.newFixedThreadPool(8);
  try{
   var q=new StructureStartCache();var counter=new AtomicInteger();var fs=new ArrayList<Future<Fake>>();
   for(int i=0;i<64;i++)fs.add(pool.submit(()->q.getOrCreateStateless(Fake.class,4,7,()->{counter.incrementAndGet();return new Fake(4,7,100);})));
   var one=fs.getFirst().get();for(var x:fs)require(x.get()==one,"concurrent duplicate plan");require(counter.get()==1,"concurrent duplicate factory");
  }finally{pool.shutdown();}
  var legacy=cache.getOrCreate(Fake.class,88,-2,()->new Fake(88,-2,5));require(legacy!=cache.getOrCreateStateless(Fake.class,88,-2,()->new Fake(88,-2,5)),"legacy cache cross scope");
  System.out.println("NATIVE_STATELESS_START_CACHE_PASS weighted bound, oversize intact, concurrent single planning, legacy isolated");
 }
}
