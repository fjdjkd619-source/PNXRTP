package org.powernukkitx.terra;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.github.benmanes.caffeine.cache.Cache;
import java.lang.reflect.*;
import java.util.*;
/** Read-only exact pinned pipeline cache diagnostic, no eviction/size/content changes. */
final class BiomePipelineCacheProbe {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.biomeCacheProbe");
 private static final String PIPE="com.dfsek.terra.addons.biome.pipeline.v2.PipelineBiomeProvider",CHUNK="com.dfsek.terra.addons.biome.pipeline.v2.pipeline.BiomeChunkImpl";
 private final List<Handle> handles;
 private BiomePipelineCacheProbe(List<Handle> handles){this.handles=handles;}
 static BiomePipelineCacheProbe attach(BiomeProvider root){
  if(!ENABLED)return new BiomePipelineCacheProbe(List.of());
  var seen=Collections.newSetFromMap(new IdentityHashMap<Object,Boolean>());var out=new ArrayList<Handle>();
  try{walk(root,seen,out,0);}catch(ReflectiveOperationException|RuntimeException e){System.out.println("P121_BIOME_CACHE_PROBE_REFUSED "+e.getClass().getSimpleName());}
  System.out.printf("P121_BIOME_CACHE_PROBE_ROOT root=%s pipelines=%d visited=%d%n",root.getClass().getName(),out.size(),seen.size());
  return new BiomePipelineCacheProbe(List.copyOf(out));
 }
 private static Field field(Class<?> c,String name)throws ReflectiveOperationException{
  var f=c.getDeclaredField(name);if(!f.trySetAccessible())throw new IllegalAccessException(name);return f;
 }
 private static void walk(BiomeProvider p,Set<Object> seen,List<Handle> out,int depth)throws ReflectiveOperationException{
  if(p==null||depth>8||seen.size()>=32||!seen.add(p))return;
  Class<?> type=p.getClass();
  if(type.getName().equals(PIPE)){
   Object raw=field(type,"biomeChunkCache").get(p);
   if(!(raw instanceof Cache<?,?> cache))throw new IllegalStateException("unexpected pipeline cache type");
   int size=field(type,"chunkSize").getInt(p),resolution=field(type,"resolution").getInt(p);
   long max=cache.policy().eviction().orElseThrow().getMaximum();
   System.out.printf("P121_BIOME_PIPELINE_CACHE max=%d chunkSize=%d resolution=%d%n",max,size,resolution);
   out.add(new Handle(cache,size,resolution));return;
  }
  for(Class<?> c=type;c!=null&&c.getName().startsWith("com.dfsek.terra.");c=c.getSuperclass())for(Field f:c.getDeclaredFields()){
   if(Modifier.isStatic(f.getModifiers())||!BiomeProvider.class.isAssignableFrom(f.getType()))continue;
   if(f.trySetAccessible())walk((BiomeProvider)f.get(p),seen,out,depth+1);
  }
 }
 void sample(int generated){
  if(!ENABLED||generated<1||(generated>4&&(generated&31)!=0))return;
  for(Handle h:handles)try{h.sample(generated);}catch(ReflectiveOperationException|RuntimeException e){System.out.println("P121_BIOME_CACHE_SAMPLE_REFUSED "+e.getClass().getSimpleName());}
 }
 private static final class Handle{
  final Cache<?,?> cache;final int chunkSize,resolution;Set<Object> previous=Set.of();boolean sampled;
  Handle(Cache<?,?> cache,int chunkSize,int resolution){this.cache=cache;this.chunkSize=chunkSize;this.resolution=resolution;}
  synchronized void sample(int generated)throws ReflectiveOperationException{
   long max=cache.policy().eviction().orElseThrow().getMaximum();
   if(max<1||max>256)throw new IllegalStateException("unexpected cache diagnostic cap");
   var now=new HashSet<Object>();int slots=-1;int checked=0;
   for(var e:cache.asMap().entrySet()){
    if(++checked>max+16)throw new IllegalStateException("cache diagnostic bound");
    now.add(e.getKey());Object value=e.getValue();
    if(slots<0&&value!=null&&value.getClass().getName().equals(CHUNK)){
     Object raw=field(value.getClass(),"biomes").get(value);if(raw instanceof Object[] a)slots=a.length;
    }
   }
   int added=0,removed=0;for(Object key:now)if(!previous.contains(key))added++;
   for(Object key:previous)if(!now.contains(key))removed++;
   System.out.printf("P121_BIOME_CACHE_SAMPLE generated=%d max=%d size=%d added=%d removed=%d prior=%s slots=%d chunkSize=%d resolution=%d%n",generated,max,now.size(),added,removed,sampled,slots,chunkSize,resolution);
   previous=Set.copyOf(now);sampled=true;
  }
 }
}
