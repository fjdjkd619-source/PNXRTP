package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.nio.file.attribute.FileTime;import java.util.*;import java.util.zip.CRC32C;
public final class ImmutableLocatorRowsContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void reject(ImmutableLocatorRows cache,Path root,CowNativeIndex.Ref r,CowNativeIndex.Key k,String id)throws Exception{
  try{cache.select(root,r,k,id);throw new AssertionError("changed/missing/linked object accepted");}catch(IOException good){}
 }
 static Path packed(Path root,String h,byte[] raw)throws Exception{
  Path dir=root.resolve("packed");Files.createDirectories(dir);
  int header=PackedCowObjects.HEADER,entry=PackedCowObjects.ENTRY;
  var b=ByteBuffer.allocate(header+entry+4+raw.length);
  b.putInt(PackedCowObjects.MAGIC).putInt(1).putInt(1).putInt(entry).putInt(raw.length);
  b.put(HexFormat.of().parseHex(h)).putInt(0).putInt(raw.length);
  var crc=new CRC32C();crc.update(b.array(),0,b.position());b.putInt((int)crc.getValue());b.put(raw);
  Path f=dir.resolve("pack-"+CowNativeIndex.sha(b.array())+".bin");Files.write(f,b.array());return f;
 }
 static void exercise(ImmutableLocatorRows cache,Path root,CowNativeIndex.Ref ref,CowNativeIndex.Key key,String id,String absent)throws Exception{
  byte[] got=cache.select(root,ref,key,id);must(Arrays.equals(got,new byte[]{1,2,3}),"exact selected");
  got[0]=99;must(Arrays.equals(cache.select(root,ref,key,id),new byte[]{1,2,3}),"no mutable returned alias");
  must(cache.select(root,ref,key,absent)==null,"exact absent key in authenticated shard");
  for(int i=0;i<512;i++)must(Arrays.equals(cache.select(root,ref,key,id),new byte[]{1,2,3}),"repeat exact");
 }
 public static void main(String[] args)throws Exception{
  String family="stable-placements",id="abc";int shard=NativeShardCatalog.shard(family,id);var k=new CowNativeIndex.Key(family,shard);
  String absent=null;for(int i=0;i<100000;i++){String v="absent-"+i;if(NativeShardCatalog.shard(family,v)==shard){absent=v;break;}}
  must(absent!=null,"same shard missing key");var map=new TreeMap<String,byte[]>();map.put(id,new byte[]{1,2,3});
  byte[] raw=CowNativeIndex.encodeRows(map,k);String h=CowNativeIndex.sha(raw);var ref=new CowNativeIndex.Ref(k,raw.length,h);
  Path standalone=Files.createTempDirectory("locator-row-standalone"),packRoot=Files.createTempDirectory("locator-row-packed");
  Path object=CowNativeIndex.object(standalone,h);Files.createDirectories(object.getParent());Files.write(object,raw);
  Path pack=packed(packRoot,h,raw);byte[] packOriginal=Files.readAllBytes(pack);
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var cache=ImmutableLocatorRows.open()){
   must(cache!=null&&JournalHeapBudget.reservedBytesForTest()==before+ImmutableLocatorRows.CAP,"bounded independent lease");
   exercise(cache,standalone,ref,k,id,absent);exercise(cache,packRoot,ref,k,id,absent);
   must(cache.hits()>=1024&&cache.misses()==2,"actual selected cache hits");
   FileTime m=Files.getLastModifiedTime(object);byte[] bad=raw.clone();bad[bad.length-1]^=1;Thread.sleep(5);Files.write(object,bad);Files.setLastModifiedTime(object,m);reject(cache,standalone,ref,k,id);
   Files.write(object,raw);exercise(cache,standalone,ref,k,id,absent);
   Files.delete(object);reject(cache,standalone,ref,k,id);
   Path alias=standalone.resolve("alias.bin");Files.write(alias,raw);Files.createSymbolicLink(object,alias);reject(cache,standalone,ref,k,id);
   Files.delete(object);Files.write(object,raw);exercise(cache,standalone,ref,k,id,absent);
   FileTime pm=Files.getLastModifiedTime(pack);byte[] pb=packOriginal.clone();pb[pb.length-1]^=1;Thread.sleep(5);Files.write(pack,pb);Files.setLastModifiedTime(pack,pm);reject(cache,packRoot,ref,k,id);
   Files.write(pack,packOriginal);exercise(cache,packRoot,ref,k,id,absent);Files.delete(pack);reject(cache,packRoot,ref,k,id);
   must(cache.entries()<=128,"entry cap");
   System.out.printf("P121_IMMUTABLE_LOCATOR_CONTRACT_PASS hits=%d misses=%d exactNegative=true tamperMissingLink=true returnedCopies=true%n",cache.hits(),cache.misses());
  }
  must(JournalHeapBudget.reservedBytesForTest()==before,"retained lease released");
 }
}
