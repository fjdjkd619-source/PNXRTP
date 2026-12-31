package org.powernukkitx.terra.crosschunk.bounds;
import java.util.*;
import java.util.function.Supplier;
/** Exact bounded LRU. A miss never holds the cache monitor while running provider work.
 * Racing immutable results must agree; exceptions leave neither an entry nor a lease. */
final class ParallelBoundedMemo<K,V>{
 private final int capacity;private final String name;
 private final LinkedHashMap<K,V> values=new LinkedHashMap<>(256,.75f,true);
 private final HashMap<K,Integer> active=new HashMap<>();
 private long misses,duplicates,overlap;private int peakDistinct;
 ParallelBoundedMemo(int capacity,String name){if(capacity<=0)throw new IllegalArgumentException();this.capacity=capacity;this.name=name;}
 V getOrCompute(K key,Supplier<V> work){
  synchronized(this){
   V v=values.get(key);if(v!=null)return v;
   active.merge(key,1,Integer::sum);peakDistinct=Math.max(peakDistinct,active.size());
   if(active.size()>1){long n=++overlap;if(n<=8||(n&127)==0)System.out.println("P121_SPARSE_PARALLEL name="+name+" overlap="+n+" distinct="+active.size()+" peak="+peakDistinct);}
  }
  try{
   V computed=Objects.requireNonNull(work.get(),"exact immutable result");
   synchronized(this){
    V existing=values.get(key);
    if(existing!=null){if(!existing.equals(computed))throw new IllegalStateException("exact parallel cache duplicate contradiction "+name);duplicates++;return existing;}
    values.put(key,computed);if(values.size()>capacity)values.remove(values.firstEntry().getKey());
    long n=++misses;if(n<=8||(n&127)==0)System.out.println("P121_SPARSE_PARALLEL_CACHE name="+name+" misses="+n+" duplicates="+duplicates+" size="+values.size()+" peakDistinct="+peakDistinct);
    return computed;
   }
  }finally{synchronized(this){int n=active.getOrDefault(key,0);if(n<=0)throw new IllegalStateException("parallel scope ownership");if(n==1)active.remove(key);else active.put(key,n-1);}}
 }
 synchronized int size(){return values.size();}
 synchronized int active(){return active.size();}
 synchronized int peakDistinct(){return peakDistinct;}
}
