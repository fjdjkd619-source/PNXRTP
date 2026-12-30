package org.powernukkitx.terra;
import java.nio.file.*;import java.util.*;import java.security.*;
import org.powernukkitx.registry.Registries;
import com.dfsek.terra.api.block.state.BlockState;

public final class NativeAirSkipBenchmark {
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.size()!=61)throw new AssertionError("60 sites");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("pack");var p=packs.iterator().next();
  var g=p.getGeneratorProvider().newInstance(p);var provider=p.getBiomeProvider();var air=platform.getWorldHandle().air();
  boolean expect=Files.readString(Path.of("AIR_SKIP_EXPECT")).trim().equals("candidate");boolean loaded=Arrays.stream(g.getClass().getDeclaredMethods()).anyMatch(m->m.getName().equals("maximumSeaLevel"));if(expect!=loaded)throw new AssertionError("wrong class");
  var states=new IdentityHashMap<BlockState,byte[]>();var seen=new HashSet<String>();
  int warm=0;for(var line:lines.subList(1,21)){var f=line.split("\\t");long seed=Long.parseLong(f[2]);int cx=(Integer.parseInt(f[3])>>4)+7,cz=(Integer.parseInt(f[5])>>4)-7;var cap=new NativeTidalTerrain.Capture(air);g.generateChunkData(cap,new NativeTidalTerrain.World(seed),provider,cx,cz);warm++;}
  long total=0;int n=0;
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   for(int[] offset : new int[][]{{0,0},{1,-1},{-1,1}})for(var line:lines.subList(1,lines.size())){var f=line.split("\\t");long seed=Long.parseLong(f[2]);int cx=(Integer.parseInt(f[3])>>4)+offset[0],cz=(Integer.parseInt(f[5])>>4)+offset[1];String key=seed+":"+cx+":"+cz;if(!seen.add(key))continue;
    var cap=new NativeTidalTerrain.Capture(air);long begin=System.nanoTime();g.generateChunkData(cap,new NativeTidalTerrain.World(seed),provider,cx,cz);total+=System.nanoTime()-begin;n++;
    var digest=MessageDigest.getInstance("SHA-256");for(int y=NativeTidalTerrain.LOW;y<=NativeTidalTerrain.MAX;y++)for(int z=0;z<16;z++)for(int x=0;x<16;x++){var b=cap.getBlock(x,y,z);var k=states.computeIfAbsent(b,bs->{try{return MessageDigest.getInstance("SHA-256").digest(bs.getAsString(true).getBytes(java.nio.charset.StandardCharsets.UTF_8));}catch(Exception e){throw new AssertionError(e);}});digest.update(k);}
    out.write(key+"\t"+HexFormat.of().formatHex(digest.digest())+"\n");
   }
  }
  System.out.printf("NATIVE_AIR_SKIP_BENCH loaded=%s warm=%d samples=%d generationMillis=%.3f%n",loaded,warm,n,total/1e6);
 }
}
