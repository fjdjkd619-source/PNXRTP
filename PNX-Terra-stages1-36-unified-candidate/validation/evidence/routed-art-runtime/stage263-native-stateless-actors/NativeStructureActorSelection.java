package org.powernukkitx.level.generator.object.structures.utils;
import org.powernukkitx.utils.random.Xoroshiro128;
/** Deterministic target-independent one-spawner local Z for a native mineshaft corridor.
 * Geometry is stable for an origin seed; no previous target order or mutable flag. */
public final class NativeStructureActorSelection {
 private NativeStructureActorSelection(){}
 public static int spiderLocalZ(long worldSeed,BoundingBox box,int sections){
  if(sections<=0)throw new IllegalArgumentException("positive corridor sections required");
  long seed=worldSeed;
  seed^=0x9E3779B97F4A7C15L*box.x0;seed^=0xC2B2AE3D27D4EB4FL*box.y0;
  seed^=0x165667B19E3779F9L*box.z0;seed^=0x85EBCA77C2B2AE63L*box.x1;
  seed^=0x27D4EB2F165667C5L*box.z1;
  var random=new Xoroshiro128(seed);
  return 1+Math.multiplyExact(5,random.nextExclusiveInt(sections))+random.nextExclusiveInt(3);
 }
}
