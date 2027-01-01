package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.zip.CRC32C;

/** Real original COW and packed-store readers, not a mock. */
final class CowHashCompareContracts {
 interface Action {void run()throws Exception;}
 static void req(boolean value,String what){if(!value)throw new AssertionError(what);}
 static void refuses(Action a,String what)throws Exception{
  try{a.run();throw new AssertionError("admitted "+what);}catch(IOException expected){}
 }
 static byte[] pack(byte[] raw,String hash){
  int offset=PackedCowObjects.HEADER+PackedCowObjects.ENTRY+4;
  ByteBuffer b=ByteBuffer.allocate(offset+raw.length);
  b.putInt(PackedCowObjects.MAGIC).putInt(1).putInt(1).putInt(PackedCowObjects.ENTRY).putInt(raw.length);
  b.put(HexFormat.of().parseHex(hash)).putInt(0).putInt(raw.length);
  CRC32C crc=new CRC32C();crc.update(b.array(),0,b.position());b.putInt((int)crc.getValue());b.put(raw);
  return b.array();
 }
 public static void main(String[] args)throws Exception{
  byte[] raw=new byte[]{11,22,33,44,55};String h=CowNativeIndex.sha(raw);
  Path dir=Files.createTempDirectory("stage641-cow-hash"),root=dir.resolve("direct"),object=CowNativeIndex.object(root,h);
  Files.createDirectories(object.getParent());Files.write(object,raw);
  req(Arrays.equals(CowNativeIndex.read(root,h,raw.length),raw),"native direct exact bytes");
  refuses(()->CowNativeIndex.read(root,h,raw.length-1),"direct over bound");
  Files.write(object,new byte[]{11,22,33,44,56});refuses(()->CowNativeIndex.read(root,h,raw.length),"direct corrupt SHA");
  Files.delete(object);Path external=dir.resolve("external");Files.write(external,raw);
  Files.createSymbolicLink(object,external);refuses(()->CowNativeIndex.read(root,h,raw.length),"direct symlink");
  Files.delete(object);Files.createDirectory(object);refuses(()->CowNativeIndex.read(root,h,raw.length),"direct nonregular");Files.delete(object);
  refuses(()->CowNativeIndex.read(root,h,raw.length),"missing object");

  Path packed=dir.resolve("packedRoot");Files.createDirectories(PackedCowObjects.dir(packed));
  byte[] bytes=pack(raw,h);Path file=PackedCowObjects.dir(packed).resolve("pack-"+PackedCowObjects.sha(bytes)+".bin");
  Files.write(file,bytes);
  req(Arrays.equals(CowNativeIndex.read(packed,h,raw.length),raw),"missing direct path falls back exact packed object");
  refuses(()->CowNativeIndex.read(packed,h,raw.length-1),"packed selected object over bound");
  byte[] corrupt=bytes.clone();corrupt[corrupt.length-1]^=1;Files.write(file,corrupt);
  refuses(()->CowNativeIndex.read(packed,h,raw.length),"packed payload SHA");
  Files.write(file,Arrays.copyOf(bytes,bytes.length-1));refuses(()->CowNativeIndex.read(packed,h,raw.length),"packed size");
  Files.delete(file);Path other=dir.resolve("packedOutside");Files.write(other,bytes);Files.createSymbolicLink(file,other);
  refuses(()->CowNativeIndex.read(packed,h,raw.length),"packed symlink");Files.delete(file);
  Files.createDirectory(file);refuses(()->CowNativeIndex.read(packed,h,raw.length),"packed nonregular");Files.delete(file);
  Files.write(file,bytes);req(Arrays.equals(CowNativeIndex.read(packed,h,raw.length),raw),"fresh metadata after refused replacement");

  Path crcRoot=dir.resolve("badCrc");Files.createDirectories(PackedCowObjects.dir(crcRoot));
  byte[] bad=bytes.clone();bad[PackedCowObjects.HEADER+PackedCowObjects.ENTRY]^=1;
  Files.write(PackedCowObjects.dir(crcRoot).resolve("pack-"+PackedCowObjects.sha(bad)+".bin"),bad);
  refuses(()->CowNativeIndex.read(crcRoot,h,raw.length),"original packed locator CRC");
  // Exact case-sensitive lowercase SHA equality and scratch lifecycle.
  java.util.Random random=new java.util.Random(0x641);
  for(int i=0;i<2200;i++){
   byte[] input=new byte[(i%47==0)?65536:(i%2049)];random.nextBytes(input);
   String hash=CowNativeIndex.sha(input);
   CowHashCompare.Scratch scratch=new CowHashCompare.Scratch();
   req(CowHashCompare.scratchContract(input,hash,scratch),"fresh SHA exact");
   req(!scratch.busy&&Arrays.equals(scratch.output,new byte[32]),"scratch cleared");
   for(String wrong:new String[]{hash.toUpperCase(java.util.Locale.ROOT),hash.substring(1),hash+"0",null,
        (hash.charAt(0)=='0'?"1":"0")+hash.substring(1)}){
    req(CowHashCompare.scratchContract(input,wrong,scratch)==CowHashCompare.canonical(input,wrong),"exact invalid/case-sensitive comparison");
   }
   scratch.busy=true;Arrays.fill(scratch.output,(byte)0x5a);
   req(CowHashCompare.scratchContract(input,hash,scratch),"forced nested canonical fallback");
   req(scratch.busy&&scratch.output[0]==(byte)0x5a,"nested fallback preserves owner scratch");
   scratch.busy=false;
  }
  var executor=java.util.concurrent.Executors.newFixedThreadPool(4);
  try{
   var futures=new java.util.ArrayList<java.util.concurrent.Future<Boolean>>();
   for(int thread=0;thread<4;thread++){int seed=thread;futures.add(executor.submit(()->{
    var rnd=new java.util.Random(seed);var scratch=new CowHashCompare.Scratch();
    for(int i=0;i<1000;i++){byte[] data=new byte[i%1537];rnd.nextBytes(data);String d=CowNativeIndex.sha(data);
      if(!CowHashCompare.scratchContract(data,d,scratch)||scratch.busy||!Arrays.equals(scratch.output,new byte[32]))return false;}
    return true;}));}
   for(var f:futures)req(f.get(),"independent concurrent SHA scratch");
  }finally{executor.shutdownNow();}
  System.out.println("P121_COW_HASH_COMPARE_CONTRACT exact=true concurrent=4000 nested=true malformed=true packedCRC=true missing=true symlink=true nonregular=true bound=true corrupt=true enabled="+CowHashCompare.ENABLED);
 }
}
