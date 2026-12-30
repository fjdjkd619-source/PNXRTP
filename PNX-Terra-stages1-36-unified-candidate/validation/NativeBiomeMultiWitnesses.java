package org.powernukkitx.terra;
import java.nio.file.*;import java.util.*;import java.security.*;import java.nio.charset.StandardCharsets;
import com.dfsek.terra.api.block.state.BlockState;
import org.powernukkitx.registry.Registries;
/** Three deterministically selected distinct actual provider chunks per profile,
 * plus a profile-local near-witness vertical material/occupancy signature. A
 * layered biome can share a whole chunk with a different biome at another Y. */
public final class NativeBiomeMultiWitnesses {
 private record Site(long seed,int x,int y,int z){int cx(){return x>>4;}int cz(){return z>>4;}}
 private static byte[] hash(String text){try{return MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8));}catch(Exception e){throw new AssertionError(e);}}
 private static String hex(MessageDigest d){return HexFormat.of().formatHex(d.digest());}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.size()!=61||!lines.getFirst().equals("biome\tcategory\tseed\tx\ty\tz"))throw new IllegalArgumentException("60 exact source locations required");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var p=packs.iterator().next();if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("incorrect pack");var provider=p.getBiomeProvider();var g=p.getGeneratorProvider().newInstance(p);var air=platform.getWorldHandle().air();
  var materialHash=new HashMap<String,byte[]>();var names=new HashSet<String>();var allProfileSignatures=new HashSet<String>();int total=0,all3=0,ordinary=0,rare=0;long queries=0;
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW);var sum=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW)){
   out.write("biome\tcategory\tsample\tseed\tx\ty\tz\tchunkX\tchunkZ\tsameIdAtWitnessYColumns\tbaseAtWitness\tnonAirBaseCells\tdistinctStatesInBase\tfullBaseDigest\tprofileCells\tprofileNonAir\tprofileMaterials\tprofileLocalDigest\n");sum.write("biome\tcategory\tsamples\tuniqueFullBaseDigests\tuniqueProfileLocalDigests\tprofileSignature\n");
   for(String line:lines.subList(1,lines.size())){
    String[] s=line.split("\t");if(s.length!=6||!names.add(s[0]))throw new AssertionError("duplicate or malformed name");if(s[1].equals("ordinary"))ordinary++;else if(s[1].equals("rare"))rare++;else throw new AssertionError("category");
    String id=s[0];var origin=new Site(Long.parseLong(s[2]),Integer.parseInt(s[3]),Integer.parseInt(s[4]),Integer.parseInt(s[5]));if(!provider.getBiome(origin.x,origin.y,origin.z,origin.seed).getID().equals(id))throw new AssertionError("invalid original witness "+id);queries++;
    var sites=new ArrayList<Site>();sites.add(origin);
    // Predetermined concentric Chebyshev rings, first matching chunk in each pass.
    // No digest/visual selection: choose by actual provider ID only.
    outer:for(int r:new int[]{1,2,4,8,16,32,64})for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++){
     if(Math.max(Math.abs(dx),Math.abs(dz))!=r)continue;var n=new Site(origin.seed,Math.addExact(origin.x,dx*16),origin.y,Math.addExact(origin.z,dz*16));queries++;
     if(provider.getBiome(n.x,n.y,n.z,n.seed).getID().equals(id)){sites.add(n);if(sites.size()==3)break outer;}
    }
    if(sites.size()==3)all3++;var fullSet=new TreeSet<String>();var localSet=new TreeSet<String>();int i=0;
    for(var site:sites){i++;total++;var chunk=new NativeTidalTerrain.Capture(air);g.generateChunkData(chunk,new NativeTidalTerrain.World(site.seed),provider,site.cx(),site.cz());var full=MessageDigest.getInstance("SHA-256");var mats=new HashSet<String>();int nonAir=0,same=0;
     for(int y=NativeTidalTerrain.LOW;y<=NativeTidalTerrain.MAX;y++)for(int z=0;z<16;z++)for(int x=0;x<16;x++){var b=chunk.getBlock(x,y,z);String material=b.getAsString(true);full.update(materialHash.computeIfAbsent(material,NativeBiomeMultiWitnesses::hash));if(!b.isAir()){nonAir++;mats.add(material);}}
     for(int x=0;x<16;x++)for(int z=0;z<16;z++){queries++;if(provider.getBiome((site.cx()<<4)+x,site.y,(site.cz()<<4)+z,site.seed).getID().equals(id))same++;}
     if(same<1||nonAir==0)throw new AssertionError("empty base or missing ID");
     var local=MessageDigest.getInstance("SHA-256");var localMaterials=new TreeSet<String>();int cells=0,filled=0;
     var witness=chunk.getBlock(site.x&15,site.y,site.z&15);String wm=witness.getAsString(true);local.update(materialHash.computeIfAbsent(wm,NativeBiomeMultiWitnesses::hash));cells++;if(!witness.isAir()){filled++;localMaterials.add(wm);}
     // Sparse fixed 4x4 grid near the ID's own altitude; include mask of which
     // positions belong to the profile, never inject biome name into the digest.
     for(int dy=-12;dy<=12;dy+=3){int y=site.y+dy;if(y<NativeTidalTerrain.LOW||y>NativeTidalTerrain.MAX){local.update((byte)2);continue;}
      for(int z=0;z<16;z+=4)for(int x=0;x<16;x+=4){queries++;boolean belongs=provider.getBiome((site.cx()<<4)+x,y,(site.cz()<<4)+z,site.seed).getID().equals(id);local.update((byte)(belongs?1:0));if(!belongs)continue;cells++;var b=chunk.getBlock(x,y,z);String m=b.getAsString(true);local.update(materialHash.computeIfAbsent(m,NativeBiomeMultiWitnesses::hash));if(!b.isAir()){filled++;localMaterials.add(m);}}
     }
     String fh=hex(full),lh=hex(local);fullSet.add(fh);localSet.add(lh);out.write(String.join("\t",id,s[1],String.valueOf(i),String.valueOf(site.seed),String.valueOf(site.x),String.valueOf(site.y),String.valueOf(site.z),String.valueOf(site.cx()),String.valueOf(site.cz()),String.valueOf(same),chunk.getBlock(site.x&15,site.y,site.z&15).getAsString(true),String.valueOf(nonAir),String.valueOf(mats.size()),fh,String.valueOf(cells),String.valueOf(filled),String.valueOf(localMaterials.size()),lh)+"\n");out.flush();
    }
    String sig=HexFormat.of().formatHex(hash(String.join("\n",localSet)));allProfileSignatures.add(sig);sum.write(id+"\t"+s[1]+"\t"+sites.size()+"\t"+fullSet.size()+"\t"+localSet.size()+"\t"+sig+"\n");sum.flush();
   }
  }
  if(names.size()!=60||ordinary!=30||rare!=30)throw new AssertionError("incomplete taxonomy");System.out.println("NATIVE_MULTI_BIOME_PANEL profiles=60 ordinary=30 rare=30 samples="+total+" threeWitnessProfiles="+all3+" uniqueProfileLocalSignatures="+allProfileSignatures.size()+" providerQueries="+queries+" no population/events/client");
 }
}
