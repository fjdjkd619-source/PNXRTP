package org.powernukkitx.level.generator.object.structures.utils;
import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.AtomicInteger;
public final class NativeBoundsCacheContracts {
 static void must(boolean v){if(!v)throw new AssertionError();}
 static List<BoundingBox> plan(int x,int z,int count){var list=new ArrayList<BoundingBox>();for(int i=0;i<count;i++)list.add(new BoundingBox(x,i-64,z,x+7,i-63,z+8));return list;}
 static int[][] tags(List<BoundingBox> p){return p.stream().map(BoundingBox::createTag).toArray(int[][]::new);}
 public static void main(String[] args)throws Exception{
  var c=new StructureBoundsCache();var calls=new AtomicInteger();int[][] expected=tags(plan(-10,5,377));
  var a=c.getOrCreate(String.class,-10,5,()->{calls.incrementAndGet();return plan(-10,5,377);});
  must(Arrays.deepEquals(expected,tags(a)));must(a==c.getOrCreate(String.class,-10,5,()->{throw new AssertionError("hit replanned");}));
  for(int i=0;i<2000;i++){var r=c.getOrCreate(i%2==0?String.class:Integer.class,i+100,i-100,()->plan(4,4,377));must(r.size()==377);}
  must(c.retainedWeightForTest()<=StructureBoundsCache.MAX_WEIGHT&&c.retainedOriginsForTest()<=85);
  must(Arrays.deepEquals(expected,tags(c.getOrCreate(String.class,-10,5,()->{calls.incrementAndGet();return plan(-10,5,377);})))) ;
  var huge=c.getOrCreate(Double.class,1,1,()->plan(1,1,StructureBoundsCache.MAX_WEIGHT+1));must(huge.size()==StructureBoundsCache.MAX_WEIGHT+1);must(c.retainedWeightForTest()<=StructureBoundsCache.MAX_WEIGHT);
  var many=new StructureBoundsCache();for(int i=0;i<8000;i++)many.getOrCreate(String.class,i,i, List::of);must(many.retainedWeightForTest()<=StructureBoundsCache.MAX_WEIGHT&&many.retainedOriginsForTest()<=4096);
  var exec=Executors.newFixedThreadPool(8);var count=new AtomicInteger();var futures=new ArrayList<Future<List<BoundingBox>>>();var shared=new StructureBoundsCache();
  for(int i=0;i<64;i++)futures.add(exec.submit(()->shared.getOrCreate(Long.class,Integer.MIN_VALUE+1,Integer.MAX_VALUE,()->{count.incrementAndGet();return plan(0,0,10);})));for(var f:futures)must(f.get().size()==10);exec.shutdown();must(count.get()==1);
  must(shared.getOrCreate(Long.class,Integer.MAX_VALUE,Integer.MIN_VALUE+1,()->plan(1,1,13)).size()==13);
  System.out.printf("NATIVE_BOUNDS_WEIGHTED_CACHE_CONTRACT_PASS weight=%d origins=%d hugeUntruncated=%d emptyOrigins=%d factoryCallsConcurrent=%d%n",c.retainedWeightForTest(),c.retainedOriginsForTest(),huge.size(),many.retainedOriginsForTest(),count.get());
 }
}
