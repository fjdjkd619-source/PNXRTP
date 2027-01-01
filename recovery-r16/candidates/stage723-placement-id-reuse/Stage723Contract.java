package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.security.MessageDigest;

/** Small actual bound journal path, including ordered duplicate, pre-force collision and cold retry.
 * BlockWrite bytes here are journal fixture payloads, not terrain-rendering evidence. */
public final class Stage723Contract {
    static String sha(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));}
    static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
    static PlacementRecord record(String w,int i,int value){
        return new PlacementRecord(new PlacementKey(w,999,new ChunkPos(0,0),"feature.é","structure.森",i,65,0,0,i),
            List.of(new BlockWrite(i,65,0,0,new byte[]{(byte)value}),new BlockWrite(16+i,66,1,0,new byte[]{(byte)(value+1)})));
    }
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]).toAbsolutePath().normalize();Files.createDirectory(dir);
        String world="stage723-test-world";
        Path wal=dir.resolve(sha(world)+".pnxterra.wal");
        var identity=new GenerationPolicyReceipt.Identity(sha(world),sha("pack"),sha("addons"),sha("config"),sha("engine"));
        GenerationPolicyReceipt.bind(wal,identity,true);
        ChunkPos anchor=new ChunkPos(0,0),neighbor=new ChunkPos(1,0);
        ArrayList<PlacementRecord> records=new ArrayList<>();
        for(int i=0;i<16;i++)records.add(record(world,i,10+i));
        List<PlacementRecord> first=List.of(records.get(0),records.get(1),records.get(0));
        List<PlacementRecord> rest=List.copyOf(records.subList(2,records.size()));
        String a,b;long finalSeq;
        // Exact fresh real bound journal uses same appendPlacementGroupForTest and WAL force.
        try(PlacementJournal j=PlacementJournal.openNewWorldImmutableBound(wal,identity)){
            need(j.appendAnchorStarted(world,anchor)==1,"start sequence");
            need(j.appendPlacementGroupForTest(first).equals(List.of(2L,3L,2L)),"group duplicate order");
            List<Long> expected=new ArrayList<>();for(long i=4;i<=17;i++)expected.add(i);
            need(j.appendPlacementGroupForTest(rest).equals(expected),"fresh group sequence");
            long old=j.lastSequence(),bytes=Files.size(wal);
            need(j.appendPlacementGroupForTest(first).equals(List.of(2L,3L,2L)),"retry sequence");
            boolean refused=false;
            try{j.appendPlacementGroupForTest(List.of(records.get(0),record(world,0,99)));}
            catch(java.io.IOException collision){refused=collision.getMessage().contains("collision");}
            need(refused&&j.lastSequence()==old&&Files.size(wal)==bytes,"collision before WAL mutation");
            need(j.appendAnchorCompleted(world,anchor)==18,"complete sequence");
            a=j.placementDigestFor(anchor);b=j.placementDigestFor(neighbor);
            need(j.appendChunkApplied(world,anchor,a)==19&&j.appendChunkApplied(world,neighbor,b)==20,"ACK sequence");
            need(j.placementsFor(anchor).size()==16&&j.placementsFor(neighbor).size()==16,"target count");
            finalSeq=j.lastSequence();need(finalSeq==20,"last sequence");
        }
        byte[] before=Files.readAllBytes(wal);
        // Cold actual native journal, not a reconstruction; no repeated effects.
        try(PlacementJournal j=PlacementJournal.openNewWorldImmutableBound(wal,identity)){
            need(j.lastSequence()==finalSeq&&j.isAnchorCompleted(world,anchor),"cold sequence/completion");
            need(j.placementDigestFor(anchor).equals(a)&&j.placementDigestFor(neighbor).equals(b),"cold projected digests");
            need(j.appliedDigestFor(world,anchor).orElseThrow().equals(a)&&j.appliedDigestFor(world,neighbor).orElseThrow().equals(b),"cold ACK");
            need(j.placementsFor(anchor).size()==16&&j.placementsFor(neighbor).size()==16,"cold target count");
            need(j.appendPlacementGroupForTest(first).equals(List.of(2L,3L,2L)),"cold retry sequence");
            need(j.appendChunkApplied(world,anchor,a)==19&&j.appendChunkApplied(world,neighbor,b)==20,"cold ACK retry");
            need(j.lastSequence()==finalSeq,"no extra cold WAL sequence");
        }
        need(Arrays.equals(before,Files.readAllBytes(wal)),"cold WAL bytes changed");
        // Exercise real helper fallback on impossible malformed prepared list separately.
        String correct=records.getFirst().key().stableId();
        need(Stage723PlacementIdReuse.resolve(records.getFirst(),List.of()).equals(correct),"empty helper fallback");
        need(Stage723PlacementIdReuse.resolve(records.getFirst(),List.of(new JournalShardedIndex.Mutation("entity-owners","x",new byte[]{1},true))).equals(correct),"wrong-family helper fallback");
        System.out.println("P121_STAGE723_CONTRACT placements=16 ack=2 coldExact=true duplicateExact=true preWalCollisionRefused=true fallbackExact=true walSHA="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(before)));
    }
}
