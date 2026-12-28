package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
import org.powernukkitx.registry.Registries;
/** Base terrain only: physical air/solid/water mask and actual native material palette. */
public final class ArtTerrainProbe {
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.isEmpty()||!lines.getFirst().equals("biome\tseed\tx\ty\tz"))throw new IllegalArgumentException("wrong witness header");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var p=packs.iterator().next();if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("incorrect pack");
  var g=p.getGeneratorProvider().newInstance(p);var provider=p.getBiomeProvider();var air=platform.getWorldHandle().air();
  var names=new IdentityHashMap<com.dfsek.terra.api.block.state.BlockState,String>();
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   out.write("biome\tseed\tx\ty\tz\tmask_sha256\tmaterial_sha256\tsolid_count\tair_count\twater_count\tmaterials\n");
   for(var line:lines.subList(1,lines.size())){
    var s=line.split("\t");long seed=Long.parseLong(s[1]);int x=Integer.parseInt(s[2]),y=Integer.parseInt(s[3]),z=Integer.parseInt(s[4]);int cx=x>>4,cz=z>>4;
    var actual=provider.getBiome(x,y,z,seed).getID();if(!actual.equals(s[0]))throw new AssertionError("natural location mismatch "+s[0]+" != "+actual);
    var chunk=new NativeTidalTerrain.Capture(air);g.generateChunkData(chunk,new NativeTidalTerrain.World(seed),provider,cx,cz);
    var mask=MessageDigest.getInstance("SHA-256");var materials=MessageDigest.getInstance("SHA-256");var counts=new TreeMap<String,Integer>();int nAir=0,nWater=0,nSolid=0;
    for(int yy=NativeTidalTerrain.LOW;yy<=NativeTidalTerrain.MAX;yy++)for(int zz=0;zz<16;zz++)for(int xx=0;xx<16;xx++){
     var b=chunk.getBlock(xx,yy,zz);var k=names.computeIfAbsent(b,NativeTidalTerrain::id);byte kind;if(b.isAir()){kind=0;nAir++;}else if(NativeTidalTerrain.water(k)){kind=1;nWater++;}else{kind=2;nSolid++;counts.merge(k,1,Integer::sum);}
     mask.update(kind);materials.update(k.getBytes(StandardCharsets.UTF_8));materials.update((byte)0);
    }
    var json=new StringJoiner(",","{","}");for(var e:counts.entrySet())json.add("\""+e.getKey()+"\":"+e.getValue());
    out.write(line+"\t"+HexFormat.of().formatHex(mask.digest())+"\t"+HexFormat.of().formatHex(materials.digest())+"\t"+nSolid+"\t"+nAir+"\t"+nWater+"\t"+json+"\n");out.flush();
   }
  }
  System.out.println("NATIVE_ART_TERRAIN_WITNESSES="+(lines.size()-1));
 }
}
