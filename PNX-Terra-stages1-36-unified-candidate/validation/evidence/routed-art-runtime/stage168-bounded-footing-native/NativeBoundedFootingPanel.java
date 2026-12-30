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
public final class NativeBoundedFootingPanel {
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
  var world=(WritableWorld)Proxy.newProxyInstance(NativeBoundedFootingPanel.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args)->{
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
  must(args.length==4,"pilot dir, exact geometry gzip dir, selected sites TSV, fresh results TSV");
  Path rootDir=Path.of(args[0]),proof=Path.of(args[1]);
  var table=new TreeMap<String,List<String[]>>();var rws=Files.readAllLines(Path.of(args[2]));
  for(var row:rws.subList(1,rws.size())){var a=row.split("\t",-1);table.computeIfAbsent(a[0],x->new ArrayList<>()).add(a);}
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"unique pack");
  var pack=packs.iterator().next();must(platform.dependencyReach(pack)==256,"exact reach");
  var registry=pack.getRegistry(Structure.class);
  var bh=platform.getWorldHandle();var stone=bh.createBlockState("minecraft:stone");var air=bh.air();var water=bh.createBlockState("minecraft:water");var bedrock=bh.createBlockState("minecraft:bedrock");var bricks=bh.createBlockState("minecraft:stone_bricks");
  BlockState alias=bh.createBlockState("minecraft:rooted_dirt");must(NativeTidalTerrain.id(alias).equals("minecraft:dirt_with_roots")&&material(alias).equals("minecraft:rooted_dirt"),"native alias mismatch");
  Function<P,BlockState> flat=p->p.y<5?stone:air;Pos loc=new Pos(20261227,0,66,0,0);
  int roots=0,flatPass=0,positives=0,negativePass=0,redSites=0;
  try(var out=Files.newBufferedWriter(Path.of(args[3]),StandardOpenOption.CREATE_NEW)){
   out.write("root\tseed\tx\ty\tz\tdepth\tverdict\tauthored\tadditional\tactors\treads\thostilePass\tlastRead\n");
   for(var entry:table.entrySet()){
    String id=entry.getKey();Path dir=rootDir.resolve(id);Set<P> shape=shape(proof.resolve(id+".tsv.gz"));
    Map<P,Integer> caps=new HashMap<>();Set<P> possible=new HashSet<>();Set<P> deeper=new HashSet<>();
    for(String line:Files.readAllLines(dir.resolve("caps.tsv"))){var a=line.split("\t");P p=new P(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]));int cap=Integer.parseInt(a[3]);must(cap>=0&&cap<=8&&caps.put(p,cap)==null,"invalid cap");for(int d=0;d<cap;d++)must(possible.add(new P(p.x,p.y-d,p.z)),"overlap support");for(int d=1;d<=cap;d++)deeper.add(new P(p.x,p.y-d,p.z));}
    must(Collections.disjoint(possible,shape)&&!caps.isEmpty(),"source support overlap");
    var original=registry.getByID(id).orElseThrow();
    Class<?> builderClass=Class.forName("com.dfsek.terra.addons.terrascript.parser.lang.functions.FunctionBuilder",true,original.getClass().getClassLoader());
    var functionRegistry=pack.getRegistry((Class)builderClass);var key=original.getClass().getMethod("getRegistryKey").invoke(original);var ctor=original.getClass().getConstructors();must(ctor.length==1,"native constructor drift");
    Structure pilot;try(InputStream input=Files.newInputStream(dir.resolve("pilot.tesf"))){pilot=(Structure)ctor[0].newInstance(input,key,platform,registry,pack.getRegistry(LootTable.class),functionRegistry);}
    var old=OrigenBoundsCatalog.requireVerified(id);var wb=old.writeBounds();var rb=old.readBounds();
    for(P p:possible)wb=union(wb,p.x,p.y,p.z);for(P p:deeper)rb=union(rb,p.x,p.y,p.z);
    int readBudget=caps.values().stream().filter(n->n>0).mapToInt(n->2*n+1).sum();
    var profile=new ScriptBoundsProfile(old.packId(),"test-only-bounded-footing-"+id,wb,rb,Math.addExact(old.maxBlockWrites(),possible.size()),Math.addExact(old.maxBlockReads(),readBudget),old.maxEntitySpawns(),old.transitiveDependencies(),"detached pilot exact source, bounded support");
    int actors=-1;Map<P,String> noneFlat=null;
    for(var r:Rotation.values()){
     Result a=generate(original,old,pack,loc,r,flat);Result b=generate(pilot,profile,pack,loc,r,flat);
     var rotated=new HashSet<P>();for(P p:shape)rotated.add(rot(p,r));
     must(a.accepted&&b.accepted&&a.states.keySet().equals(rotated)&&b.states.equals(a.states)&&b.actors==a.actors,"flat exact geometry/actor/suffix drift "+id+" "+r);
     if(r==Rotation.NONE){actors=a.actors;noneFlat=a.states;}
     flatPass++;
    }
    must(actors>=0&&noneFlat!=null,"missing flat reference");roots++;
    System.out.printf("BOUNDED_FOOTING_FLAT4 %s authored=%d actors=%d maxSupport=%d%n",id,shape.size(),actors,possible.size());
    NativeAuthorNaturalSitePanel.Terrain tr=null;long terrainSeed=Long.MIN_VALUE;
    for(var a:entry.getValue()){
     Pos site=new Pos(Long.parseLong(a[2]),Integer.parseInt(a[3]),Integer.parseInt(a[4]),Integer.parseInt(a[5]),Integer.parseInt(a[8]));int requiredDepth=Integer.parseInt(a[9]);
     if(tr==null||terrainSeed!=site.seed){terrainSeed=site.seed;tr=new NativeAuthorNaturalSitePanel.Terrain(site.seed,pack.getGeneratorProvider().newInstance(pack),pack.getBiomeProvider(),air);}
     must(tr.surface(site.x,site.z)==site.y&&pack.getBiomeProvider().getBiome(site.x,site.y,site.z,site.seed).getID().equals(a[1]),"site changed "+id);
     var sourceTerrain=tr;Function<P,BlockState> terrain=p->sourceTerrain.at(site.x+p.x,site.y+p.y,site.z+p.z);
     Set<P> extra=new HashSet<>();
     for(var e:caps.entrySet()){P p=e.getKey();for(int d=0;d<e.getValue();d++){P at=new P(p.x,p.y-d,p.z);if(!COVER.contains(material(terrain.apply(at))))break;must(extra.add(at),"duplicate expected support");}}
     Result before=generate(original,old,pack,site,Rotation.NONE,terrain);must(!before.accepted&&before.states.isEmpty(),"prior refusal changed "+id);
     Result originalFlat=generate(original,old,pack,site,Rotation.NONE,flat);Result actual=generate(pilot,profile,pack,site,Rotation.NONE,terrain);
     if(!actual.accepted){
      redSites++;out.write(String.join("\t",id,""+site.seed,""+site.x,""+site.y,""+site.z,""+requiredDepth,"REFUSED_ZERO_WRITES",""+shape.size(),"0","0",""+actual.reads,"0",actual.lastRead)+"\n");out.flush();continue;
     }
     must(extra.size()==site.expected&&!extra.isEmpty()&&actual.actors==originalFlat.actors&&actual.actors==actors,"support/actor witness drift "+id+" "+site);
     var want=new HashMap<>(originalFlat.states);for(P p:extra)must(want.put(p,fingerprint(bricks))==null,"support intersects authored voxel");
     must(actual.states.equals(want),"actual optional support or unchanged geometry/actor mismatch "+id);
     positives++;int negative=0;P first=extra.iterator().next();P high=shape.stream().filter(p->p.y>=5).findFirst().orElseThrow();
     // Grounding cell reached by this exact column. The three injections
     // independently deny fluid support, protected bearing and clearance.
     P grounded=first;while(extra.contains(grounded))grounded=new P(grounded.x,grounded.y-1,grounded.z);
     for(var injection:List.of(Map.entry(grounded,water),Map.entry(first,bedrock),Map.entry(high,stone))){
      Result no=generate(pilot,profile,pack,site,Rotation.NONE,p->p.equals(injection.getKey())?injection.getValue():terrain.apply(p));must(!no.accepted&&no.states.isEmpty()&&no.actors==0,"hostile site produced partial writes "+id);negative++;negativePass++;
     }
     out.write(String.join("\t",id,""+site.seed,""+site.x,""+site.y,""+site.z,""+requiredDepth,"ACCEPTED_DETACHED_ONLY",""+shape.size(),""+extra.size(),""+actual.actors,""+actual.reads,""+negative,actual.lastRead)+"\n");out.flush();
     System.out.printf("BOUNDED_FOOTING_NATIVE_SITE %s seed=%d x=%d y=%d z=%d support=%d depth=%d actors=%d hostile=%d%n",id,site.seed,site.x,site.y,site.z,extra.size(),requiredDepth,actual.actors,negative);
    }
   }
  }
  must(roots==table.size()&&flatPass==4*roots&&positives+redSites==rws.size()-1&&negativePass==3*positives,"wrong actual proof inventory");
  System.out.printf("BOUNDED_FOOTING_NATIVE_COMPLETE roots=%d flatRotations=%d detachedAccepted=%d refused=%d hostilePass=%d noRegistrationWorldWALClient%n",roots,flatPass,positives,redSites,negativePass);
 }
}
