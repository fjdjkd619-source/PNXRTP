package org.powernukkitx.terra;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.github.benmanes.caffeine.cache.Cache;
import java.lang.reflect.*;
import java.util.*;
/** Fixture-only bounded eviction-size experiment on one exact immutable overworld provider. */
final class BiomePipelineCacheProbe {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.biomeCacheProbe");
 private static final boolean GROW=Boolean.getBoolean("pnxterra.fixture.biomeCacheGrow");
 private static final long EXTRA_BOUND=12L*1024*1024;
 private static final java.util.concurrent.atomic.AtomicBoolean CLAIMED=new java.util.concurrent.atomic.AtomicBoolean();
 private static final String PIPE="com.dfsek.terra.addons.biome.pipeline.v2.PipelineBiomeProvider",CHUNK="com.dfsek.terra.addons.biome.pipeline.v2.pipeline.BiomeChunkImpl";
 private final List<Handle> handles;
 private BiomePipelineCacheProbe(List<Handle> handles){this.handles=handles;}
 static BiomePipelineCacheProbe attach(BiomeProvider root,boolean immutableOverworld){
  if(!ENABLED||!immutableOverworld)return new BiomePipelineCacheProbe(List.of());
  var seen=Collections.newSetFromMap(new IdentityHashMap<Object,Boolean>());var out=new ArrayList<Handle>();
  try{walk(root,seen,out,0);}catch(ReflectiveOperationException|RuntimeException e){System.out.println("P121_BIOME_CACHE_PROBE_REFUSED "+e.getClass().getSimpleName());}
  System.out.printf("P121_BIOME_CACHE_PROBE_ROOT root=%s pipelines=%d visited=%d%n",root.getClass().getName(),out.size(),seen.size());
  return new BiomePipelineCacheProbe(out.size()==1?List.copyOf(out):List.of());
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
  final Cache<?,?> cache;final int chunkSize,resolution;Set<Object> previous=Set.of();boolean sampled,attempted;
  Handle(Cache<?,?> cache,int chunkSize,int resolution){this.cache=cache;this.chunkSize=chunkSize;this.resolution=resolution;}
  synchronized void sample(int generated)throws ReflectiveOperationException{
   long max=cache.policy().eviction().orElseThrow().getMaximum();
   if(max<1||max>256)throw new IllegalStateException("unexpected cache diagnostic cap");
   var now=new HashSet<Object>();int slots=-1;int checked=0;Object representativeKey=null,representativeValue=null;boolean exactShape=true;
   Object pipeline=null;
   for(var e:cache.asMap().entrySet()){
    if(++checked>max+16)throw new IllegalStateException("cache diagnostic bound");
    now.add(e.getKey());Object value=e.getValue();
    if(value==null||!value.getClass().getName().equals(CHUNK)){exactShape=false;continue;}
    Object raw=field(value.getClass(),"biomes").get(value);
    if(!(raw instanceof Object[] values)){exactShape=false;continue;}
    if(slots<0){slots=values.length;representativeKey=e.getKey();representativeValue=value;}
    if(!attempted){
     Object currentPipeline=field(value.getClass(),"pipeline").get(value);
     if(pipeline==null)pipeline=currentPipeline;
     if(currentPipeline!=pipeline||values.length!=10404)exactShape=false;
    }
   }
   int added=0,removed=0;for(Object key:now)if(!previous.contains(key))added++;
   for(Object key:previous)if(!now.contains(key))removed++;
   System.out.printf("P121_BIOME_CACHE_SAMPLE generated=%d max=%d size=%d added=%d removed=%d prior=%s slots=%d chunkSize=%d resolution=%d%n",generated,max,now.size(),added,removed,sampled,slots,chunkSize,resolution);
   previous=Set.copyOf(now);sampled=true;
   // Same deterministic fresh array shadow in both arms. One attempt after the
   // original cache really fills, before any policy change. Never alter values.
   if(!attempted&&now.size()>=64){
    attempted=true;
    if(max!=64||chunkSize!=16||resolution!=4||!exactShape||pipeline==null||slots!=10404
      ||!pipeline.getClass().getName().equals("com.dfsek.terra.addons.biome.pipeline.v2.pipeline.PipelineImpl")
      ||!representativeKey.getClass().getName().equals("com.dfsek.terra.api.util.cache.SeededVector2Key"))throw new IllegalStateException("pinned pipeline shape mismatch");
    var storage=pipeline.getClass().getDeclaredMethod("storageSize");if(!storage.trySetAccessible()||((Number)storage.invoke(pipeline)).intValue()!=slots)throw new IllegalStateException("pipeline storage size mismatch");
    var regen=pipeline.getClass().getDeclaredMethod("generateChunk",representativeKey.getClass());
    if(!regen.trySetAccessible())throw new IllegalAccessException("generateChunk");
    Object fresh=regen.invoke(pipeline,representativeKey);
    if(fresh==null||fresh.getClass()!=representativeValue.getClass())throw new IllegalStateException("fresh pipeline type mismatch");
    Object[] expected=(Object[])field(representativeValue.getClass(),"biomes").get(representativeValue);
    Object[] actual=(Object[])field(fresh.getClass(),"biomes").get(fresh);
    if(!Arrays.equals(expected,actual))throw new IllegalStateException("fresh pipeline array mismatch");
    System.out.printf("P121_BIOME_CACHE_REBUILD_SHADOW slots=%d exact=true%n",slots);
    // Upper-bound all added entries using 8-byte references and generous fixed
    // per-row overhead. Existing immutable canonical biome objects are shared.
    long additional=64L*(8L*slots+4096L);
    var heap=Runtime.getRuntime();
    if(GROW){
     if(additional>EXTRA_BOUND||heap.maxMemory()<2500L*1024*1024
       ||heap.maxMemory()-(heap.totalMemory()-heap.freeMemory())<1024L*1024*1024
       ||!CLAIMED.compareAndSet(false,true))throw new IllegalStateException("bounded cache growth not admitted");
     cache.policy().eviction().orElseThrow().setMaximum(128);
     if(cache.policy().eviction().orElseThrow().getMaximum()!=128)throw new IllegalStateException("cache maximum did not change");
     System.out.printf("P121_BIOME_CACHE_GROW old=64 new=128 slots=%d additionalBound=%d%n",slots,additional);
    }
   }
  }
 }
}
