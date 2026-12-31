package org.powernukkitx.terra.crosschunk.bounds;
import java.nio.file.*;
import java.util.*;
public final class RefinedRootReachContracts {
 static void yes(boolean v){if(!v)throw new AssertionError("refined root certificate");}
 public static void main(String[] args)throws Exception{
  Path original=Path.of(args[0]);RefinedRootReach.verify(original);
  for(var row:Map.of("large_pine_tree_procedural",47,"ice_stalactite",58,"ice_stalagmite",58,"stone_spike",58).entrySet())
   yes(RefinedRootReach.refine(row.getKey(),row.getValue())==32);
  yes(RefinedRootReach.refine("unknown",62)==62);
  try{RefinedRootReach.refine("stone_spike",57);throw new AssertionError("changed bound accepted");}catch(IllegalStateException expected){}
  Path tmp=Files.createTempDirectory("refined-root-certificate-");
  try{
   for(String f:RefinedRootReach.SCRIPTS.keySet()){Path p=tmp.resolve(f);Files.createDirectories(p.getParent());Files.copy(original.resolve(f),p);}
   RefinedRootReach.verify(tmp);
   Files.writeString(tmp.resolve("structures/vegetation/trees/birch/birch_leaves_clump.tesf"),"changed",StandardOpenOption.APPEND);
   try{RefinedRootReach.verify(tmp);throw new AssertionError("changed transitive script accepted");}catch(IllegalStateException expected){}
  }finally{try(var paths=Files.walk(tmp)){for(Path p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  int cases=0;
  for(int dx=-6;dx<=6;dx++)for(int dz=-6;dz<=6;dz++)for(int sx=0;sx<16;sx++)for(int sz=0;sz<16;sz++){
   if(Math.abs(dx)<=2&&Math.abs(dz)<=2)continue;
   int x=dx*16+sx,z=dz*16+sz;
   int gapX=x<0?-x:x>15?x-15:0,gapZ=z<0?-z:z>15?z-15:0;
   yes(Math.max(gapX,gapZ)>32);cases++;
  }
  System.out.printf("P121_REFINED_ROOT_CONTRACTS PASS geometry=%d exact-file-and-transitive-drift refusal%n",cases);
 }
}
