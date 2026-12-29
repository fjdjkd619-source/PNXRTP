package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.utils.ItemHelper;
import java.lang.reflect.Proxy;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Evaluate exact compiled marker variants on known actual natural native
 * terrain, using the new full lexical catalog, independent authored SNBT and
 * historical full physical geometry digests. No real Level scheduling here. */
public final class NativeLootMarkerTerrainWitness {
 record Site(String root,long seed,int x,int y,int z,int[] writes,String baseSha){}
 record P(int x,int y,int z){}
 static final List<Site> SITES=List.of(
  new Site("fantasy_astral_gate",20261227,-11112,69,-10201,new int[]{313564,313589,313589,313570},"88ff360e37bb622cd49e0595290c071e48c53daf292fe292e9038595dfe82e7e"),
  new Site("fantasy_prism_engine",0,8972,67,15981,new int[]{179814,179824,179782,179763},"54471e542fb6abe2d5d6ea286094f8160433f6e3722aa5622767cb73d86da943"));
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  boolean legacy=args.length==4&&args[3].equals("--legacy");
  if(args.length!=3&&!legacy)throw new IllegalArgumentException("companion TSV exact catalog tree new-results-tsv [--legacy]");
  must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[1]),"wrong exact candidate catalog");
  Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();
  org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();
  var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"one pack");
  var pack=packs.iterator().next();must(platform.dependencyReach(pack)==256&&pack.getStages().size()==13,"wrong pack reach/stages");
  var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
  Map<String,Map<P,CompoundTag>> author=new HashMap<>();
  for(var line:Files.readAllLines(Path.of(args[0]))){var f=line.split("\t");if(f[1].equals("fantasy_astral_gate")||f[1].equals("fantasy_prism_engine")){
   var q=new P(Integer.parseInt(f[2]),Integer.parseInt(f[3]),Integer.parseInt(f[4]));
   var expected=SpongeSnbtParser.parseCompound(new String(Base64.getDecoder().decode(f[5]),java.nio.charset.StandardCharsets.UTF_8));
   must(author.computeIfAbsent(f[1],a->new HashMap<>()).put(q,expected)==null,"duplicate expected actor");
  }}
  try(var writer=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW)){
   writer.write("root\tseed\tquarter\twrites\tactors\tmarkerChests\tstacks\tnamed\tenchanted\tbaseSHA256\n");
   for(var s:SITES)for(var rotation:Rotation.values()){
    Bounds3i.QuarterTurn turn=switch(rotation){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
    int quarter=turn.ordinal(); // same labels as prior native terrain evidence
    var profile=OrigenBoundsCatalog.requireProfile(s.root());var script=pack.getRegistry(Structure.class).getByID(s.root()).orElseThrow();
    var guard=new PlacementRuntimeGuard(profile,s.x,s.y,s.z,turn);
    var cache=new HashMap<Long,NativeTidalTerrain.Capture>();var writes=new HashMap<P,BlockState>();
    var world=(WritableWorld)Proxy.newProxyInstance(NativeLootMarkerTerrainWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
     if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
     return switch(m.getName()){
      case "getSeed"->s.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
      case "getMinHeight"->-64;case "getMaxHeight"->320;
      case "getBlockState"->{
       int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);
       BlockState found=writes.get(new P(x,y,z));if(found!=null)yield found;if(y< -64||y>319)yield air;
       long key=((long)(x>>4)<<32)|((z>>4)&0xffffffffL);
       var terrain=cache.computeIfAbsent(key,k->{var cap=new NativeTidalTerrain.Capture(air);generator.generateChunkData(cap,new NativeTidalTerrain.World(s.seed),provider,x>>4,z>>4);return cap;});
       yield terrain.getBlock(x&15,y,z&15);
      }
      case "setBlockState"->{
       int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);
       must(writes.put(new P(x,y,z),(BlockState)a[3])==null,"duplicate physical write");yield null;
      }
      default->throw new IllegalStateException("unknown native access "+m.getName());
     };
    });
    must(script.generate(Vector3Int.of(s.x,s.y,s.z),world,new Random(s.seed),rotation),"natural guard refused "+s.root);
    var proof=guard.complete();must(proof.writes()==writes.size()&&writes.size()==s.writes[quarter],"historical physical count differs "+s.root+" q"+quarter+" expected="+s.writes[quarter]+" native="+writes.size()+" guard="+proof.writes());
    var hash=MessageDigest.getInstance("SHA-256");int actors=0,chests=0,stacks=0,named=0,enchanted=0;
    var expected=new HashMap<P,CompoundTag>();
    for(var e:author.get(s.root).entrySet()){var q=e.getKey();P rotated=switch(rotation){case NONE->q;case CW_90->new P(q.z,q.y,-q.x);case CW_180->new P(-q.x,q.y,-q.z);case CCW_90->new P(-q.z,q.y,q.x);};expected.put(rotated,e.getValue());}
    var key=new PlacementKey("private-actual-terrain",s.seed,ChunkPos.fromBlock(s.x,s.z),"fixture",s.root,s.x,s.y,s.z,turn.ordinal(),1);
    for(var entry:writes.entrySet().stream().sorted(Map.Entry.comparingByKey(Comparator.comparingInt(P::x).thenComparingInt(P::y).thenComparingInt(P::z))).toList()){
     P p=entry.getKey();var state=(org.powernukkitx.block.BlockState)entry.getValue().getHandle();byte[] base=PnxBlockStateCodec.encode(state);
     hash.update(ByteBuffer.allocate(16).putInt(p.x).putInt(p.y).putInt(p.z).putInt(base.length).array());hash.update(base);
     if(entry.getValue() instanceof PNXBlockEntityState blockEntity){
      actors++;var typed=(BlockEntityHolder<?>)state.toBlock();
      var raw=SpongeSnbtParser.parseCompound(blockEntity.snbt());
      if(typed.getBlockEntityType().equals("Chest")){
       var want=expected.remove(new P(p.x-s.x,p.y-s.y,p.z-s.z));must(want!=null,"unexpected actual natural chest");
       if(legacy)must(raw.containsList("Items")&&!raw.contains(PnxStructureLoot.MARKER)&&raw.getString("CustomName").equals(want.getString("CustomName")),"legacy chest identity");
       else must(Arrays.equals(PnxBlockEntityNbtCodec.encode(raw),PnxBlockEntityNbtCodec.encode(want)),"compiled TerraScript marker differs from authored native SNBT");
       var selected=PnxStructureLoot.resolve(key,p.x,p.y,p.z,"Chest",raw);
       var intent=PnxBlockEntityNbtCodec.toIntent(p.x,p.y,p.z,"Chest",selected);
       var check=PnxBlockEntityNbtCodec.fromIntent(intent);
       must(!check.contains(PnxStructureLoot.MARKER),"unresolved marker escaped");
       for(var stack:check.getList("Items",CompoundTag.class).getAll()){var item=ItemHelper.read(stack.copy());must(!item.isNull(),"air loot");stacks++;if(item.hasCustomName())named++;if(item.getEnchantments().length>0)enchanted++;}
       chests++;
      }else must(!raw.contains(PnxStructureLoot.MARKER),"unexpected marker on other actor family");
     }
    }
    String digest=HexFormat.of().formatHex(hash.digest());
    must((quarter!=0||digest.equals(s.baseSha))&&actors==11&&chests==7&&expected.isEmpty(),"prior full native geometry/actor count differs "+s.root+" "+digest);
    String row=String.join("\t",s.root,""+s.seed,""+quarter,""+writes.size(),""+actors,""+chests,""+stacks,""+named,""+enchanted,digest);
    writer.write(row+"\n");writer.flush();
    System.out.println("NATIVE_LOOT_MARKER_TERRAIN_PASS "+row);
   }
  }
 }
}
