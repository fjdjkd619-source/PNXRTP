package org.powernukkitx.terra.admin;
import java.util.*;
/** Small deterministic square around the actual spawn, bounded to 169 targets. */
public final class SpawnWarmupPlan {
 public record Target(int x,int z){}
 public static List<Target> targets(int cx,int cz,int radius){
  if(radius<1||radius>6)throw new IllegalArgumentException("radius must be 1..6");
  var out=new ArrayList<Target>();
  for(int dx=-radius;dx<=radius;dx++)for(int dz=-radius;dz<=radius;dz++)out.add(new Target(Math.addExact(cx,dx),Math.addExact(cz,dz)));
  out.sort(Comparator.comparingLong((Target p)->{long x=(long)p.x-cx,z=(long)p.z-cz;return x*x+z*z;}).thenComparingInt(Target::x).thenComparingInt(Target::z));
  return List.copyOf(out);
 }
}
