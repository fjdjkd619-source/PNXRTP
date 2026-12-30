package com.dfsek.terra.addons.terrascript.script;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
public final class SingleAirGuardContracts {
 static void require(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 public static void main(String[] args)throws Exception{
  String[] ids={"zephyrglass_sky_cloister","aurewind_skyport","nimbus_hollow_flying_district","starvine_hanging_vineyard"};
  long checks=0,reads=0,boxes=0,writes=0;
  try(var z=new ZipFile(args[0]);var original=new ZipFile(args[1])){
   for(String id0:ids){
    String id="fantasy_r16_author_"+id0,p="structures/fantasy/"+id+".tesf";
    String source=new String(z.getInputStream(z.getEntry(p)).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8);
    String prior=new String(original.getInputStream(original.getEntry(p)).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8);
    var oldG=AuthorGuardCompactor.compact(id,prior);var oldW=AuthorCuboidCompactor.compact(oldG);
    var g=AuthorGuardCompactor.compact(id,source);require(g.replaced()==0&&g.preflightEnd()>0&&g.groups().isEmpty(),"single-only prefix not recognized "+id);
    var w=AuthorCuboidCompactor.compact(g);require(w.boxes()==oldW.boxes()&&w.writes()==oldW.writes(),"geometry changed "+id);
    var f=AuthorNativePreflight.compact(g,w);require(!f.checks().isEmpty(),"no native preflight "+id);
    for(var c:f.checks())require(c.materials().equals(Set.of("minecraft:air")),"non-air in floating guard "+id);
    var oldF=AuthorNativePreflight.compact(oldG,oldW);require(f.reads()>oldF.reads(),"clearance reads not added "+id);
    require(f.source().contains(AuthorNativePreflight.FUNCTION)&&w.source().substring(g.preflightEnd()).equals(oldW.source().substring(oldG.preflightEnd())),"compiled suffix changed "+id);
    var bad=AuthorGuardCompactor.compact("foreign_structure",source);require(bad.preflightEnd()==0,"foreign prefix compacted");
    checks+=f.checks().size();reads+=f.reads();boxes+=w.boxes();writes+=w.writes();
    System.out.printf("AIRBORNE_STRICT_GUARD %s nativeCuboids=%d airReads=%d previous=%d exactWriteCuboids=%d exactWrites=%d%n",id,f.checks().size(),f.reads(),oldF.reads(),w.boxes(),w.writes());
   }
  }
  System.out.printf("AIRBORNE_SINGLE_ONLY_NATIVE_COMPACTOR_PASS roots=4 checks=%d airReads=%d exactWriteCuboids=%d exactWrites=%d%n",checks,reads,boxes,writes);
 }
}
