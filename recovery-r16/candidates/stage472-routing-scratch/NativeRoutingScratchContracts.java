package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.charset.StandardCharsets;import java.security.*;import java.util.*;import java.util.concurrent.*;
public final class NativeRoutingScratchContracts {
 static int exact(String f,String key)throws Exception{
  var d=MessageDigest.getInstance("SHA-256");d.update(f.getBytes(StandardCharsets.UTF_8));d.update((byte)0);
  var h=d.digest(key.getBytes(StandardCharsets.UTF_8));return ((h[0]&255)<<4)|((h[1]&240)>>>4);
 }
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void one(long seed)throws Exception{
  var r=new Random(seed);var local=JournalShardedIndex.class.getDeclaredMethod("shardId",String.class,String.class);local.setAccessible(true);
  for(int i=0;i<16384;i++){
   String f="route_"+(i&31);int n=1+r.nextInt(128);var b=new StringBuilder();
   for(int j=0;j<n;j++)b.append((char)(i%3==0?r.nextInt(65536):32+r.nextInt(95)));
   String key=b.toString();int expected=exact(f,key);
   must(NativeRoutingScratch.route(f,key,true)==expected,"direct scratch parity");
   must(NativeShardCatalog.shard(f,key)==expected,"native catalog route parity");
   must(((Integer)local.invoke(null,f,key))==expected,"local journal route parity");
  }
  for(String k:List.of("x".repeat(4096),"é".repeat(2048),String.valueOf((char)0xd800),String.valueOf((char)0xdc00),"a"+(char)0+"b","")){
   must(NativeRoutingScratch.route("route",k,false)==exact("route",k),"boundary/unchecked parity");
   if(!k.isEmpty())must(NativeRoutingScratch.route("route",k,true)==exact("route",k),"boundary checked");
  }
  for(String k:List.of("","x".repeat(4097),"é".repeat(2049))){
   try{NativeRoutingScratch.route("route",k,true);throw new AssertionError("bad length accepted");}catch(IOException good){}
   must(NativeRoutingScratch.route("route","after",true)==exact("route","after"),"state not reset after reject");
  }
 }
 public static void main(String[]args)throws Exception{
  var pool=Executors.newFixedThreadPool(4);
  try{var tasks=new ArrayList<Future<?>>();for(int i=0;i<4;i++){final int n=i;tasks.add(pool.submit(()->{one(999+n);return null;}));}for(var f:tasks)f.get();}
  finally{pool.shutdownNow();}
  System.out.println("P121_ROUTING_SCRATCH_CONTRACT_PASS cases=65536 comparisons=196608 boundary=true concurrency=4");
 }
}
