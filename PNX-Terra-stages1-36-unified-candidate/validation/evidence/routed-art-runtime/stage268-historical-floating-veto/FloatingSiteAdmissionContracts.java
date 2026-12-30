package org.powernukkitx.terra.delegate;
public final class FloatingSiteAdmissionContracts {
 static void must(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  for(String root:new String[]{"fantasy_floating_island","fantasy_floating_island_small","fantasy_floating_island_giant"}){
   var a=new FloatingSiteAdmission(true,root);
   must(a.allowsWrite(false,"minecraft:air","minecraft:air"));
   must(a.allowsWrite(true,"minecraft:stone","minecraft:water")); // same root's staged replacement
   must(!a.allowsWrite(false,"minecraft:air","minecraft:water")&&a.refused());
   must(!a.allowsWrite(false,"minecraft:air","minecraft:air")&&!a.allowsWrite(true,"minecraft:air","minecraft:air"));
   var b=new FloatingSiteAdmission(true,root);must(!b.allowsWrite(false,"minecraft:stone","minecraft:air")&&b.refused());
   var legacy=new FloatingSiteAdmission(false,root);must(legacy.allowsWrite(false,"minecraft:stone","minecraft:water")&&!legacy.refused());
  }
  var normal=new FloatingSiteAdmission(true,"fantasy_r16_author_zephyrglass_sky_cloister");must(normal.allowsWrite(false,"minecraft:stone","minecraft:air")&&!normal.refused());
  System.out.println("HISTORICAL_FLOATING_ROOT_SITE_VETO_CONTRACT_PASS air both layers, own repeats allowed, sticky refusal, legacy other roots unchanged");
 }
}
