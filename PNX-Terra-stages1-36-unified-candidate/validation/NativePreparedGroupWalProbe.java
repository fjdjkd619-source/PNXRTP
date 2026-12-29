package org.powernukkitx.terra.validation;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.block.BlockStone;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.crosschunk.finalize.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.*;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Real native owners + actual journal preparation; v3 raw read-only bridge.
 * Test-only private reentry and group PENDING checkpoint, never production
 * activation, effects, ACK, or public availability. */
public final class NativePreparedGroupWalProbe extends PluginBase{
    static final List<ChunkPos> OWNERS=List.of(new ChunkPos(18,18),new ChunkPos(18,19),new ChunkPos(19,18),new ChunkPos(19,19));
    static final List<ChunkPos> REQUESTED=List.of(OWNERS.getFirst());
    static final Map<ChunkPos,PhysicsIntent> ROOTS=Map.of(OWNERS.get(0),new PhysicsIntent(303,195,303,true),
            OWNERS.get(1),new PhysicsIntent(303,195,304,true),OWNERS.get(2),new PhysicsIntent(304,195,303,true));
    private Level level;
    private Level.ChunkPrewarmView retain;
    static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
    interface Checked{void run()throws Exception;}
    static void refuse(Checked c,String label)throws Exception{
        try{c.run();throw new AssertionError("accepted "+label);}
        catch(IllegalStateException|IllegalArgumentException|IOException e){System.out.println("PREPARED_WAL_REFUSED "+label+" "+e.getMessage());}
    }
    static String q(NativeFrozenTickCheckpoint.QueueProof q){return q.count()+"\t"+q.clock()+"\t"+q.nativeIdentity()+"\t"+q.delayIdentity();}
    static NativeFrozenTickCheckpoint.QueueProof q(String[] f,int i){return new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[i]),Long.parseLong(f[i+1]),f[i+2],f[i+3]);}
    static PlacementRecord record(String world,ChunkPos p,int id,PhysicsIntent root)throws IOException{
        var state=PnxBlockStateCodec.encode(id==1?BlockStone.PROPERTIES.getDefaultState():org.powernukkitx.block.BlockDirt.PROPERTIES.getDefaultState());
        return new PlacementRecord(new PlacementKey(world,20261228,p,"private_group_fixture","strata_fixture",16*p.x()+8,195,16*p.z()+8,0,id),
                List.of(new BlockWrite(16*p.x()+8,195,16*p.z()+8,0,state)),List.of(),root==null?List.of():List.of(root));
    }
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            yes(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")&&getServer().getOnlinePlayers().isEmpty(),"marked diagnostic only");
            level=getServer().getDefaultLevel();
            var futures=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{
                    var mode=System.getProperty("pnxterra.privategroup.mode","");
                    Map<ChunkPos,Chunk> physical=new TreeMap<>();
                    for(int i=0;i<OWNERS.size();i++){var p=OWNERS.get(i);if(mode.equals("prepared-wal-cold")){
                        yes(futures.get(i).isCompletedExceptionally(),"v3 PENDING public completion escaped");
                        physical.put(p,(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z()));
                    }else{if(error!=null)throw new IllegalStateException(error);physical.put(p,(Chunk)futures.get(i).join());}}
                    if(mode.equals("prepared-wal-cold"))cold(physical);else seed(physical);
                }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    void seed(Map<ChunkPos,Chunk> physical)throws Exception{
        retain=level.beginChunkPrewarm();
        var runtime=PnxGenerationJournalRuntime.open(Path.of("fixture-wal"),level,0);
        var world=runtime.worldKey();var journal=runtime.journal();
        for(var e:physical.entrySet()){
            var p=e.getKey();var c=e.getValue();
            yes(retain.retainLoadedChunk(p.x(),p.z())&&c.isInitiated()&&c.isAvailable(),"warm native owner");
            yes(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"fixture private reentry");
            journal.appendAnchorStarted(world,p);journal.appendPlacement(record(world,p,1,ROOTS.get(p)));journal.appendAnchorCompleted(world,p);
        }
        var coordinator=new ChunkFinalizationCoordinator<PnxChunkHandle>(world,journal,Runnable::run);
        for(var e:physical.entrySet()){
            var p=e.getKey();var h=new PnxChunkHandle(e.getValue());
            runtime.startTargetFinalization(p,()->coordinator.prepare(p,CompletableFuture.completedFuture(null),()->h).thenAccept(v->runtime.putPendingFinalization(p,v))).join();
        }
        var closure=runtime.snapshotPreparedClosure(REQUESTED);yes(closure.plan().hasCompleteDirectClosure()&&closure.plan().owners().equals(OWNERS)&&closure.plan().activeRoots().size()==3,"actual prepared root closure");
        var claim=runtime.claimPreparedClosure(closure);
        Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks=new TreeMap<>();Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> nativeInputs=new TreeMap<>();
        StringBuilder independent=new StringBuilder();int total=0;
        for(var e:physical.entrySet()){
            var p=e.getKey();var c=e.getValue();var a=NativeFrozenTickCheckpoint.captureBeforeHold(level,c);ticks.put(p,a);
            independent.append(p.x()).append('\t').append(p.z()).append('\t').append(q(a.scheduled())).append('\t').append(q(a.random())).append('\n');
            total+=a.scheduled().count()+a.random().count();
            nativeInputs.put(p,new InitialPhysicsOwnerClosure.Projection(p,ColdPendingNativePreflight.capturePrivateTerrain(level,c),closure.prepared().get(p).physicsIntents()));
            yes(!runtime.scheduleTargetPersistence(p),"individual callback accepted group owner");
        }
        var nativePending=NativeFrozenTickCheckpoint.bind(InitialPhysicsGroupReceipt.prepare(world,REQUESTED,nativeInputs),ticks);
        var bound=claim.bindNativeReceipt(nativePending);yes(bound.hasWalProjections(),"actual native+WAL v3 identity");
        Files.writeString(Path.of("independent-group.txt"),bound.encode(),StandardOpenOption.CREATE_NEW);
        Files.writeString(Path.of("independent-ticks.tsv"),independent,StandardOpenOption.CREATE_NEW);
        var hold=NativeFrozenTickCheckpoint.requireBoundHold(bound,ticks);
        for(var e:physical.entrySet()){
            var c=e.getValue();c.armGenerationPublicationHold(hold);c.getExtraData().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,bound.encode());c.setChanged();
            yes(NativeFrozenTickCheckpoint.captureWarm(level,c).equals(ticks.get(e.getKey())),"warm native queue changed");
        }
        // Diagnostic PENDING test write, no publication or ACK. Child killed
        // before any legacy shutdown persistence or native effect dispatch.
        ((LevelDBProvider)level.getProvider()).getStorage().writePrivateGenerationGroupDurable(List.copyOf(physical.values()));
        yes(journal.stats().appliedChunkCount()==0,"unexpected ACK");
        getLogger().info("PREPARED_WAL_NATIVE_PENDING owners=4 roots=3 ticks="+total+" nativeTerrain+WAL v3, ACK=0");
    }
    void cold(Map<ChunkPos,Chunk> physical)throws Exception{
        var receipt=InitialPhysicsGroupReceipt.decode(Files.readString(Path.of("independent-group.txt")));
        Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks=new TreeMap<>();
        for(String l:Files.readAllLines(Path.of("independent-ticks.tsv"))){var f=l.split("\\t");ticks.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),new NativeFrozenTickCheckpoint.Proof(q(f,2),q(f,6)));}
        var runtime=PnxGenerationJournalRuntime.open(Path.of("fixture-wal"),level,0);var j=runtime.journal();
        var proof=WalBoundColdPendingPreflight.verify(level,receipt,REQUESTED,physical,ticks,j);
        yes(proof.inspectedCells()==786432&&proof.frozenTicks().equals(ticks)&&j.stats().appliedChunkCount()==0,"native+WAL cold exact proof");
        Map<ChunkPos,List<PhysicsIntent>> roots=new TreeMap<>();for(var p:OWNERS)roots.put(p,ROOTS.containsKey(p)?List.of(ROOTS.get(p)):List.of());
        refuse(()->ColdPendingNativePreflight.reserveFrozen(level,receipt,REQUESTED,roots,physical,ticks),"v3 must not activate");
        // Mutate only this copied WAL, not the source or native raw terrain.
        j.appendPlacement(record(runtime.worldKey(),OWNERS.get(2),2,null));
        refuse(()->WalBoundColdPendingPreflight.verify(level,receipt,REQUESTED,physical,ticks,j),"different actual WAL projection");
        for(var c:physical.values())yes(c.hasPersistentGenerationPublicationHold()&&!c.isInitiated()&&!c.isAvailable(),"v3 quarantine lost");
        getLogger().info("PREPARED_WAL_NATIVE_COLD_PASS 4 owners 786432 native cells exact WAL roots/digests; 2 refusals; ACK=0, no publication");
    }
}
