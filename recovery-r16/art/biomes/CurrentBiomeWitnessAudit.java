package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
import org.powernukkitx.registry.Registries;

/** Recheck all 60 previously observed natural coordinates on exact current art
 * pack. Changed provider IDs are reported rather than silently reassigned or
 * declared unreachable. Full native detached base geometry, not client art. */
public final class CurrentBiomeWitnessAudit {
 public static void main(String[] args)throws Exception{
  if(args.length!=2)throw new IllegalArgumentException("60 witness TSV, new output TSV");
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.size()!=61||!lines.getFirst().equals("biome\tcategory\tseed\tx\ty\tz"))throw new IllegalArgumentException("60 named location witnesses required");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var p=packs.iterator().next();if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("incorrect pack");
  var g=p.getGeneratorProvider().newInstance(p);var provider=p.getBiomeProvider();var air=platform.getWorldHandle().air();var declared=new HashSet<String>();for(var b:provider.getBiomes())declared.add(b.getID());
  var states=new IdentityHashMap<com.dfsek.terra.api.block.state.BlockState,byte[]>();var names=new HashSet<String>();int ordinary=0,rare=0,matchedOrd=0,matchedRare=0,declaredTargets=0;Set<String> unique=new HashSet<>();
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   out.write("expected\tactual\tcategory\tseed\tx\ty\tz\tdeclared\tmatch\tchunkX\tchunkZ\tsameIdAtWitnessYColumns\tbaseAtWitness\tnonAirBaseCells\tdistinctStatesInBase\tbaseDigest\tminSolidY\tmaxSolidY\tmaxAdjacent\twaterColumns\n");
   for(var line:lines.subList(1,lines.size())){
    var s=line.split("\t");if(s.length!=6||!names.add(s[0]))throw new AssertionError("duplicate or malformed name");long seed=Long.parseLong(s[2]);int x=Integer.parseInt(s[3]),y=Integer.parseInt(s[4]),z=Integer.parseInt(s[5]);int cx=x>>4,cz=z>>4;
    var actual=provider.getBiome(x,y,z,seed).getID();boolean match=actual.equals(s[0]),isDeclared=declared.contains(s[0]);if(isDeclared)declaredTargets++;
    if(s[1].equals("ordinary")){ordinary++;if(match)matchedOrd++;}else if(s[1].equals("rare")){rare++;if(match)matchedRare++;}else throw new AssertionError("category");
    var chunk=new NativeTidalTerrain.Capture(air);g.generateChunkData(chunk,new NativeTidalTerrain.World(seed),provider,cx,cz);
    var digest=MessageDigest.getInstance("SHA-256");int same=0,count=0,water=0,min=320,max=-64,adjacent=0;int[][] top=new int[16][16];var materials=new HashSet<String>();
    for(int yy=NativeTidalTerrain.LOW;yy<=NativeTidalTerrain.MAX;yy++)for(int zz=0;zz<16;zz++)for(int xx=0;xx<16;xx++){
     var b=chunk.getBlock(xx,yy,zz);var k=states.computeIfAbsent(b,bs->{try{return MessageDigest.getInstance("SHA-256").digest(bs.getAsString(true).getBytes(StandardCharsets.UTF_8));}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}});digest.update(k);
     if(!b.isAir()){count++;materials.add(b.getAsString(true));}
    }
    for(int xx=0;xx<16;xx++)for(int zz=0;zz<16;zz++){
        if(provider.getBiome((cx<<4)+xx,y,(cz<<4)+zz,seed).getID().equals(actual))same++;
        int yy=319;boolean wet=false;for(;yy>=-64;yy--){var b=chunk.getBlock(xx,yy,zz);if(NativeTidalTerrain.water(NativeTidalTerrain.id(b)))wet=true;else if(b.getBlockType().isSolid())break;}
        if(yy< -64)throw new AssertionError("no solid terrain column");top[xx][zz]=yy;min=Math.min(min,yy);max=Math.max(max,yy);if(wet)water++;
    }
    for(int xx=0;xx<16;xx++)for(int zz=0;zz<16;zz++){if(xx>0)adjacent=Math.max(adjacent,Math.abs(top[xx][zz]-top[xx-1][zz]));if(zz>0)adjacent=Math.max(adjacent,Math.abs(top[xx][zz]-top[xx][zz-1]));}
    if(same<1||count==0||materials.isEmpty())throw new AssertionError("empty physical base/witness");String hash=HexFormat.of().formatHex(digest.digest());unique.add(hash);
    out.write(String.join("\t",s[0],actual,s[1],s[2],s[3],s[4],s[5],""+isDeclared,""+match,""+cx,""+cz,""+same,chunk.getBlock(x&15,y,z&15).getAsString(true),""+count,""+materials.size(),hash,""+min,""+max,""+adjacent,""+water)+"\n");out.flush();
   }
  }
  if(names.size()!=60||ordinary!=30||rare!=30)throw new AssertionError("incomplete scope");System.out.println("CURRENT_NATIVE_BIOME_WITNESS declared="+declaredTargets+"/60 matchedOldSites="+(matchedOrd+matchedRare)+"/60 ordinary="+matchedOrd+"/30 rare="+matchedRare+"/30 generatedBase=60 distinctBaseDigests="+unique.size()+" no population/events/client");
 }
}
