package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import java.io.*;import java.lang.reflect.Proxy;import java.nio.charset.StandardCharsets;import java.nio.file.*;import java.util.*;import java.util.zip.GZIPOutputStream;
/** Exact actual native-repertoire natural geometry probe; no server or persistence claims. */
public final class NaturalArtWitness {
 public static void main(String[] args)throws Exception {
  Path out=Path.of(args[0]);Files.createDirectories(out);long seed=Long.parseLong(args[1]);
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("one pack required");var pack=packs.iterator().next();var gen=pack.getGeneratorProvider().newInstance(pack);var h=platform.getWorldHandle();
  try(var ledger=Files.newBufferedWriter(out.resolve("natural.tsv"),StandardOpenOption.CREATE_NEW)){
   ledger.write("id\tseed\tresult\treads\twrites\toccupied\n");
   for(String id:Arrays.copyOfRange(args,2,args.length)){
    var rec=new ExactGeometryProbe.Recorder(pack,gen,h.air(),h.createBlockState("minecraft:stone"),seed);
    var world=(WritableWorld)Proxy.newProxyInstance(NaturalArtWitness.class.getClassLoader(),new Class[]{WritableWorld.class},rec);
    boolean ok=pack.getRegistry(Structure.class).getByID(id).orElseThrow().generate(Vector3Int.of(0,180,0),world,new Random(seed),Rotation.NONE);
    if(!ok||!rec.failure.isEmpty())throw new AssertionError(id+" "+rec.failure);
    int n=0;
    try(var gz=new GZIPOutputStream(Files.newOutputStream(out.resolve(id+".tsv.gz")));var w=new BufferedWriter(new OutputStreamWriter(gz,StandardCharsets.UTF_8))){
     for(var e:rec.writes.entrySet()){
      if(e.getValue().isAir())continue;var p=e.getKey();String mat=((org.powernukkitx.block.BlockState)e.getValue().getHandle()).getIdentifier();w.write(p.x()+"\t"+(p.y()-180)+"\t"+p.z()+"\t"+mat+"\n");n++;
     }
    }
    ledger.write(String.join("\t",id,""+seed,"PASS",""+rec.reads,""+rec.attempts,""+n)+"\n");ledger.flush();System.out.println("NATURAL_NATIVE_PASS "+id+" cells="+n);
   }
  }
 }
}
