import java.lang.reflect.Proxy;
import java.util.*;
import java.nio.file.*;
import com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider;
import com.dfsek.terra.addons.biome.extrusion.api.*;
import com.dfsek.terra.addons.biome.extrusion.extrusions.*;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.util.*;
import com.dfsek.terra.api.util.collection.ProbabilityCollection;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;

public class Contract744 {
 static int calls;
 static Biome biome(String id){
  var ctx=new com.dfsek.terra.api.properties.Context();
  return (Biome)Proxy.newProxyInstance(Biome.class.getClassLoader(),new Class<?>[]{Biome.class},(p,m,a)->switch(m.getName()){
   case "getTags"->Set.of(id);
   case "getContext"->ctx;
   case "equals"->p==a[0];
   case "hashCode"->System.identityHashCode(p);
   case "toString"->id;
   default->throw new AssertionError(m);
  });
 }
 static ReplaceExtrusion replacement(Biome to,Range range,String tag){
  ProbabilityCollection<ReplaceableBiome> p=new ProbabilityCollection<>();
  p.add(ReplaceableBiome.of(to),1);
  NoiseSampler n=new NoiseSampler(){
   public double noise(long seed,double x,double y,double z){calls++;return 0;}
   public double noise(long seed,double x,double z){calls++;return 0;}
  };
  return new ReplaceExtrusion(n,range,p,tag);
 }
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  Path marker=Path.of(".begin-native-motion");
  Files.deleteIfExists(marker);
  Thread.currentThread().setName("ComputeThreadPool-thread-0");
  Biome a=biome("a"),b=biome("b"),c=biome("c");
  BiomeProvider delegate=new BiomeProvider(){
   public Biome getBiome(int x,int y,int z,long seed){return a;}
   public Iterable<Biome> getBiomes(){return List.of(a,b,c);}
  };
  ConstantRange r=new ConstantRange(-64,20),r2=new ConstantRange(-20,42);
  ArrayList<Extrusion> l=new ArrayList<>(List.of(replacement(b,r,"a"),replacement(c,r2,"b")));
  var p=new BiomeExtrusionProvider(delegate,l,4);
  // sample1 inactive; sample2 overlapping chained replacement; sample3 fresh live range mutation.
  for(int i=0;i<4096;i++)need(p.extrude(a,0,100,0,999L)==a);
  for(int i=0;i<4096;i++)need(p.extrude(a,0,0,0,999L)==c);
  r.setMax(120);
  for(int i=0;i<4096;i++)need(p.extrude(a,0,100,0,999L)==b);
  r.setMax(20);
  l.add(replacement(c,new ConstantRange(90,110),"a"));
  for(int i=0;i<4096;i++)need(p.extrude(a,0,100,0,999L)==c);
  var unsupported=new BiomeExtrusionProvider(delegate,List.copyOf(l),4);
  for(int i=0;i<4096;i++)need(unsupported.extrude(a,0,100,0,999L)==c);
  // Fill the independent startup quota, then verify additional calls do
  // not sample. Marker is absent during those extra batches.
  for(int j=0;j<6;j++)for(int i=0;i<4096;i++)need(p.extrude(a,0,100,0,999L)==c);
  Files.writeString(marker,"ordinary native survival steps; no teleport\n",StandardOpenOption.CREATE_NEW);
  Thread.sleep(300); // allow coarse marker poll
  for(int i=0;i<4096;i++)need(p.extrude(a,0,100,0,999L)==c);
  // A fast burst must not exhaust the moving quota or create a second row.
  for(int j=0;j<3;j++)for(int i=0;i<4096;i++)need(p.extrude(a,0,100,0,999L)==c);
  Thread.sleep(550);
  for(int i=0;i<4096;i++)need(p.extrude(a,0,-100,0,999L)==a);
  need(calls==4096*(5+6+1+3));
  System.out.println("CONTRACT PASS calls="+calls+" originalLoopOrder=true mutableRange=true mutableList=true");
 }
}
