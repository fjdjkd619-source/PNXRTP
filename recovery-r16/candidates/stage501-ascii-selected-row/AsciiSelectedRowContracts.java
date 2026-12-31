package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.util.*;
import java.util.zip.CRC32C;
/** Exact old/new selected-row differential, collision groups, zero values and malformed frames. */
public final class AsciiSelectedRowContracts {
 static int checks;
 static void eq(boolean pass){if(!pass)throw new AssertionError("row parity "+checks);checks++;}
 static void parity(byte[] raw,CowNativeIndex.Key k,String wanted)throws Exception{
  byte[] old=null,now=null;boolean oe=false,ne=false;
  try{old=CowNativeIndex.selectedRowDecoded(raw,k,wanted);}catch(IOException e){oe=true;}
  try{now=CowNativeIndex.selectedRowAscii(raw,k,wanted);}catch(IOException e){ne=true;}
  eq(oe==ne&&(oe||Arrays.equals(old,now)));
 }
 static byte[] crc(byte[] raw){var c=new CRC32C();c.update(raw,0,raw.length-4);ByteBuffer.wrap(raw).putInt(raw.length-4,(int)c.getValue());return raw;}
 public static void main(String[] args)throws Exception{
  Random r=new Random(501);var groups=new TreeMap<Integer,TreeMap<String,byte[]>>();
  String f="anchor_placements";
  for(int i=0;i<32768;i++){
   String k=switch(i%7){case 0->"a"+i;case 1->"a"+i+(char)0;case 2->"a"+i+"é";case 3->"x"+i+"𐐀";default->"s"+i+"-"+Long.toHexString(r.nextLong());};
   int id=NativeShardCatalog.shard(f,k);byte[] v=new byte[i%13];r.nextBytes(v);
   groups.computeIfAbsent(id,a->new TreeMap<>()).put(k,v);
  }
  int tested=0;
  for(var e:groups.entrySet()){
   if(tested++>=600)break;
   var key=new CowNativeIndex.Key(f,e.getKey());byte[] raw=CowNativeIndex.encodeRows(e.getValue(),key);
   for(String s:e.getValue().keySet())parity(raw,key,s);
   parity(raw,key,"missing");parity(raw,key,"缺");parity(raw,key,"");
   byte[] bad=raw.clone();bad[bad.length-1]^=1;parity(bad,key,"missing");
   bad=raw.clone();ByteBuffer.wrap(bad).putInt(16,0);parity(crc(bad),key,"missing");
   bad=raw.clone();ByteBuffer.wrap(bad).putInt(20,-1);parity(crc(bad),key,"missing");
   bad=raw.clone();bad[24]=(byte)0xff;parity(crc(bad),key,"missing");
   parity(raw,new CowNativeIndex.Key(f,(key.shard()+1)&4095),"missing");
   parity(Arrays.copyOf(raw,raw.length-1),key,"missing");
  }
  // Explicit ASCII-only sorted collision group. Equal key lengths allow
  // reordering or duplication without changing framing or valid shard route.
  var ascii=new TreeMap<String,byte[]>();int target=NativeShardCatalog.shard(f,"a0000000");
  for(int i=0;ascii.size()<20&&i<200000;i++){
   String k=String.format(Locale.ROOT,"a%07d",i);
   if(NativeShardCatalog.shard(f,k)==target)ascii.put(k,new byte[]{1,2,3});
  }
  eq(ascii.size()==20);var ak=new CowNativeIndex.Key(f,target);byte[] plain=CowNativeIndex.encodeRows(ascii,ak);
  for(String k:ascii.keySet())parity(plain,ak,k);
  byte[] dup=plain.clone();System.arraycopy(dup,24,dup,43,8);parity(crc(dup),ak,"missing");
  byte[] swapped=plain.clone();byte[] first=Arrays.copyOfRange(swapped,24,32);System.arraycopy(swapped,43,swapped,24,8);System.arraycopy(first,0,swapped,43,8);parity(crc(swapped),ak,"missing");
  var empty=new CowNativeIndex.Key(f,0);byte[] raw=CowNativeIndex.encodeRows(new TreeMap<>(),empty);parity(raw,empty,"x");
  System.out.printf("P121_ASCII_SELECTED_ROW_CONTRACTS checks=%d groups=%d%n",checks,Math.min(tested,600));
 }
}
