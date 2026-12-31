package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.nio.channels.*;import java.nio.file.*;import java.nio.file.attribute.FileTime;import java.nio.charset.StandardCharsets;import java.util.*;
public final class LocatorBloomContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static String id(int n){return SealedRegionalWal.hex(SealedRegionalWal.digest().digest(("fixture-"+n).getBytes(StandardCharsets.UTF_8)));}
 public static void main(String[]args)throws Exception{
  must(CowNativeIndex.BLOOM,"enable test filter");var many=new TreeSet<String>();for(int n=0;n<256;n++)many.add(id(n));
  byte[] f=LocatorBloom.build(many);must(f!=null&&Arrays.equals(f,LocatorBloom.build(many)),"deterministic bloom");
  for(String k:many)must(LocatorBloom.might(f,k),"no false negative");
  int negative=0;for(int n=256;n<2304;n++)if(!LocatorBloom.might(f,id(n)))negative++;must(negative>1500,"useful bounded negative proof");
  must(LocatorBloom.build(List.of("not-native-id"))==null&&LocatorBloom.might(f,"not-native-id"),"unknown key native fallback");
  Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath().normalize();String present=id(0);
  int shard=NativeShardCatalog.shard("stable-locators",present);var key=new CowNativeIndex.Key("stable-locators",shard);
  var rows=new TreeMap<String,byte[]>();rows.put(present,new byte[]{10,20,30});
  var identity=new CowNativeIndex.Identity("bloom-fixture","1".repeat(64),1,"2".repeat(64));
  var trust=CowNativeIndex.buildRows(Map.of(key,rows),root,identity);var opened=CowNativeIndex.open(root,trust);
  var ref=CowNativeIndex.loadPage(root,opened.pages().get(shard&255),shard&255).get(key);
  must(ref.filter()!=null&&Arrays.equals(ref.filter(),LocatorBloom.build(rows.keySet())),"v2 page exact roundtrip");
  int n=1;String absent;do{absent=id(n++);must(n<1_000_000,"same-shard search");}while(NativeShardCatalog.shard("stable-locators",absent)!=shard||LocatorBloom.might(ref.filter(),absent));
  must(Arrays.equals(CowNativeIndex.get(root,opened,key.family(),present),new byte[]{10,20,30}),"true positive exact native row");
  must(CowNativeIndex.get(root,opened,key.family(),absent)==null,"proved absent");
  byte[] bad=ref.filter();Arrays.fill(bad,(byte)0);try{LocatorBloomProof.verify(root,ref,bad);throw new AssertionError("false filter accepted");}catch(java.io.IOException expected){}
  must(CowNativeIndex.get(root,opened,key.family(),absent)==null,"proof reestablished");
  Path object=CowNativeIndex.object(root,ref.sha());FileTime mt=Files.getLastModifiedTime(object);byte previous;
  try(var c=FileChannel.open(object,StandardOpenOption.READ,StandardOpenOption.WRITE)){var b=ByteBuffer.allocate(1);must(c.read(b,0)==1,"read original");previous=b.array()[0];c.write(ByteBuffer.wrap(new byte[]{(byte)(previous^1)}),0);c.force(true);}
  Files.setLastModifiedTime(object,mt);
  try{CowNativeIndex.get(root,opened,key.family(),absent);throw new AssertionError("same mtime corruption hidden");}catch(java.io.IOException expected){}
  finally{try(var c=FileChannel.open(object,StandardOpenOption.WRITE)){c.write(ByteBuffer.wrap(new byte[]{previous}),0);c.force(true);}Files.setLastModifiedTime(object,mt);}
  must(CowNativeIndex.get(root,opened,key.family(),absent)==null,"restored exact proof");
  var legacy=new TreeMap<CowNativeIndex.Key,CowNativeIndex.Ref>();legacy.put(key,new CowNativeIndex.Ref(key,ref.bytes(),ref.sha()));
  String h=CowNativeIndex.page(root,shard&255,legacy);must(CowNativeIndex.loadPage(root,h,shard&255).get(key).filter()==null,"v1 fallback format");
  System.out.printf("P121_LOCATOR_BLOOM_CONTRACT_PASS known=%d absentRejected=%d exactRow=true restoredMtimeCorruptionRejected=true v1Fallback=true%n",many.size(),negative);
 }
}
