package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

public final class PolicyBoundJournalTest {
    private static final String WORLD="fantasy|20261228|dimension=0",FOREIGN="other|20261228|dimension=0";
    private static final ChunkPos ANCHOR=new ChunkPos(0,0),TARGET=new ChunkPos(1,0);
    static void must(boolean condition,String reason){if(!condition)throw new AssertionError(reason);}
    static String hash(String value)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
    }
    static GenerationPolicyReceipt.Identity identity(String world,String pack)throws Exception{
        return new GenerationPolicyReceipt.Identity(hash(world),hash(pack),hash("addons"),hash("config"),hash("engine"));
    }
    static PlacementRecord record(String world){
        var key=new PlacementKey(world,20261228L,ANCHOR,"test:policy","test:cross_chunk",1,65,1,0,0);
        return new PlacementRecord(key,List.of(new BlockWrite(1,65,1,0,new byte[]{1}),new BlockWrite(17,66,1,0,new byte[]{2})));
    }
    @FunctionalInterface interface Operation{void run()throws Exception;}
    static void refuse(Operation op,String detail)throws Exception{
        boolean failed=false;try{op.run();}catch(IOException expected){failed=true;must(expected.getMessage()!=null,"missing failure detail");}
        must(failed,detail);
    }
    static void refuseContains(Operation op,String reason)throws Exception{
        boolean failed=false;try{op.run();}catch(IOException expected){
            failed=true;must(expected.getMessage().contains(reason),"unexpected refusal: "+expected);
        }
        must(failed,"expected refusal: "+reason);
    }
    static void unchanged(Path wal,byte[] before){try{must(Arrays.equals(before,Files.readAllBytes(wal)),"authoritative WAL altered");}catch(IOException e){throw new AssertionError(e);}}
    public static void main(String[] args)throws Exception{
        JournalCommittedDiskUsage.resetForTest();
        Path root=Files.createTempDirectory("policy-bound-journal"),good=Files.createDirectory(root.resolve("good"));
        var policy=identity(WORLD,"pack-a");Path wal=good.resolve(policy.worldKeySha256()+".pnxterra.wal");
        refuse(()->{try(var j=PlacementJournal.openPolicyBound(wal,policy)){throw new AssertionError("unbound journal opened "+j.path());}},"missing receipt accepted");
        must(!Files.exists(wal),"failed receipt check created WAL");
        must(GenerationPolicyReceipt.bind(wal,policy,true)==GenerationPolicyReceipt.Result.CREATED,"actual receipt publication");
        var receipt=wal.resolveSibling(wal.getFileName()+".generation-policy");
        byte[] receiptBytes=Files.readAllBytes(receipt),validWal;
        var valid=record(WORLD);
        try(var j=PlacementJournal.openPolicyBound(wal,policy)){
            byte[] pristine=Files.readAllBytes(wal);
            refuse(()->j.appendAnchorStarted(FOREIGN,ANCHOR),"foreign anchor start accepted");unchanged(wal,pristine);
            refuse(()->j.appendPlacement(record(FOREIGN)),"foreign placement accepted");unchanged(wal,pristine);
            refuse(()->j.appendPlacementGroupForTest(List.of(record(FOREIGN))),"foreign placement group accepted");unchanged(wal,pristine);
            must(j.appendAnchorStarted(WORLD,ANCHOR)==1,"actual start");
            must(j.appendPlacement(valid)==2,"actual placement");
            byte[] current=Files.readAllBytes(wal);
            refuse(()->j.appendAnchorCompleted(FOREIGN,ANCHOR),"foreign completion accepted");unchanged(wal,current);
            String digest=j.placementDigestFor(TARGET);
            refuse(()->j.appendChunkApplied(FOREIGN,TARGET,digest),"foreign applied receipt accepted");unchanged(wal,current);
            refuse(()->{try(var concurrent=PlacementJournal.openPolicyBound(wal,policy)){throw new AssertionError(concurrent.path());}},"second policy-bound journal opened");
            must(j.appendAnchorCompleted(WORLD,ANCHOR)==3,"actual complete");
            must(j.appendChunkApplied(WORLD,TARGET,digest)==4,"actual applied receipt");
            validWal=Files.readAllBytes(wal);
        }
        refuse(()->{try(var j=new PlacementJournal(wal)){throw new AssertionError(j.path());}},"legacy open accepted bound WAL");unchanged(wal,validWal);
        refuse(()->{try(var j=PlacementJournal.openPolicyBound(wal,identity(WORLD,"pack-b"))){throw new AssertionError(j.path());}},"changed pack identity accepted");unchanged(wal,validWal);
        try(var j=PlacementJournal.openPolicyBound(wal,policy)){
            must(j.isAnchorCompleted(WORLD,ANCHOR),"cold completion");
            must(j.placementsFor(TARGET).equals(List.of(valid)),"cold record");
            must(j.isChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET)),"cold acknowledgement");
        }
        unchanged(wal,validWal);must(Arrays.equals(receiptBytes,Files.readAllBytes(receipt)),"receipt changed");
        // Real checkpoint recovery uses the same event/world guard.
        try(var j=PlacementJournal.openPolicyBound(wal,policy)){j.compact();}
        Path checkpoint=wal.resolveSibling(wal.getFileName()+".checkpoint");
        must(Files.size(checkpoint)>0,"no actual checkpoint");
        byte[] compactWal=Files.readAllBytes(wal),compactBytes=Files.readAllBytes(checkpoint);
        try(var j=PlacementJournal.openPolicyBound(wal,policy)){
            must(j.placementsFor(TARGET).equals(List.of(valid))&&j.isChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET)),"bound checkpoint recovery");
        }
        unchanged(wal,compactWal);unchanged(checkpoint,compactBytes);
        must(Arrays.equals(receiptBytes,Files.readAllBytes(receipt)),"compaction altered receipt");
        // Explicit negative: a separately written legacy WAL containing a
        // foreign event paired with a byte-identical receipt is not accepted.
        JournalCommittedDiskUsage.resetForTest();
        Path wrong=Files.createDirectory(root.resolve("wrong")),foreignWal=wrong.resolve(wal.getFileName());
        try(var j=new PlacementJournal(foreignWal)){j.appendAnchorStarted(FOREIGN,ANCHOR);j.appendPlacement(record(FOREIGN));}
        byte[] foreignBytes=Files.readAllBytes(foreignWal);
        Files.copy(receipt,foreignWal.resolveSibling(foreignWal.getFileName()+".generation-policy"));
        refuseContains(()->{try(var j=PlacementJournal.openPolicyBound(foreignWal,policy)){throw new AssertionError(j.path());}},"world key hash differs");unchanged(foreignWal,foreignBytes);
        // Same foreign event in an authoritative checkpoint must also refuse.
        JournalCommittedDiskUsage.resetForTest();
        Path wrongCheckpointDir=Files.createDirectory(root.resolve("wrong-checkpoint")),foreignCheckpointWal=wrongCheckpointDir.resolve(wal.getFileName());
        try(var j=new PlacementJournal(foreignCheckpointWal)){j.appendAnchorStarted(FOREIGN,ANCHOR);j.appendPlacement(record(FOREIGN));j.compact();}
        Path foreignCheckpoint=foreignCheckpointWal.resolveSibling(foreignCheckpointWal.getFileName()+".checkpoint");
        byte[] foreignCompactWal=Files.readAllBytes(foreignCheckpointWal),foreignCheckpointBytes=Files.readAllBytes(foreignCheckpoint);
        Files.copy(receipt,foreignCheckpointWal.resolveSibling(foreignCheckpointWal.getFileName()+".generation-policy"));
        refuseContains(()->{try(var j=PlacementJournal.openPolicyBound(foreignCheckpointWal,policy)){throw new AssertionError(j.path());}},"world key hash differs");
        unchanged(foreignCheckpointWal,foreignCompactWal);unchanged(foreignCheckpoint,foreignCheckpointBytes);
        // Existing unbound WAL may not be automatically migrated or stamped.
        JournalCommittedDiskUsage.resetForTest();
        Path unboundDir=Files.createDirectory(root.resolve("legacy")),unbound=unboundDir.resolve(wal.getFileName());
        try(var j=new PlacementJournal(unbound)){j.appendAnchorStarted(WORLD,ANCHOR);}
        byte[] unboundBytes=Files.readAllBytes(unbound);
        refuse(()->GenerationPolicyReceipt.bind(unbound,policy,true),"unbound legacy migration accepted");unchanged(unbound,unboundBytes);
        refuse(()->{try(var j=PlacementJournal.openPolicyBound(unbound,policy)){throw new AssertionError(j.path());}},"unbound old WAL accepted");unchanged(unbound,unboundBytes);
        Path wrongNamed=good.resolve(hash(FOREIGN)+".pnxterra.wal");
        Files.copy(receipt,wrongNamed.resolveSibling(wrongNamed.getFileName()+".generation-policy"));
        refuse(()->{try(var j=PlacementJournal.openPolicyBound(wrongNamed,policy)){throw new AssertionError(j.path());}},"receipt on wrong filename accepted");
        must(!Files.exists(wrongNamed),"foreign name open created WAL");
        System.out.println("POLICY_BOUND_JOURNAL_PASS exact receipt + exclusive lock + world hash on live, WAL and checkpoint recovery; legacy/mismatch/foreign refuse without WAL mutation");
    }
}
