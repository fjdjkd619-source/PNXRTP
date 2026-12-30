package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;

public final class LiveTargetCoalesceContracts {
 static final String WORLD="world|42|dimension=0";static final ChunkPos A=new ChunkPos(0,0);
 static String sha(String v)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(v.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 static String fileSha(Path p)throws Exception{try(var input=Files.newInputStream(p)){var md=MessageDigest.getInstance("SHA-256");input.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));return HexFormat.of().formatHex(md.digest());}}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static PlacementRecord record(int i){return new PlacementRecord(new PlacementKey(WORLD,42,A,"test","group",0,70,0,0,i),List.of(
  new BlockWrite(-17,70+i%100,0,0,new byte[]{1}),new BlockWrite(0,70+i%100,0,0,new byte[]{2}),new BlockWrite(17,70+i%100,0,0,new byte[]{3})));}
 static Map<String,String> tree(Path dir)throws Exception{var result=new TreeMap<String,String>();try(var files=Files.walk(dir)){for(Path p:files.filter(Files::isRegularFile).toList())result.put(dir.relativize(p).toString(),fileSha(p));}return result;}
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();JournalCommittedDiskUsage.resetForTest();
  var policy=new GenerationPolicyReceipt.Identity(sha(WORLD),sha("pack"),sha("addons"),sha("config"),sha("engine"));
  Path wal=root.resolve(policy.worldKeySha256()+".pnxterra.wal"),receipt=wal.resolveSibling(wal.getFileName()+".generation-policy");
  must(GenerationPolicyReceipt.bind(wal,policy,true)==GenerationPolicyReceipt.Result.CREATED,"bind");
  long begin=System.nanoTime(); Map<ChunkPos,String> digests=new TreeMap<>();
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
   j.appendAnchorStarted(WORLD,A);
   for(int base=0;base<512;base+=32){var group=new ArrayList<PlacementRecord>();for(int i=base;i<base+32;i++)group.add(record(i));
    var seq=j.appendPlacementGroupForTest(group);must(seq.size()==32&&seq.getFirst()==base+2&&seq.getLast()==base+33,"group sequence");
    must(j.appendPlacementGroupForTest(List.of(record(base),record(base))).equals(List.of((long)base+2,(long)base+2)),"duplicate");
   }
   j.appendAnchorCompleted(WORLD,A);
   for(int x:new int[]{-2,0,1}){ChunkPos p=new ChunkPos(x,0);must(j.placementsFor(p).size()==512,"target link count");digests.put(p,j.placementDigestFor(p));}
   System.out.println("LIVE_SECONDS="+((System.nanoTime()-begin)/1e9));
   System.out.println("WAL="+fileSha(wal));System.out.println("RECEIPT="+fileSha(receipt));
   for(var e:digests.entrySet())System.out.println("TARGET="+e.getKey()+" "+e.getValue());
   for(var e:tree(wal.resolveSibling(wal.getFileName()+".indexes")).entrySet())System.out.println("INDEX="+e.getKey()+" "+e.getValue());
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){must(j.lastSequence()==514&&j.isAnchorCompleted(WORLD,A),"cold sequence");for(var e:digests.entrySet())must(j.placementsFor(e.getKey()).size()==512&&j.placementDigestFor(e.getKey()).equals(e.getValue()),"cold digest");}
  System.out.println("LIVE_TARGET_COALESCE_CONTRACT_PASS");
 }
}
