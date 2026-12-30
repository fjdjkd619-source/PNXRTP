package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;
public final class TinyV2JournalContracts {
 static final String WORLD="world|20261228|dimension=0";static final ChunkPos A=new ChunkPos(0,0),T=new ChunkPos(1,0),TAIL=new ChunkPos(2,-3);
 interface Checked{void run()throws Exception;}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static void refuse(Checked x)throws Exception{try{x.run();throw new AssertionError("incorrect journal accepted");}catch(IOException expected){}}
 static String sha(String v)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(v.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 static GenerationPolicyReceipt.Identity identity()throws Exception{return new GenerationPolicyReceipt.Identity(sha(WORLD),sha("fixture-pack"),sha("fixture-addons"),sha("fixture-config"),sha("fixture-engine"));}
 static Path create(Path root,String name,GenerationPolicyReceipt.Identity policy)throws Exception {Path d=Files.createDirectory(root.resolve(name)),w=d.resolve(policy.worldKeySha256()+".pnxterra.wal");must(GenerationPolicyReceipt.bind(w,policy,true)==GenerationPolicyReceipt.Result.CREATED,"bind");return w;}
 static Path suffix(Path p,String s){return p.resolveSibling(p.getFileName()+s);}
 static int version(Path checkpoint)throws Exception{try(var in=new DataInputStream(Files.newInputStream(checkpoint))){must(in.readInt()==0x50584350,"magic");return in.readInt();}}
 static String populate(PlacementJournal j)throws Exception {var key=new PlacementKey(WORLD,20261228L,A,"test:policy","test:cross_chunk",1,65,1,0,0);var record=new PlacementRecord(key,List.of(new BlockWrite(1,65,1,0,new byte[]{1}),new BlockWrite(17,66,1,0,new byte[]{2})));must(j.appendAnchorStarted(WORLD,A)==1,"start");must(j.appendPlacement(record)==2,"placement");must(j.appendAnchorCompleted(WORLD,A)==3,"complete");String digest=j.placementDigestFor(T);must(j.appendChunkApplied(WORLD,T,digest)==4,"ACK");return digest;}
 static void verify(PlacementJournal j,String digest,long seq)throws Exception{must(j.lastSequence()==seq&&j.isAnchorCompleted(WORLD,A)&&j.isChunkApplied(WORLD,T,digest)&&j.placementDigestFor(T).equals(digest),"recovered semantics");}
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath().normalize();var policy=identity();int n=0;
  JournalCommittedDiskUsage.resetForTest();Path w=create(root,"ordinary-bound",policy),cp=suffix(w,".checkpoint"),receipt=suffix(w,".generation-policy");byte[] receiptBytes=Files.readAllBytes(receipt);String digest;
  try(var j=PlacementJournal.openNewWorldImmutableBound(w,policy)){digest=populate(j);j.compact();must(version(cp)==2&&Files.size(w)==0&&!Files.exists(suffix(w,".compact")),"native compressed compaction");verify(j,digest,4);n++;must(j.appendAnchorStarted(WORLD,TAIL)==5,"append after compaction");n++;}
  try(var j=PlacementJournal.openNewWorldImmutableBound(w,policy)){verify(j,digest,5);must(j.isAnchorStarted(WORLD,TAIL)&&Arrays.equals(receiptBytes,Files.readAllBytes(receipt)),"v2 checkpoint + tail recovery");n++;}
  JournalCommittedDiskUsage.resetForTest();Path crash=create(root,"marker-window",policy),ccp=suffix(crash,".checkpoint"),marker=suffix(crash,".compact");String dg;
  try(var j=PlacementJournal.openNewWorldImmutableBound(crash,policy)){dg=populate(j);var snap=j.checkpointSnapshot();JournalCheckpoint.writeCompressedAtomically(ccp,snap.lastSequence(),snap.events().size(),sink->{for(var e:snap.events())sink.accept(e);});JournalCompactionMarker.writeAtomically(marker,snap.lastSequence());must(Files.size(crash)>0,"pretruncate crash fixture");}
  try(var j=PlacementJournal.openNewWorldImmutableBound(crash,policy)){verify(j,dg,4);must(Files.size(crash)==0&&!Files.exists(marker),"marker recovery did not finish truncate");n++;}
  JournalCommittedDiskUsage.resetForTest();Path bad=create(root,"corrupt-v2-marker",policy),bcp=suffix(bad,".checkpoint"),bm=suffix(bad,".compact");
  try(var j=PlacementJournal.openNewWorldImmutableBound(bad,policy)){populate(j);var snap=j.checkpointSnapshot();JournalCheckpoint.writeCompressedAtomically(bcp,snap.lastSequence(),snap.events().size(),sink->{for(var e:snap.events())sink.accept(e);});JournalCompactionMarker.writeAtomically(bm,snap.lastSequence());}
  byte[] original=Files.readAllBytes(bad),corrupt=Files.readAllBytes(bcp);corrupt[corrupt.length-1]^=1;Files.write(bcp,corrupt);
  refuse(()->{try(var j=PlacementJournal.openNewWorldImmutableBound(bad,policy)){throw new AssertionError("opened corrupt");}});must(Arrays.equals(original,Files.readAllBytes(bad))&&Files.exists(bm),"corrupt compressed checkpoint truncated WAL");n++;
  JournalCommittedDiskUsage.resetForTest();Path old=create(root,"historical-bound",policy);
  try(var j=PlacementJournal.openPolicyBound(old,policy)){String d=populate(j);j.compact();must(version(suffix(old,".checkpoint"))==1,"historical policy upgraded without authorization");verify(j,d,4);n++;}
  JournalCommittedDiskUsage.resetForTest();Path legacy=Files.createDirectory(root.resolve("legacy")).resolve("world.wal");
  try(var j=new PlacementJournal(legacy)){String d=populate(j);j.compact();must(version(suffix(legacy,".checkpoint"))==1,"legacy writer changed");verify(j,d,4);n++;}
  System.out.println("ACTUAL_COMPRESSED_BOUND_JOURNAL_CONTRACT_PASS cases="+n+" real file admission, compact, checkpoint+tail recovery, marker window recovery, corrupt v2 preserves WAL, v1 legacy preserved");
 }
}
