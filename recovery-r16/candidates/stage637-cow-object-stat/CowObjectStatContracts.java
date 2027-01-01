package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.zip.CRC32C;

/** Real original COW and packed-store readers, not a mock. */
final class CowObjectStatContracts {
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
  Path dir=Files.createTempDirectory("stage637-cow-stat"),root=dir.resolve("direct"),object=CowNativeIndex.object(root,h);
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
  System.out.println("P121_COW_OBJECT_STAT_CONTRACT exact=true packedCRC=true missing=true symlink=true nonregular=true bound=true corrupt=true enabled="+CowObjectStatTrace.ENABLED);
 }
}
