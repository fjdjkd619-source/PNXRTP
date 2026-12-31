package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.io.*;import java.util.*;import java.util.zip.CRC32C;
final class SelectedPayloadReuseContracts{
 static byte[] frame(byte[] payload){
  var crc=new CRC32C();crc.update(payload);return ByteBuffer.allocate(payload.length+12).putInt(0x50584a31).putInt(payload.length).put(payload).putInt((int)crc.getValue()).array();
 }
 static void accepted(byte[] f,long seq,String world)throws Exception{
  SealedRegionalWal.verifySelectedNativeFrame(f,seq,world);
  var retained=SealedRegionalWal.verifySelectedNativeFrame(f,seq,world,true);
  byte[] expected=Arrays.copyOfRange(f,8,f.length-4);
  if(retained==null||!Arrays.equals(retained.payload(),expected)||retained.header()!=null&&!retained.header().equals(PlacementJournal.currentPlacementHeader(expected)))throw new AssertionError("selected payload/header parity");
  retained.payload()[0]^=1;if(f[8]!=expected[0])throw new AssertionError("returned payload aliases frame");
  try(var in=new DataInputStream(new ByteArrayInputStream(f))){var exact=SealedRegionalWal.next(in,seq,world);if(exact==null||!Arrays.equals(exact.raw(),f)||in.read()!=-1)throw new AssertionError("legacy exact");}
 }
 static void rejected(byte[] f,long seq,String world)throws Exception{
  try{SealedRegionalWal.verifySelectedNativeFrame(f,seq,world);throw new AssertionError("selected invalid accepted");}catch(IOException|IllegalArgumentException|IllegalStateException expected){}
  try{SealedRegionalWal.verifySelectedNativeFrame(f,seq,world,true);throw new AssertionError("retained invalid accepted");}catch(IOException|IllegalArgumentException|IllegalStateException expected){}
  try(var in=new DataInputStream(new ByteArrayInputStream(f))){SealedRegionalWal.next(in,seq,world);if(in.read()==-1)throw new AssertionError("legacy invalid accepted");}catch(IOException|IllegalArgumentException|IllegalStateException expected){}
 }
 public static void main(String[] args)throws Exception{
  String world="route|999|dimension=0";var random=new SplittableRandom(464);long writes=0;
  byte[] sample=null,payloadSample=null;
  for(int n=0;n<2000;n++){
   var source=new ChunkPos(random.nextInt(-32768,32768),random.nextInt(-32768,32768));
   var k=new PlacementKey(world,999,source,"fixture","root"+n,source.x()*16,64,source.z()*16,0,n);
   var list=new ArrayList<BlockWrite>();
   for(int j=0;j<1+n%251;j++){byte[] v=new byte[1+n%47];random.nextBytes(v);
    list.add(new BlockWrite((source.x()+random.nextInt(-4,5))*16+random.nextInt(16),random.nextInt(-64,320),(source.z()+random.nextInt(-4,5))*16+random.nextInt(16),j%2,v));writes++;}
   var tiles=n%9==0?List.of(new BlockEntityIntent(source.x()*16,65,source.z()*16,"fixture",new byte[]{1})):List.<BlockEntityIntent>of();
   byte[] payload=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(n+1,new PlacementRecord(k,list,tiles,List.of())));
   byte[] f=frame(payload);accepted(f,n+1,world);if(n==1){sample=f;payloadSample=payload;}
  }
  var malformed=sample.clone();malformed[malformed.length-1]^=1;rejected(malformed,2,world);
  malformed=sample.clone();ByteBuffer.wrap(malformed).putInt(4,1);rejected(malformed,2,world);
  malformed=sample.clone();malformed[0]^=1;rejected(malformed,2,world);
  rejected(sample,3,world);rejected(sample,2,"wrong");
  var h=PlacementJournal.currentPlacementHeader(payloadSample);byte[] bad=payloadSample.clone();bad[h.writesOffset()+4+12]=2;rejected(frame(bad),2,world);
  bad=payloadSample.clone();ByteBuffer.wrap(bad).putInt(h.writesOffset(),-1);rejected(frame(bad),2,world);
  System.out.printf("P121_SELECTED_PAYLOAD_REUSE_CONTRACTS exact=2000 writes=%d negative=7%n",writes);
 }
}
