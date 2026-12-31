package org.powernukkitx.terra.crosschunk.bounds;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.LongAdder;
import java.util.function.Supplier;
/** Bounded immutable exact target answers; only hits bypass miss serialization.
 * The same expensive provider/closure computation remains serialized. */
final class FastSparseTargetCache<K,V> {
 private final int capacity;private final ConcurrentHashMap<K,V> fast=new ConcurrentHashMap<>();
 private final LinkedHashMap<K,V> insertion=new LinkedHashMap<>();
 private final LongAdder hits=new LongAdder();private long misses;
 FastSparseTargetCache(int capacity){if(capacity<=0)throw new IllegalArgumentException();this.capacity=capacity;}
 V getIfPresent(K key){V hit=fast.get(key);if(hit!=null)hits.increment();return hit;}
 V getOrCompute(K key,Supplier<V> compute){
  synchronized(insertion){
   V hit=fast.get(key);if(hit!=null){hits.increment();return hit;}
   V result=Objects.requireNonNull(compute.get(),"exact target result");
   if(insertion.size()>=capacity){var old=insertion.firstEntry();insertion.remove(old.getKey());fast.remove(old.getKey(),old.getValue());}
   insertion.put(key,result);fast.put(key,result);
   long n=++misses;if(n<=8||(n&127)==0)System.out.printf("P121_SPARSE_FAST n=%d hits=%d size=%d%n",n,hits.sum(),insertion.size());
   return result;
  }
 }
 int size(){synchronized(insertion){if(insertion.size()!=fast.size())throw new AssertionError("cache publication mismatch");return insertion.size();}}
}
