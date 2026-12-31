package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.util.*;
public final class RawFrameRouteContracts{
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface Attempt{void run()throws Exception;}
 static void reject(Attempt a)throws Exception{try{a.run();throw new AssertionError("invalid raw route accepted");}catch(java.io.IOException|IllegalArgumentException|IllegalStateException good){}}
 public static void main(String[] args)throws Exception{
  var random=new SplittableRandom(41720261231L);long exact=0,complex=0,writes=0;
  for(int n=0;n<1600;n++){
   var source=new ChunkPos(random.nextInt(-32768,32768),random.nextInt(-32768,32768));
   var k=new PlacementKey("route|999|dimension=0",999,source,"feature","root"+n,source.x()*16,64,source.z()*16,n%4,n);
   var list=new ArrayList<BlockWrite>();for(int j=0;j<1+n%383;j++){
    int cx=source.x()+random.nextInt(-4,5),cz=source.z()+random.nextInt(-4,5);byte[] b=new byte[1+n%47];random.nextBytes(b);
    list.add(new BlockWrite(cx*16+random.nextInt(16),random.nextInt(-64,320),cz*16+random.nextInt(16),j%2,b));writes++;
   }
   var tiles=n%9==0?List.of(new BlockEntityIntent(source.x()*16,65,source.z()*16,"fixture",new byte[]{1})):List.<BlockEntityIntent>of();
   var rec=new PlacementRecord(k,list,tiles,List.of());var event=new JournalEvent.PlacementCommitted(n+1,rec);byte[] raw=PlacementJournal.encodeCurrentEvent(event);
   var actual=RawBlockOnlyDigest.routeOrNull(raw);
   if(tiles.isEmpty()){need(actual!=null&&actual.equals(RegionalEventRouting.route(event)),"exact signed route "+n);exact++;}
   else{need(actual==null,"complex fallback "+n);complex++;}
  }
  var a=new ChunkPos(-32,31);var k=new PlacementKey("route|999|dimension=0",999,a,"fixture","too-wide",-512,65,496,0,0);
  var list=new ArrayList<BlockWrite>();for(int i=0;i<257;i++)list.add(new BlockWrite(-512+i*16,65,496,0,new byte[]{1,2}));
  byte[] bad=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,new PlacementRecord(k,list)));
  reject(()->RawBlockOnlyDigest.routeOrNull(bad));
  byte[] good=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,new PlacementRecord(k,List.of(list.getFirst()))));
  var h=PlacementJournal.currentPlacementHeader(good);
  byte[] truncated=Arrays.copyOf(good,good.length-1);reject(()->RawBlockOnlyDigest.routeOrNull(truncated));
  byte[] layer=good.clone();layer[h.writesOffset()+4+12]=2;reject(()->RawBlockOnlyDigest.routeOrNull(layer));
  byte[] count=good.clone();ByteBuffer.wrap(count).putInt(h.writesOffset(),-1);reject(()->RawBlockOnlyDigest.routeOrNull(count));
  byte[] trailing=Arrays.copyOf(good,good.length+1);reject(()->RawBlockOnlyDigest.routeOrNull(trailing));
  System.out.printf("RAW_FRAME_ROUTE_CONTRACT_PASS exact=%d complex=%d writes=%d negative=5%n",exact,complex,writes);
 }
}
