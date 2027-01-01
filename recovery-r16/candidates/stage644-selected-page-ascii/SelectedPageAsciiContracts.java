package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.CRC32C;

final class SelectedPageAsciiContracts {
 static final int BUCKET=1;
 static final String HASH="abcdef0123456789".repeat(4);
 record Row(String family,int shard,long bytes,String sha){}
 interface Action{void run()throws Exception;}
 static void req(boolean ok,String what){if(!ok)throw new AssertionError(what);}
 static void refuses(Action a,String what)throws Exception{
  try{a.run();throw new AssertionError("admitted "+what);}catch(IOException expected){}
 }
 static byte[] encode(List<Row> rows,int count,int bucket,boolean trailing)throws IOException{
  var bytes=new ByteArrayOutputStream();
  try(var out=new DataOutputStream(bytes)){
   out.writeInt(CowNativeIndex.PAGE);out.writeInt(1);out.writeInt(bucket);out.writeInt(count);
   for(var r:rows){out.writeUTF(r.family());out.writeInt(r.shard());out.writeLong(r.bytes());out.writeUTF(r.sha());}
   if(trailing)out.writeByte(0);
  }return bytes.toByteArray();
 }
 static byte[] modified(boolean malformed)throws IOException{
  var bytes=new ByteArrayOutputStream();
  try(var out=new DataOutputStream(bytes)){
   out.writeInt(CowNativeIndex.PAGE);out.writeInt(1);out.writeInt(BUCKET);out.writeInt(2);
   out.writeUTF("a");out.writeInt(1);out.writeLong(20);out.writeUTF(HASH);
   // Valid overlong modified UTF encoding of 'b' (or malformed continuation).
   out.writeShort(2);out.writeByte(0xc1);out.writeByte(malformed?0x22:0xa2);
   out.writeInt(1);out.writeLong(21);out.writeUTF(HASH);
  }return bytes.toByteArray();
 }
 static void exact(byte[] raw,CowNativeIndex.Key wanted)throws IOException{
  CowNativeIndex.Ref expected=CowNativeIndex.selectedPageDecoded(raw,BUCKET,wanted);
  req(Objects.equals(expected,SelectedPageAscii.candidateContract(raw,BUCKET,wanted)),"complete decoded/candidate page match");
 }
 static void bad(byte[] raw,String what)throws Exception{
  var wanted=new CowNativeIndex.Key("a",1);
  refuses(()->CowNativeIndex.selectedPageDecoded(raw,BUCKET,wanted),"legacy "+what);
  refuses(()->SelectedPageAscii.candidateContract(raw,BUCKET,wanted),"candidate "+what);
 }
 static byte[] pack(byte[] raw,String sha){
  int offset=PackedCowObjects.HEADER+PackedCowObjects.ENTRY+4;
  ByteBuffer b=ByteBuffer.allocate(offset+raw.length);
  b.putInt(PackedCowObjects.MAGIC).putInt(1).putInt(1).putInt(PackedCowObjects.ENTRY).putInt(raw.length);
  b.put(HexFormat.of().parseHex(sha)).putInt(0).putInt(raw.length);
  CRC32C crc=new CRC32C();crc.update(b.array(),0,b.position());b.putInt((int)crc.getValue());b.put(raw);
  return b.array();
 }
 static void actual(byte[] raw,CowNativeIndex.Key wanted)throws Exception{
  String h=CowNativeIndex.sha(raw);Path dir=Files.createTempDirectory("stage644-page"),root=dir.resolve("direct"),object=CowNativeIndex.object(root,h);
  Files.createDirectories(object.getParent());Files.write(object,raw);
  var expected=CowNativeIndex.selectedPageDecoded(raw,BUCKET,wanted);
  req(Objects.equals(expected,CowNativeIndex.selectedPageRef(root,h,BUCKET,wanted)),"actual directly read page");
  byte[] damaged=raw.clone();damaged[damaged.length-1]^=1;Files.write(object,damaged);
  refuses(()->CowNativeIndex.selectedPageRef(root,h,BUCKET,wanted),"actual direct hash corrupt");
  Files.write(object,raw);req(Objects.equals(expected,CowNativeIndex.selectedPageRef(root,h,BUCKET,wanted)),"actual restore");
  Path packed=dir.resolve("packedRoot");Files.createDirectories(PackedCowObjects.dir(packed));
  byte[] bytes=pack(raw,h);Path file=PackedCowObjects.dir(packed).resolve("pack-"+PackedCowObjects.sha(bytes)+".bin");Files.write(file,bytes);
  req(Objects.equals(expected,CowNativeIndex.selectedPageRef(packed,h,BUCKET,wanted)),"actual selected packed page");
  byte[] corrupt=bytes.clone();corrupt[corrupt.length-1]^=1;Files.write(file,corrupt);
  refuses(()->CowNativeIndex.selectedPageRef(packed,h,BUCKET,wanted),"actual packed payload hash");
  Files.write(file,bytes);req(Objects.equals(expected,CowNativeIndex.selectedPageRef(packed,h,BUCKET,wanted)),"actual packed restore");
  byte[] large=new byte[CowNativeIndex.MAX_PAGE+1];String lh=CowNativeIndex.sha(large);Path lp=CowNativeIndex.object(root,lh);
  Files.createDirectories(lp.getParent());Files.write(lp,large);
  refuses(()->CowNativeIndex.selectedPageRef(root,lh,BUCKET,wanted),"actual page length bound");
 }
 public static void main(String[] args)throws Exception{
  var wanted=new CowNativeIndex.Key("a",1);var absent=new CowNativeIndex.Key("nonexistent",1);
  var rows=List.of(new Row("a",1,20,HASH),new Row("a",257,CowNativeIndex.MAX_SHARD,HASH),
    new Row("a-0",1,22,HASH),new Row("a_0",1,21,HASH),new Row("b",1,24,HASH));
  byte[] valid=encode(rows,rows.size(),BUCKET,false);
  for(var r:rows)exact(valid,new CowNativeIndex.Key(r.family(),r.shard()));
  exact(valid,absent);exact(valid,null);req(SelectedPageAscii.candidateContract(valid,BUCKET,absent)==null,"missing exact");
  actual(valid,wanted);
  byte[] utf=modified(false);exact(utf,new CowNativeIndex.Key("b",1));exact(utf,wanted);
  req(SelectedPageAscii.candidateContract(utf,BUCKET,new CowNativeIndex.Key("b",1))!=null,"modified UTF accepted unchanged");
  bad(modified(true),"invalid modified UTF");
  var a=rows.get(0);
  bad(encode(List.of(a,a),2,BUCKET,false),"duplicate");
  bad(encode(List.of(rows.get(1),a),2,BUCKET,false),"descending same family shard");
  bad(encode(List.of(rows.get(4),a),2,BUCKET,false),"descending family");
  bad(encode(List.of(a),1,BUCKET,true),"trailing");
  bad(encode(List.of(a),1,2,false),"wrong bucket header");
  bad(encode(List.of(),0,BUCKET,false),"zero count");
  bad(encode(List.of(),65537,BUCKET,false),"oversized count");
  bad(encode(List.of(new Row("a",-1,20,HASH)),1,BUCKET,false),"negative shard");
  bad(encode(List.of(new Row("a",4096,20,HASH)),1,BUCKET,false),"shard limit");
  bad(encode(List.of(new Row("a",2,20,HASH)),1,BUCKET,false),"shard route");
  bad(encode(List.of(new Row("a",1,19,HASH)),1,BUCKET,false),"minimum row length");
  bad(encode(List.of(new Row("a",1,CowNativeIndex.MAX_SHARD+1,HASH)),1,BUCKET,false),"maximum row length");
  bad(encode(List.of(new Row("A",1,20,HASH)),1,BUCKET,false),"family uppercase");
  bad(encode(List.of(new Row("a".repeat(33),1,20,HASH)),1,BUCKET,false),"family length");
  bad(encode(List.of(new Row("a",1,20,HASH.toUpperCase(Locale.ROOT))),1,BUCKET,false),"hash case");
  bad(encode(List.of(a,new Row("b",1,20,"0".repeat(63))),2,BUCKET,false),"malformed row after matched target");
  for(int n=0;n<valid.length;n++)bad(Arrays.copyOf(valid,n),"truncation "+n);
  var max=new ArrayList<Row>();for(int i=0;i<65536;i++)max.add(new Row("a"+String.format(Locale.ROOT,"%05d",i),1,20,HASH));
  byte[] maxRaw=encode(max,max.size(),BUCKET,false);req(maxRaw.length<=CowNativeIndex.MAX_PAGE,"maximum page fixture");
  exact(maxRaw,new CowNativeIndex.Key("a65535",1));exact(maxRaw,absent);
  var random=new Random(644);
  for(int i=0;i<500;i++){
   var randomRows=new ArrayList<Row>();int n=1+random.nextInt(64);
   for(int j=0;j<n;j++)randomRows.add(new Row("b"+String.format(Locale.ROOT,"%03d",j),BUCKET+256*random.nextInt(16),20+random.nextInt(4000),HASH));
   byte[] raw=encode(randomRows,n,BUCKET,false);var row=randomRows.get(random.nextInt(n));exact(raw,new CowNativeIndex.Key(row.family(),row.shard()));exact(raw,absent);
  }
  var executor=Executors.newFixedThreadPool(4);
  try{
   var futures=new ArrayList<Future<Void>>();
   for(int thread=0;thread<4;thread++)futures.add(executor.submit(()->{for(int j=0;j<500;j++){exact(valid,wanted);exact(valid,absent);}return null;}));
   for(var f:futures)f.get();
  }finally{executor.shutdownNow();}
  System.out.println("P121_SELECTED_PAGE_ASCII_CONTRACT exact=true nativeDirect=true nativePacked=true modifiedUTF=true malformed=true maxRows=65536 concurrent=4000 enabled="+SelectedPageAscii.ENABLED);
 }
}
