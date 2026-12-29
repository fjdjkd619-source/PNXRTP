package org.powernukkitx.terra.crosschunk.physics;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.identity.LoadedGenerationInputs;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Explicitly marked actual immutable-bound reopen fixture. No general
 * production authority, no PENDING/RUNNING replay, no arbitrary actor or
 * unknown request set. Exact held seed may be recovered before normal
 * admission only with the loaded policy and complete native proof. */
public final class NativeEnvelopeDurableStartupRecovery {
    private NativeEnvelopeDurableStartupRecovery(){}
    private static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    public static void requireFixture(Level level,int reach)throws IOException{
        var root=Path.of(".").toRealPath();var marker=root.resolve(".pnxterra-bound-resume-diagnostic");
        must(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeResume")&&Boolean.getBoolean("pnxterra.testOnly.boundImmutablePolicy")
                &&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeImmutableNative")
                &&Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.size(marker)<=8192
                &&Files.readString(marker).equals("pnxterra-bound-resume-v1\n"+root+"\n")
                &&level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0&&reach==256,
                "Exact marked immutable native bound resume fixture required");
    }
    public static void recover(Level level,Chunk held,PnxGenerationJournalRuntime runtime,LoadedGenerationInputs.Evidence evidence)throws Exception{
        requireFixture(level,256);
        must(Boolean.getBoolean("pnxterra.testOnly.actualTerraStartupRecovery")&&Boolean.getBoolean("pnxterra.testOnly.actualTerraColdExteriorBeehive")
                &&Boolean.getBoolean("pnxterra.testOnly.actualTerraColdDurableRelease")
                &&level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode()&&!level.isClosing()
                &&level.getPlayers().isEmpty()&&level.getServer().getOnlinePlayers().isEmpty()
                &&level.getProvider() instanceof LevelDBProvider&&held.hasPersistentGenerationPublicationHold(),"No exact pre-admission native fixture recovery authority");
        var provider=(LevelDBProvider)level.getProvider();var db=provider.getStorage().getDb();
        var proof=NativeEnvelopeDurableRecoveryProof.read(db,new ChunkPos(held.getX(),held.getZ()));
        must(proof.members().size()==12&&proof.receipt().reach()==256&&proof.members().containsKey(new ChunkPos(0,0)),"Exact actual native fixture group");
        var physical=new TreeMap<ChunkPos,Chunk>();
        for(var p:proof.members().keySet()){
            var c=provider.getChunk(p.x(),p.z(),false);
            must(c instanceof Chunk&&level.getPhysicalChunkIfLoaded(p.x(),p.z())==c,"Missing stored native held member "+p);
            physical.put(p,(Chunk)c);
        }
        must(physical.get(new ChunkPos(held.getX(),held.getZ()))==held,"Recovery seed physical identity changed");
        var world=runtime.worldKey();var policy=new GenerationPolicyReceipt.Identity(
                HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(world.getBytes(java.nio.charset.StandardCharsets.UTF_8))),evidence.packSha256(),evidence.addonsSha256(),evidence.configSha256(),evidence.engineSemanticsSha256());
        var j=runtime.journal();
        var frontier=proof.verifyColdPhysical(level,physical);var exterior=proof.verifiedFrozenExterior(level,physical);
        // Current actual fixture has one independently defined request at (0,0).
        // Arbitrary durable requested groups require separate versioned schema.
        var requested=List.of(new ChunkPos(0,0));
        try(var scope=level.reserveColdNativeEnvelopeWithFrozenExteriorForFixture(proof.hold(),physical.values(),exterior)){
            scope.requireExact();
            var before=proof.receipt().verifySettled(j,world,requested,256,policy,proof.verifyColdPhysical(level,physical,true),ColdBoundaryWalEvidence.AckMode.ANY);
            var inputs=before.inputs();var digests=new TreeMap<ChunkPos,String>();
            inputs.projections().forEach((p,v)->digests.put(p,v.projectionSha256()));
            scope.requireExact();must(proof.verifyColdPhysical(level,physical,true).equals(frontier),"Bound startup physical proof changed before ACK");
            var acks=j.appendSettledEnvelopeApplied(inputs.world(),digests,inputs.sourceAnchors(),inputs.journalSequence());
            var after=proof.receipt().verifySettled(j,world,requested,256,policy,frontier,ColdBoundaryWalEvidence.AckMode.ALL);
            must(ColdBoundaryWalEvidence.sameInputs(before.inputs(),after.inputs())&&acks.keySet().equals(digests.keySet())&&acks.keySet().equals(after.acknowledged()),"Bound startup source ACK inputs differ");
            org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect verifyBefore=()->{
                scope.requireExact();var current=proof.verifyColdPhysical(level,physical,true);
                must(current.equals(frontier),"Bound startup physical proof differs before release");
                var read=proof.receipt().verifySettled(j,world,requested,256,policy,current,ColdBoundaryWalEvidence.AckMode.ALL);
                must(ColdBoundaryWalEvidence.sameInputs(after.inputs(),read.inputs())&&read.acknowledged().equals(acks.keySet()),"Bound startup ACK witness changed");
            };
            org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect verifyAfter=()->{
                var current=proof.verifyFencedReleasedPhysical(level,physical,scope);
                must(current.equals(frontier),"Bound startup released physical proof differs");
                var read=proof.receipt().verifySettled(j,world,requested,256,policy,current,ColdBoundaryWalEvidence.AckMode.ALL);
                must(ColdBoundaryWalEvidence.sameInputs(after.inputs(),read.inputs())&&read.acknowledged().equals(acks.keySet()),"Bound startup released ACK witness changed");
            };
            scope.releaseVerifiedAckedColdSettlement(proof.phase(),verifyBefore,verifyAfter,()->proof.verifyInitializedClosed(level,physical));
            proof.verifyImmediatelyPublished(level,physical);
            System.out.printf("ACTUAL_BOUND_NATIVE_STARTUP_RECOVERY_PASS public=%d ACK=%d nativeExterior=%d noReplay=true preAdmission=true%n",physical.size(),acks.size(),exterior.size());
        }
    }
}
