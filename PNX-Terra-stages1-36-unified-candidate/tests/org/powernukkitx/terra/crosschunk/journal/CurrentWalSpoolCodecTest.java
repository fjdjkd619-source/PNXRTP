package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.CRC32C;

/** Byte-level fixture for all current event kinds and typed intents. Also runnable
 * against the previous adapter to capture an independent legacy writer golden. */
public final class CurrentWalSpoolCodecTest {
    public static void main(String[] args) throws Exception {
        Path dir=Files.createTempDirectory("current-wal-spool-codec");
        Path wal=dir.resolve("fixture.wal");
        String world="мир/幻想|seed=77";
        ChunkPos anchor=new ChunkPos(-2,3), target=new ChunkPos(-1,3);
        PlacementKey key=new PlacementKey(world,77L,anchor,"terra:oak","terra:ancient_oak",-31,68,49,2,9L);
        byte[] maxState=new byte[65_536];Arrays.fill(maxState,(byte)0xab);
        byte[] maxIntent=new byte[1_048_576];Arrays.fill(maxIntent,(byte)0xca);
        EntitySpawnIntent spawn=new EntitySpawnIntent(EntitySpawnIntent.deterministicUuid(key.stableId(),0),
                "minecraft:villager",-15.5,69.0,50.25,90.0f,-15.0f,new byte[0]);
        PlacementRecord placement=new PlacementRecord(key,
                List.of(new BlockWrite(-31,68,49,0,maxState),new BlockWrite(-15,68,49,1,new byte[]{3})),
                List.of(new BlockEntityIntent(-31,68,49,"minecraft:chest",maxIntent)),
                List.of(new PhysicsIntent(-31,68,49,true),new PhysicsIntent(-15,68,49,false)),List.of(spawn));
        PlacementKey key2=new PlacementKey(world,77L,anchor,"terra:oak","terra:flower",-31,69,50,0,10L);
        PlacementRecord placement2=new PlacementRecord(key2,List.of(new BlockWrite(-31,69,50,0,new byte[]{9})));
        List<JournalEvent> expected;
        String digest;
        byte[] originalWal,originalSpool;
        try(PlacementJournal journal=new PlacementJournal(wal)) {
            require(journal.appendAnchorStarted(world,anchor)==1,"start sequence");
            require(journal.appendPlacement(placement)==2,"placement sequence");
            require(journal.appendPlacement(placement2)==3,"second sequence");
            require(journal.appendPlacement(placement)==2,"idempotent placement");
            require(journal.appendAnchorCompleted(world,anchor)==4,"complete sequence");
            digest=journal.placementDigestFor(target);
            require(journal.appendChunkApplied(world,target,digest)==5,"ACK sequence");
            require(journal.appendChunkApplied(world,target,digest)==5,"duplicate ACK");
            expected=List.of(new JournalEvent.AnchorStarted(1,world,anchor),
                new JournalEvent.PlacementCommitted(2,placement),new JournalEvent.PlacementCommitted(3,placement2),
                new JournalEvent.AnchorCompleted(4,world,anchor),new JournalEvent.ChunkApplied(5,world,target,digest));
            var field=PlacementJournal.class.getDeclaredField("history");field.setAccessible(true);
            var history=(JournalEventSpool)field.get(journal);
            var pathField=JournalEventSpool.class.getDeclaredField("path");pathField.setAccessible(true);
            originalWal=Files.readAllBytes(wal);originalSpool=Files.readAllBytes((Path)pathField.get(history));
            verifyExactWalSpool(originalWal,originalSpool,expected);
            var restored=new ArrayList<JournalEvent>();history.forEach(restored::add);
            require(restored.equals(expected),"history decode changed an intent");
        }
        try(PlacementJournal recovered=new PlacementJournal(wal)) {
            require(recovered.lastSequence()==5,"reopen sequence");
            require(recovered.placementsFor(anchor).containsAll(List.of(placement,placement2)),"reopen placement");
            require(recovered.isAnchorCompleted(world,anchor),"reopen complete");
            require(recovered.isChunkApplied(world,target,digest),"reopen ACK");
            require(Arrays.equals(originalWal,Files.readAllBytes(wal)),"reopen changed WAL");
            recovered.compact();
        }
        try(PlacementJournal recovered=new PlacementJournal(wal)) {
            require(recovered.lastSequence()==5,"checkpoint sequence");
            require(recovered.placementsFor(anchor).containsAll(List.of(placement,placement2)),"checkpoint placement");
            require(recovered.isChunkApplied(world,target,digest),"checkpoint ACK");
        }
        require(hash(originalWal).equals("48ab2496b9b857e4c250de3aabf3bf34ea3cba053dd2ab25367740896f397c8f"),"legacy v4 WAL changed");
        require(hash(originalSpool).equals("84a54fbc2369f348dcb74b9a3ff310aab5af567443516ed0d5c27f7e4e14b50e"),"legacy spool changed");
        System.out.printf("CURRENT_WAL_SPOOL_CODEC_PASS frames=5 wal=%s spool=%s bytes=%d/%d%n",
                hash(originalWal),hash(originalSpool),originalWal.length,originalSpool.length);
        verifyFailureAfterDurability(dir.resolve("fault-io.wal"),false);
        verifyFailureAfterDurability(dir.resolve("fault-error.wal"),true);
        System.out.println("CURRENT_WAL_SPOOL_FAILURE_PASS io=1 error=1 recovered=2");
    }
    private static void verifyFailureAfterDurability(Path wal,boolean error)throws Exception {
        ChunkPos anchor=new ChunkPos(5,6);
        List<JournalEvent> expected=List.of(new JournalEvent.AnchorStarted(1,"fault-world",anchor));
        byte[] retained;
        try(PlacementJournal journal=new PlacementJournal(wal)) {
            var field=PlacementJournal.class.getDeclaredField("history");field.setAccessible(true);
            var history=(JournalEventSpool)field.get(journal);
            var outputField=JournalEventSpool.class.getDeclaredField("output");outputField.setAccessible(true);
            var original=(DataOutputStream)outputField.get(history);
            outputField.set(history,new DataOutputStream(new FilterOutputStream(original) {
                @Override public void write(int value)throws IOException { fail(); }
                @Override public void write(byte[] value,int offset,int length)throws IOException { fail(); }
                private void fail()throws IOException {
                    if(error)throw new AssertionError("injected post-WAL spool Error");
                    throw new IOException("injected post-WAL spool IOException");
                }
            }));
            boolean threw=false;
            try { journal.appendAnchorStarted("fault-world",anchor); }
            catch(IOException expectedFailure) { require(!error,"unexpected IOException");threw=true; }
            catch(AssertionError expectedFailure) { require(error&&expectedFailure.getMessage().contains("injected"),"unexpected Error");threw=true; }
            require(threw,"spool fault not propagated");
            retained=Files.readAllBytes(wal);
            require(retained.length>12,"fault happened before a durable frame");
            boolean refused=false;
            try { journal.lastSequence(); } catch(IllegalStateException expectedFailure) { refused=true; }
            require(refused,"durable WAL/spool mismatch allowed stale journal read");
        }
        try(PlacementJournal recovered=new PlacementJournal(wal)) {
            require(recovered.events().equals(expected),"failed spool did not recover exact authoritative event");
            require(recovered.lastSequence()==1&&recovered.isAnchorStarted("fault-world",anchor),"recovery identity");
            require(Arrays.equals(retained,Files.readAllBytes(wal)),"recovery modified intact WAL");
            require(recovered.appendAnchorStarted("fault-world",anchor)==1,"recovery idempotence");
        }
    }

