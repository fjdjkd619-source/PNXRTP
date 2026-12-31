package com.dfsek.terra.addons.chunkgenerator.generation.math.interpolation;
import java.lang.ref.WeakReference;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;

/** Exact final blend-grid value, reused only for the same frozen receipt-bound
 * provider, property identity, seed, height range, blend extent and signed
 * world x/y/z. No approximation or new interpolation; unknown provider falls
 * through to native calculation. Bounded shared cache, no live chunk objects. */
public final class GridMemo {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.grid.memo");
 static final boolean SHADOW=Boolean.getBoolean("pnxterra.grid.memo.shadow");
 static final int CAP=65536;
 static final Cache<Key,Double> CACHE=Caffeine.newBuilder().maximumSize(CAP).build();
 static final AtomicLong HIT=new AtomicLong(),COMPUTE=new AtomicLong(),RACE=new AtomicLong(),PROVIDER_IDS=new AtomicLong();
 private static final Map<Object,Long> PROVIDERS=Collections.synchronizedMap(new WeakHashMap<>());
 record Last(WeakReference<Object> ref,long id){}
 private static final ThreadLocal<Last> LAST=new ThreadLocal<>();
 static final class Key{
  final long provider,seed;final Object property;final int min,max,blend,x,y,z,hash;
  Key(long provider,Object property,long seed,int min,int max,int blend,int x,int y,int z){
   this.provider=provider;this.property=property;this.seed=seed;this.min=min;this.max=max;this.blend=blend;this.x=x;this.y=y;this.z=z;
   long h=provider*0x9e3779b97f4a7c15L+seed;h=(h^x)*0xbf58476d1ce4e5b9L;h=(h^y)*0x94d049bb133111ebL;h=(h^z)*0x9e3779b97f4a7c15L;
   h^=((long)min<<32)^max^((long)blend<<16)^System.identityHashCode(property);h^=h>>>31;hash=(int)(h^(h>>>32));
  }
  @Override public int hashCode(){return hash;}
  @Override public boolean equals(Object obj){return obj instanceof Key k&&provider==k.provider&&property==k.property&&seed==k.seed&&min==k.min&&max==k.max&&blend==k.blend&&x==k.x&&y==k.y&&z==k.z;}
 }
 static long providerId(Object provider){
  if(!ENABLED||provider==null||!provider.getClass().getName().equals("org.powernukkitx.terra.SharedColumnMemo"))return 0;
  var last=LAST.get();if(last!=null&&last.ref().get()==provider)return last.id();
  long id;
  synchronized(PROVIDERS){id=PROVIDERS.computeIfAbsent(provider,p->PROVIDER_IDS.incrementAndGet());}
  LAST.set(new Last(new WeakReference<>(provider),id));return id;
 }
 static Key key(Object provider,Object property,long seed,int min,int max,int blend,int x,int y,int z){
  long id=providerId(provider);return id==0||property==null?null:new Key(id,property,seed,min,max,blend,x,y,z);
 }
 public static Double lookup(Object provider,Object property,long seed,int min,int max,int blend,int x,int y,int z){
  Key key=key(provider,property,seed,min,max,blend,x,y,z);if(key==null)return null;
  Double cached=CACHE.getIfPresent(key);if(cached==null)return null;
  long hits=HIT.incrementAndGet();
  if(hits==1||(hits&8191L)==0)System.out.printf(java.util.Locale.ROOT,"P121_GRID_MEMO_HIT hits=%d computes=%d shadow=%s%n",hits,COMPUTE.get(),SHADOW);
  return SHADOW?null:cached;
 }
 static void publish(Key key,double result){
  if(!Double.isFinite(result))return;
  Double prior=CACHE.asMap().putIfAbsent(key,result);
  if(prior!=null){
   if(Double.doubleToRawLongBits(prior)!=Double.doubleToRawLongBits(result))throw new IllegalStateException("Exact shared grid raw-bit mismatch at "+key.x+","+key.y+","+key.z);
   long count=RACE.incrementAndGet();if(count==1||(count&8191L)==0)System.out.printf("P121_GRID_MEMO_MATCH n=%d shadow=%s%n",count,SHADOW);
  }
 }
 public static void store(Object provider,Object property,long seed,int min,int max,int blend,int x,int y,int z,double result){
  Key key=key(provider,property,seed,min,max,blend,x,y,z);if(key==null)return;
  COMPUTE.incrementAndGet();publish(key,result);
 }
}
