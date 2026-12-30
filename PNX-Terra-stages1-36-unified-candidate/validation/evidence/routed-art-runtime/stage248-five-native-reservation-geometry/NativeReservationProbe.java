package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.Generator;
import org.powernukkitx.level.generator.populator.normal.*;
import org.powernukkitx.level.generator.populator.placement.StructurePlacement;
import org.powernukkitx.level.generator.object.structures.utils.*;
import org.powernukkitx.math.ChunkVector2;
import org.powernukkitx.utils.random.Xoroshiro128;
import java.lang.reflect.*;import java.util.*;
public final class NativeReservationProbe extends PluginBase {
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static String signature(List<BoundingBox> bs){return bs.stream().map(b->Arrays.toString(b.createTag())).sorted().toList().toString();}
 static Method method(Class<?> c,String name,Class<?>...types)throws Exception{var m=c.getDeclaredMethod(name,types);m.setAccessible(true);return m;}
 static StructurePlacement placement(Class<?> c)throws Exception{return (StructurePlacement)c.getField("PLACEMENT").get(null);}
 static boolean candidate(Class<?> c,Level l,int x,int z)throws Exception{
  if(c==MineshaftPopulator.class)return (boolean)method(c,"isMineshaftStart",long.class,int.class,int.class).invoke(null,l.getSeed(),x,z);
  return c==TrialChambersPopulator.class?placement(c).canGenerate(l.getSeed(),new Xoroshiro128(l.getSeed()),x,z,0):placement(c).canGenerate(l.getSeed(),new Xoroshiro128(l.getSeed()),x,z,l.getBiomePicker());
 }
 @SuppressWarnings("unchecked") static List<BoundingBox> exact(Class<?> c,Level l,int x,int z)throws Exception{
  if(c==AncientCityPopulator.class||c==TrialChambersPopulator.class)return (List<BoundingBox>)method(c,"createPieceBounds",Level.class,int.class,int.class).invoke(null,l,x,z);
  var start=(StructureStart)method(c,"createStart",Level.class,int.class,int.class).invoke(null,l,x,z);var b=new ArrayList<BoundingBox>();if(start.isValid())for(var p:start.getPieces())b.add(new BoundingBox(p.getBoundingBox()));return b;
 }
 static ChunkVector2 find(Class<?> c,Level l)throws Exception{
  if(c==MineshaftPopulator.class){for(int x=-240;x<-120;x++)for(int z=160;z<280;z++)if(candidate(c,l,x,z))return new ChunkVector2(x,z);throw new IllegalStateException("no mineshaft candidate");}
  if(c==TrialChambersPopulator.class)return new ChunkVector2(-31,218);
  var p=placement(c);var a=p.findNearestGenerationChunk(new ChunkVector2(-200,200),new Xoroshiro128(l.getSeed()),l.getBiomePicker(),512);if(a==null)a=p.findNearestGenerationChunk(new ChunkVector2(-200,200),new Xoroshiro128(l.getSeed()),l.getBiomePicker(),1024);must(a!=null,"no native candidate for "+c.getSimpleName());return a;
 }
 @SuppressWarnings("unchecked") static void probe(Class<?> c,Level l)throws Exception{
  var origin=find(c,l);int ox=origin.getX(),oz=origin.getZ();must(candidate(c,l,ox,oz),"native origin must be valid");var nativePieces=exact(c,l,ox,oz);must(!nativePieces.isEmpty(),"no pieces");
  var first=nativePieces.getFirst();int cx=first.x0>>4,cz=first.z0>>4;must(l.getChunkIfLoaded(cx,cz)==null,"target already loaded");
  var f=c.getDeclaredField("START_SEARCH_RADIUS");f.setAccessible(true);int radius=f.getInt(null);var ref=new ArrayList<BoundingBox>();int origins=0;long begin=System.nanoTime();
  for(int x=cx-radius;x<=cx+radius;x++)for(int z=cz-radius;z<=cz+radius;z++)if(candidate(c,l,x,z)){
    origins++;for(var box:exact(c,l,x,z))if(box.x0<=(cx<<4)+15&&box.x1>=cx<<4&&box.z0<=(cz<<4)+15&&box.z1>=cz<<4)ref.add(box);
  }
  var query=method(c,"protectedPieceBounds",Level.class,Generator.class,int.class,int.class);var actual=(List<BoundingBox>)query.invoke(null,l,l.getGenerator(),cx,cz);must(!actual.isEmpty()&&signature(ref).equals(signature(actual)),"exact reference mismatch "+c.getSimpleName());
  var saved=signature(actual);actual.getFirst().x0+=1;var again=(List<BoundingBox>)query.invoke(null,l,l.getGenerator(),cx,cz);must(saved.equals(signature(again)),"mutable copy leaked");must(l.getChunkIfLoaded(cx,cz)==null,"detached query loaded native target");
  System.out.printf("NATIVE_RESERVATION_EXACT %s origin=%d,%d nativePieces=%d target=%d,%d exactPieces=%d starts=%d detached=true copy=true seconds=%.3f%n",c.getSimpleName(),ox,oz,nativePieces.size(),cx,cz,again.size(),origins,(System.nanoTime()-begin)/1e9);
 }
 @Override public void onEnable(){try{var l=getServer().getDefaultLevel();must(l!=null&&l.getSeed()==20261228L,"seed");for(var c:List.of(TrialChambersPopulator.class,AncientCityPopulator.class,MineshaftPopulator.class,StrongholdPopulator.class,OceanMonumentPopulator.class))probe(c,l);System.out.println("NATIVE_RESERVATION_EXACT_5_TYPES_PASS");}catch(Throwable e){e.printStackTrace();throw new IllegalStateException(e);}}
}
