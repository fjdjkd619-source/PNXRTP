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

/** Actual cold copy, same exact core/adapter/pack policy. No plugin event
 * listeners, no generation, no effects, no ACK or native release. */
public final class ActualTerraColdHeldWitness extends PluginBase {
    private static void must(boolean v,String s){if(!v)throw new IllegalStateException(s);}
    private static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    private record Row(String terrain,NativeFrozenTickCheckpoint.Proof ticks,String actor){}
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
        var lines=Files.readAllLines(Path.of("real-terra-envelope-pending.tsv"));must(lines.size()==13,"exact independent 12-member receipt table");
        var receipt=InitialPhysicsNativeFrontierReceipt.decode(lines.getFirst());var expected=new TreeMap<ChunkPos,Row>();
        for(var l:lines.subList(1,lines.size())){
            var t=l.split("\\t",-1);must(t.length==12,"bad PENDING row");var ticks=new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[3]),Long.parseLong(t[4]),t[5],t[6]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[7]),Long.parseLong(t[8]),t[9],t[10]));must(expected.put(new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1])),new Row(t[2],ticks,t[11].equals("-")?null:t[11]))==null,"duplicate row");
        }
        if(detached){
            for(var p:expected.keySet()){
                try{level.getChunk(p.x(),p.z(),true);throw new AssertionError("detached ordinary force load exposed held chunk "+p);}
                catch(IllegalStateException refused){must(refused.getMessage().contains("Persistently held generation chunk"),"unexpected detached force-load error "+refused);}
            }
            verify(level,world,journal,policy,receipt,expected);return;
        }
        var futures=expected.keySet().stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{must(error!=null&&futures.stream().allMatch(CompletableFuture::isCompletedExceptionally),"held chunk escaped ordinary COMPLETE");verify(level,world,journal,policy,receipt,expected);}
            catch(Throwable failure){getLogger().error("ACTUAL_TERRA_COLD_HELD_FAIL",failure);}
        }));
    }
    private void verify(Level level,String world,Path path,GenerationPolicyReceipt.Identity policy,InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Row> expected)throws Exception{
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var pending=GenerationEnvelopePhaseReceipt.pending(hold);var frontier=new TreeMap<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity>();int actorCount=0;var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
        try(var snapshot=db.getSnapshot()){
            var read=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var e:expected.entrySet()){
                var p=e.getKey();var row=e.getValue();var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());
                must(c!=null&&c.isStorageResolved()&&c.isGenerationComplete()&&!c.isInitiated()&&!c.isAvailable()&&c.hasPersistentGenerationPublicationHold()&&c.requireGenerationPublicationHold().equals(hold)&&!c.hasGenerationCheckpointPin()&&c.getBlockEntities().isEmpty()&&c.getEntities().isEmpty(),"cold native private actor lifecycle changed "+p);
                must(c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(pending.encode())&&c.getExtraData().getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode()),"cold live PENDING receipt changed "+p);
                var rawTile=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(p.x(),p.z()),read);String actor=null;
                if(row.actor()==null)must(rawTile==null,"unexpected cold raw tiles "+p);else{must(rawTile!=null&&row.actor().equals(sha(rawTile)),"cold raw frozen Beehive differs "+p);var n=PnxBlockEntityNbtCodec.decode(rawTile);must(n.getString("id").equals("Beehive"),"cold native Beehive id");actor=sha(rawTile);actorCount++;}
                must(liveTerrain(c,p).equals(row.terrain()),"cold full native terrain digest mismatch "+p);
                var tick=NativeFrozenTickCheckpoint.verifyCold(level,Map.of(p,c),Map.of(p,row.ticks())).get(p);
                if(!receipt.owners().owners().contains(p))frontier.put(p,new InitialPhysicsNativeFrontierReceipt.NativeIdentity(row.terrain(),NativeFrozenTickCheckpoint.memberIdentity(tick),actor));
            }
        }
        try(PlacementJournal j=PlacementJournal.openPolicyBound(path,policy)){
            receipt.verify(j,world,List.of(new ChunkPos(0,0)),256,policy,frontier);
            must(j.stats().appliedChunkCount()==0&&actorCount==1&&frontier.size()==8,"cold native WAL/actor envelope mismatch");
            for(var p:expected.keySet()){var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());must(c!=null&&!c.isAvailable()&&!c.isInitiated()&&c.requireGenerationPublicationHold().equals(hold),"cold held owner changed during real replay");}
        }
        getLogger().info("ACTUAL_TERRA_COLD_HELD_PASS physical12 refusedPublic12 coldTerrain2359296 exactNativeQueues12 frozenExteriorBeehive1 exactBoundWAL ACK=0 no actor activation or effects mode="+(Boolean.getBoolean("pnxterra.testOnly.actualTerraColdHeldDetached")?"detached-not-normal-startup":"ordinary"));
    }
    private static String liveTerrain(Chunk c,ChunkPos p)throws Exception{
        var hash=MessageDigest.getInstance("SHA-256");hash.update("pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII));var memo=new IdentityHashMap<BlockState,byte[]>();var ints=ByteBuffer.allocate(20);
        for(int sy=-4;sy<=19;sy++)for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int l=0;l<2;l++){
            int y=sy*16+ly;var state=c.getBlockState(x,y,z,l);var b=memo.get(state);if(b==null){b=PnxBlockStateCodec.encode(state);memo.put(state,b);}ints.clear();ints.putInt(p.x()*16+x).putInt(y).putInt(p.z()*16+z).putInt(l).putInt(b.length);hash.update(ints.array());hash.update(b);
        }return HexFormat.of().formatHex(hash.digest());
    }
}
