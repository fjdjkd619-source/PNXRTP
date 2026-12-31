package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
final class AnchorPlacementWeightContracts{
 static long checks;
 static void same(boolean ok){if(!ok)throw new AssertionError("weight parity "+checks);checks++;}
 static final class Count extends OutputStream{
  long n;public void write(int a){n++;}public void write(byte[] a,int off,int len){n+=len;}
 }
 static long nativeSize(PlacementRecord r)throws IOException{var c=new Count();try(var out=new DataOutputStream(c)){JournalCheckpoint.writeEvent(out,new JournalEvent.PlacementCommitted(1,r));}return c.n;}
 static void test(PlacementRecord r)throws Exception{
  long nativeBytes=nativeSize(r);same(AnchorPlacementWeight.encodedLength(r)==nativeBytes);
  long expected=Math.addExact(JournalHeapBudget.estimateWeight(nativeBytes,3L,65536L),96L*(r.writes().size()+(long)r.blockEntities().size()+r.physics().size()+r.entitySpawns().size()));
  same(AnchorPlacementWeight.retained(r)==expected);
 }
 public static void main(String[] args)throws Exception{
  var random=new SplittableRandom(503);
  for(int i=0;i<10000;i++){
   var s=new StringBuilder();for(int z=0;z<i%19;z++)s.append((char)random.nextInt(65536));
   String v=s.toString();same(AnchorPlacementWeight.utf8Length(v,1048576)==v.getBytes(StandardCharsets.UTF_8).length);
  }
  String world="route|999|dimension=0";String[] texts={"plain","фэнтези","𐐀","x"+(char)0+"y","odd"+(char)0xd800,"tail"+(char)0xdc00};
  for(int i=0;i<2000;i++){
   var source=new ChunkPos(i-1000,1000-i);var k=new PlacementKey(world,999,source,texts[i%texts.length],"root"+texts[(i+1)%texts.length],source.x()*16,64,source.z()*16,0,i);
   var bl=new ArrayList<BlockWrite>();for(int j=0;j<1+i%55;j++){byte[] bytes=new byte[1+(i+j)%73];random.nextBytes(bytes);bl.add(new BlockWrite(source.x()*16+j%16,64+j,source.z()*16,j&1,bytes));}
   var ents=i%3==0?List.of(new BlockEntityIntent(source.x()*16,64,source.z()*16,texts[i%texts.length],new byte[]{1,2})):List.<BlockEntityIntent>of();
   var phy=i%4==0?List.of(new PhysicsIntent(1,2,3,true),new PhysicsIntent(4,5,6,false)):List.<PhysicsIntent>of();
   var sp=i%5==0?List.of(new EntitySpawnIntent(new UUID(i,9),"minecraft:pig",1,2,3,0,90,new byte[i%11])):List.<EntitySpawnIntent>of();
   test(new PlacementRecord(k,bl,ents,phy,sp));
  }
  var k=new PlacementKey(world,999,new ChunkPos(0,0),"a","b",0,64,0,0,0);
  test(new PlacementRecord(k,List.of(new BlockWrite(0,64,0,1,new byte[65536])),List.of(new BlockEntityIntent(0,64,0,"x",new byte[1048576])),List.of(),List.of(new EntitySpawnIntent(new UUID(1,2),"minecraft:pig",0,64,0,0,0,new byte[1048576]))));
  try{AnchorPlacementWeight.utf8Length("a".repeat(1048577),1048576);throw new AssertionError("string bound");}catch(IOException expected){checks++;}
  System.out.printf("P121_ANCHOR_WEIGHT_CONTRACTS checks=%d%n",checks);
 }
}
