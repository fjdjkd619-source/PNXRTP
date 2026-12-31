package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.util.*;

public final class AsciiSelectedPageContracts{
 private static final String HA="a".repeat(64),HB="0123456789abcdef".repeat(4);
 private record Row(String family,int shard,long bytes,String sha){}
 private static Row row(String f,int s,long n,String h){return new Row(f,s,n,h);}
 private static CowNativeIndex.Key key(String f,int s){return new CowNativeIndex.Key(f,s);}
 private static void must(boolean yes,String message){if(!yes)throw new AssertionError(message);}
 private static byte[] page(int bucket,List<Row> rows)throws IOException{
  var raw=new ByteArrayOutputStream();try(var out=new DataOutputStream(raw)){
   out.writeInt(CowNativeIndex.PAGE);out.writeInt(1);out.writeInt(bucket);out.writeInt(rows.size());
   for(Row r:rows){out.writeUTF(r.family());out.writeInt(r.shard());out.writeLong(r.bytes());out.writeUTF(r.sha());}
  }return raw.toByteArray();
 }
 private static CowNativeIndex.Ref same(byte[] raw,int bucket,CowNativeIndex.Key wanted)throws IOException{
  CowNativeIndex.Ref expected=CowNativeIndex.selectedPageRefDecoded(raw,bucket,wanted);
  var got=CowNativeIndex.selectedPageRefRaw(raw,bucket,wanted);
  must(Objects.equals(expected,got),"fast page differs from exact old parser");return got;
 }
 private static void bad(byte[] raw,int bucket,CowNativeIndex.Key wanted)throws IOException{
  IOException expected;
  try{CowNativeIndex.selectedPageRefDecoded(raw,bucket,wanted);throw new AssertionError("bad fixture accepted by original");}
  catch(IOException x){expected=x;}
  try{CowNativeIndex.selectedPageRefRaw(raw,bucket,wanted);throw new AssertionError("bad page accepted by candidate");}
  catch(IOException x){must(x.getClass()==expected.getClass()&&Objects.equals(x.getMessage(),expected.getMessage()),"failure differs from original");}
 }
 private static byte[] overlong(int bucket)throws IOException{
  var raw=new ByteArrayOutputStream();try(var out=new DataOutputStream(raw)){
   out.writeInt(CowNativeIndex.PAGE);out.writeInt(1);out.writeInt(bucket);out.writeInt(1);
   // Original DataInputStream.readUTF decodes overlong two-byte ASCII 'a'.
   out.writeShort(2);out.writeByte(0xc1);out.writeByte(0xa1);
   out.writeInt(bucket);out.writeLong(20L);out.writeUTF(HA);
  }return raw.toByteArray();
 }
 public static void main(String[] args)throws Exception{
  var rows=List.of(row("a",255,20,HA),row("a",511,21,HB),row("a-",255,32,HB),row("a0",4095,CowNativeIndex.MAX_SHARD,HA),row("aa",255,33,HA),row("z",255,34,HB));
  byte[] raw=page(255,rows);
  for(var r:rows)must(same(raw,255,key(r.family(),r.shard())).equals(new CowNativeIndex.Ref(key(r.family(),r.shard()),r.bytes(),r.sha())),"exact selected ref");
  must(same(raw,255,key("a",767))==null&&same(raw,255,key("aaa",255))==null&&same(raw,255,key("zz",255))==null&&same(raw,255,null)==null,"exact misses");
  byte[] mut=raw.clone();mut[0]^=1;bad(mut,255,key("a",255));
  mut=raw.clone();mut[7]=2;bad(mut,255,key("a",255));
  bad(raw,0,key("a",255));
  mut=Arrays.copyOf(raw,raw.length+1);bad(mut,255,key("a",255));
  for(int n=0;n<raw.length;n++)bad(Arrays.copyOf(raw,n),255,key("a",255));
  bad(page(255,List.of()),255,key("a",255));
  bad(page(255,List.of(row("a",255,20,HA),row("a",255,20,HB))),255,key("a",255));
  bad(page(255,List.of(row("a",511,20,HA),row("a",255,20,HB))),255,key("a",255));
  bad(page(255,List.of(row("b",255,20,HA),row("a",255,20,HB))),255,key("a",255));
  for(int s:new int[]{-1,0,4096,Integer.MAX_VALUE,Integer.MIN_VALUE})bad(page(255,List.of(row("a",s,20,HA))),255,key("a",255));
  for(long n:new long[]{-1,19,CowNativeIndex.MAX_SHARD+1,Long.MAX_VALUE})bad(page(255,List.of(row("a",255,n,HA))),255,key("a",255));
  for(String f:new String[]{"","A","9a","a"+ "z".repeat(32),"aé",("a"+(char)0)})bad(page(255,List.of(row(f,255,20,HA))),255,key("a",255));
  for(String h:new String[]{"",HA.substring(1),HA+"a","A"+HA.substring(1),"g"+HA.substring(1),"é"+HA.substring(1)})bad(page(255,List.of(row("a",255,20,h))),255,key("a",255));
  mut=page(255,List.of(row("a",255,20,HA)));mut[18]=(byte)0x80;bad(mut,255,key("a",255));
  must(same(overlong(255),255,key("a",255)).equals(new CowNativeIndex.Ref(key("a",255),20L,HA)),"preserve accepted overlong modified UTF");
  var random=new Random(598L);long cases=0;
  for(int bucket=0;bucket<256;bucket++){
   var sorted=new TreeMap<CowNativeIndex.Key,Row>();
   for(int i=0;i<32;i++){
    String f="f"+Integer.toString(random.nextInt(16),36)+(i%2==0?"":"_-");
    int shard=bucket+256*random.nextInt(16);var r=row(f,shard,20L+random.nextInt(65536),(i%2==0?HA:HB));sorted.put(key(f,shard),r);
   }
   raw=page(bucket,new ArrayList<>(sorted.values()));
   for(var r:sorted.values()){must(same(raw,bucket,key(r.family(),r.shard())).equals(new CowNativeIndex.Ref(key(r.family(),r.shard()),r.bytes(),r.sha())),"random exact ref");cases++;}
   must(same(raw,bucket,key("z",bucket))==null,"random exact miss");cases++;
  }
  System.out.println("P121_ASCII_SELECTED_PAGE_CONTRACT_PASS cases="+cases+" exact successes, failures, MUTF fallback");
 }
}
