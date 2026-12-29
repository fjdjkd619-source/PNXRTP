package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** The buffered read variant must preserve real CRC, truncation and torn-tail evidence contracts. */
public final class BufferedNativeColdReadWitness {
    public static void main(String[] args)throws Exception{
        var root=Files.createTempDirectory("buffered-v8-read");
        var dir=Files.createDirectories(root.resolve("plugins/PNX-Terra/journal"));
        Files.writeString(root.resolve(".pnxterra-grouped-native-derived-fixture"),"pnxterra-grouped-native-derived-v1\n"+root.toRealPath()+"\n");
        Path good=dir.resolve("good.wal");
        try(var j=new PlacementJournal(good)){
            j.appendAnchorStarted(GroupedNativeJournalWitness.WORLD,GroupedNativeJournalWitness.ANCHOR);
            for(int i=0;i<64;i++)j.appendPlacement(GroupedNativeJournalWitness.record(i));
            j.appendAnchorCompleted(GroupedNativeJournalWitness.WORLD,GroupedNativeJournalWitness.ANCHOR);
        }
        byte[] source=Files.readAllBytes(good);
        System.setProperty(GroupedNativeJournalWitness.PROPERTY,"true");
        System.setProperty("pnxterra.testOnly.groupedNativeColdRecovery","true");
        System.setProperty("pnxterra.testOnly.groupedNativeColdPlan","true");
        System.setProperty("pnxterra.testOnly.bufferedNativeColdRead","true");
        Path torn=dir.resolve("torn.wal");Files.write(torn,source);Files.write(torn,new byte[]{0x50,0x58,0x4a},StandardOpenOption.APPEND);
        try(var j=new PlacementJournal(torn)){
            require(j.lastSequence()==66&&j.isAnchorCompleted(GroupedNativeJournalWitness.WORLD,GroupedNativeJournalWitness.ANCHOR),"torn recovery state");
            require(j.stats().recoveredTailBytes()==3,"torn evidence count");
        }
        require(Arrays.equals(source,Files.readAllBytes(torn)),"torn prefix changed");
        Path corrupt=dir.resolve("corrupt.wal");byte[] bad=source.clone();bad[bad.length-1]^=1;Files.write(corrupt,bad);
        try(var j=new PlacementJournal(corrupt)){throw new AssertionError("corrupt complete frame accepted");}
        catch(IOException expected){require(expected.getMessage().contains("CRC32C mismatch"),"wrong corruption failure "+expected);}
        require(Arrays.equals(bad,Files.readAllBytes(corrupt)),"corrupt WAL modified");
        try(var j=new PlacementJournal(good)){require(j.lastSequence()==66,"clean cold recovery");}
        require(Arrays.equals(source,Files.readAllBytes(good)),"good WAL modified");
        System.out.println("BUFFERED_NATIVE_COLD_READ_PASS good=66 completeCRCRejected=1 tailBytes=3 exactPrefix=true");
    }
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
}
