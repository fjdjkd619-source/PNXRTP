package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;
import static org.powernukkitx.terra.crosschunk.journal.TinyV2JournalContracts.*;

/** Separate JVM abrupt stops at every authoritative publication/rotation boundary. */
public final class V2CrashContracts {
 public static void main(String[] args)throws Exception {
  var policy=identity();Path root=Path.of(args[1]).toAbsolutePath();String window=args[2];
  if(args[0].equals("crash")){
   Path wal=create(root,window,policy),cp=suffix(wal,".checkpoint");
   var j=PlacementJournal.openNewWorldImmutableBound(wal,policy);String digest=populate(j);
   Files.writeString(wal.resolveSibling("expected.txt"),digest,StandardOpenOption.CREATE_NEW);
   var snap=j.checkpointSnapshot();
   JournalCheckpoint.writeCompressedAtomically(cp,snap.lastSequence(),snap.events().size(),sink->{for(var e:snap.events())sink.accept(e);});
   if(!window.equals("checkpoint-only"))JournalCompactionMarker.writeAtomically(suffix(wal,".compact"),snap.lastSequence());
   if(window.equals("after-truncate"))try(var channel=FileChannel.open(wal,StandardOpenOption.WRITE)){channel.truncate(0);channel.force(true);}
   System.out.println("CRASH_WINDOW_READY "+window);System.out.flush();Runtime.getRuntime().halt(47);
  }
  Path wal=root.resolve(window).resolve(policy.worldKeySha256()+".pnxterra.wal");Path cp=suffix(wal,".checkpoint"),marker=suffix(wal,".compact");
  String expected=Files.readString(wal.resolveSibling("expected.txt"));
  byte[] receipt=Files.readAllBytes(suffix(wal,".generation-policy"));
  must(version(cp)==2,"v2 checkpoint");
  if(window.equals("checkpoint-only"))must(Files.size(wal)>0&&!Files.exists(marker),"pre-marker fixture");
  if(window.equals("after-marker"))must(Files.size(wal)>0&&Files.exists(marker),"post-marker fixture");
  if(window.equals("after-truncate"))must(Files.size(wal)==0&&Files.exists(marker),"post-truncate fixture");
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
   verify(j,expected,4);must(!Files.exists(marker),"marker remains");must(j.appendAnchorStarted(WORLD,TAIL)==5,"post-crash append");
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
   verify(j,expected,5);must(j.isAnchorStarted(WORLD,TAIL)&&Arrays.equals(receipt,Files.readAllBytes(suffix(wal,".generation-policy"))),"reopen tail/receipt");
  }
  System.out.println("V2_CRASH_WINDOW_PASS "+window);
 }
}
