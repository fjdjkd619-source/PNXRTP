package org.powernukkitx.terra.validation;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.DimensionData;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.generator.Normal;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.finalize.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.*;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Actual registered Normal native generator, real Core generation tasks and
 * actual afterLighting / afterChunkStorageComplete finalizer hooks.
 * The controlled dry pool is authored only for four test coordinates.
 * No COMPLETE reentry, fake status, individual fallback, or player. */
public final class NativeActualStorageGroupHookProbe extends PluginBase {
    static final List<ChunkPos> OWNERS=NativeFencedInitialPhysicsGroupProbe.OWNERS;
    static final List<ChunkPos> REQUESTED=NativeFencedInitialPhysicsGroupProbe.REQUESTED;
    static final boolean BOUNDARY_MODE=Boolean.getBoolean("pnxterra.privategroup.boundaryHookTest");
    static final boolean MUTATE_BOUNDARY=Boolean.getBoolean("pnxterra.privategroup.boundaryMutationTest");
    static final boolean ENVELOPE_ONLY=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeOnlyTest");
    static final boolean ENVELOPE_WARM=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest");
    static final boolean LIQUID_CAPTURE=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidCaptureTest");
    static final boolean LIQUID_SEAL=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidSealTest");
    static final boolean LIQUID_RELEASE=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidReleaseTest");
    static final boolean LIQUID_FLOW=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidFlowTest");
    static final boolean LIQUID_FLOW_AFTER_RESTART=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidFlowAfterRestartTest");
    static final boolean WATERLOGGED=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWaterloggedCaptureTest");
    static final boolean LIQUID_RECOVER_RELEASE=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidRecoveredReleaseTest");
    static final boolean LIQUID_MUTATED=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidMutationTest");
    static final boolean LIQUID_PREFIX=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidPrefixTest");
    static final boolean LIQUID_REFUSED=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidRefusedTest");
    static final boolean LIQUID_MATERIAL=LIQUID_CAPTURE||LIQUID_REFUSED;
    static final boolean ENVELOPE_MUTATION=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeMutationTest");
    static final boolean ENVELOPE_RUNNING=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeRunningTest");
    static final boolean ENVELOPE_DISPATCH=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeDispatchTest");
    static final boolean ENVELOPE_SETTLED=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeSettledTest");
    static final boolean ENVELOPE_ACK=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeAckTest");
    static final boolean ENVELOPE_RELEASE=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeReleaseTest");
    static final boolean ENVELOPE_RELEASE_CRASH=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeReleaseCrashTest");
    static final boolean ENVELOPE_RELEASE_MUTATION=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeReleaseMutationTest");
    static final boolean ENVELOPE_ACK_PREFIX=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeAckPrefixTest");
    static final boolean ENVELOPE_ACK_MUTATION=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeAckMutationTest");
    static final boolean ENVELOPE_SETTLED_SOURCE_MUTATION=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeSettledSourceMutationTest");
    static final boolean ENVELOPE_DISPATCH_MUTATION=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeDispatchMutationTest");
    static final boolean ENVELOPE_ACTIVATION=Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeActivationTest");
    static final boolean RECEIPT_ONLY=Boolean.getBoolean("pnxterra.privategroup.boundaryReceiptOnlyTest");
    static final boolean RECEIPT_MUTATION=Boolean.getBoolean("pnxterra.privategroup.boundaryReceiptMutationTest");
    static final Set<ChunkPos> BOUNDARY=boundary();
    static final List<ChunkPos> ALL=all();
    static Set<ChunkPos> boundary(){var out=new TreeSet<ChunkPos>();if(BOUNDARY_MODE){for(var p:OWNERS)out.addAll(List.of(new ChunkPos(p.x()-1,p.z()),new ChunkPos(p.x()+1,p.z()),new ChunkPos(p.x(),p.z()-1),new ChunkPos(p.x(),p.z()+1)));out.removeAll(OWNERS);}return Set.copyOf(out);}
    static List<ChunkPos> all(){var out=new TreeSet<>(OWNERS);out.addAll(BOUNDARY);return List.copyOf(out);}
    static final String PROJECTION="pnxterra:projection-v1";
    static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
    static BlockState fixtureState(int x,int y,int z,int layer,boolean landed){
        var baseline=NativeFencedInitialPhysicsGroupProbe.expected(x,y,z,layer,landed);
        if(!LIQUID_MATERIAL)return baseline;
        for(var col:NativeFencedInitialPhysicsGroupProbe.COLUMNS)if(x==col.x()&&z==col.z()&&y>=col.start()&&y<col.start()+col.count()){
            if(WATERLOGGED&&y==col.start())return layer==0?org.powernukkitx.block.BlockOakSlab.PROPERTIES.getDefaultState():org.powernukkitx.block.BlockWater.PROPERTIES.getDefaultState();
            if(layer==0)return y==col.start()?org.powernukkitx.block.BlockWater.PROPERTIES.getDefaultState():org.powernukkitx.block.BlockAir.STATE;
        }
        return baseline;
    }
    static void writeIndependentLiquidSchedule()throws Exception{
        var rows=new ArrayList<String>();
        for(var root:NativeFencedInitialPhysicsGroupProbe.ROOTS)for(var d:List.of(new int[]{1,0,0},new int[]{-1,0,0},new int[]{0,1,0},new int[]{0,-1,0},new int[]{0,0,1},new int[]{0,0,-1})){
            int x=root.x()+d[0],y=root.y()+d[1],z=root.z()+d[2];int layer=WATERLOGGED?1:0;var state=fixtureState(x,y,z,layer,false);
            if(state.getIdentifier().equals("minecraft:water"))rows.add(x+"\t"+y+"\t"+z+"\t"+layer+"\t5\t0\ttrue\t"+HexFormat.of().formatHex(PnxBlockStateCodec.encode(state)));
        }
        yes(!rows.isEmpty(),"independent native liquid expected nonempty");Collections.sort(rows);Files.write(Path.of("native-liquid-expected.tsv"),rows,StandardOpenOption.CREATE_NEW);
    }
    private static String hash(Chunk c,boolean predict,boolean raw)throws Exception{
        var h=MessageDigest.getInstance("SHA-256");h.update("pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII));
        var memo=new IdentityHashMap<BlockState,byte[]>();var ints=ByteBuffer.allocate(20);
        var db=((LevelDBProvider)c.getProvider()).getStorage().getDb();
        try(var snapshot=db.getSnapshot()){
            var read=new org.iq80.leveldb.ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(int sy=-4;sy<=19;sy++){
                var section=raw?NativeFencedInitialPhysicsGroupProbe.decode(db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(c.getX(),c.getZ(),sy),read),sy):null;
                for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<2;layer++){
                    int wx=c.getX()*16+x,wz=c.getZ()*16+z,y=sy*16+ly;
                    var state=raw?(section==null?org.powernukkitx.block.BlockAir.STATE:section.getBlockState(x,ly,z,layer)):c.getBlockState(x,y,z,layer);
                    if(predict&&NativeFencedInitialPhysicsGroupProbe.pool(wx,y,wz)){
                        yes(state.equals(fixtureState(wx,y,wz,layer,false)),"independent pool baseline mismatch "+wx+","+y+","+wz);
                        state=fixtureState(wx,y,wz,layer,true);
                    }
                    byte[] canonical=memo.get(state);if(canonical==null){canonical=PnxBlockStateCodec.encode(state);memo.put(state,canonical);}
                    ints.clear();ints.putInt(wx).putInt(y).putInt(wz).putInt(layer).putInt(canonical.length);
                    h.update(ints.array());h.update(canonical);
                }
            }
        }
        return HexFormat.of().formatHex(h.digest());
    }
    public static final class HookGenerator extends Normal {
        volatile PnxGenerationJournalRuntime runtime;
        final Set<ChunkPos> storageCallbacks=ConcurrentHashMap.newKeySet();
        final Set<ChunkPos> lightingCallbacks=ConcurrentHashMap.newKeySet();
        final Set<ChunkPos> lightingReuse=ConcurrentHashMap.newKeySet();
        final Map<ChunkPos,String> boundaryBaseline=new ConcurrentHashMap<>();
        public HookGenerator(DimensionData data,Map<String,Object> options){super(data,options);}
        @Override public String getName(){return "warmgroupfixture";}
        @Override public boolean usesBoundedGenerationDemand(){return true;}
        @Override public boolean requiresDurableChunkPublication(){return true;}
        @Override public CompletableFuture<Void> afterInitialLighting(IChunk chunk){
            var p=new ChunkPos(chunk.getX(),chunk.getZ());if(!ALL.contains(p))return CompletableFuture.completedFuture(null);
            try{
                yes(runtime!=null,"actual initial lighting fixture runtime");
                // Hydrated DONE chunks intentionally revisit CFRD/lighting in
                // current Core. Do NOT re-author the diagnostic pool when the
                // actual durable current WAL projection is already acknowledged.
                if(chunk.getExtraData().contains(PROJECTION)){
                    String prior=chunk.getExtraData().getString(PROJECTION);
                    if(runtime.journal().isChunkApplied(runtime.worldKey(),p,prior)){
                        yes(lightingReuse.add(p),"duplicate cold ACK reuse");
                        return PnxCrossChunkFinalizer.afterLighting(runtime,level,chunk);
                    }
                }
                yes(lightingCallbacks.add(p),"actual initial lighting fixture owner");
                // The normal terrain and all native generation stages ran
                // normally. Author the isolated dry pool only in this test
                // post-initial-lighting hook; no claim about client lighting.
                for(int x=NativeFencedInitialPhysicsGroupProbe.LOW_X;x<=NativeFencedInitialPhysicsGroupProbe.HIGH_X;x++)
                    for(int z=NativeFencedInitialPhysicsGroupProbe.LOW_Z;z<=NativeFencedInitialPhysicsGroupProbe.HIGH_Z;z++){
                        if((x>>4)!=p.x()||(z>>4)!=p.z())continue;
                        for(int y=NativeFencedInitialPhysicsGroupProbe.FLOOR;y<=NativeFencedInitialPhysicsGroupProbe.TOP;y++)
                            for(int l=0;l<=1;l++)chunk.setBlockState(x&15,y,z&15,fixtureState(x,y,z,l,false),l);
                    }
                String digest=runtime.journal().placementDigestFor(p);
                chunk.getExtraData().putString(PROJECTION,digest);
                return PnxCrossChunkFinalizer.afterLighting(runtime,level,chunk);
            }catch(Throwable failure){return CompletableFuture.failedFuture(failure);}
        }
        @Override public CompletableFuture<Void> afterChunkStorageComplete(IChunk chunk){
            var p=new ChunkPos(chunk.getX(),chunk.getZ());
            if(!ALL.contains(p))return CompletableFuture.completedFuture(null);
            yes(runtime!=null&&storageCallbacks.add(p),"actual single storage COMPLETE callback");
            var c=(Chunk)chunk;
            yes(c.isGenerationComplete()&&c.isGenerationPublicationPending()&&!c.isAvailable(),"Core storage COMPLETE prematurely visible");
            if(BOUNDARY.contains(p))try{
                String digest=chunk.getExtraData().getString(PROJECTION);
                if(!runtime.journal().isChunkApplied(runtime.worldKey(),p,digest))
                    yes(boundaryBaseline.putIfAbsent(p,hash(c,false,false))==null,"duplicate frontier baseline");
            }catch(Exception failure){return CompletableFuture.failedFuture(failure);}
            return PnxCrossChunkFinalizer.publishAfterStorageComplete(runtime,level,chunk);
        }
    }
    @Override public void onLoad(){
        try{
            yes(Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")&&Files.readString(Path.of(".pnxterra-private-group-fixture"))
                    .equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked native hook fixture");
            Registries.GENERATOR.register("warmgroupfixture",HookGenerator.class);
        }catch(Exception failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            Level level=getServer().getDefaultLevel();yes(level.getGenerator() instanceof HookGenerator,"registered actual Normal fixture generator");
            var gen=(HookGenerator)level.getGenerator();
            gen.runtime=PnxGenerationJournalRuntime.open(Path.of("fixture-wal"),level,0);
            boolean cold=System.getProperty("pnxterra.privategroup.mode","").equals("actual-hook-cold");
            if(cold){if(LIQUID_FLOW&&(!LIQUID_FLOW_AFTER_RESTART||Files.exists(Path.of(".native-postflow-reopen"))))coldLiquidFlowPublished(level,gen);else if(ENVELOPE_WARM&&(!LIQUID_MATERIAL||LIQUID_RELEASE))coldWarmEnvelopePublished(level,gen);else if(ENVELOPE_ONLY)coldEnvelope(level,gen);else if(RECEIPT_ONLY)coldReceipt(level,gen);else cold(level,gen);return;}
            var j=gen.runtime.journal();var world=gen.runtime.worldKey();
            if(LIQUID_MATERIAL)writeIndependentLiquidSchedule();
            for(var p:ALL){
                if(BOUNDARY.contains(p)){j.appendAnchorStarted(world,p);j.appendAnchorCompleted(world,p);continue;}
                var roots=NativeFencedInitialPhysicsGroupProbe.ROOTS.stream().filter(r->r.chunk().equals(p)).toList();var r=roots.getFirst();
                // WAL contains the real winning air cell immediately beneath the
                // authored column and its actual physics root, no fake digest.
                var record=new PlacementRecord(new PlacementKey(world,20261228,p,"private_group_fixture","dry_pool",r.x(),r.y(),r.z(),0,1),
                        List.of(new BlockWrite(r.x(),r.y(),r.z(),0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),roots);
                j.appendAnchorStarted(world,p);j.appendPlacement(record);j.appendAnchorCompleted(world,p);
            }
            FixtureWarmGroupPublication.install(level,gen.runtime,REQUESTED,OWNERS,BOUNDARY,exact->{
                var expected=new TreeMap<ChunkPos,String>();
                for(var e:exact.entrySet())expected.put(e.getKey(),hash(e.getValue(),!LIQUID_MATERIAL&&(!RECEIPT_ONLY||ENVELOPE_DISPATCH||ENVELOPE_WARM),false));
                yes(gen.boundaryBaseline.keySet().equals(BOUNDARY),"native frontier actual storage callbacks missing");var allExpected=new TreeMap<>(expected);allExpected.putAll(gen.boundaryBaseline);
                StringBuilder rows=new StringBuilder();for(var e:allExpected.entrySet())rows.append(e.getKey().x()).append('\t').append(e.getKey().z()).append('\t').append(e.getValue()).append('\n');
                Files.writeString(Path.of("independent-final.tsv"),rows,StandardOpenOption.CREATE_NEW);
                if(MUTATE_BOUNDARY){
                    var q=new TreeSet<>(BOUNDARY).getFirst();int x=q.x()*16+8,z=q.z()*16+8;
                    j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,q,"private_group_fixture","boundary_mutation",x,80,z,0,2),
                            List.of(new BlockWrite(x,80,z,0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),List.of()));
                }
                return ENVELOPE_WARM?allExpected:expected;
            });
            // Only request the central COMPLETE. Actual storage callback must
            // drive the other three without waiting on this public future.
            var p=REQUESTED.getFirst();
            level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE).whenComplete((c,failure)->{
                if(failure!=null){
                    if(LIQUID_REFUSED){getServer().getScheduler().scheduleTask(this,()->{
                        try{
                            String reason=failure.toString();for(Throwable cause=failure.getCause();cause!=null;cause=cause.getCause())reason+=" "+cause;
                            yes(reason.contains("Unsupported private cold normal material"),"unexpected dry-scope water refusal "+reason);
                            yes(j.stats().appliedChunkCount()==0&&!Files.exists(Path.of("native-liquid-captured.tsv")),"dry scope emitted ACK or captured water");
                            var expected=readIndependentFinal();
                            for(var q:ALL){var heldChunk=(Chunk)level.getPhysicalChunkIfLoaded(q.x(),q.z());yes(heldChunk!=null&&heldChunk.hasPersistentGenerationPublicationHold()&&heldChunk.hasGenerationCheckpointPin()&&!heldChunk.isAvailable()
                                &&hash(heldChunk,false,true).equals(expected.get(q))&&hash(heldChunk,false,false).equals(expected.get(q)),"dry refusal changed held baseline "+q);}
                            getLogger().info("ACTUAL_NATIVE_LIQUID_DRY_SCOPE_REFUSED rawLiveBaseline=12 ACK=0 all held pins=12 no capture");
                        }catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
                    });return;}
                    if(MUTATE_BOUNDARY){getServer().getScheduler().scheduleTask(this,()->{
                        try{
                            yes(j.stats().appliedChunkCount()==0,"changed frontier caused native ACK");
                            for(var q:ALL){var raw=level.getPhysicalChunkIfLoaded(q.x(),q.z());if(raw instanceof Chunk ch)yes(!ch.hasPersistentGenerationPublicationHold()&&!ch.hasWarmGenerationCheckpointPin()&&!ch.getExtraData().contains(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY)&&!ch.isAvailable(),"changed boundary entered native hold or publication "+q);}
                            String reason=failure.toString();for(Throwable cause=failure.getCause();cause!=null;cause=cause.getCause())reason+=" "+cause;
                            yes(reason.contains("Boundary WAL projection changed")||reason.contains("Boundary WAL changed"),"unexpected failure: "+reason);
                            getLogger().info("ACTUAL_GROUP_HOOK_BOUNDARY_MUTATION_REFUSED owners=4 boundary=8 ACK=0 no held native state");
                        }catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
                    });return;}
                    getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);return;
                }
                getServer().getScheduler().scheduleTask(this,()->{
                    try{yes(!MUTATE_BOUNDARY,"changed boundary accepted");if(ENVELOPE_WARM)verifyEnvelopeReleasedPublic(level,gen,readIndependentFinal(),false);else verifyPublished(level,gen,false);}
                    catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
                });
            });
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    void coldWarmEnvelopePublished(Level level,HookGenerator gen){
        var futures=ALL.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{yes(error==null,"warm released cold COMPLETE refused");verifyEnvelopeReleasedPublic(level,gen,readIndependentFinal(),true);}
            catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        }));
    }
    void coldEnvelope(Level level,HookGenerator gen){
        var futures=ALL.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{
                if(ENVELOPE_RELEASE&&Files.exists(Path.of(".native-envelope-released-reopen"))){
                    yes(error==null&&futures.stream().allMatch(f->f.isDone()&&!f.isCompletedExceptionally()),"released cold envelope not publicly COMPLETE");
                    verifyEnvelopeReleasedPublic(level,gen,readIndependentFinal(),true);return;
                }
                yes(error!=null&&futures.stream().allMatch(CompletableFuture::isCompletedExceptionally),"native envelope member escaped public COMPLETE");
                var lines=Files.readAllLines(Path.of("native-envelope-pending.tsv"));
                var receipt=InitialPhysicsNativeFrontierReceipt.decode(lines.getFirst());yes(lines.size()==ALL.size()+1,"complete independent physical proof");
                var members=new TreeMap<ChunkPos,NativeFrontierCheckpoint.Member>();
                var physical=new TreeMap<ChunkPos,Chunk>();var j=gen.runtime.journal();var world=gen.runtime.worldKey();
                for(var row:lines.subList(1,lines.size())){
                    var t=row.split("\\t");yes(t.length==11,"native envelope proof row");
                    var p=new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1]));
                    var ticks=new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[3]),Long.parseLong(t[4]),t[5],t[6]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[7]),Long.parseLong(t[8]),t[9],t[10]));
                    members.put(p,new NativeFrontierCheckpoint.Member(t[2],ticks));
                    var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());
                    yes(c!=null&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated(),"missing physically retained envelope "+p);
                    physical.put(p,c);
                }
                if(ENVELOPE_RUNNING&&Files.exists(Path.of(".native-envelope-running-reopen"))){
                    var hold=physical.firstEntry().getValue().requireGenerationPublicationHold();
                    if(ENVELOPE_SETTLED){
                        var expected=readIndependentFinal();
                        if(LIQUID_SEAL){
                            var finalProof=readLiquidFinal();var finalTicks=finalProof.finalTicks();
                            if(LIQUID_RECOVER_RELEASE){
                                if(LIQUID_MUTATED){
                                    try{NativeFrontierCheckpoint.acknowledgeRecoveredLiquidSettledFixture(level,j,world,REQUESTED,receipt,physical,members,expected,finalTicks);throw new AssertionError("mutated water schedule admitted ACK");}
                                    catch(IOException|IllegalStateException refused){yes(refused.getMessage().contains("raw native tick checkpoint differs"),"unexpected liquid tick mutation refusal "+refused);}
                                    yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"mutated liquid queue escaped hold");
                                    getLogger().info("ACTUAL_NATIVE_LIQUID_MUTATED_SCOPE_REFUSED ACK=0 all held pins=0 no replay");return;
                                }
                                var ack=NativeFrontierCheckpoint.acknowledgeRecoveredLiquidSettledFixture(level,j,world,REQUESTED,receipt,physical,members,expected,finalTicks);
                                yes(ack.phase().equals(finalProof.phase())&&ack.sequences().size()==12&&j.stats().appliedChunkCount()==12,"cold liquid ACK differs");
                                if(LIQUID_PREFIX&&Files.exists(Path.of(".native-liquid-ack-only"))){
                                    yes(physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"liquid ACK prefix source escaped hold");
                                    getLogger().info("ACTUAL_NATIVE_LIQUID_ACK_HELD_PASS ACK=12 scheduled=30 all held pins=0 no replay");return;
                                }
                                var released=NativeFrontierCheckpoint.releaseRecoveredLiquidAckedFixture(level,j,world,REQUESTED,receipt,physical,members,expected,finalTicks,()->{
                                    for(var q:ALL){var c=physical.get(q);yes(level.getChunkIfLoaded(q.x(),q.z())==null&&level.getChunkAsync(q.x(),q.z()).isCompletedExceptionally()&&!c.isAvailable()&&!c.isInitiated()&&c.isNativeEnvelopeGroupFenced(),"liquid intermediate release escaped runtime gate");}
                                });
                                yes(released.equals(ack.phase()),"liquid released wrong phase");
                                var publicFutures=ALL.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
                                CompletableFuture.allOf(publicFutures.toArray(CompletableFuture[]::new)).whenComplete((none,failure)->getServer().getScheduler().scheduleTask(this,()->{
                                    try{yes(failure==null,"public liquid COMPLETE refused after recovered release "+failure);verifyEnvelopeReleasedPublic(level,gen,expected,false);}
                                    catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
                                }));return;
                            }
                            var observed=NativeFrontierCheckpoint.observeLiquidSettledFixture(level,j,world,REQUESTED,receipt,physical,members,expected,finalTicks);
                            yes(observed.phase().equals(finalProof.phase()),"cold independent liquid SETTLED hash differs");
                            try(var unexpected=NativeFrontierCheckpoint.reserveFixture(level,j,world,REQUESTED,receipt,physical,members)){throw new AssertionError("liquid SETTLED admitted as PENDING "+unexpected.proof());}
                            catch(IOException refused){yes(refused.getMessage().contains("raw/live envelope phase mismatch"),"unexpected liquid SETTLED pending refusal "+refused);}
                            yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"liquid SETTLED escaped cold hold");
                            int count=observed.finalTicks().values().stream().mapToInt(t->t.scheduled().count()).sum();
                            getLogger().info("ACTUAL_NATIVE_LIQUID_SETTLED_COLD_PASS scheduled="+count+" nativeCells=2359296 ACK=0 all held pins=0 no replay effects="+observed.phase().effectsSha256());return;
                        }
                        if(ENVELOPE_ACK){
                            long before=j.stats().appliedChunkCount();
                            yes(before==(ENVELOPE_ACK_PREFIX?5:12),"unexpected actual cold ACK prefix "+before);
                            if(Files.exists(Path.of(".native-envelope-release-physical-mutation"))){
                                try{NativeFrontierCheckpoint.releaseRecoveredAckedFixture(level,j,world,REQUESTED,receipt,physical,members,expected,()->{throw new AssertionError("altered physical release callback entered");});
                                    throw new AssertionError("altered ACKed physical release accepted");}
                                catch(IOException refused){yes(refused.getMessage().contains("raw/live independent SETTLED terrain differs"),"unexpected physical release refusal "+refused);}
                                yes(j.stats().appliedChunkCount()==12&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"altered ACKed physical release escaped hold");
                                getLogger().info("ACTUAL_NATIVE_ENVELOPE_RELEASE_PHYSICAL_MUTATION_REFUSED ACK=12 all held pins=0 no replay");return;
                            }
                            var ack=NativeFrontierCheckpoint.acknowledgeRecoveredSettledFixture(level,j,world,REQUESTED,receipt,physical,members,expected);
                            yes(ack.sequences().size()==ALL.size()&&j.stats().appliedChunkCount()==ALL.size(),"cold exact envelope ACK recovery incomplete");
                            yes(physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.hasPrivateColdGenerationRuntime()&&!c.isAvailable()&&!c.isInitiated()),"recovered ACK escaped hold/activated");
                            for(var p:ALL)yes(j.isChunkApplied(world,p,j.placementDigestFor(p)),"recovered ACK digest differs");
                            if(ENVELOPE_RELEASE){
                                if(ENVELOPE_RELEASE_MUTATION){
                                    var q=new TreeSet<>(BOUNDARY).getFirst();int x=q.x()*16+8,z=q.z()*16+8;
                                    j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,q,"private_group_fixture","after_ack_before_release_mutation",x,80,z,0,2),
                                            List.of(new BlockWrite(x,80,z,0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),List.of()));
                                    try{NativeFrontierCheckpoint.releaseRecoveredAckedFixture(level,j,world,REQUESTED,receipt,physical,members,expected,()->{throw new AssertionError("stale ACK release callback entered");});
                                        throw new AssertionError("stale ACK admitted release");}
                                    catch(IOException|IllegalStateException refused){
                                        String reason=refused.toString();yes(reason.contains("Cold SETTLED projection or ACK differs")||reason.contains("Read-only WAL boundary differs from receipt"),"unexpected stale ACK release refusal "+reason);}
                                    yes(j.stats().appliedChunkCount()==12&&!j.isChunkApplied(world,q,j.placementDigestFor(q))&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"stale ACK release escaped hold");
                                    for(var e:physical.entrySet())yes(hash(e.getValue(),false,true).equals(expected.get(e.getKey()))&&hash(e.getValue(),false,false).equals(expected.get(e.getKey())),"stale ACK release changed native final terrain");
                                    getLogger().info("ACTUAL_NATIVE_ENVELOPE_RELEASE_SOURCE_MUTATION_REFUSED previousACK=12 currentChangedProjectionUnacked all held pins=0 no replay");return;
                                }
                                var phase=NativeFrontierCheckpoint.releaseRecoveredAckedFixture(level,j,world,REQUESTED,receipt,physical,members,expected,()->{
                                    for(var p:ALL){var c=physical.get(p);
                                        yes(level.getChunkIfLoaded(p.x(),p.z())==null&&level.getChunkAsync(p.x(),p.z()).isCompletedExceptionally()
                                                &&!c.isAvailable()&&!c.isInitiated()&&c.isNativeEnvelopeGroupFenced()&&!c.hasPersistentGenerationPublicationHold(),"runtime group gate escaped after durable marker removal");
                                    }
                                    if(ENVELOPE_RELEASE_CRASH){
                                        getLogger().info("ACTUAL_NATIVE_ENVELOPE_RELEASE_FENCED_CRASH_POINT ACK=12 nativeCells=2359296 all raw holds removed runtime gate closed pins=12 no ordinary init");
                                        Thread.sleep(10000);throw new AssertionError("controlled release-fenced kill did not arrive");
                                    }
                                });
                                yes(phase.equals(ack.phase()),"released ACKed SETTLED identity changed");
                                var publicFutures=ALL.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
                                CompletableFuture.allOf(publicFutures.toArray(CompletableFuture[]::new)).whenComplete((none,failure)->getServer().getScheduler().scheduleTask(this,()->{
                                    try{yes(failure==null,"public COMPLETE refused after verified native release "+failure);verifyEnvelopeReleasedPublic(level,gen,expected,false);}
                                    catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
                                }));
                                return;
                            }
                            getLogger().info("ACTUAL_NATIVE_ENVELOPE_ACK_COLD_PASS before="+before+" ACK=12 nativeCells=2359296 all held pins=0 no replay effects="+ack.phase().effectsSha256());return;
                        }
                        if(Files.exists(Path.of(".native-envelope-settled-mutation"))){
                            try{NativeFrontierCheckpoint.observeSettledFixture(level,j,world,REQUESTED,receipt,physical,members,expected);throw new AssertionError("altered SETTLED frontier accepted");}
                            catch(IOException refused){yes(refused.getMessage().contains("raw/live independent SETTLED terrain differs"),"unexpected SETTLED mutation refusal "+refused);}
                            yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"altered SETTLED escaped cold hold");
                            getLogger().info("ACTUAL_NATIVE_ENVELOPE_SETTLED_MUTATION_REFUSED owners=4 boundary=8 ACK=0 all held pins=0 no replay");return;
                        }
                        var settled=NativeFrontierCheckpoint.observeSettledFixture(level,j,world,REQUESTED,receipt,physical,members,expected);
                        try(var unexpected=NativeFrontierCheckpoint.reserveFixture(level,j,world,REQUESTED,receipt,physical,members)){throw new AssertionError("SETTLED admitted as PENDING "+unexpected.proof());}
                        catch(IOException refused){
                            yes(refused.getMessage().contains("raw/live envelope phase mismatch"),"unexpected SETTLED PENDING refusal "+refused);}
                        yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"SETTLED escaped cold hold");
                        getLogger().info("ACTUAL_NATIVE_ENVELOPE_SETTLED_COLD_OBSERVATION_PASS owners=4 boundary=8 nativeCells=2359296 ACK=0 all held pins=0 no replay effects="+settled.effectsSha256());return;
                    }
                    var running=org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.pending(hold).begin();
                    yes(physical.values().stream().allMatch(c->c.getExtraData().getString(org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(running.encode())),"not exact hydrated RUNNING receipt");
                    try(var unexpected=NativeFrontierCheckpoint.reserveFixture(level,j,world,REQUESTED,receipt,physical,members)){throw new AssertionError("RUNNING admitted for PENDING replay "+unexpected.proof());}
                    catch(IOException refused){yes(refused.getMessage().contains("raw/live envelope phase mismatch"),"wrong RUNNING refusal "+refused);}
                    yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"RUNNING escaped quarantine");
                    getLogger().info("ACTUAL_NATIVE_ENVELOPE_RUNNING_REOPEN_REFUSED owners=4 boundary=8 ACK=0 all held pins=0 no replay");return;
                }
                if(ENVELOPE_MUTATION){
                    try(var unexpected=NativeFrontierCheckpoint.reserveFixture(level,j,world,REQUESTED,receipt,physical,members)){throw new AssertionError("changed physical frontier accepted "+unexpected.proof());}
                    catch(IOException refused){yes(refused.getMessage().contains("raw/live envelope physical terrain differs"),"wrong changed frontier rejection "+refused);}
                    yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"changed exterior escaped quarantine or leaked cold pin");
                    getLogger().info("ACTUAL_NATIVE_ENVELOPE_FRONTIER_CHANGED_REFUSED owners=4 boundary=8 ACK=0 all held pins=0");return;
                }
                var hold=physical.firstEntry().getValue().requireGenerationPublicationHold();
                try{level.reserveColdNativeEnvelope(hold,physical.values().stream().limit(11).toList());throw new AssertionError("missing exterior accepted");}
                catch(IllegalArgumentException refused){yes(refused.getMessage().contains("Incomplete native cold envelope"),"wrong incomplete scope rejection");}
                yes(physical.values().stream().noneMatch(Chunk::hasGenerationCheckpointPin),"incomplete scope pinned prefix");
                long cells;
                var lease=NativeFrontierCheckpoint.reserveFixture(level,j,world,REQUESTED,receipt,physical,members);
                boolean retainedForDispatch=false;
                try{
                    var observed=lease.proof();cells=observed.cells();
                    yes(cells==2359296&&observed.hold().isNativeEnvelope()&&observed.hold().effectOwners().size()==4&&observed.hold().owners().size()==12,"exact native envelope scope");
                    yes(physical.values().stream().allMatch(Chunk::hasGenerationCheckpointPin),"physical pins missing");
                    try{level.reserveColdNativeEnvelope(hold,new ArrayList<>(physical.descendingMap().values()));throw new AssertionError("reverse/overlap acquired");}
                    catch(IllegalStateException refused){yes(refused.getMessage().contains("exclusive primary Level"),"wrong overlap rejection");}
                    try{level.reserveColdGenerationOwnersWithFrozenTicks(observed.hold(),physical.values());throw new AssertionError("legacy reservation admitted exterior as effect owner");}
                    catch(IllegalStateException refused){yes(refused.getMessage().contains("exclusive primary Level"),"wrong legacy rejection "+refused);}
                    var c=physical.get(new TreeSet<>(BOUNDARY).getFirst());
                    yes(!c.unload(false,false),"pinned frontier unloaded");
                    try{c.setBlockState(0,80,0,org.powernukkitx.block.BlockAir.STATE,0);throw new AssertionError("raw block setter wrote held exterior");}
                    catch(IllegalStateException refused){yes(refused.getMessage().contains("Held native envelope block writes"),"wrong held setter rejection");}
                    try{c.getAndSetBlockState(0,80,0,org.powernukkitx.block.BlockAir.STATE,0);throw new AssertionError("getAndSet wrote held exterior");}
                    catch(IllegalStateException refused){yes(refused.getMessage().contains("Held native envelope block writes"),"wrong held getAndSet rejection");}
                    var unsafe=new org.powernukkitx.level.format.UnsafeChunk(c);
                    try{unsafe.setBlockState(0,80,0,org.powernukkitx.block.BlockAir.STATE,0);throw new AssertionError("unsafe setter wrote held exterior");}
                    catch(IllegalStateException refused){yes(refused.getMessage().contains("Held native envelope unsafe block writes"),"wrong unsafe setter rejection");}
                    try{unsafe.getAndSetBlockState(0,80,0,org.powernukkitx.block.BlockAir.STATE,0);throw new AssertionError("unsafe getAndSet wrote held exterior");}
                    catch(IllegalStateException refused){yes(refused.getMessage().contains("Held native envelope unsafe block writes"),"wrong unsafe getAndSet rejection");}
                    var foreign=CompletableFuture.supplyAsync(()->{try{lease.proof();return false;}catch(IllegalStateException refused){return refused.getMessage().contains("Foreign cold native envelope thread");}}).join();
                    yes(foreign,"foreign thread gained lease");
                    lease.verifyAgain();
                    if(ENVELOPE_RUNNING){
                        var running=lease.markRunningForFixture();
                        yes(running.phase().phase()==org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.Phase.RUNNING&&running.cells()==cells,"RUNNING atomic readback");
                        try{lease.proof();throw new AssertionError("expired PENDING lease remained usable");}
                        catch(IllegalStateException refused){yes(refused.getMessage().contains("PENDING observation expired"),"wrong stale lease refusal");}
                        if(ENVELOPE_DISPATCH){
                            var batch=lease.dispatchForFixture();
                            retainedForDispatch=true;
                            if(ENVELOPE_DISPATCH_MUTATION){
                                var q=new TreeSet<>(BOUNDARY).getFirst();int x=q.x()*16+8,z=q.z()*16+8;
                                j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,q,"private_group_fixture","dispatch_after_admission_mutation",x,80,z,0,2),
                                    List.of(new BlockWrite(x,80,z,0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),List.of()));
                                getServer().getScheduler().scheduleDelayedTask(this,()->observeEnvelopeDispatchMutation(level,gen,batch,physical,members),20);
                            }else getServer().getScheduler().scheduleDelayedTask(this,()->observeEnvelopeDispatch(level,gen,lease,batch,physical,0),20);
                            return;
                        }
                        if(ENVELOPE_ACTIVATION){
                            lease.inspectEffectOwnerRolesForFixture();
                            yes(physical.values().stream().noneMatch(Chunk::hasPrivateColdGenerationRuntime),"inspection leaked internal activation");
                        }
                    }
                }finally{if(!retainedForDispatch)lease.close();}
                yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&!c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"lease escaped quarantine or leaked pins");
                if(ENVELOPE_RUNNING){
                    var running=org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.pending(hold).begin();
                    yes(physical.values().stream().allMatch(c->c.getExtraData().getString(org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(running.encode())),"RUNNING marker not common");
                    getLogger().info((ENVELOPE_ACTIVATION?"ACTUAL_NATIVE_ENVELOPE_EFFECT_ROLE_INSPECTION_PASS":"ACTUAL_NATIVE_ENVELOPE_RUNNING_DURABLE")+" owners=4 boundary=8 rawCells="+cells+" ACK=0 all held pins=0 "+(ENVELOPE_ACTIVATION?"activated4 frontier8 frozen write refusal no effects":"no effects"));return;
                }
                try(var repeat=NativeFrontierCheckpoint.reserveFixture(level,j,world,REQUESTED,receipt,physical,members)){yes(repeat.proof().cells()==cells,"reacquire exact envelope after close");}
                getLogger().info("ACTUAL_NATIVE_ENVELOPE_PENDING_COLD_PASS owners=4 boundary=8 rawCells="+cells+" ACK=0 legacy refusal lease12/12 overlap/missing/write/foreign refused pins=0");
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        }));
    }
    void coldReceipt(Level level,HookGenerator gen){
        var futures=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{
                yes(error!=null&&futures.stream().allMatch(CompletableFuture::isCompletedExceptionally),"V4 held owner escaped public COMPLETE");
                var lines=Files.readAllLines(Path.of("boundary-pending-proof.tsv"));var expected=InitialPhysicsGroupReceipt.decode(lines.getFirst());
                yes(expected.hasBoundaryProjections()&&expected.phase()==InitialPhysicsGroupReceipt.Phase.PENDING&&lines.size()==5,"independent V4 receipt checkpoint");
                var ticks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();for(var row:lines.subList(1,lines.size())){
                    var t=row.split("\t");yes(t.length==10,"exact independent tick proof row");var p=new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1]));
                    ticks.put(p,new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[2]),Long.parseLong(t[3]),t[4],t[5]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[6]),Long.parseLong(t[7]),t[8],t[9])));
                }
                var physical=new TreeMap<ChunkPos,Chunk>();var nativeInputs=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();var wal=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();var j=gen.runtime.journal();var world=gen.runtime.worldKey();
                if(RECEIPT_MUTATION){var q=new TreeSet<>(BOUNDARY).getFirst();int x=q.x()*16+8,z=q.z()*16+8;
                    j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,q,"private_group_fixture","cold_boundary_mutation",x,80,z,0,2),List.of(new BlockWrite(x,80,z,0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),List.of()));}
                ColdBoundaryWalEvidence.Proof sourceProof=null;
                if(RECEIPT_MUTATION){try{ColdBoundaryWalEvidence.readPending(j,expected,world,REQUESTED,0);throw new AssertionError("changed V4 cold source proof accepted");}
                    catch(IllegalStateException|IOException refusal){yes(refusal.getMessage().contains("boundary differs")||refusal.getMessage().contains("closure")||refusal.getMessage().contains("projection or ACK"),"unexpected source proof refusal "+refusal);}}
                else {sourceProof=ColdBoundaryWalEvidence.readPending(j,expected,world,REQUESTED,0);yes(sourceProof.projections().keySet().equals(Set.copyOf(ALL))&&sourceProof.sourceAnchors().size()==ALL.size(),"complete native fixture source envelope");}
                // Actual marked generator fixture uses one explicitly completed
                // source per target (reach zero). The same receipt cannot
                // certify the real R16 reach256 or even missing reach16 donors.
                try{ColdBoundaryWalEvidence.readPending(j,expected,world,REQUESTED,16);throw new AssertionError("incomplete wider source radius accepted");}
                catch(IOException refusal){yes(refusal.getMessage().contains("Incomplete required source anchor"),"unexpected wider source refusal "+refusal);}
                for(var p:ALL){var records=j.placementsFor(p);var digest=PlacementDigest.compute(records,p);yes(digest.equals(j.placementDigestFor(p))&&j.isAnchorCompleted(world,p)&&!j.isChunkApplied(world,p,digest),"cold WAL envelope differs "+p);wal.put(p,new InitialPhysicsOwnerClosure.Projection(p,digest,PlacementProjection.resolvePhysics(records,p)));}
                for(var p:OWNERS){
                    var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());yes(c!=null&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated(),"actual V4 physical hold missing "+p);
                    var baseline=expected.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256();
                    yes(hash(c,false,true).equals(baseline)&&hash(c,false,false).equals(baseline),"V4 raw and hydrated baseline differed "+p);
                    physical.put(p,c);nativeInputs.put(p,new InitialPhysicsOwnerClosure.Projection(p,baseline,wal.get(p).intents()));
                }
                if(RECEIPT_MUTATION){
                    try{expected.verifyInputsWithBoundary(world,REQUESTED,nativeInputs,wal);throw new AssertionError("changed cold V4 frontier accepted");}
                    catch(IllegalStateException refusal){yes(refusal.getMessage().contains("independently revalidated owner/boundary"),"unexpected V4 boundary refusal "+refusal);}
                }else expected.verifyInputsWithBoundary(world,REQUESTED,nativeInputs,wal);
                yes(NativeFrozenTickCheckpoint.verifyColdBound(level,physical,expected,ticks).equals(ticks),"raw V4 receipt, hold or native queue mismatched");
                if(sourceProof!=null){yes(sourceProof.projections().equals(wal),"independent source envelope and actual WAL read differ");ColdBoundaryWalEvidence.verifyAgain(j,sourceProof);System.out.printf("ACTUAL_V4_COLD_COMPLETE_SOURCE_ENVELOPE reach=0 targets=%d anchors=%d wider16 refused%n",ALL.size(),sourceProof.sourceAnchors().size());}
                try{WalBoundColdPendingPreflight.verify(level,expected,REQUESTED,physical,ticks,j);throw new AssertionError("legacy v3 bridge admitted V4");}
                catch(IllegalStateException refusal){yes(refusal.getMessage().contains("V4 requires"),"unexpected old bridge refusal "+refusal);}
                yes(j.stats().appliedChunkCount()==0,"V4 observation manufactured ACK");
                for(var c:physical.values())yes(c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated(),"V4 read-only proof released native owner");
                getLogger().info((RECEIPT_MUTATION?"ACTUAL_V4_BOUNDARY_CHANGED_REFUSED":"ACTUAL_V4_BOUNDARY_PENDING_COLD_PASS")+" owners=4 boundary=8 rawCells=786432 ACK=0 V3 refusal no native mutation");
            }catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
        }));
    }
    void observeEnvelopeDispatchMutation(Level level,HookGenerator gen,org.powernukkitx.level.OwnedNormalUpdateBatch batch,Map<ChunkPos,Chunk> physical,Map<ChunkPos,NativeFrontierCheckpoint.Member> members){
        try{
            yes(batch.hasFailed()&&!batch.hasStarted()&&batch.drained().isCompletedExceptionally()&&batch.actorCascadesProcessed()==0,"mutated source admitted dispatch");
            try{batch.drained().join();throw new AssertionError("mutation did not poison direct batch");}
            catch(CompletionException refused){String reason=refused.toString();for(Throwable cause=refused.getCause();cause!=null;cause=cause.getCause())reason+=" "+cause;
                yes(reason.contains("Cold boundary evidence changed")||reason.contains("Boundary WAL projection changed")||reason.contains("Boundary WAL changed")||reason.contains("receipt does not match")||reason.contains("Read-only WAL boundary differs from receipt")||reason.contains("Incomplete or changed bidirectional owner closure"),"unexpected source mutation reason "+reason);}
            for(var e:physical.entrySet()){
                var p=e.getKey();var c=e.getValue();
                yes(hash(c,false,true).equals(members.get(p).terrain())&&hash(c,false,false).equals(members.get(p).terrain()),"source mutation changed native terrain "+p);
                yes(c.hasGenerationCheckpointPin()&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated()&&level.getChunkIfLoaded(p.x(),p.z())==null,"source mutation escaped quarantine");
                yes(c.hasPrivateColdGenerationRuntime()==OWNERS.contains(p),"source mutation changed native role");
            }
            yes(!level.hasQueuedNormalUpdatesForNativeEnvelope(physical.values().iterator().next().requireGenerationPublicationHold(),physical.values())&&gen.runtime.journal().stats().appliedChunkCount()==0,"mutated batch queue or ACK leaked");
            getLogger().info("ACTUAL_NATIVE_ENVELOPE_DISPATCH_LATE_SOURCE_REFUSED direct=0 actorCausal=0 nativeCells=2359296 rawLiveBaseline=12 ACK=0 all held pins=12");
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
    void verifyEnvelopeReleasedPublic(Level level,HookGenerator gen,Map<ChunkPos,String> expected,boolean cold)throws Exception{
        var j=gen.runtime.journal();var phaseKey=org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY;
        for(var p:ALL){
            var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());
            yes(c!=null&&c.isInitiated()&&c.isAvailable()&&!c.hasGenerationCheckpointPin()&&!c.hasPersistentGenerationPublicationHold()
                &&!c.isNativeEnvelopeGroupFenced()&&!c.isGenerationPublicationPending()&&level.getChunkIfLoaded(p.x(),p.z())==c
                &&level.getChunkAsync(p.x(),p.z()).getNow(null)==c,"released public chunk unavailable or held "+p);
            yes(org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.decode(c.getExtraData().getString(phaseKey)).phase()==org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.Phase.SETTLED,"released SETTLED receipt missing "+p);
            yes(hash(c,false,true).equals(expected.get(p))&&hash(c,false,false).equals(expected.get(p)),"released public native state differs "+p);
            yes(j.isChunkApplied(gen.runtime.worldKey(),p,j.placementDigestFor(p)),"released public WAL ACK differs "+p);
        }
        yes(j.stats().appliedChunkCount()==ALL.size(),"released public ACK count differs");
        if(LIQUID_RELEASE||LIQUID_RECOVER_RELEASE){
            var finalProof=readLiquidFinal();var physical=new TreeMap<ChunkPos,Chunk>();for(var p:ALL)physical.put(p,(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z()));
            NativeFrontierCheckpoint.verifyPublishedLiquidQueueFixture(level,physical,finalProof.finalTicks());
            int count=finalProof.finalTicks().values().stream().mapToInt(t->t.scheduled().count()).sum();
            getLogger().info((cold?"ACTUAL_NATIVE_LIQUID_RELEASED_COLD_PASS":"ACTUAL_NATIVE_LIQUID_PUBLIC_RELEASE_PASS")+" ACK=12 publicComplete=12 scheduled="+count+" nativeCells=2359296 holds=0 pins=0 runtimeGate=open no effect replay");
            if(LIQUID_FLOW&&(LIQUID_FLOW_AFTER_RESTART==cold))beginLiquidFlow(level,gen);return;
        }
        getLogger().info((cold?"ACTUAL_NATIVE_ENVELOPE_RELEASED_COLD_PASS":"ACTUAL_NATIVE_ENVELOPE_PUBLIC_RELEASE_PASS")+" ACK=12 publicComplete=12 nativeCells=2359296 holds=0 pins=0 runtimeGate=open no effect replay");
    }
    /** Observe actual ordinary Level ticking-area simulation, not manual
     * scheduler.tick or direct placement of the expected flow destinations. */
    private void beginLiquidFlow(Level level,HookGenerator gen)throws Exception{
        yes(level.getPlayers().isEmpty()&&getServer().getOnlinePlayers().isEmpty(),"marked liquid flow only");
        for(var r:NativeFencedInitialPhysicsGroupProbe.ROOTS)yes(level.getBlockState(r.x(),r.y(),r.z(),0,false).equals(org.powernukkitx.block.BlockAir.STATE),"post-release root not initially air");
        var area=new org.powernukkitx.level.tickingarea.TickingArea("native-liquid-flow-fixture",level.getName(),OWNERS.stream().map(p->new org.powernukkitx.level.tickingarea.TickingArea.ChunkPos(p.x(),p.z())).toArray(org.powernukkitx.level.tickingarea.TickingArea.ChunkPos[]::new));
        long start=level.getCurrentTick();getServer().getTickingAreaManager().addTickingArea(area);
        getServer().getScheduler().scheduleDelayedTask(this,()->observeLiquidFlow(level,gen,area,start,0),1);
    }
    private static boolean water(BlockState state){return state.getIdentifier().equals("minecraft:water")||state.getIdentifier().equals("minecraft:flowing_water");}
    private void observeLiquidFlow(Level level,HookGenerator gen,org.powernukkitx.level.tickingarea.TickingArea area,long start,int round){
        try{
            int wet=0;for(var r:NativeFencedInitialPhysicsGroupProbe.ROOTS)if(water(level.getBlockState(r.x(),r.y(),r.z(),0,false)))wet++;
            if(wet!=4){yes(round<120&&level.getCurrentTick()-start<180,"ordinary native water failed to flow to every root: "+wet);getServer().getScheduler().scheduleDelayedTask(this,()->observeLiquidFlow(level,gen,area,start,round+1),1);return;}
            yes(level.getCurrentTick()>start,"initial liquid flow did not run ordinary world ticks");
            for(var p:OWNERS){var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());yes(c.getBlockUpdateScheduler().getLastTick()>start&&c.isAvailable()&&!c.isGenerationPublicationPending(),"native ordinary scheduled tick did not advance "+p);}
            getServer().getTickingAreaManager().removeTickingArea(area);
            getServer().getScheduler().scheduleDelayedTask(this,()->saveLiquidPostFlow(level,gen,start),1);
        }catch(Throwable bad){getServer().getTickingAreaManager().removeTickingArea(area);getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
    }
    private void saveLiquidPostFlow(Level level,HookGenerator gen,long start){
        try{
            var physical=new TreeMap<ChunkPos,Chunk>();var queueProofs=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();var liveTerrain=new TreeMap<ChunkPos,String>();
            var prior=readLiquidFinal().finalTicks();int retainedRawClock=0;
            for(var p:ALL){
                var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());yes(c!=null&&c.isAvailable()&&!c.isGenerationPublicationPending(),"postflow retained native owner");physical.put(p,c);
                var live=NativeFrozenTickCheckpoint.capturePublicLiquidFlowFixture(level,c);var old=prior.get(p);
                // Cold hydration rebases scheduled clocks without marking the
                // raw queue dirty. An unchanged queue's original absolute raw
                // proof must survive an ordinary save; the exact remaining
                // delays still have to match the currently hydrated live queue.
                var scheduled=c.getBlockUpdateScheduler().hasStorageChanges()?live.scheduled():old.scheduled();
                var random=c.getRandomBlockUpdateScheduler().hasStorageChanges()?live.random():old.random();
                yes(scheduled.count()==live.scheduled().count()&&scheduled.delayIdentity().equals(live.scheduled().delayIdentity()),"ordinary save would lose scheduled delay progress "+p);
                yes(random.equals(live.random()),"ordinary save would lose random queue state "+p);
                if(!scheduled.equals(live.scheduled()))retainedRawClock++;
                queueProofs.put(p,new NativeFrozenTickCheckpoint.Proof(scheduled,random));liveTerrain.put(p,hash(c,false,false));
            }
            getLogger().info("ACTUAL_NATIVE_LIQUID_ORDINARY_SAVE_EXPECTED retainedRawScheduleClocks="+retainedRawClock+" exact relative queues");
            var roots=new ArrayList<String>();for(var r:NativeFencedInitialPhysicsGroupProbe.ROOTS){var state=level.getBlockState(r.x(),r.y(),r.z(),0,false);yes(water(state),"postflow destination ceased water");roots.add(r.x()+"\t"+r.y()+"\t"+r.z()+"\t"+HexFormat.of().formatHex(PnxBlockStateCodec.encode(state)));}
            yes(level.save(true),"ordinary native world save refused");
            NativeFrontierCheckpoint.verifyPublishedLiquidQueueFixture(level,physical,queueProofs);
            for(var e:physical.entrySet())yes(hash(e.getValue(),false,true).equals(liveTerrain.get(e.getKey())),"postflow native save readback differs "+e.getKey());
            var old=readIndependentFinal();yes(!old.equals(liveTerrain),"ordinary water flow did not change original terrain witness");
            var terrainRows=new ArrayList<String>();for(var e:liveTerrain.entrySet())terrainRows.add(e.getKey().x()+"\t"+e.getKey().z()+"\t"+e.getValue());Files.write(Path.of("native-postflow-terrain.tsv"),terrainRows,StandardOpenOption.CREATE_NEW);
            var tickRows=new ArrayList<String>();for(var e:queueProofs.entrySet()){StringBuilder row=new StringBuilder().append(e.getKey().x()).append('\t').append(e.getKey().z());for(var t:List.of(e.getValue().scheduled(),e.getValue().random()))row.append('\t').append(t.count()).append('\t').append(t.clock()).append('\t').append(t.nativeIdentity()).append('\t').append(t.delayIdentity());tickRows.add(row.toString());}
            Files.write(Path.of("native-postflow-queues.tsv"),tickRows,StandardOpenOption.CREATE_NEW);Files.write(Path.of("native-postflow-roots.tsv"),roots,StandardOpenOption.CREATE_NEW);
            yes(gen.runtime.journal().stats().appliedChunkCount()==ALL.size(),"ordinary flow minted or lost ACK");
            getLogger().info("ACTUAL_NATIVE_LIQUID_FLOW_DURABLE_PASS roots=4/4 ordinaryWorldTicks="+(level.getCurrentTick()-start)+" nativeCells=2359296 rawLive=12 ACK=12 originalTerrainChanged no manual tick");
        }catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
    }
    private void coldLiquidFlowPublished(Level level,HookGenerator gen){
        var all=ALL.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
        CompletableFuture.allOf(all.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{
                yes(error==null,"ordinary postflow reload refused "+error);var physical=new TreeMap<ChunkPos,Chunk>();var expected=new TreeMap<ChunkPos,String>();
                for(var row:Files.readAllLines(Path.of("native-postflow-terrain.tsv"))){var t=row.split("\\t");yes(t.length==3&&expected.put(new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1])),t[2])==null,"invalid postflow terrain proof");}
                yes(expected.keySet().equals(Set.copyOf(ALL)),"missing postflow terrain proof");
                for(var p:ALL){var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());yes(c!=null&&c.isAvailable()&&!c.isGenerationPublicationPending()&&!c.hasPersistentGenerationPublicationHold()&&hash(c,false,true).equals(expected.get(p))&&hash(c,false,false).equals(expected.get(p)),"cold postflow native terrain differs "+p);physical.put(p,c);yes(gen.runtime.journal().isChunkApplied(gen.runtime.worldKey(),p,gen.runtime.journal().placementDigestFor(p)),"postflow reload ACK differs");}
                var queues=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();for(var row:Files.readAllLines(Path.of("native-postflow-queues.tsv"))){var t=row.split("\\t");yes(t.length==10,"invalid postflow queue row");var p=new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1]));yes(queues.put(p,new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[2]),Long.parseLong(t[3]),t[4],t[5]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[6]),Long.parseLong(t[7]),t[8],t[9])))==null,"duplicate postflow queue");}
                NativeFrontierCheckpoint.verifyPublishedLiquidQueueFixture(level,physical,queues);
                var roots=Files.readAllLines(Path.of("native-postflow-roots.tsv"));yes(roots.size()==4,"missing flowed root witness");for(var row:roots){var t=row.split("\\t");var state=level.getBlockState(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2]),0,false);yes(water(state)&&HexFormat.of().formatHex(PnxBlockStateCodec.encode(state)).equals(t[3]),"cold ordinary flow root lost "+row);}
                yes(gen.lightingCallbacks.isEmpty()&&gen.runtime.journal().stats().appliedChunkCount()==12,"cold postflow reauthored geometry or changed ACK count");
                getLogger().info("ACTUAL_NATIVE_LIQUID_FLOW_COLD_PASS roots=4/4 nativeCells=2359296 rawLive=12 ACK=12 no reauthor postphysics retained");
            }catch(Throwable bad){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",bad);}
        }));
    }
    static NativeFrontierCheckpoint.LiquidSettlement readLiquidFinal()throws IOException{
        var data=Files.readAllLines(Path.of("native-liquid-sealed.tsv"));yes(data.size()==ALL.size()+1,"incomplete independent final liquid schedule proof");
        var finalTicks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();
        for(var row:data.subList(1,data.size())){
            var t=row.split("\\t");yes(t.length==10,"final liquid scheduled proof row");var p=new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1]));
            var scheduled=new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[2]),Long.parseLong(t[3]),t[4],t[5]);
            var random=new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(t[6]),Long.parseLong(t[7]),t[8],t[9]);
            yes(finalTicks.put(p,new NativeFrozenTickCheckpoint.Proof(scheduled,random))==null,"duplicate final liquid queue owner");
        }
        return new NativeFrontierCheckpoint.LiquidSettlement(org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.decode(data.getFirst()),finalTicks);
    }
    static Map<ChunkPos,String> readIndependentFinal()throws IOException{
        var expected=new TreeMap<ChunkPos,String>();for(String row:Files.readAllLines(Path.of("independent-final.tsv"))){
            var f=row.split("\\t");yes(f.length==3&&expected.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2])==null,"independent TSV duplicate/invalid");}
        return Map.copyOf(expected);
    }
    void observeEnvelopeDispatch(Level level,HookGenerator gen,NativeFrontierCheckpoint.ColdLease lease,org.powernukkitx.level.OwnedNormalUpdateBatch batch,Map<ChunkPos,Chunk> physical,int round){
        try{
            if(!lease.dispatchDrainedForFixture()){
                yes(round<30,"native envelope dispatch did not drain");
                getServer().getScheduler().scheduleDelayedTask(this,()->observeEnvelopeDispatch(level,gen,lease,batch,physical,round+1),20);return;
            }
            var expected=new TreeMap<ChunkPos,String>();for(String row:Files.readAllLines(Path.of("independent-final.tsv"))){
                var f=row.split("\\t");expected.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2]);}
            getLogger().info("NATIVE_ENVELOPE_DISPATCH_ACCOUNTING direct="+batch.drained().join()+" causal="+batch.synchronousCascadesDrained().join()+" actorCausal="+batch.actorCascadesProcessed());
            for(var col:NativeFencedInitialPhysicsGroupProbe.COLUMNS){
                var c=physical.get(ChunkPos.fromBlock(col.x(),col.z()));
                var actual=new ArrayList<String>();for(int y=191;y<=200;y++)if(c.getBlockState(col.x()&15,y,col.z()&15,0)!=org.powernukkitx.block.BlockAir.STATE)
                    actual.add(y+":"+c.getBlockState(col.x()&15,y,col.z()&15,0).getIdentifier());
                getLogger().info("NATIVE_ENVELOPE_DISPATCH_COLUMN x="+col.x()+" z="+col.z()+" blocks="+actual);
            }
            int altered=0;for(var e:physical.entrySet()){
                var p=e.getKey();var c=e.getValue();
                yes(hash(c,false,false).equals(expected.get(p)),"live independent native effect terrain mismatch "+p);
                if(!hash(c,false,true).equals(expected.get(p)))altered++;
                yes(c.hasGenerationCheckpointPin()&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated()&&level.getChunkIfLoaded(p.x(),p.z())==null,"dispatch escaped visibility");
                yes(c.hasPrivateColdGenerationRuntime()==OWNERS.contains(p),"dispatch role changed");
            }
            yes(altered==4&&gen.runtime.journal().stats().appliedChunkCount()==0,"no durable mutation or ACK before settlement");
            yes(batch.drained().join()==24&&batch.synchronousCascadesDrained().join()>0&&batch.actorCascadesProcessed()==48&&batch.actorCascadesPending()==0,"actual native effect accounting");
            if(ENVELOPE_SETTLED){
                if(ENVELOPE_SETTLED_SOURCE_MUTATION){
                    var q=new TreeSet<>(BOUNDARY).getFirst();int x=q.x()*16+8,z=q.z()*16+8;
                    var j=gen.runtime.journal();var world=gen.runtime.worldKey();
                    j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,q,"private_group_fixture","after_dispatch_before_settlement_mutation",x,80,z,0,2),
                            List.of(new BlockWrite(x,80,z,0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),List.of()));
                    try{lease.settleForFixture(expected);throw new AssertionError("altered source admitted SETTLED");}
                    catch(IOException|IllegalStateException refused){
                        String reason=refused.toString();
                        yes(reason.contains("Read-only WAL boundary differs from receipt")||reason.contains("Cold boundary evidence changed")||reason.contains("Incomplete or changed bidirectional owner closure"),"unexpected source settlement refusal "+reason);}
                    var baseline=new TreeMap<ChunkPos,String>();
                    for(var row:Files.readAllLines(Path.of("native-envelope-pending.tsv")).subList(1,13)){var f=row.split("\\t");baseline.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2]);}
                    for(var e:physical.entrySet()){
                        var p=e.getKey();var c=e.getValue();
                        yes(hash(c,false,true).equals(baseline.get(p))&&hash(c,false,false).equals(expected.get(p)),"source mutation changed durable or predicted live state "+p);
                        yes(c.hasGenerationCheckpointPin()&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated()&&org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.decode(c.getExtraData().getString(org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)).phase()==org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.Phase.RUNNING,"source mutation escaped RUNNING hold");
                    }
                    yes(j.stats().appliedChunkCount()==0,"source mutation caused ACK");
                    getLogger().info("ACTUAL_NATIVE_ENVELOPE_SETTLED_SOURCE_MUTATION_REFUSED owners=4 boundary=8 nativeCells=2359296 rawBaseline=12 liveFinal=12 ACK=0 all held pins=12");return;
                }
                var settled=lease.settleForFixture(expected);
                yes(gen.runtime.journal().stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"native SETTLED changed ACK or hold");
                if(ENVELOPE_ACK){
                    var j=gen.runtime.journal();var world=gen.runtime.worldKey();
                    if(ENVELOPE_ACK_MUTATION){
                        var q=new TreeSet<>(BOUNDARY).getFirst();int x=q.x()*16+8,z=q.z()*16+8;
                        j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,q,"private_group_fixture","after_settled_before_ack_mutation",x,80,z,0,2),
                            List.of(new BlockWrite(x,80,z,0,PnxBlockStateCodec.encode(org.powernukkitx.block.BlockAir.STATE))),List.of(),List.of()));
                        try{lease.acknowledgeSettledForFixture();throw new AssertionError("altered SETTLED source admitted ACK");}
                        catch(IOException|IllegalStateException refused){
                            String reason=refused.toString();yes(reason.contains("Read-only WAL boundary differs from receipt")||reason.contains("Incomplete or changed bidirectional owner closure")||reason.contains("settled native frontier/policy/source receipt differs"),"unexpected source ACK refusal "+reason);}
                        yes(j.stats().appliedChunkCount()==0&&physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"source mutation caused ACK/release");
                        for(var e:physical.entrySet())yes(hash(e.getValue(),false,true).equals(expected.get(e.getKey()))&&hash(e.getValue(),false,false).equals(expected.get(e.getKey())),"source ACK mutation changed settled terrain");
                        getLogger().info("ACTUAL_NATIVE_ENVELOPE_ACK_SOURCE_MUTATION_REFUSED ACK=0 nativeCells=2359296 all held pins=12");return;
                    }
                    var ack=lease.acknowledgeSettledForFixture();
                    yes(ack.sequences().size()==ALL.size()&&ack.phase().equals(settled)&&j.stats().appliedChunkCount()==ALL.size(),"exact envelope ACK incomplete");
                    long seq=j.lastSequence();var repeat=lease.acknowledgeSettledForFixture();
                    yes(repeat.equals(ack)&&j.lastSequence()==seq,"same-scope ACK retry appended new frames");
                    for(var p:ALL)yes(j.isChunkApplied(world,p,j.placementDigestFor(p)),"held native ACK digest differs");
                    yes(physical.values().stream().allMatch(c->c.hasPersistentGenerationPublicationHold()&&c.hasGenerationCheckpointPin()&&!c.isAvailable()&&!c.isInitiated()),"native ACK released hold");
                    getLogger().info("ACTUAL_NATIVE_ENVELOPE_ACK_HELD_PASS ACK=12 nativeCells=2359296 all held pins=12 exact retry effects="+settled.effectsSha256());return;
                }
                getLogger().info("ACTUAL_NATIVE_ENVELOPE_SETTLED_HELD_PASS owners=4 boundary=8 nativeCells=2359296 direct=24 causal=48 actorCausal=48 ACK=0 all held pins=12 effects="+settled.effectsSha256());return;
            }
            getLogger().info("ACTUAL_NATIVE_ENVELOPE_DISPATCH_PASS owners=4 boundary=8 nativeCells=2359296 direct="+batch.drained().join()+" causal="+batch.synchronousCascadesDrained().join()+" actorCausal="+batch.actorCascadesProcessed()+" ACK=0 rawBaseline=12 liveFinal=12 all held pins=12 no durable settlement");
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
    void cold(Level level,HookGenerator gen){
        var futures=ALL.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{if(error!=null)throw new IllegalStateException(error);verifyPublished(level,gen,true);}
            catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        }));
    }
    void verifyPublished(Level level,HookGenerator gen,boolean cold)throws Exception{
        var expected=new TreeMap<ChunkPos,String>();for(String row:Files.readAllLines(Path.of("independent-final.tsv"))){var f=row.split("\t");expected.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2]);}
        var j=gen.runtime.journal();var digests=new TreeMap<ChunkPos,String>();int liveEqual=0;
        for(var p:ALL){
            var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());
            yes(c!=null&&c.isAvailable()&&!c.isGenerationPublicationPending()&&!c.hasPersistentGenerationPublicationHold(),"actual Core published exact four owners");
            var digest=j.placementDigestFor(p);digests.put(p,digest);
            yes(j.isChunkApplied(gen.runtime.worldKey(),p,digest)&&gen.runtime.getPendingFinalization(p)==null,"actual durable WAL before Core publication");
            yes(hash(c,false,true).equals(expected.get(p)),"actual raw native final terrain mismatch "+p);
            if(hash(c,false,false).equals(expected.get(p)))liveEqual++;
            if(OWNERS.contains(p)){
                var receipt=InitialPhysicsGroupReceipt.decode(c.getExtraData().getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY));
                receipt.verifyWalProjections(OWNERS.stream().collect(java.util.stream.Collectors.toMap(q->q,q->{try{return j.placementDigestFor(q);}catch(IOException ex){throw new java.io.UncheckedIOException(ex);}})));
            }else yes(!c.getExtraData().contains(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY),"read-only frontier incorrectly included in native group receipt");
        }
        yes(j.stats().appliedChunkCount()==ALL.size(),"exact actual ACK count");
        if(!cold)yes(gen.storageCallbacks.equals(Set.copyOf(ALL))&&gen.lightingCallbacks.equals(Set.copyOf(ALL)),"actual four Core hooks");
        else yes(gen.storageCallbacks.equals(Set.copyOf(ALL))&&gen.lightingCallbacks.isEmpty()&&gen.lightingReuse.equals(Set.copyOf(ALL)),"cold re-authored acknowledged chunks or missed actual no-op hook");
        yes(liveEqual==ALL.size(),"actual live terrain differs from independently expected final before fixture completion");
        getLogger().info((cold?"ACTUAL_GROUP_HOOK_COLD_PASS":"ACTUAL_GROUP_HOOK_CORE_PUBLICATION_PASS")+" owners=4 boundary="+BOUNDARY.size()+" rawCells="+(ALL.size()*196608L)+" liveEqual="+liveEqual+"/"+ALL.size()+" ACK="+ALL.size()+" no reentry");
    }
}
