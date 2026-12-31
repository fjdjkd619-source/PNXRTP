package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
final class TargetProjectionPlanContracts{
 static void req(boolean ok){if(!ok)throw new AssertionError("target projection parity");}
 public static void main(String[] args){
  Random r=new Random(515);ChunkPos target=new ChunkPos(0,0);long checked=0;
  for(int i=0;i<1200;i++){
   var records=new ArrayList<PlacementRecord>();
   for(int k=0;k<5;k++){
    var key=new PlacementKey("probe|999|dimension=0",999,target,"feature","root"+i+"_"+k,0,64,0,0,k);
    var writes=new ArrayList<BlockWrite>();
    for(int j=0;j<20;j++)writes.add(new BlockWrite(j%3==0?17:r.nextInt(4),64+r.nextInt(3),r.nextInt(4),j&1,new byte[]{(byte)j,(byte)k}));
    var be=List.of(new BlockEntityIntent(k%4,64,k%4,"fixture",new byte[]{(byte)k}));
    var phys=List.of(new PhysicsIntent(k%4,64,k%4,k%2==0),new PhysicsIntent(0,64,0,k%2==1));
    var sp=List.of(new EntitySpawnIntent(new UUID(i,k),"minecraft:pig",k,65,k,0,0,new byte[]{(byte)k}));
    records.add(new PlacementRecord(key,writes,be,phys,sp));
   }
   records.add(records.get(0));Collections.shuffle(records,r);
   var p=new TargetProjectionPlan(records,target);
   req(p.digest().equals(PlacementDigest.compute(records,target)));
   req(p.blocks().equals(PlacementProjection.resolve(records,target)));
   req(p.tiles().equals(PlacementProjection.resolveBlockEntities(records,target)));
   req(p.spawns().equals(PlacementProjection.resolveEntitySpawns(records,target)));
   req(p.physics().equals(PlacementProjection.resolvePhysics(records,target)));checked+=5;
   var remote=new ChunkPos(1,0);var q=new TargetProjectionPlan(records,remote);
   req(q.digest().equals(PlacementDigest.compute(records,remote))&&q.blocks().equals(PlacementProjection.resolve(records,remote)));checked++;
  }
  var k=new PlacementKey("probe|999|dimension=0",999,target,"feature","conflict",0,64,0,0,0);
  var a=new PlacementRecord(k,List.of(new BlockWrite(0,64,0,0,new byte[]{1})));
  var b=new PlacementRecord(k,List.of(new BlockWrite(0,64,0,0,new byte[]{2})));
  try{new TargetProjectionPlan(List.of(a,b),target);throw new AssertionError("stable ID conflict accepted");}catch(IllegalStateException expected){checked++;}
  System.out.printf("P121_TARGET_PROJECTION_PLAN_CONTRACTS checks=%d%n",checked);
 }
}
