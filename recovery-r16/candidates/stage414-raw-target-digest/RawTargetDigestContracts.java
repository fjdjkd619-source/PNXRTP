package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.util.*;
public final class RawTargetDigestContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface Attempt{void run()throws Exception;}
 static void reject(Attempt a)throws Exception{try{a.run();throw new AssertionError("unexpected acceptance");}catch(java.io.IOException|IllegalArgumentException good){}}
 static String raw(List<PlacementRecord> records,ChunkPos target)throws Exception{
  var ordered=PlacementProjection.orderedRecords(records).stream().filter(r->r.targetChunks().contains(target)).toList();
  return PlacementDigest.computeStreamingRaw(target,ordered.size(),consumer->{long seq=101;for(var r:ordered)
   consumer.accept(r.key().stableId(),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(seq++,r)));});
 }
 public static void main(String[] args)throws Exception{
  var random=new SplittableRandom(41420261231L);int exact=0,blocks=0,complex=0;
  for(int n=0;n<800;n++){
   var target=new ChunkPos(random.nextInt(-4096,4096),random.nextInt(-4096,4096));var records=new ArrayList<PlacementRecord>();
   for(int j=0;j<1+n%7;j++){
    var anchor=new ChunkPos(target.x()+random.nextInt(-2,3),target.z()+random.nextInt(-2,3));
    var key=new PlacementKey("raw|999|dimension=0",999,anchor,"feature"+n,"root"+j,anchor.x()*16,65,anchor.z()*16,n%4,j);
    boolean actor=(n+j)%7==0,onlyActor=actor&&(n%5==0);
    var writes=new ArrayList<BlockWrite>();if(!onlyActor)for(int k=0;k<1+n%183;k++){
     int x=target.x()*16+random.nextInt(16),z=target.z()*16+random.nextInt(16),y=random.nextInt(-64,320);
     if(k>0&&random.nextInt(3)==0)x+=16;
     byte[] v=new byte[1+random.nextInt(60)];random.nextBytes(v);writes.add(new BlockWrite(x,y,z,k%2,v));
    }
    int x=target.x()*16+1,z=target.z()*16+2;
    var tiles=actor?List.of(new BlockEntityIntent(x,64,z,"fixture",new byte[]{1,2,3})):List.<BlockEntityIntent>of();
    var physics=actor?List.of(new PhysicsIntent(x,65,z,true),new PhysicsIntent(x+16,66,z,false)):List.<PhysicsIntent>of();
    var spawns=actor?List.of(new EntitySpawnIntent(UUID.nameUUIDFromBytes(("entity"+n+"-"+j).getBytes(java.nio.charset.StandardCharsets.UTF_8)),"minecraft:armor_stand",x+.5,67,z+.5,90,0,new byte[]{7,8})):List.<EntitySpawnIntent>of();
    var r=new PlacementRecord(key,writes,tiles,physics,spawns);records.add(r);if(actor)complex++;else blocks++;
    byte[] payload=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(10+j,r));
    var h=PlacementJournal.currentPlacementHeader(payload);must(h.sequence()==10+j&&h.key().equals(key),"header exact");
   }
   System.clearProperty("pnxterra.fixture.rawTargetDigest");String expected=PlacementDigest.compute(records,target);
   must(raw(records,target).equals(expected),"raw target canonical digest "+n);
   System.setProperty("pnxterra.fixture.rawTargetDigest","true");must(PlacementDigest.compute(records,target).equals(expected),"in-memory streaming raw mode "+n);System.clearProperty("pnxterra.fixture.rawTargetDigest");
   exact++;
  }
  var a=new ChunkPos(-32,65);var key=new PlacementKey("raw|999|dimension=0",999,a,"negative","fixture",-512,65,1040,0,0);
  var rec=new PlacementRecord(key,List.of(new BlockWrite(-512,65,1040,1,new byte[]{1,2,3})));
  byte[] raw=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,rec));var h=PlacementJournal.currentPlacementHeader(raw);String id=key.stableId();
  reject(()->PlacementDigest.computeStreamingRaw(a,1,c->c.accept("0".repeat(64),raw)));
  reject(()->PlacementDigest.computeStreamingRaw(a,2,c->c.accept(id,raw)));
  reject(()->PlacementDigest.computeStreamingRaw(a,2,c->{c.accept(id,raw);c.accept(id,raw);}));
  reject(()->PlacementDigest.computeStreamingRaw(a,1,c->c.accept(id,Arrays.copyOf(raw,raw.length-1))));
  byte[] layer=raw.clone();layer[h.writesOffset()+4+12]=2;reject(()->PlacementDigest.computeStreamingRaw(a,1,c->c.accept(id,layer)));
  byte[] length=raw.clone();ByteBuffer.wrap(length).putInt(h.writesOffset()+4+13,65537);reject(()->PlacementDigest.computeStreamingRaw(a,1,c->c.accept(id,length)));
  byte[] count=raw.clone();ByteBuffer.wrap(count).putInt(h.writesOffset(),-1);reject(()->PlacementDigest.computeStreamingRaw(a,1,c->c.accept(id,count)));
  reject(()->PlacementDigest.computeStreamingRaw(new ChunkPos(a.x()+1,a.z()),1,c->c.accept(id,raw)));
  byte[] trailing=Arrays.copyOf(raw,raw.length+1);reject(()->PlacementDigest.computeStreamingRaw(a,1,c->c.accept(id,trailing)));
  System.out.printf("RAW_TARGET_DIGEST_CONTRACT_PASS exact=%d blockOnly=%d complex=%d negative=9%n",exact,blocks,complex);
 }
}
