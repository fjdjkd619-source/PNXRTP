package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.util.*;
final class AuthenticatedPageContracts {
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 static byte[] page(int bucket,int variant)throws Exception{
  var b=new ByteArrayOutputStream();try(var o=new DataOutputStream(b)){
   o.writeInt(CowNativeIndex.PAGE);o.writeInt(1);o.writeInt(bucket);o.writeInt(16);
   for(int h=0;h<16;h++){o.writeUTF("target-links");o.writeInt(bucket+256*h);o.writeLong(20+variant);o.writeUTF(String.format("%064x",1L+variant*16L+h));}
  }return b.toByteArray();
 }
 static void reject(Path root,String h,int bucket,CowNativeIndex.Key key)throws Exception{
  try{CowNativeIndex.selectedPageRef(root,h,bucket,key);throw new AssertionError("bad cached bytes accepted");}catch(IOException expected){}
 }
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]);Files.createDirectories(root);
  Random rng=new Random(440);long checks=0;
  for(int i=0;i<512;i++){
   int b=rng.nextInt(256);byte[] raw=page(b,i);String h=CowNativeIndex.sha(raw);Path file=CowNativeIndex.object(root,h);Files.createDirectories(file.getParent());Files.write(file,raw);
   for(int k=0;k<24;k++){
    var key=new CowNativeIndex.Key(k<16?"target-links":"not-present",b+256*(k%16));
    var expected=CowNativeIndex.selectedPageRefRaw(raw,b,key);
    req(Objects.equals(expected,CowNativeIndex.selectedPageRef(root,h,b,key)),"fresh");
    req(Objects.equals(expected,CowNativeIndex.selectedPageRef(root,h,b,key)),"cached");checks+=2;
   }
   if(i%64==0){
    var key=new CowNativeIndex.Key("target-links",b);
    byte[] altered=raw.clone();altered[altered.length-1]^=1;Files.write(file,altered);reject(root,h,b,key);
    Files.write(file,raw);reject(root,h,(b+1)&255,key);Files.delete(file);reject(root,h,b,key);Files.write(file,raw);
   }
  }
  long[] state=CowNativeIndex.decodedPageCacheState();req(state[0]<=128&&state[1]<=4L*1024*1024&&state[2]>10000&&state[3]>=512,"cache bounds/witness");
  System.out.printf("P121_AUTH_PAGE_CONTRACTS exact=%d fresh_corruption_and_missing_and_wrong_bucket=24 pages=%d weight=%d hits=%d misses=%d%n",checks,state[0],state[1],state[2],state[3]);
 }
}
