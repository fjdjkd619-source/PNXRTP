package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.LootTable;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.io.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.function.Function;
import java.util.zip.GZIPInputStream;

/** Actual pinned TerraScript constructor/runtime against a detached native
 * terrain read source and recording sink. Not registered, no world/WAL writes. */
public final class NativeHoneyveilOneCellPilot {
 static final String ROOT="fantasy_r16_author_honeyveil_apiary";
 record P(int x,int y,int z){}
 record Pos(long seed,int x,int y,int z,int expected){}
 record Result(boolean accepted,Map<P,String> states,int actors,int reads,String lastRead){}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static P rot(P p,Rotation r){return switch(r){case NONE->p;case CW_90->new P(p.z,p.y,-p.x);case CW_180->new P(-p.x,p.y,-p.z);case CCW_90->new P(-p.z,p.y,p.x);};}
 static Bounds3i.QuarterTurn turn(Rotation r){return switch(r){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};}
 static Bounds3i union(Bounds3i b,int x,int y,int z){return new Bounds3i(Math.min(b.minX(),x),Math.min(b.minY(),y),Math.min(b.minZ(),z),Math.max(b.maxX(),x),Math.max(b.maxY(),y),Math.max(b.maxZ(),z));}
 static String fingerprint(BlockState s){return s.getAsString(true)+(s instanceof PNXBlockEntityState a?"|"+a.snbt():"");}
 static String material(BlockState s){String m=s.getAsString();int i=m.indexOf('[');return i<0?m:m.substring(0,i);}
 static final Set<String> COVER=Set.of("minecraft:air","minecraft:sand","minecraft:red_sand","minecraft:gravel","minecraft:snow","minecraft:snow_block");
 static Set<P> readBearing(Path p)throws Exception{var s=new HashSet<P>();for(var row:Files.readAllLines(p)){var a=row.split("\t");must(s.add(new P(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]))),"duplicate bearing");}return s;}
 static Set<P> shape(Path p)throws Exception{var s=new HashSet<P>();try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(p))))){for(String line;(line=r.readLine())!=null;){var a=line.split("\t");must(s.add(new P(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]))),"source overlap");}}return s;}
 static Result generate(Structure script,ScriptBoundsProfile profile,com.dfsek.terra.api.config.ConfigPack pack,Pos site,Rotation r,Function<P,BlockState> read){
  var guard=new PlacementRuntimeGuard(profile,site.x,site.y,site.z,turn(r));var written=new HashMap<P,String>();int[] counts={0,0};String[] last={"-"};
  var world=(WritableWorld)Proxy.newProxyInstance(NativeHoneyveilOneCellPilot.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args)->{
   if(m.isDefault())return InvocationHandler.invokeDefault(o,m,args);
   return switch(m.getName()){
    case "getSeed"->site.seed;case "getPack"->pack;case "getBiomeProvider"->pack.getBiomeProvider();
    case "getMinHeight"->NativeTidalTerrain.LOW;case "getMaxHeight"->NativeTidalTerrain.MAX;
    case "getBlockState"->{int x=(int)args[0],y=(int)args[1],z=(int)args[2];guard.beforeRead(x,y,z,true);counts[0]++;P pos=new P(x-site.x,y-site.y,z-site.z);BlockState state=read.apply(pos);last[0]=pos+" "+NativeTidalTerrain.id(state)+" "+material(state);yield state;}
    case "setBlockState"->{int x=(int)args[0],y=(int)args[1],z=(int)args[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);var b=(BlockState)args[3];must(!(boolean)args[4],"unexpected native physics flag");if(b instanceof PNXBlockEntityState){counts[1]++;guard.beforeBlockEntityIntent(x,y,z);}
      must(written.put(new P(x-site.x,y-site.y,z-site.z),fingerprint(b))==null,"duplicate write");yield null;}
    default->throw new AssertionError("unexpected "+m.getName());};
  });
  boolean ok=script.generate(Vector3Int.of(site.x,site.y,site.z),world,new Random(site.seed),r);
  if(ok)guard.complete();else {must(written.isEmpty()&&counts[1]==0,"partial writes on refusal");guard.abort();}
  return new Result(ok,written,counts[1],counts[0],last[0]);
 }
 @SuppressWarnings({"rawtypes","unchecked"})
 public static void main(String[] args)throws Exception{
  must(args.length==3,"pilot dir, exact geometry gzip, actual feasibility TSV");
  Path pilotDir=Path.of(args[0]);Set<P> bearing=readBearing(pilotDir.resolve("adaptive-bearing.tsv"));Set<P> shape=shape(Path.of(args[1]));
  must(bearing.size()==2336&&shape.size()==35180&&Collections.disjoint(bearing,shape),"field proof drift");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"unique pack");
  var pack=packs.iterator().next();must(platform.dependencyReach(pack)==256,"exact reach");
  var registry=pack.getRegistry(Structure.class);var original=registry.getByID(ROOT).orElseThrow();
  Class<?> builderClass=Class.forName("com.dfsek.terra.addons.terrascript.parser.lang.functions.FunctionBuilder",true,original.getClass().getClassLoader());
  var functionRegistry=pack.getRegistry((Class)builderClass);
  var key=original.getClass().getMethod("getRegistryKey").invoke(original);
  var ctor=original.getClass().getConstructors();must(ctor.length==1,"native constructor drift");
  Structure pilot;
  try(InputStream input=Files.newInputStream(pilotDir.resolve("honeyveil_onecell_pier_pilot.tesf"))){
   pilot=(Structure)ctor[0].newInstance(input,key,platform,registry,pack.getRegistry(LootTable.class),functionRegistry);
  }
  var old=OrigenBoundsCatalog.requireVerified(ROOT);var wb=old.writeBounds();var rb=old.readBounds();
  for(P p:bearing){wb=union(wb,p.x,p.y,p.z);rb=union(rb,p.x,p.y-1,p.z);}
  var profile=new ScriptBoundsProfile(old.packId(),"test-only-honeyveil-onecell-pier",wb,rb,Math.addExact(old.maxBlockWrites(),bearing.size()),Math.addExact(old.maxBlockReads(),bearing.size()*2),old.maxEntitySpawns(),old.transitiveDependencies(),"detached pilot exact source, one cell max");
  var bh=platform.getWorldHandle();
  BlockState alias=bh.createBlockState("minecraft:rooted_dirt");
  must(NativeTidalTerrain.id(alias).equals("minecraft:dirt_with_roots")&&material(alias).equals("minecraft:rooted_dirt"),"native alias mismatch");
  System.out.println("EXACT_ROOTED_DIRT_NATIVE_ALIAS "+NativeTidalTerrain.id(alias)+" -> "+material(alias));
  var stone=bh.createBlockState("minecraft:stone");var air=bh.air();var water=bh.createBlockState("minecraft:water");var bedrock=bh.createBlockState("minecraft:bedrock");var bricks=bh.createBlockState("minecraft:stone_bricks");
  Function<P,BlockState> flat=p->p.y<5?stone:air;
  Pos loc=new Pos(20261227,0,66,0,0);
  for(var r:Rotation.values()){
   Result a=generate(original,old,pack,loc,r,flat);Result b=generate(pilot,profile,pack,loc,r,flat);
   var rotated=new HashSet<P>();for(P p:shape)rotated.add(rot(p,r));
   if(!(a.accepted&&b.accepted&&a.states.keySet().equals(rotated)&&b.states.equals(a.states)&&a.actors==3&&b.actors==3)){
    var left=new HashSet<>(a.states.keySet());left.removeAll(b.states.keySet());var right=new HashSet<>(b.states.keySet());right.removeAll(a.states.keySet());
    var diff=a.states.entrySet().stream().filter(e->b.states.containsKey(e.getKey())&&!e.getValue().equals(b.states.get(e.getKey()))).limit(5).map(e->e.getKey()+": "+e.getValue()+" != "+b.states.get(e.getKey())).toList();
    System.out.printf("PILOT_FLAT_RED rotation=%s accepted=%s/%s writes=%d/%d actors=%d/%d reads=%d/%d originalShapeMatch=%s leftOnly=%d rightOnly=%d differingExamples=%s%n",r,a.accepted,b.accepted,a.states.size(),b.states.size(),a.actors,b.actors,a.reads,b.reads,a.states.keySet().equals(rotated),left.size(),right.size(),diff);
    throw new AssertionError("flat exact geometry/actor/suffix drift "+r);
   }
   System.out.println("HONEYVEIL_FLAT_EXACT "+r+" writes="+b.states.size()+" actors="+b.actors+" optionalSupports=0");
  }
  int positives=0,negatives=0;
  var rows=Files.readAllLines(Path.of(args[2]));
  for(var row:rows.subList(1,rows.size())){
   var a=row.split("\t",-1);if(!a[0].equals(ROOT)||!a[6].equals("POTENTIAL_ONLY")||!a[9].equals("1"))continue;
   Pos site=new Pos(Long.parseLong(a[2]),Integer.parseInt(a[3]),Integer.parseInt(a[4]),Integer.parseInt(a[5]),Integer.parseInt(a[8]));
   var tr=new NativeAuthorNaturalSitePanel.Terrain(site.seed,pack.getGeneratorProvider().newInstance(pack),pack.getBiomeProvider(),air);
   must(tr.surface(site.x,site.z)==site.y&&pack.getBiomeProvider().getBiome(site.x,site.y,site.z,site.seed).getID().equals(a[1]),"site changed");
   Function<P,BlockState> terrain=p->tr.at(site.x+p.x,site.y+p.y,site.z+p.z);
   var extra=new HashSet<P>();for(P p:bearing)if(COVER.contains(material(terrain.apply(p))))extra.add(p);must(extra.size()==site.expected&&!extra.isEmpty(),"actual optional support witness drift");
   Result red=generate(original,old,pack,site,Rotation.NONE,terrain);must(!red.accepted&&red.states.isEmpty(),"old strict site unexpectedly passed");
   Result originalFlat=generate(original,old,pack,site,Rotation.NONE,flat);Result actual=generate(pilot,profile,pack,site,Rotation.NONE,terrain);
   if(!actual.accepted||actual.actors!=originalFlat.actors||actual.actors!=3){
    System.out.printf("PILOT_ACTUAL_RED site=%s accepted=%s actors=%d/%d reads=%d last=%s%n",site,actual.accepted,actual.actors,originalFlat.actors,actual.reads,actual.lastRead);
    throw new AssertionError("native pilot refused on feasibility site");
   }
   var want=new HashMap<>(originalFlat.states);for(P p:extra)must(want.put(p,fingerprint(bricks))==null,"support intersects authored voxel");
   must(actual.states.equals(want),"actual optional support or unchanged geometry/actor mismatch");
   System.out.printf("HONEYVEIL_NATIVE_TERRAIN_PILOT seed=%d x=%d y=%d z=%d exactAuthored=%d support=%d actors=%d reads=%d%n",site.seed,site.x,site.y,site.z,shape.size(),extra.size(),actual.actors,actual.reads);positives++;
   P first=extra.iterator().next(),below=new P(first.x,first.y-1,first.z),high=shape.stream().filter(p->p.y>=5).findFirst().orElseThrow();
   for(var injection:List.of(Map.entry(below,water),Map.entry(first,bedrock),Map.entry(high,stone))){
    Result no=generate(pilot,profile,pack,site,Rotation.NONE,p->p.equals(injection.getKey())?injection.getValue():terrain.apply(p));
    must(!no.accepted&&no.states.isEmpty()&&no.actors==0,"hostile site produced partial writes");negatives++;
   }
  }
  must(positives==3&&negatives==9,"wrong actual proof inventory");
  System.out.printf("HONEYVEIL_ONECELL_PILOT_PASS flatRotations=4 nativeTerrainSites=%d hostile=%d zeroHostileWrites=true noRegistrationWorldWALClient%n",positives,negatives);
 }
}
