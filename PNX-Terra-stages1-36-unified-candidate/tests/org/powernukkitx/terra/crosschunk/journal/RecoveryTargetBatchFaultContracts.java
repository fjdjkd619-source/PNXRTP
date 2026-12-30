package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import static org.powernukkitx.terra.crosschunk.journal.TinyV2JournalContracts.*;

public final class RecoveryTargetBatchFaultContracts {
    public static void main(String[] args)throws Exception{
        Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();
        JournalCommittedDiskUsage.resetForTest();
        var policy=identity();
        Path wal=create(root,"corrupt",policy), receipt=suffix(wal,".generation-policy");
        String digest;
        try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){digest=populate(j);}
        byte[] raw=Files.readAllBytes(wal), binding=Files.readAllBytes(receipt), corrupt=raw.clone();
        corrupt[corrupt.length-1]^=1; Files.write(wal,corrupt);
        refuse(()->{try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){throw new AssertionError("corrupt recovery opened");}});
        must(Arrays.equals(corrupt,Files.readAllBytes(wal))&&Arrays.equals(binding,Files.readAllBytes(receipt)),"authority changed");
        must(!Files.exists(suffix(wal,".indexes").resolve(".ready")),"corrupt recovery published");
        Files.write(wal,raw);
        try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){verify(j,digest,4);}
        must(Arrays.equals(raw,Files.readAllBytes(wal)),"retry modified authority");
        JournalCommittedDiskUsage.resetForTest();
        Path dir=Files.createDirectory(root.resolve("quota"));
        JournalCommittedDiskUsage.registerRoot(dir);
        try(var index=JournalShardedIndex.createUnpublished(dir)){
            try(var batch=new RecoveryTargetBatch(index)){
                batch.index(sha("fixture"),Set.of(new ChunkPos(-3,4)));
                var fs=Files.getFileStore(dir);long total=fs.getTotalSpace(),safe=Math.max(2L*1024*1024*1024,total/5);
                long committed=JournalCommittedDiskUsage.bytesForPath(dir);
                long quota=JournalDiskBudget.calculateMaximumCommittedBytes(total,fs.getUsableSpace(),committed,safe,1536L*1024*1024)-committed;
                must(quota>0,"positive real quota needed");
                try(var full=JournalDiskBudget.reserveCommitted(dir,quota)){
                    refuse(batch::flush);
                    must(!Files.exists(dir.resolve(".ready")),"quota refusal published tree");
                }
            }
            // A new batch on the still-private empty index succeeds after admission released.
            try(var batch=new RecoveryTargetBatch(index)){batch.index(sha("fixture"),Set.of(new ChunkPos(-3,4)));batch.flush();}
            try(var ready=index.publishRecoveredTree(JournalShardedIndex.RecoveryBarrierObserver.NONE)){
                must(new JournalTargetIndex(ready).count(new ChunkPos(-3,4))==1,"quota released retry failed");
            }
        }
        System.out.println("RECOVERY_TARGET_BATCH_FAULT_PASS complete CRC rejected, exact WAL receipt preserved, no publication, actual committed reservation refusal, retry exact");
    }
}
