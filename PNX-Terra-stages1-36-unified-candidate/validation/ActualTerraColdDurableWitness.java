package org.powernukkitx.terra.validation;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.*;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.PNXPlatform;
import org.powernukkitx.terra.TerraGenerator;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Actual cold durable member witness, exact core/adapter/pack policy. No plugin event
 * listeners, no generation, no effects, no ACK or native release. */
public final class ActualTerraColdDurableWitness extends PluginBase {
    private static void must(boolean v,String s){if(!v)throw new IllegalStateException(s);}
    private static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{begin();}catch(Throwable e){getLogger().error("ACTUAL_TERRA_COLD_HELD_FAIL",e);}
    },20);}
    private void begin()throws Exception{
        Path cwd=Path.of("").toRealPath();must(Boolean.getBoolean("pnxterra.testOnly.actualTerraColdHeld")&&Files.readString(cwd.resolve(".actual-terra-cold-held")).equals("actual-terra-cold-held-v1\n"+cwd+"\n"),"exact disposable cold marker required");
        final boolean detached=Boolean.getBoolean("pnxterra.testOnly.actualTerraColdHeldDetached");
        final Level level;
        if(detached){
            // Actual normal startup was separately observed refusing a held default spawn.
            // Do not change that policy or pretend this detached inspection is startup.
            var path=cwd.resolve("held-level/world");var config=getServer().getLevelConfig(path.toString());
            must(config!=null&&config.generators().size()==3&&config.generators().containsKey(0)&&config.generators().get(0).name().equals("terra"),"exact detached actual three-dimension world config");
            level=new Level(getServer(),"world",path.toString(),config.generators().size(),LevelDBProvider.class,config.generators().get(0));
        }else level=getServer().getDefaultLevel();
        must(level!=null&&getServer().isPrimaryThread()&&!getServer().isLevelThreadMode()&&level.getPlayers().isEmpty()&&getServer().getOnlinePlayers().isEmpty()&&level.getName().equals("world")&&level.getSeed()==20261228&&level.getGenerator() instanceof TerraGenerator,"exact real held level");
        var gen=(TerraGenerator)level.getGenerator();must(gen.dependencyReach()==256,"loaded full reach changed");
        var evidence=PNXPlatform.getInstance().verifiedGenerationInputs(gen.getConfigPack()).orElseThrow();String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();String wh=sha(world.getBytes(StandardCharsets.UTF_8));
        var policy=new GenerationPolicyReceipt.Identity(wh,evidence.packSha256(),evidence.addonsSha256(),evidence.configSha256(),evidence.engineSemanticsSha256());
        Path journal=Path.of("plugins/PNX-Terra/journal",wh+".pnxterra.wal");GenerationPolicyReceipt.verifyBound(journal,policy);
        must(Boolean.getBoolean("pnxterra.testOnly.actualTerraColdDurableMembers"),"marked durable fixture required");
        {
            must(detached&&Boolean.getBoolean("pnxterra.testOnly.actualTerraColdSettled"),"Exact detached durable cold fixture only");
            var storage=((LevelDBProvider)level.getProvider()).getStorage();
            var proof=NativeEnvelopeDurableRecoveryProof.read(storage.getDb(),new ChunkPos(0,0));
            must(proof.members().size()==12&&proof.receipt().reach()==256,"Unexpected durable actual group scope");
            var physical=new TreeMap<ChunkPos,Chunk>();
            for(var p:proof.members().keySet()){
                try{level.getChunk(p.x(),p.z(),true);throw new AssertionError("detached ordinary force load exposed durable held chunk "+p);}
                catch(IllegalStateException refused){must(refused.getMessage().contains("Persistently held generation chunk"),"unexpected durable force-load error "+refused);}
                var c=level.getPhysicalChunkIfLoaded(p.x(),p.z());must(c instanceof Chunk,"Missing durable held physical chunk "+p);physical.put(p,(Chunk)c);
            }
            var frontier=proof.verifyColdPhysical(level,physical);
            boolean acknowledge=Boolean.getBoolean("pnxterra.testOnly.actualTerraColdDurableAck");
            boolean release=Boolean.getBoolean("pnxterra.testOnly.actualTerraColdDurableRelease");
            must(!release||acknowledge,"Release requires explicit actual durable ACK proof");
            if(acknowledge){
                // Exact native private actor retention before the actual ACK.
                var exterior=proof.verifiedFrozenExterior(level,physical);
                try(var scope=level.reserveColdNativeEnvelopeWithFrozenExteriorForFixture(proof.hold(),physical.values(),exterior);
                    PlacementJournal j=PlacementJournal.openPolicyBound(journal,policy)){
                    scope.requireExact();
                    must(proof.verifyColdPhysical(level,physical,true).equals(frontier),"Pinned durable cold physical frontier differs");
                    var before=proof.receipt().verifySettled(j,world,List.of(new ChunkPos(0,0)),256,policy,frontier,ColdBoundaryWalEvidence.AckMode.ANY);
                    var inputs=before.inputs();var digests=new TreeMap<ChunkPos,String>();
                    inputs.projections().forEach((p,v)->digests.put(p,v.projectionSha256()));
                    scope.requireExact();must(proof.verifyColdPhysical(level,physical,true).equals(frontier),"Pinned durable cold proof changed before ACK");
                    var acks=j.appendSettledEnvelopeApplied(inputs.world(),digests,inputs.sourceAnchors(),inputs.journalSequence());
                    var after=proof.receipt().verifySettled(j,world,List.of(new ChunkPos(0,0)),256,policy,frontier,ColdBoundaryWalEvidence.AckMode.ALL);
                    must(ColdBoundaryWalEvidence.sameInputs(before.inputs(),after.inputs())&&acks.keySet().equals(digests.keySet())&&acks.keySet().equals(after.acknowledged())
                            &&proof.verifyColdPhysical(level,physical,true).equals(frontier),"Actual durable ACK proof differs");
                    scope.requireExact();
                    getLogger().info("ACTUAL_TERRA_COLD_DURABLE_ACK_PASS keys="+acks.size()+" nativeFrozenExterior="+exterior.size()+" no publication");
                    if(release){
                        org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect beforeRelease=()->{
                            scope.requireExact();
                            var physicalFrontier=proof.verifyColdPhysical(level,physical,true);
                            must(physicalFrontier.equals(frontier),"Physical proof changed before actual release");
                            var verified=proof.receipt().verifySettled(j,world,List.of(new ChunkPos(0,0)),256,policy,physicalFrontier,ColdBoundaryWalEvidence.AckMode.ALL);
                            must(ColdBoundaryWalEvidence.sameInputs(after.inputs(),verified.inputs())&&verified.acknowledged().equals(acks.keySet()),"Actual release ACK inputs changed");
                        };
                        org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect afterRelease=()->{
                            var physicalFrontier=proof.verifyFencedReleasedPhysical(level,physical,scope);
                            must(physicalFrontier.equals(frontier),"Fenced released physical proof differs");
                            var verified=proof.receipt().verifySettled(j,world,List.of(new ChunkPos(0,0)),256,policy,physicalFrontier,ColdBoundaryWalEvidence.AckMode.ALL);
                            must(ColdBoundaryWalEvidence.sameInputs(after.inputs(),verified.inputs())&&verified.acknowledged().equals(acks.keySet()),"Actual fenced release ACK proof differs");
                        };
                        scope.releaseVerifiedAckedColdSettlement(proof.phase(),beforeRelease,afterRelease,()->proof.verifyInitializedClosed(level,physical));
                        proof.verifyImmediatelyPublished(level,physical);
                        getLogger().info("ACTUAL_TERRA_COLD_DURABLE_PUBLICATION_PASS public=12 ACK=12 nativeBeehive=1 allRawAndLive=true noReplay=true detachedFixture=true");
                    }
                }
            }else try(PlacementJournal j=PlacementJournal.openPolicyBound(journal,policy)){
                proof.receipt().verifySettled(j,world,List.of(new ChunkPos(0,0)),256,policy,frontier,ColdBoundaryWalEvidence.AckMode.NONE);
                must(j.stats().appliedChunkCount()==0&&proof.verifyColdPhysical(level,physical).equals(frontier),"Durable actual cold state changed during real WAL recovery");
            }
            must(proof.members().values().stream().mapToInt(m->m.settled().ticks().scheduled().count()).sum()==380
                    &&proof.members().values().stream().filter(m->m.settled().frozenActor()!=null).count()==1,"Actual cold durable member totals differ");
            getLogger().info("ACTUAL_TERRA_COLD_HELD_PASS physical12 "+(release?"public12":"refusedPublic12")+" coldTerrain2359296 exactNativeQueues12 frozenExteriorBeehive1 exactBoundWAL ACK="+(acknowledge?12:0)+" phase=SETTLED scheduled=380 durableMetadata12 noExternalTsv=true detached-not-normal-startup");
            return;
        }
    }
}
