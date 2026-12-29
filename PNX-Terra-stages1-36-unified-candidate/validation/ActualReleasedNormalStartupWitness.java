package org.powernukkitx.terra.validation;

import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.nbt.tag.CompoundTag;
import java.io.ByteArrayInputStream;
import org.powernukkitx.level.format.*;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.TerraGenerator;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Normal default-world boot, already released raw native group, no
 * pre-admission recovery hook or private Level. Read-only witness only. */
public final class ActualReleasedNormalStartupWitness extends PluginBase {
    static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
    @Override public void onEnable(){
        try{
            Path cwd=Path.of("").toRealPath();
            must(Files.readString(cwd.resolve(".actual-released-normal-start")).equals("actual-released-normal-start-v1\n"+cwd+"\n"),"exact disposable normal fixture required");
            var level=getServer().getDefaultLevel();
            must(level!=null&&getServer().isPrimaryThread()&&level.getName().equals("world")&&level.getSeed()==20261228
                    &&level.getGenerator() instanceof TerraGenerator gen&&gen.dependencyReach()==256&&getServer().getOnlinePlayers().isEmpty(),"wrong actual normal startup world");
            var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
            byte[] raw=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(0,0));
            must(raw!=null&&raw.length<=1024*1024,"released normal seed storage absent");
            CompoundTag first;
            try(var in=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(in)){
                first=CompoundTag.fromNetwork((org.cloudburstmc.nbt.NbtMap)reader.readTag());
                must(in.available()==0&&!first.contains(GenerationPublicationHold.EXTRA_DATA_KEY),"released normal seed still held");
            }
            var receipt=InitialPhysicsNativeFrontierReceipt.decode(first.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY));
            var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
            var phase=GenerationEnvelopePhaseReceipt.decode(first.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY));
            must(hold.owners().size()==12&&phase.matches(hold)&&phase.phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED,"normal startup envelope identity differs");
            var futures=hold.owners().stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException("normal stored COMPLETE admission failed",error);
                    verify(level,receipt,hold,phase);
                }catch(Throwable failure){getLogger().error("ACTUAL_RELEASED_NORMAL_STARTUP_FAIL",failure);}
            }));
        }catch(Throwable failure){getLogger().error("ACTUAL_RELEASED_NORMAL_STARTUP_FAIL",failure);}
    }
    private void verify(Level level,InitialPhysicsNativeFrontierReceipt receipt,GenerationPublicationHold hold,GenerationEnvelopePhaseReceipt phase)throws Exception{
            var members=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();var physical=new TreeMap<ChunkPos,Chunk>();
            for(var owner:hold.owners()){
                var p=new ChunkPos(owner.x(),owner.z());var got=level.getChunk(p.x(),p.z(),false);
                must(got instanceof Chunk,"normal released member missing "+p);var c=(Chunk)got;
                must(c.isAvailable()&&c.isInitiated()&&!c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin(),"normal released member unavailable "+p);
                var proof=NativeEnvelopeDurableMemberProof.decode(c.getExtraData().getString(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY));
                must(members.put(p,proof)==null&&physical.put(p,c)==null,"duplicate normal member");
            }
            must(phase.effectsSha256().equals(NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,members)),"normal group commitment differs");
            var proved=new NativeEnvelopeDurableRecoveryProof(receipt,hold,phase,members);
            proved.verifyImmediatelyPublished(level,physical);
            must(members.values().stream().mapToInt(m->m.settled().ticks().scheduled().count()).sum()==380,"wrong native schedule total");
            getLogger().info("ACTUAL_RELEASED_NORMAL_STARTUP_PASS public12 rawLiveTerrain12 nativeBeehive1 exactScheduled380 noPrivateScope noRegeneration");
    }
}