    private static void verifyExactWalSpool(byte[] wal,byte[] spool,List<JournalEvent> expected)throws Exception {
        try(var w=new DataInputStream(new ByteArrayInputStream(wal));
            var s=new DataInputStream(new ByteArrayInputStream(spool))) {
            for(JournalEvent event:expected) {
                require(w.readInt()==0x50584A31,"WAL magic");
                int length=w.readInt();byte[] frame=w.readNBytes(length);require(frame.length==length&&frame[0]==4,"WAL frame");
                CRC32C crc=new CRC32C();crc.update(frame);require((int)crc.getValue()==w.readInt(),"WAL CRC");
                require(PlacementJournal.decode(frame).equals(event),"WAL decoded event");
                int n=s.readInt();byte[] payload=s.readNBytes(n);require(n==length-1&&payload.length==n,"spool frame");
                require(Arrays.equals(payload,Arrays.copyOfRange(frame,1,frame.length)),"same event payload");
                crc.reset();crc.update(payload);require((int)crc.getValue()==s.readInt(),"spool CRC");
                var reference=new ByteArrayOutputStream();
                try(var out=new DataOutputStream(reference)){JournalCheckpoint.writeEvent(out,event);}
                require(Arrays.equals(reference.toByteArray(),payload),"checkpoint encoding parity");
            }
            require(w.read()==-1&&s.read()==-1,"extra WAL or spool bytes");
        }
    }
    private static String hash(byte[] bytes)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));}
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
