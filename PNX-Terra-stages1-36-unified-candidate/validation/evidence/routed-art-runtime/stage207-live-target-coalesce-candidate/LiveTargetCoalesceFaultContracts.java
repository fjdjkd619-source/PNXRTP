package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import static org.powernukkitx.terra.crosschunk.journal.LiveTargetCoalesceContracts.*;

public final class LiveTargetCoalesceFaultContracts {
 static void refuse(Checked test)throws Exception{try{test.run();throw new AssertionError("incorrectly accepted");}catch(IOException expected){}}
 interface Checked{void run()throws Exception;}
 public static void main(String[] args)throws Exception{
    Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();JournalCommittedDiskUsage.resetForTest();
    var policy=new GenerationPolicyReceipt.Identity(sha(WORLD),sha("pack"),sha("addons"),sha("config"),sha("engine"));
    Path wal=root.resolve(policy.worldKeySha256()+".pnxterra.wal"),receipt=wal.resolveSibling(wal.getFileName()+".generation-policy");
    must(GenerationPolicyReceipt.bind(wal,policy,true)==GenerationPolicyReceipt.Result.CREATED,"bind");
    List<PlacementRecord> group=new ArrayList<>();for(int i=0;i<32;i++)group.add(record(i));
    byte[] durable,binding=Files.readAllBytes(receipt);
    try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
        j.appendAnchorStarted(WORLD,A);
        byte[] prefix=Files.readAllBytes(wal);
        // Actual committed reservation refusal retains original WAL/no group.
        var fs=Files.getFileStore(wal);long total=fs.getTotalSpace(),safe=Math.max(2L*1024*1024*1024,total/5);
        long committed=JournalCommittedDiskUsage.bytesForPath(wal);
        long quota=JournalDiskBudget.calculateMaximumCommittedBytes(total,fs.getUsableSpace(),committed,safe,1536L*1024*1024)-committed;
        try(var full=JournalDiskBudget.reserveCommitted(wal,quota)){
            refuse(()->j.appendPlacementGroupForTest(group));
            must(Arrays.equals(prefix,Files.readAllBytes(wal))&&j.lastSequence()==1,"preflight refusal changed authority");
        }
        // Real private derived file fault AFTER group WAL force, when appendEncoded
        // writes the first event to the spool. Do not change the authoritative WAL.
        var st=PlacementJournal.class.getDeclaredField("placementStore");st.setAccessible(true);
        var index=(JournalShardedIndex)st.get(j);
        Path path=index.shardPathForTest("target-directory","-2:0");
        var hf=PlacementJournal.class.getDeclaredField("history");hf.setAccessible(true);
        var history=(JournalEventSpool)hf.get(j);
        var of=JournalEventSpool.class.getDeclaredField("output");of.setAccessible(true);
        var original=(DataOutputStream)of.get(history);
        of.set(history,new DataOutputStream(new FilterOutputStream(original){
            boolean injected;
            void inject()throws IOException{if(!injected){injected=true;Files.createDirectories(path.getParent());Files.write(path,new byte[]{1,2,3},StandardOpenOption.CREATE_NEW);}}
            @Override public void write(int a)throws IOException{inject();out.write(a);}
            @Override public void write(byte[] a,int o,int l)throws IOException{inject();out.write(a,o,l);}
        }));
        refuse(()->j.appendPlacementGroupForTest(group));
        try{j.lastSequence();throw new AssertionError("poisoned journal readable");}catch(IllegalStateException expected){}
        must(Files.exists(path),"derived fault not injected");
        durable=Files.readAllBytes(wal);
        must(durable.length>prefix.length&&Arrays.equals(prefix,Arrays.copyOf(durable,prefix.length)),"durable forced group missing");
    }
    try(var j=PlacementJournal.openNewWorldImmutableBound(wal,policy)){
        must(j.lastSequence()==33,"recovery lost group");
        for(int x:new int[]{-2,0,1})must(j.placementsFor(new ChunkPos(x,0)).size()==32,"missing links");
        var seq=j.appendPlacementGroupForTest(group);must(seq.getFirst()==2&&seq.getLast()==33,"retry duplicate");
        must(Arrays.equals(durable,Files.readAllBytes(wal))&&Arrays.equals(binding,Files.readAllBytes(receipt)),"authority changed");
    }
    System.out.println("LIVE_TARGET_COALESCE_FAULT_PASS exact quota refusal, real post-force derived failure poisons, all32 recovered and retry idempotent");
 }
}
