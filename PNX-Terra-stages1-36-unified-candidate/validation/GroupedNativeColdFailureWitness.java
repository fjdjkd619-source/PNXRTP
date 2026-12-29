package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Cold derived sync faults: constructor may not expose readiness, and exact
 * authoritative WAL must remain immutable. Then real recovery verifies all families. */
public final class GroupedNativeColdFailureWitness {
    public static void main(String[] args)throws Exception {
        var root=Files.createTempDirectory("native-cold-faults");
        var dir=Files.createDirectories(root.resolve("plugins/PNX-Terra/journal"));
        Files.writeString(root.resolve(".pnxterra-grouped-native-derived-fixture"),"pnxterra-grouped-native-derived-v1\n"+root.toRealPath()+"\n");
        Path wal=dir.resolve("fixture.wal");Map<String,String> rows;
        try(var journal=new PlacementJournal(wal)){
            journal.appendAnchorStarted(GroupedNativeJournalWitness.WORLD,GroupedNativeJournalWitness.ANCHOR);
            for(int i=0;i<64;i++)journal.appendPlacement(GroupedNativeJournalWitness.record(i));
            journal.appendAnchorCompleted(GroupedNativeJournalWitness.WORLD,GroupedNativeJournalWitness.ANCHOR);
            rows=GroupedNativeJournalWitness.rows(journal);
        }
        byte[] source=Files.readAllBytes(wal);
        System.setProperty(GroupedNativeJournalWitness.PROPERTY,"true");
        System.setProperty("pnxterra.testOnly.groupedNativeColdRecovery","true");
        for(String boundary:List.of("before","after")){
            System.setProperty("pnxterra.testOnly.coldNativeFailure",boundary);
            try(var rejected=new PlacementJournal(wal)){throw new AssertionError("constructor returned partial native index");}
            catch(IOException expected){if(!expected.getMessage().contains("injected"))throw expected;}
            finally{System.clearProperty("pnxterra.testOnly.coldNativeFailure");}
            if(!Arrays.equals(source,Files.readAllBytes(wal)))throw new AssertionError("cold fault changed WAL");
            try(var journal=new PlacementJournal(wal)){
                if(!GroupedNativeJournalWitness.rows(journal).equals(rows)||journal.lastSequence()!=66 ||
                        !journal.isAnchorCompleted(GroupedNativeJournalWitness.WORLD,GroupedNativeJournalWitness.ANCHOR))
                    throw new AssertionError("reconstruction mismatch "+boundary);
            }
            if(!Arrays.equals(source,Files.readAllBytes(wal)))throw new AssertionError("cold retry changed WAL");
        }
        System.out.println("GROUPED_NATIVE_COLD_FAILURE_PASS exactRows="+rows.size()+" faultBoundaries=2 intactWal=true");
    }
}
