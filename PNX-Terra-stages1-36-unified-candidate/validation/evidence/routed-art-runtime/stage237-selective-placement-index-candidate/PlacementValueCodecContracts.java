package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.util.*;
public final class PlacementValueCodecContracts {
 interface Checked {void run()throws Exception;}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static void refuse(Checked c)throws Exception{try{c.run();throw new AssertionError("unexpected acceptance");}catch(IOException expected){}}
 static byte[] record(int n, int seed, boolean random){byte[] b=new byte[n];if(random)new Random(seed).nextBytes(b);b[0]=4;b[1]=1;return b;}
 public static void main(String[] args)throws Exception{
  int cases=0;
  try(var c=new JournalPlacementValueCodec()){
   for(int n:new int[]{10,127,128,129,255,256,1024,32768,65535,65536,65537,1023,1025,8388607,8388608,8388609}){
    for(boolean random:new boolean[]{false,true}){
     byte[] raw=record(n,n,random),stored=c.encode(raw);must((n<1024||n>8388608||random ? stored[0]==4 : stored[0]==0x58)&&stored.length<=raw.length&&Arrays.equals(c.decode(stored),raw),"roundtrip "+n+" "+random);must(Arrays.equals(stored,c.encode(raw)),"deterministic encoding");cases++;
    }
   }
   byte[] raw=record(1024,5,false),z=c.encode(raw);must(z[0]==0x58&&z.length<raw.length,"compressed branch");
   byte[] crc=z.clone();crc[8]^=1;refuse(()->c.decode(crc));cases++;
   byte[] corrupt=z.clone();corrupt[corrupt.length/2]^=127;refuse(()->c.decode(corrupt));cases++;
   refuse(()->c.decode(Arrays.copyOf(z,z.length-1)));cases++;
   refuse(()->c.decode(Arrays.copyOf(z,z.length+1)));cases++;
   byte[] shorter=z.clone();ByteBuffer.wrap(shorter,1,4).putInt(1023);refuse(()->c.decode(shorter));cases++;
   byte[] larger=z.clone();ByteBuffer.wrap(larger,1,4).putInt(8388609);refuse(()->c.decode(larger));cases++;
   byte[] wrong=raw.clone();wrong[0]=0x58;refuse(()->c.encode(wrong));cases++;
   refuse(()->c.decode(new byte[0]));cases++;
   must(Arrays.equals(c.decode(z),raw),"codec reusable after failure");cases++;
  }
  var closed=new JournalPlacementValueCodec();closed.close();refuse(()->closed.encode(record(128,0,false)));cases++;
  System.out.println("PLACEMENT_VALUE_CODEC_PASS cases="+cases+" bounded, deterministic, raw fallback, CRC/trailing/truncated/expansion refusal");
 }
}
