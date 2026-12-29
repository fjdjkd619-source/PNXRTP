package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.identity.GenerationInputFingerprint.Snapshot;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.identity.LoadedGenerationInputs;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Arrays;

/** Neutral Level lifecycle contract; evidence is explicitly synthetic, not a loaded-world attestation. */
public final class PolicyBoundRuntimeLifecycleTest {
    static String sha(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));}
    static Snapshot snapshot(String s){return new Snapshot(s.repeat(64),s.repeat(64),1,1);}
    static LoadedGenerationInputs.Evidence evidence(String pack){return new LoadedGenerationInputs.Evidence(
        new LoadedGenerationInputs.Packs(snapshot("a"),snapshot(pack)),snapshot("b"),snapshot("c"),
        new LoadedGenerationInputs.Engine(snapshot("d"),snapshot("e")));}
    static void must(boolean condition,String reason){if(!condition)throw new AssertionError(reason);}
    public static void main(String[] args)throws Exception{
        Path dir=Files.createTempDirectory("policy-bound-runtime-");Level l=new Level();
        String world=l.getName()+"|"+l.getSeed()+"|dimension=0", hash=sha(world);
        Path wal=dir.resolve(hash+".pnxterra.wal");var e=evidence("1");
        try(var r=PnxGenerationJournalRuntime.openPolicyBound(dir,l,0,e)){throw new AssertionError(r.worldKey());}
        catch(IOException expected){must(!Files.exists(wal),"unbound open created WAL");}
        var identity=new GenerationPolicyReceipt.Identity(hash,e.packSha256(),e.addonsSha256(),e.configSha256(),e.engineSemanticsSha256());
        GenerationPolicyReceipt.bind(wal,identity,true);
        try(var r=PnxGenerationJournalRuntime.openPolicyBound(dir,l,0,e)){
            must(r.worldKey().equals(world),"wrong runtime world");r.journal().appendAnchorStarted(world,new org.powernukkitx.terra.crosschunk.journal.ChunkPos(6,-2));
        }
        byte[] raw=Files.readAllBytes(wal);
        try(var r=PnxGenerationJournalRuntime.openPolicyBound(dir,l,0,evidence("2"))){throw new AssertionError(r.worldKey());}
        catch(IOException expected){must(Arrays.equals(raw,Files.readAllBytes(wal)),"mismatch touched WAL");}
        try(var r=PnxGenerationJournalRuntime.open(dir,l,0)){throw new AssertionError(r.worldKey());}
        catch(IOException expected){must(Arrays.equals(raw,Files.readAllBytes(wal)),"legacy touched WAL");}
        try(var r=PnxGenerationJournalRuntime.openPolicyBound(dir,l,0,e)){
            must(r.journal().isAnchorStarted(world,new org.powernukkitx.terra.crosschunk.journal.ChunkPos(6,-2)),"actual cold anchor missing");
        }
        must(Arrays.equals(raw,Files.readAllBytes(wal)),"cold recovery changed WAL");
        System.out.println("POLICY_BOUND_RUNTIME_LIFECYCLE_PASS exact receipt, cold reopen, mismatched and legacy refusal; synthetic Level/evidence only");
    }
}
