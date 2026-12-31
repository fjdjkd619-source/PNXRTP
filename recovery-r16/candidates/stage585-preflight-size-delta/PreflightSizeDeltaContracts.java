package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
import java.nio.charset.StandardCharsets;
final class PreflightSizeDeltaContracts{
 public static void main(String[] args)throws Exception{
  var rng=new Random(20261231);var a=new TreeMap<String,byte[]>();var b=new TreeMap<String,byte[]>();long size=0;
  for(int i=0;i<50000;i++){
   String key="k"+rng.nextInt(400)+(i%7==0?"\u0410":"");
   byte[] v=new byte[rng.nextInt(128)];rng.nextBytes(v);boolean absent=rng.nextBoolean();
   size=JournalShardedIndex.applySizedMutation(a,size,new JournalShardedIndex.Mutation("test",key,v,absent));
   if(absent)b.putIfAbsent(key,v);else b.put(key,v);
   long check=0;for(var row:b.entrySet())check+=8L+row.getKey().getBytes(StandardCharsets.UTF_8).length+row.getValue().length;
   if(check!=size||!a.keySet().equals(b.keySet()))throw new AssertionError("delta step "+i);
   for(var e:b.entrySet())if(!Arrays.equals(e.getValue(),a.get(e.getKey())))throw new AssertionError("row content");
  }
  System.out.println("P121_PREFLIGHT_SIZE_DELTA_CONTRACT randomized=50000 identical=true");
 }
}
