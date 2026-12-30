package org.powernukkitx.level.generator.object.structures.utils;
import java.util.*;
/** Geometry snapshots are independent of mutable starts used for native placement. */
public final class NativeReservationGeometry {
 private NativeReservationGeometry(){}
 public static void requireSafeChunk(int cx,int cz,int radius){
  long lo=(Integer.MIN_VALUE>>4)+radius,hi=(Integer.MAX_VALUE>>4)-radius;
  if(radius<0||cx<lo||cx>hi||cz<lo||cz>hi)throw new IllegalArgumentException("native reservation chunk coordinate out of range");
 }
 public static List<BoundingBox> snapshot(StructureStart start){
  if(!start.isValid())return List.of();
  var result=new ArrayList<BoundingBox>();
  for(var piece:start.getPieces())result.add(new BoundingBox(piece.getBoundingBox()));
  return List.copyOf(result);
 }
 public static void copyIntersecting(List<BoundingBox> out,List<BoundingBox> pieces,int cx,int cz){
  long minX=(long)cx*16,minZ=(long)cz*16;
  for(var box:pieces)if(box.x0<=minX+15&&box.x1>=minX&&box.z0<=minZ+15&&box.z1>=minZ)out.add(new BoundingBox(box));
 }
}
