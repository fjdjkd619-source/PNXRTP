package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** Actual native-derived overlay contract: matching bound group cold replay,
 * and an otherwise structurally valid legacy WAL containing a foreign placement
 * after a correct-world start. Must reject in the optimized cold decode path,
 * before any authoritative WAL or receipt change. Disposable roots only. */
public final class BoundNativeRecoveryWitness {
    static final String WORLD="world|20261228|dimension=0", FOREIGN="foreign|20261228|dimension=0";
    static final ChunkPos ANCHOR=new ChunkPos(0,0),TARGET=new ChunkPos(1,0);
    static String hash(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));}
    static void must(boolean c,String message){if(!c)throw new AssertionError(message);}
    static PlacementRecord record(String world,int index){
        var key=new PlacementKey(world,20261228,ANCHOR,"fixture:bound-native","fixture:cold",1,65,1,0,index);
        return new PlacementRecord(key,List.of(new BlockWrite(17+index,65,1,0,new byte[]{(byte)(index+1)})));
    }
    static Path fixture(Path root,GenerationPolicyReceipt.Identity id)throws Exception{
        Files.createDirectory(root);Path journal=Files.createDirectories(root.resolve("plugins/PNX-Terra/journal"));
        Files.writeString(root.resolve(".pnxterra-grouped-native-derived-fixture"),"pnxterra-grouped-native-derived-v1\n"+root.toRealPath()+"\n",StandardOpenOption.CREATE_NEW);
        return journal.resolve(id.worldKeySha256()+".pnxterra.wal");
    }
    static Path receipt(Path wal){return wal.resolveSibling(wal.getFileName()+".generation-policy");}
    public static void main(String[] args)throws Exception{
        must(args.length==1,"fresh disposable parent required");Path root=Files.createDirectory(Path.of(args[0]));
        var id=new GenerationPolicyReceipt.Identity(hash(WORLD),hash("pack"),hash("addons"),hash("config"),hash("engine"));
        System.setProperty("pnxterra.testOnly.groupedNativeDerivedFixture","true");
        Path good=fixture(root.resolve("good"),id);GenerationPolicyReceipt.bind(good,id,true);
        var expected=List.of(record(WORLD,0),record(WORLD,1));
        try(var j=PlacementJournal.openPolicyBound(good,id)){
            j.appendAnchorStarted(WORLD,ANCHOR);j.appendPlacementGroupForTest(expected);j.appendAnchorCompleted(WORLD,ANCHOR);
            must(j.placementsFor(TARGET).equals(expected),"live native group mismatch");
            j.appendChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET));
        }
        byte[] source=Files.readAllBytes(good),receiptBytes=Files.readAllBytes(receipt(good));
        System.setProperty("pnxterra.testOnly.groupedNativeColdRecovery","true");System.setProperty("pnxterra.testOnly.groupedNativeColdBorrow","true");
        try(var j=PlacementJournal.openPolicyBound(good,id)){
            must(j.isAnchorCompleted(WORLD,ANCHOR)&&j.placementsFor(TARGET).equals(expected),"native cold recovery differs");
            must(j.isChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET)),"native recovered ACK missing");
        }
        must(Arrays.equals(source,Files.readAllBytes(good))&&Arrays.equals(receiptBytes,Files.readAllBytes(receipt(good))),"positive recovery touched authoritative source");
        JournalCommittedDiskUsage.resetForTest();
        System.clearProperty("pnxterra.testOnly.groupedNativeDerivedFixture");
        Path bad=fixture(root.resolve("bad"),id);
        // Construct legacy source with first event correct world; the only foreign
        // event is a placement, so native cold group decoding must catch it.
        try(var j=new PlacementJournal(bad)){
            j.appendAnchorStarted(WORLD,ANCHOR);j.appendPlacement(record(FOREIGN,0));j.appendAnchorCompleted(WORLD,ANCHOR);
        }
        Files.copy(receipt(good),receipt(bad));byte[] invalid=Files.readAllBytes(bad);
        System.setProperty("pnxterra.testOnly.groupedNativeDerivedFixture","true");
        try(var j=PlacementJournal.openPolicyBound(bad,id)){throw new AssertionError("foreign cold group accepted "+j.path());}
        catch(IOException expectedRefusal){must(expectedRefusal.getMessage().contains("world key"),"wrong refusal: "+expectedRefusal);}
        must(Arrays.equals(invalid,Files.readAllBytes(bad))&&Arrays.equals(receiptBytes,Files.readAllBytes(receipt(bad))),"foreign replay touched authoritative source");
        System.out.println("BOUND_NATIVE_COLD_PASS actual native group WAL and ACK exact, foreign placement inside cold replay refused without source mutation");
    }
}
