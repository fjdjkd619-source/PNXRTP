package org.powernukkitx.terra;
import java.nio.file.*;import java.util.*;import java.security.*;import java.nio.charset.StandardCharsets;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.structure.feature.Feature;
import org.powernukkitx.registry.Registries;
/** Inspect exact inherited runtime feature maps, not guessed YAML inheritance or colors. */
public final class NativeBiomeEcosystemWitnesses {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));}
 @SuppressWarnings({"rawtypes","unchecked"}) public static void main(String[] args)throws Exception{
  var sites=Files.readAllLines(Path.of(args[0]));must(sites.size()==61,"60 exact natural witness rows");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"exact one pack");var p=packs.iterator().next();must(p.getStages().size()==13&&platform.dependencyReach(p)==256,"all13 stages");
  var stage=p.getStages().stream().filter(v->v instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();var fk=stage.getClass().getDeclaredField("biomeFeaturesKey");fk.setAccessible(true);var key=(PropertyKey)fk.get(stage);var provider=p.getBiomeProvider();var names=new HashSet<String>();var unique=new HashSet<String>();var uniqueStructure=new HashSet<String>();var uniqueLandscape=new HashSet<String>();var uniqueFlora=new HashSet<String>();int ordinary=0,rare=0,featureRows=0;
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW);var rows=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW)){
   out.write("biome\tcategory\tactualStages\tuniqueFeatures\tstructureCount\tfloraCount\ttreeCount\tlandformCount\teffectiveSignature\tstructureSignature\n");rows.write("biome\tcategory\tstage\tfeature\n");
   for(var line:sites.subList(1,sites.size())){var s=line.split("\t");must(s.length==6&&names.add(s[0]),"duplicate named profile");if(s[1].equals("ordinary"))ordinary++;else if(s[1].equals("rare"))rare++;else throw new AssertionError("category");var b=provider.getBiome(Integer.parseInt(s[3]),Integer.parseInt(s[4]),Integer.parseInt(s[5]),Long.parseLong(s[2]));must(b.getID().equals(s[0]),"native witness mismatch");var props=b.getContext().get(key);var actual=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var byStage=new TreeMap<String,List<String>>();var distinct=new TreeSet<String>();
    for(var e:actual.entrySet()){String id=((StringIdentifiable)e.getKey()).getID();var ids=new ArrayList<String>();for(var obj:(List<?>)e.getValue()){var feature=(Feature)obj;ids.add(feature.getID());distinct.add(feature.getID());featureRows++;rows.write(String.join("\t",s[0],s[1],id,feature.getID())+"\n");}Collections.sort(ids);must(byStage.put(id,ids)==null,"duplicate stage ID");}
    var flat=new ArrayList<String>();for(var e:byStage.entrySet())for(var id:e.getValue())flat.add(e.getKey()+":"+id);String signature=sha(String.join("\n",flat));unique.add(signature);var structures=byStage.getOrDefault("structures",List.of());var flora=byStage.getOrDefault("flora",List.of());var trees=byStage.getOrDefault("trees",List.of());var landforms=byStage.getOrDefault("landforms",List.of());String struct=sha(String.join("\n",structures));uniqueStructure.add(struct);uniqueLandscape.add(sha(String.join("\n",landforms)));uniqueFlora.add(sha(String.join("\n",flora)+"\n--trees--\n"+String.join("\n",trees)));out.write(String.join("\t",s[0],s[1],""+byStage.size(),""+distinct.size(),""+structures.size(),""+flora.size(),""+trees.size(),""+landforms.size(),signature,struct)+"\n");out.flush();rows.flush();
   }
  }
  must(names.size()==60&&ordinary==30&&rare==30,"biome taxonomy");System.out.printf("NATIVE_EFFECTIVE_ECOSYSTEM_PANEL total=60 ordinary=30 rare=30 uniqueEffectiveFeatureSets=%d uniqueStructureSets=%d uniqueLandformSets=%d uniqueFloraTreeSets=%d effectiveFeatureRows=%d no actual population frequency or visual claim%n",unique.size(),uniqueStructure.size(),uniqueLandscape.size(),uniqueFlora.size(),featureRows);
 }
}
