package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.lang.reflect.*;import java.util.*;import java.util.concurrent.locks.ReentrantLock;
import static org.powernukkitx.terra.crosschunk.journal.TinyV2JournalContracts.*;
/** Real FileStore reservation exhaustion, no disk filling or quota overrides. */
public final class V2DiskQuotaContracts {
 static final long MIB=1024L*1024L,GIB=1024L*MIB;
 static void writeCandidate(PlacementJournal j, Path cp)throws Exception{
  Field h=PlacementJournal.class.getDeclaredField("history"), l=PlacementJournal.class.getDeclaredField("lock");h.setAccessible(true);l.setAccessible(true);
  Method m=PlacementJournal.class.getDeclaredMethod("writeCompressedCheckpointWithAdmission",Path.class,long.class,JournalEventSpool.class);m.setAccessible(true);
  var lock=(ReentrantLock)l.get(j);lock.lock();try{m.invoke(j,cp,j.lastSequence(),h.get(j));}catch(InvocationTargetException e){if(e.getCause() instanceof IOException io)throw io;throw e;}finally{lock.unlock();}
 }
 static void noTemps(Path cp)throws Exception{try(var files=Files.list(cp.getParent())){must(files.noneMatch(f->f.getFileName().toString().startsWith(cp.getFileName()+".payload-")||f.getFileName().toString().startsWith(cp.getFileName()+".tmp-")),"checkpoint residue");}}
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();var policy=identity();JournalCommittedDiskUsage.resetForTest();Path wal=create(root,"quota",policy),cp=suffix(wal,".checkpoint");
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
   String digest=populate(j);byte[] original=Files.readAllBytes(wal);var store=Files.getFileStore(wal);long total=store.getTotalSpace(),safe=Math.max(2*GIB,total/5);int cases=0;
   // Maintenance owner already holds reserved headroom; leave only one byte physical room.
   try(var maint=JournalMaintenanceGate.acquire(wal)){
    long room=store.getUsableSpace()-safe-JournalDiskBudget.reservedBytesForTest(wal);must(room>1,"fixture requires usable disk headroom");
    try(var full=JournalDiskBudget.reserveTransient(wal,room-1)){
     refuse(()->writeCandidate(j,cp));must(!Files.exists(cp)&&Arrays.equals(original,Files.readAllBytes(wal)),"physical refusal touched authority");noTemps(cp);cases++;
    }
   }
   // Committed J quota refusal after preparing the actual compressed payload.
   try(var maint=JournalMaintenanceGate.acquire(wal)){
    long committed=JournalCommittedDiskUsage.bytesForPath(wal);long maximum=JournalDiskBudget.calculateMaximumCommittedBytes(total,store.getUsableSpace(),committed,safe,1536*MIB);
    long quota=maximum-committed;must(quota>0,"fixture needs positive committed quota");
    try(var full=JournalDiskBudget.reserveCommitted(wal,quota)){
     refuse(()->writeCandidate(j,cp));must(!Files.exists(cp)&&Arrays.equals(original,Files.readAllBytes(wal)),"J quota refusal touched authority");noTemps(cp);cases++;
    }
   }
   j.compact();verify(j,digest,4);must(version(cp)==2&&Files.size(wal)==0,"retry failed after released quota");cases++;
   System.out.println("V2_DISK_QUOTA_CONTRACTS_PASS cases="+cases+" physical preparation and committed publication refusal, exact WAL preserved, no orphan temp, retry succeeds");
  }
 }
}
