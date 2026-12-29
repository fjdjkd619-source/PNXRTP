package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.*;
import java.util.Arrays;

/** Actual private native DB owned-family upper bound, not a production backend.
 * Demonstrates small reads under tight reservations and possible visibility of
 * a large row when sync succeeded but publication faulted. */
public final class NativeOwnedWarmReadBoundContract {
    static void must(boolean pass,String label){if(!pass)throw new AssertionError(label);}
    public static void main(String[] args)throws Exception{
        must(Boolean.getBoolean("pnxterra.testOnly.groupedNativeOwnedReadWeight"),"explicit diagnostic flag");
        var root=Files.createDirectory(Path.of(args[0]));JournalCommittedDiskUsage.registerRoot(root);
        var index=Files.createDirectory(root.resolve("index"));
        try(var db=new FixtureGroupedLevelDbDerivedIndex(index)){
            byte[] tiny=new byte[]{1,2,3};db.put("completed-anchors","a",tiny);
            long avail=JournalHeapBudget.availableBytesForTest(),remaining=2L*1024*1024;
            must(avail>128L*1024*1024+remaining,"test must demonstrate old reservation would fail");
            try(var pressure=JournalHeapBudget.reserve(avail-remaining)){
                must(Arrays.equals(tiny,db.get("completed-anchors","a")),"tiny owned row");
                must(db.get("completed-anchors","missing")==null,"missing owned row");
                must(db.get("placements","missing")==null,"unpopulated family must reserve bounded overhead");
            }
            byte[] uncertain=new byte[512*1024];uncertain[0]=42;uncertain[uncertain.length-1]=99;
            System.setProperty("pnxterra.testOnly.fixtureBatchFailure","after");
            try{db.put("placements","uncertain",uncertain);throw new AssertionError("injected post-sync failure absent");}
            catch(IOException expected){must(expected.getMessage().contains("after derived batch sync"),"wrong failure boundary");}
            finally{System.clearProperty("pnxterra.testOnly.fixtureBatchFailure");}
            must(Arrays.equals(uncertain,db.get("placements","uncertain")),"possibly visible row exceeds stale bound");
        }
        must(JournalHeapBudget.reservedBytesForTest()==0,"heap reservation leaked");
        System.out.println("NATIVE_OWNED_WARM_READ_BOUND_CONTRACT_PASS tiny/missing/unpopulated under 2MiB, uncertain 512KiB visible, no lease leak");
    }
}
