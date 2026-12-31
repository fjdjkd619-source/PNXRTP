package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.*;import java.io.*;
public final class LocalSelectedContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void flag(boolean b){System.setProperty("pnxterra.fixture.localSelectedRow",Boolean.toString(b));}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("pnx-local-selected-");JournalCommittedDiskUsage.registerRoot(root);
  try(var idx=new JournalShardedIndex(root.resolve("index"))){
   String family="placements",one="root-key";Path shard=idx.shardPathForTest(family,one);
   List<String> keys=new ArrayList<>();keys.add(one);String missing=null;
   for(int n=0;n<200000&&keys.size()<24;n++){String k="key-"+n;if(idx.shardPathForTest(family,k).equals(shard))keys.add(k);}
   must(keys.size()==24,"same shard fixture");
   for(int n=200000;n<400000;n++){String k="absent-"+n;if(idx.shardPathForTest(family,k).equals(shard)){missing=k;break;}}
   must(missing!=null,"missing same shard");
   var values=new LinkedHashMap<String,byte[]>();
   for(int i=0;i<keys.size();i++){byte[] v=new byte[i%3==0?0:i%3==1?4096:16384];new SplittableRandom(i).nextBytes(v);values.put(keys.get(i),v);idx.put(family,keys.get(i),v);}
   for(String k:keys){flag(false);byte[] old=idx.get(family,k);flag(true);byte[] now=idx.get(family,k);must(Arrays.equals(old,now)&&Arrays.equals(now,values.get(k)),"exact selected");}
   for(String k:List.of(missing,"other-absent")){flag(false);var old=idx.get(family,k);flag(true);must(old==null&&idx.get(family,k)==null,"exact absent");}
   byte[] raw=Files.readAllBytes(shard);raw[raw.length-8]^=1;Files.write(shard,raw);
   for(boolean b:new boolean[]{false,true}){flag(b);try{idx.get(family,one);throw new AssertionError("CRC corruption accepted "+b);}catch(IOException expected){}}
   flag(true);System.out.println("P121_LOCAL_SELECTED_CONTRACTS keys=24 absence=2 nonselectedCorruption=2");
  }
 }
}
