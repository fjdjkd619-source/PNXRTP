package org.powernukkitx.terra.crosschunk.bounds;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
/** Exact frozen source proof certificate, no change to native structure script. */
final class RefinedRootReach {
 private static final Map<String,Integer> OLD=Map.of("large_pine_tree_procedural",47,"ice_stalactite",58,"ice_stalagmite",58,"stone_spike",58);
 static final Map<String,String> SCRIPTS=Map.ofEntries(
   Map.entry("structures/vegetation/trees/pine/large_pine_tree_procedural.tesf","69209f95f1568a2dfb1c98f27974bbcd84adec48a473d6b7ce88a3888eaf6427"),
   Map.entry("structures/vegetation/trees/birch/birch_leaves_clump.tesf","63e6d42b8b116f01a44399437b623e2b9a36ca112d315c14d8394237bca1a587"),
   Map.entry("structures/vegetation/trees/pine/tall_thin_pine_tree_procedural.tesf","30617551b90f95c9a7f37fbd04de4f4de240970623ef6252b0ae6aa039f7825c"),
   Map.entry("structures/geological/ice/ice_stalactite.tesf","2261aea78e649388dd4a1c4c2b1728514304288f357513e3fec3405ddb3d0d51"),
   Map.entry("structures/geological/ice/ice_stalagmite.tesf","541075f42e649696bf77d03b23ccbf9fc38a566928e6a6f0d3ae7ea5be02abb5"),
   Map.entry("structures/geological/stone_spike.tesf","31d4027df4f205be2a9d0c74a18d38453fd7050c700be9c035b2e95a3ca98233"),
   Map.entry("features/vegetation/trees/pine_trees.yml","376739cc05ce894169c684bf21e200706c98a03ce9c88cd674b687cff5abf8cd"),
   Map.entry("features/geological/ice/ice_cave_stalactites.yml","dde7fc8b2ad159412f04583d9aa4adb54dbf05e2ea20bff33416a8d3d7e5688f"),
   Map.entry("features/geological/ice/ice_cave_stalagmites.yml","bc4e53ae678759e89264929905107fe8ca5717c21857113cc1e3440c454bb119"),
   Map.entry("features/geological/underwater_stone_spikes.yml","55efb42ab18823efa0f7cb374bf0863971777c9282c7f8525bca7844c0c02c91")
 );
 static int refine(String root,int old){
  Integer pinned=OLD.get(root);if(pinned==null)return old;
  if(pinned!=old)throw new IllegalStateException("legacy reach drift for "+root+" "+old);
  return 32;
 }
 static void verify(Path pack)throws Exception{
  var md=MessageDigest.getInstance("SHA-256");
  for(var e:SCRIPTS.entrySet()){
   Path f=pack.resolve(e.getKey());
   if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||Files.size(f)>65536L||!HexFormat.of().formatHex(md.digest(Files.readAllBytes(f))).equals(e.getValue()))
    throw new IllegalStateException("exact refined source proof refused "+e.getKey());
  }
  System.out.printf("P121_REFINED_ROOT_PROOF files=%d legacyRoots=%d%n",SCRIPTS.size(),OLD.size());
 }
}
