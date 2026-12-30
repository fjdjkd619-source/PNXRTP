package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.util.*;
import static org.powernukkitx.terra.crosschunk.journal.TinyV2JournalContracts.*;
public final class V2RotationResidueContracts {
 static final String NONCE="d98ba552-15a4-4a63-bb37-7808c2c14a7c";
 public static void main(String[] args)throws Exception{
  var policy=identity();Path root=Path.of(args[1]).toAbsolutePath();
  if(args[0].equals("crash")){
   Path wal=create(root,"residue",policy),cp=suffix(wal,".checkpoint");
   var j=PlacementJournal.openNewWorldImmutableBound(wal,policy);String digest=populate(j);
   Files.writeString(wal.resolveSibling("expected.txt"),digest,StandardOpenOption.CREATE_NEW);
   var snap=j.checkpointSnapshot();
   // Actual prepared v2 payload, abandoned before publish/close. Other two are partial
   // output fixtures; no authoritative checkpoint or compaction marker has been published.
   long logical=12;for(var e:snap.events()){var b=new ByteArrayOutputStream();try(var d=new DataOutputStream(b)){JournalCheckpoint.writeEvent(d,e);}logical+=b.size();}
   var prepared=JournalCheckpoint.prepareCompressedPayload(cp,snap.lastSequence(),snap.events().size(),sink->{for(var e:snap.events())sink.accept(e);},logical);
   Files.writeString(suffix(cp,".tmp-"+NONCE),"incomplete checkpoint");Files.writeString(suffix(wal,".compact.tmp-"+NONCE),"incomplete marker");
   Files.writeString(suffix(cp,".payload-not-our-uuid"),"unrelated");
   Files.writeString(wal.resolveSibling("other.pnxterra.wal.checkpoint.tmp-"+NONCE),"sibling");
   must(prepared.fileBytes()>0&&Files.size(wal)>0&&!Files.exists(cp),"pre-publication fixture");
   System.out.println("V2_RESIDUE_CRASH_READY");System.out.flush();Runtime.getRuntime().halt(48);
  }
  Path wal=root.resolve("residue").resolve(policy.worldKeySha256()+".pnxterra.wal"),cp=suffix(wal,".checkpoint"),marker=suffix(wal,".compact");
  String expected=Files.readString(wal.resolveSibling("expected.txt"));byte[] original=Files.readAllBytes(wal);
  Path link=suffix(cp,".payload-"+NONCE);Files.createSymbolicLink(link,wal.getFileName());
  refuse(()->{try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){throw new AssertionError("recognized symbolic link accepted");}});
  must(Files.isSymbolicLink(link)&&Arrays.equals(original,Files.readAllBytes(wal))&&Files.exists(suffix(cp,".tmp-"+NONCE)),"refusal changed input");Files.delete(link);
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
   verify(j,expected,4);must(Arrays.equals(original,Files.readAllBytes(wal))&&!Files.exists(cp)&&!Files.exists(marker),"residue gained authority");
   try(var paths=Files.list(wal.getParent())){must(paths.noneMatch(p->p.getFileName().toString().matches(java.util.regex.Pattern.quote(cp.getFileName().toString())+"\\.(payload|tmp)-[0-9a-f-]{36}")||p.equals(suffix(wal,".compact.tmp-"+NONCE))),"owned residue remains");}
   must(Files.exists(suffix(cp,".payload-not-our-uuid"))&&Files.exists(wal.resolveSibling("other.pnxterra.wal.checkpoint.tmp-"+NONCE)),"unrelated names removed");
   j.compact();verify(j,expected,4);must(version(cp)==2&&Files.size(wal)==0,"compact after cleanup");
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){verify(j,expected,4);}
  System.out.println("V2_ROTATION_RESIDUE_PASS abrupt prepared payload + partial outputs, foreign names preserved, symlink fail-closed, v2 recovery");
 }
}
