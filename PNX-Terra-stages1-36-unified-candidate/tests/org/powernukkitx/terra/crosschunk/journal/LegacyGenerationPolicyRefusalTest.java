package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.IOException;
import java.nio.file.*;
import java.util.Arrays;

/** Actual default PlacementJournal constructor must reject all incompatible receipts
 * before creating a new WAL, or rewriting a pre-existing WAL/derived files. */
public final class LegacyGenerationPolicyRefusalTest {
    public static void main(String[] args)throws Exception{
        Path root=Files.createTempDirectory("legacy-receipt-refusal");
        Path existing=root.resolve("a".repeat(64)+".pnxterra.wal");
        try(var journal=new PlacementJournal(existing)){
            journal.appendAnchorStarted("world",new ChunkPos(0,0));
        }
        byte[] source=Files.readAllBytes(existing);
        Path sentinel=existing.resolveSibling(existing.getFileName()+".indexes").resolve("must-preserve");
        Files.createDirectories(sentinel.getParent());Files.writeString(sentinel,"untouched");
        Files.writeString(existing.resolveSibling(existing.getFileName()+".generation-policy"),"malformed");
        refuse(existing);
        require(Arrays.equals(source,Files.readAllBytes(existing)) && Files.readString(sentinel).equals("untouched"),"existing data mutated");
        Path bound=root.resolve("b".repeat(64)+".pnxterra.wal");
        var identity=new GenerationPolicyReceipt.Identity("b".repeat(64),"2".repeat(64),"3".repeat(64),"4".repeat(64),"5".repeat(64));
        GenerationPolicyReceipt.bind(bound,identity,true);
        refuse(bound);require(!Files.exists(bound),"bound legacy open created WAL");
        Path dangling=root.resolve("c".repeat(64)+".pnxterra.wal");
        Files.createSymbolicLink(dangling.resolveSibling(dangling.getFileName()+".generation-policy"),root.resolve("absent"));
        refuse(dangling);require(!Files.exists(dangling),"dangling receipt created WAL");
        // The global journal inventory also refuses symlinks. Remove only this
        // disposable negative-control link before testing an unrelated ordinary WAL.
        Files.delete(dangling.resolveSibling(dangling.getFileName()+".generation-policy"));
        Path plain=root.resolve("plain.wal");
        try(var journal=new PlacementJournal(plain)){require(journal.lastSequence()==0,"unbound legacy refusal");}
        System.out.println("LEGACY_POLICY_REFUSAL_PASS malformedExisting=1 boundNew=1 dangling=1 ordinaryUnbound=1 noDataMutation");
    }
    @SuppressWarnings("try") // Opening itself is the negative control; body must not be reached.
    private static void refuse(Path wal)throws IOException{
        try(var opened=new PlacementJournal(wal)){throw new AssertionError("legacy bound open succeeded");}
        catch(IOException expected){if(!expected.getMessage().contains("generation policy receipt"))throw expected;}
    }
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
