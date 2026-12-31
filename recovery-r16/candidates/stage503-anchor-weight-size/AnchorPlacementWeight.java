package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
/** Exact length of pinned JournalCheckpoint.writeEvent(PlacementCommitted).
 * No state/NBT copies; no serialization, no admission scratch. Actual retained
 * weight formula and every durable write/force/admission remain unchanged. */
final class AnchorPlacementWeight {
 private static final long MAX_STRING=1048576L;
 private static final java.util.concurrent.atomic.AtomicLong FAST=new java.util.concurrent.atomic.AtomicLong();
 static int utf8Length(String value,long limit)throws IOException{
  long n=0;
  for(int i=0;i<value.length();i++){
   char c=value.charAt(i);
   if(c<=0x7f)n++;
   else if(c<=0x7ff)n+=2;
   else if(Character.isHighSurrogate(c)&&i+1<value.length()&&Character.isLowSurrogate(value.charAt(i+1))){n+=4;i++;}
   else if(Character.isSurrogate(c))n++; // Java UTF-8 encoder replacement '?'.
   else n+=3;
   if(n>limit)throw new IOException("Checkpoint string exceeds size limit");
  }
  return (int)n;
 }
 static long encodedLength(PlacementRecord r)throws IOException{
  PlacementKey k=r.key();if(k.worldKey().isBlank())throw new IllegalArgumentException("World key must be non-blank");
  final int w;
  try{w=utf8Length(k.worldKey(),256);}catch(IOException tooLong){throw new IllegalArgumentException("World key exceeds 256 UTF-8 bytes",tooLong);}
  long total=77L+w+utf8Length(k.featureId(),MAX_STRING)+utf8Length(k.structureId(),MAX_STRING);
  for(BlockWrite v:r.writes()){
   int len=v.canonicalStateLength();if(len<1||len>65536)throw new IOException("Checkpoint byte array exceeds size limit");
   total=Math.addExact(total,17L+len);
  }
  for(BlockEntityIntent v:r.blockEntities()){
   int len=v.payloadLength();if(len<1||len>1048576)throw new IOException("Checkpoint byte array exceeds size limit");
   total=Math.addExact(total,20L+utf8Length(v.type(),MAX_STRING)+len);
  }
  total=Math.addExact(total,13L*r.physics().size());
  for(EntitySpawnIntent v:r.entitySpawns()){
   int len=v.payloadLength();if(len<0||len>1048576)throw new IOException("Checkpoint byte array exceeds size limit");
   total=Math.addExact(total,56L+utf8Length(v.type(),MAX_STRING)+len);
  }
  return total;
 }
 static long retained(PlacementRecord r)throws IOException{
  long n=encodedLength(r);
  long result=Math.addExact(JournalHeapBudget.estimateWeight(n,3L,65536L),
                    96L*(r.writes().size()+(long)r.blockEntities().size()+r.physics().size()+r.entitySpawns().size()));
  long call=FAST.incrementAndGet();
  if(call<=8||(call&4095)==0)System.out.printf("P121_ANCHOR_WEIGHT_SIZE n=%d encoded=%d retained=%d%n",call,n,result);
  return result;
 }
}
