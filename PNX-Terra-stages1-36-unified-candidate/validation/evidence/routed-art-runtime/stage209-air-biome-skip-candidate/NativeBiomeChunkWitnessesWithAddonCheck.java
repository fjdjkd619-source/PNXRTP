package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import java.security.*;
import org.powernukkitx.registry.Registries;
/** Direct real final provider and pinned full NOISE_3D/carver for all designated natural
 * witnesses. Hash includes unpopulated layer-zero base states in strict Y/Z/X order, not
 * structures, layered adapter effects, actor finalization, renders or a client connection. */
public final class NativeBiomeChunkWitnesses{
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.size()!=61||!lines.getFirst().equals("biome\tcategory\tseed\tx\ty\tz"))throw new IllegalArgumentException("60 named location witnesses required");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var p=packs.iterator().next();if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("incorrect pack");
  var g=p.getGeneratorProvider().newInstance(p);var provider=p.getBiomeProvider();var air=platform.getWorldHandle().air();
  boolean expect=Files.readString(Path.of("AIR_SKIP_EXPECT")).trim().equals("candidate");boolean loaded=Arrays.stream(g.getClass().getDeclaredMethods()).anyMatch(m->m.getName().equals("maximumSeaLevel"));if(expect!=loaded)throw new AssertionError("Wrong noise addon class loaded");System.out.println("EXACT_AIR_SKIP_CLASS_LOADED="+loaded);
  var states=new IdentityHashMap<com.dfsek.terra.api.block.state.BlockState,byte[]>();var names=new HashSet<String>();int ordinary=0,rare=0;Set<String> unique=new HashSet<>();
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   out.write("biome\tcategory\tseed\tx\ty\tz\tchunkX\tchunkZ\tsameIdAtWitnessYColumns\tbaseAtWitness\tnonAirBaseCells\tdistinctStatesInBase\tbaseDigest\n");
   for(var line:lines.subList(1,lines.size())){
    var s=line.split("\t");if(s.length!=6||!names.add(s[0]))throw new AssertionError("duplicate or malformed name");long seed=Long.parseLong(s[2]);int x=Integer.parseInt(s[3]),y=Integer.parseInt(s[4]),z=Integer.parseInt(s[5]);int cx=x>>4,cz=z>>4;
    if(s[1].equals("ordinary"))ordinary++;else if(s[1].equals("rare"))rare++;else throw new AssertionError("category");
    var actual=provider.getBiome(x,y,z,seed).getID();if(!actual.equals(s[0]))throw new AssertionError("natural location mismatch "+s[0]+" != "+actual);
    var chunk=new NativeTidalTerrain.Capture(air);g.generateChunkData(chunk,new NativeTidalTerrain.World(seed),provider,cx,cz);
    var digest=MessageDigest.getInstance("SHA-256");int same=0,count=0;var materials=new HashSet<String>();
    for(int yy=NativeTidalTerrain.LOW;yy<=NativeTidalTerrain.MAX;yy++)for(int zz=0;zz<16;zz++)for(int xx=0;xx<16;xx++){
     var b=chunk.getBlock(xx,yy,zz);var k=states.computeIfAbsent(b,bs->{try{return MessageDigest.getInstance("SHA-256").digest(bs.getAsString(true).getBytes(java.nio.charset.StandardCharsets.UTF_8));}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}});digest.update(k);
     if(!b.isAir()){count++;materials.add(b.getAsString(true));}
    }
    for(int xx=0;xx<16;xx++)for(int zz=0;zz<16;zz++)if(provider.getBiome((cx<<4)+xx,y,(cz<<4)+zz,seed).getID().equals(actual))same++;
    if(same<1||count==0||materials.isEmpty())throw new AssertionError("empty physical base/witness");String hash=HexFormat.of().formatHex(digest.digest());unique.add(hash);
    out.write(line+"\t"+cx+"\t"+cz+"\t"+same+"\t"+chunk.getBlock(x&15,y,z&15).getAsString(true)+"\t"+count+"\t"+materials.size()+"\t"+hash+"\n");out.flush();
   }
  }
  if(names.size()!=60||ordinary!=30||rare!=30)throw new AssertionError("incomplete scope");System.out.println("NATIVE FULL NATURAL BASE PASS observed=60 ordinary=30 rare=30 generatedAtWitness=60 distinctBaseDigests="+unique.size()+" no population/events/client");
 }
}
