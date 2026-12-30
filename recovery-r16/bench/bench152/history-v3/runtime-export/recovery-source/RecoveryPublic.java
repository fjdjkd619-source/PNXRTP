package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/**
 * Public constructor only. Handshakes isolate constructor wall/RSS/IO from validation.
 * Internal index inspection is read-only and occurs only AFTER CONSTRUCTOR_DONE.
 */
public final class RecoveryPublic {
    static void signal(BufferedReader control,String expected)throws IOException{
        if(!expected.equals(control.readLine()))throw new IOException("Expected control "+expected);
    }
    public static void main(String[] args)throws Exception{
        Path wal=Path.of(args[0]),expectedPath=Path.of(args[1]),knownPath=Path.of(args[2]),out=Path.of(args[3]);
        Properties expected=new Properties();
        try(var input=Files.newInputStream(expectedPath)){expected.load(input);}
        BufferedReader control=new BufferedReader(new InputStreamReader(System.in));
        System.out.println("CONSTRUCTOR_READY");System.out.flush();signal(control,"GO");
        long begin=System.nanoTime();
        PlacementJournal journal=new PlacementJournal(wal);
        long elapsed=System.nanoTime()-begin;
        var original=journal.stats();
        System.out.println("CONSTRUCTOR_DONE\t"+elapsed+"\t"+original);System.out.flush();
        signal(control,"VALIDATE");
        long indexed[] = {0};
        try(journal){
            for(String name:List.of("walBytes","eventCount","placementCount","startedAnchorCount",
                    "completedAnchorCount","appliedChunkCount","lastSequence")){
                long actual=((Number)original.getClass().getMethod(name).invoke(original)).longValue();
                long wanted=Long.parseLong(expected.getProperty("stats."+name));
                if(actual!=wanted)throw new AssertionError("Recovered stats differ: "+name+" "+actual+" != "+wanted);
            }
            if(original.recoveredTailBytes()!=0)throw new AssertionError("Torn tail on clean primary");
            String world=expected.getProperty("worldKey");
            for(int[] target:new int[][]{{0,0},{2,2},{-3,-3}}){
                ChunkPos position=new ChunkPos(target[0],target[1]);
                String digest=journal.placementDigestFor(position);
                if(!digest.equals(expected.getProperty("digest."+target[0]+"."+target[1])))
                    throw new AssertionError("Canonical digest mismatch "+position);
                if(!journal.isChunkApplied(world,position,digest))
                    throw new AssertionError("Durable applied ack missing "+position);
            }
            // One index entry/payload at a time; no events(), checkpointSnapshot() or global List.
            var field=PlacementJournal.class.getDeclaredField("placementStore");field.setAccessible(true);
            JournalShardedIndex store=(JournalShardedIndex)field.get(journal);
            try(var dump=new PrintWriter(Files.newBufferedWriter(out.resolve("backend-identities.tsv")))){
                store.forEach("placements",(id,raw)->{
                    JournalEvent event=PlacementJournal.decode(raw);
                    if(!(event instanceof JournalEvent.PlacementCommitted p)
                            ||!id.equals(p.record().key().stableId()))
                        throw new IOException("Backend placement identity mismatch");
                    try{dump.println(id+"\t"+PrimaryIdentityAudit.canonicalHash(event));}
                    catch(Exception error){throw new IOException(error);}
                    indexed[0]++;
                });
                if(dump.checkError())throw new IOException("Backend identity output failed");
            }
            if(indexed[0]!=original.placementCount())throw new AssertionError("Backend identity count mismatch");
            var known=JournalCheckpoint.read(knownPath); // one diagnostic record, not full history
            if(known.events().size()!=1||!(known.events().get(0) instanceof JournalEvent.PlacementCommitted event))
                throw new AssertionError("Known diagnostic record is not a singleton");
            if(!event.record().key().stableId().equals(expected.getProperty("knownPlacementId")))
                throw new AssertionError("Known identity mismatch");
            long previousBytes=Files.size(wal),previousSequence=journal.lastSequence();
            long sequence=journal.appendPlacement(event.record());
            if(sequence!=event.sequence()||journal.lastSequence()!=previousSequence
                    ||Files.size(wal)!=previousBytes||!original.equals(journal.stats()))
                throw new AssertionError("Idempotent known append mutated journal");
        }
        System.out.println("VALIDATION_DONE");System.out.flush();
        Files.writeString(out.resolve("official-recovery-validation.json"),
            "{\"public_constructor\":true,\"constructor_nanos\":"+elapsed
            +",\"stats_match_pre_stop\":true,\"canonical_digests_and_acks_match\":3"
            +",\"backend_identity_count\":"+indexed[0]
            +",\"idempotent_append_no_sequence_wal_or_stats_growth\":true,\"close_completed\":true}\n");
    }
}
