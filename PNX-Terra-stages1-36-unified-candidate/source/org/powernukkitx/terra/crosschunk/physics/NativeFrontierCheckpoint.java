package org.powernukkitx.terra.crosschunk.physics;

import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.*;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.migration.leveldb.LevelDBMigrationVersionStore;
import org.powernukkitx.terra.crosschunk.finalize.PnxChunkHandle;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Marked native-envelope checkpoint and held native effects. Exterior is
 * immutable terrain, never effect ownership or publication. The diagnostic
 * path may persist SETTLED while every member remains privately held; no ACK
 * or publication authority. */
public final class NativeFrontierCheckpoint {
    private static final String FLAG="pnxterra.privategroup.nativeEnvelopeOnlyTest";
    public record Member(String terrain,NativeFrozenTickCheckpoint.Proof ticks,String frozenExteriorActorSha256){
        public Member(String terrain,NativeFrozenTickCheckpoint.Proof ticks){this(terrain,ticks,null);}
        public Member{if(terrain==null||!terrain.matches("[0-9a-f]{64}")||frozenExteriorActorSha256!=null&&!frozenExteriorActorSha256.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("native terrain/actor SHA");Objects.requireNonNull(ticks);}
        InitialPhysicsNativeFrontierReceipt.NativeIdentity identity(){return new InitialPhysicsNativeFrontierReceipt.NativeIdentity(terrain,NativeFrozenTickCheckpoint.memberIdentity(ticks),frozenExteriorActorSha256);}
    }
    public record Observation(InitialPhysicsNativeFrontierReceipt receipt,GenerationPublicationHold hold,GenerationEnvelopePhaseReceipt phase,Map<ChunkPos,Member> members,long cells){
        public Observation{members=Map.copyOf(members);}
    }
    @FunctionalInterface public interface Recorder{void record(InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Member> members)throws IOException;}
    private NativeFrontierCheckpoint(){}
    private static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    private static void marked(Level level)throws IOException{
        must(Boolean.getBoolean(FLAG)&&Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")&&Files.readString(Path.of(".pnxterra-private-group-fixture"))
                .equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")&&level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode()
                &&level.getPlayers().isEmpty()&&level.getServer().getOnlinePlayers().isEmpty()&&level.getDimension()==0
                &&level.getDimensionData().getMinSectionY()==-4&&level.getDimensionData().getMaxSectionY()==19
                &&level.getProvider() instanceof LevelDBProvider,"marked exclusive normal-generator envelope fixture required");
    }
    private static String sha(byte[] b)throws IOException{try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String sourceHash(Class<?> type)throws IOException{
        try{var p=Path.of(type.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
            must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"fixture code source not regular file");
            var digest=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)digest.update(b,0,n);}return HexFormat.of().formatHex(digest.digest());
        }catch(java.net.URISyntaxException|NoSuchAlgorithmException e){throw new IOException("fixture code identity",e);}
    }
    /** Exact actual marked fixture code/config, NOT a Terra production policy
     * attestation. Real PNXRTP will require LoadedGenerationInputs policy. */
    public static GenerationPolicyReceipt.Identity fixturePolicy(Level level,String world)throws IOException{
        marked(level);
        must(level.getGenerator().getName().equals("warmgroupfixture"),"unexpected fixture generator");
        String generator=sourceHash(level.getGenerator().getClass());
        String adapter=sourceHash(NativeFrontierCheckpoint.class);
        String core=sourceHash(Level.class);
        String config=sha(Files.readAllBytes(Path.of("worlds",level.getName(),"config.json")));
        return new GenerationPolicyReceipt.Identity(sha(world.getBytes(StandardCharsets.UTF_8)),generator,adapter,config,core);
    }
    /** Separate real Terra marked PENDING-only authority. Never derive policy
     * from the receipt, fake generator, or configured filename alone. */
    private static GenerationPolicyReceipt.Identity actualTerraPolicy(Level level,PlacementJournal journal,String world)throws IOException{
        marked(level);
        must(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeHold")&&level.getGenerator() instanceof org.powernukkitx.terra.TerraGenerator,"actual Terra PENDING diagnostic required");
        var generator=(org.powernukkitx.terra.TerraGenerator)level.getGenerator();
        org.powernukkitx.terra.crosschunk.finalize.RealTerraEnvelopeReadinessDiagnostic.requireMarked(level,generator.dependencyReach());
        must(generator.dependencyReach()==256,"actual Terra native envelope must use full loaded reach");
        var evidence=org.powernukkitx.terra.PNXPlatform.getInstance().verifiedGenerationInputs(generator.getConfigPack())
                .orElseThrow(()->new IOException("Actual Terra loaded generation inputs no longer verified"));
        var policy=new GenerationPolicyReceipt.Identity(sha(world.getBytes(StandardCharsets.UTF_8)),evidence.packSha256(),evidence.addonsSha256(),evidence.configSha256(),evidence.engineSemanticsSha256());
        GenerationPolicyReceipt.verifyBound(journal.path(),policy);
        return policy;
    }
    private static Map<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity> frontier(InitialPhysicsGroupReceipt receipt,Map<ChunkPos,Member> members){
        var out=new TreeMap<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity>();
        members.forEach((p,m)->{if(!receipt.owners().contains(p))out.put(p,m.identity());});return Map.copyOf(out);
    }
    private static GenerationPublicationHold hold(InitialPhysicsNativeFrontierReceipt receipt){
        return GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
    }
    private static Set<ChunkPos> envelope(GenerationPublicationHold h){return h.owners().stream().map(p->new ChunkPos(p.x(),p.z())).collect(java.util.stream.Collectors.toUnmodifiableSet());}
    private record WarmArmed(Observation proof,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<Chunk,Object> pins,List<Chunk> ownerRetains){}
    public static Observation armFixture(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
            Map<ChunkPos,Chunk> exterior,Object exteriorToken,Recorder recorder)throws IOException{
        return armWarm(level,runtime,claim,exterior,exteriorToken,recorder).proof();
    }
    /** Real Terra exact native PENDING checkpoint only. No effects, ACK, or release path. */
    public static Observation armActualTerraFixture(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
            Map<ChunkPos,Chunk> exterior,Object exteriorToken,Recorder recorder)throws IOException{
        actualTerraPolicy(level,runtime.journal(),runtime.worldKey());
        return armWarm(level,runtime,claim,exterior,exteriorToken,recorder,true).proof();
    }
    private static WarmArmed armWarm(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
            Map<ChunkPos,Chunk> exterior,Object exteriorToken,Recorder recorder)throws IOException{
        return armWarm(level,runtime,claim,exterior,exteriorToken,recorder,false);
    }
    private static WarmArmed armWarm(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
            Map<ChunkPos,Chunk> exterior,Object exteriorToken,Recorder recorder,boolean realTerra)throws IOException{
        marked(level);Objects.requireNonNull(recorder);exterior=Map.copyOf(exterior);
        must(claim.belongsTo(runtime)&&claim.frontier()!=null&&!claim.nativeCheckpointStarted()&&exterior.keySet().equals(claim.frontier().boundary().keySet()),"exact prepared frontier required");
        var closure=claim.closure();var physical=new TreeMap<ChunkPos,Chunk>();var pins=new HashMap<Chunk,Object>();var pinned=new ArrayList<Chunk>();var retained=new ArrayList<Chunk>();
        var ownerToken=new Object();
        try{
            for(var e:closure.prepared().entrySet()){
                must(e.getValue().chunk() instanceof PnxChunkHandle,"prepared owner not native");
                var c=(Chunk)((PnxChunkHandle)e.getValue().chunk()).chunk();
                must(level.getPhysicalChunkIfLoaded(e.getKey().x(),e.getKey().z())==c,"physical owner changed");
                c.pinWarmGenerationCheckpoint(ownerToken);pinned.add(c);level.retainGenerationTask(c.getIndex());retained.add(c);
                physical.put(e.getKey(),c);pins.put(c,ownerToken);
            }
            for(var e:exterior.entrySet()){
                var c=e.getValue();must(physical.putIfAbsent(e.getKey(),c)==null&&pins.putIfAbsent(c,exteriorToken)==null
                    &&level.getPhysicalChunkIfLoaded(e.getKey().x(),e.getKey().z())==c&&c.matchesWarmGenerationCheckpoint(exteriorToken,null),"foreign or duplicate frontier");
            }
            claim.verifyPinnedBoundary();
            var members=new TreeMap<ChunkPos,Member>();var ownerTicks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();var ownerProjections=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
            for(var e:physical.entrySet()){
                var c=e.getValue();must(c.matchesWarmGenerationCheckpoint(pins.get(c),null),"warm pin changed");
                String actorSha=null;
                if(realTerra&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeExteriorBeehive")){
                    var frozen=c.getFrozenWarmExteriorBeehiveNbt(pins.get(c));
                    if(frozen!=null){must(exterior.containsKey(e.getKey()),"effect owner cannot carry frozen exterior actor");actorSha=sha(org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.encode(frozen));}
                }
                var m=new Member(ColdPendingNativePreflight.capturePrivateTerrain(level,c),NativeFrozenTickCheckpoint.captureBeforeHold(level,c),actorSha);members.put(e.getKey(),m);
                if(closure.prepared().containsKey(e.getKey())){ownerTicks.put(e.getKey(),m.ticks());ownerProjections.put(e.getKey(),new InitialPhysicsOwnerClosure.Projection(e.getKey(),m.terrain(),closure.prepared().get(e.getKey()).physicsIntents()));}
            }
            var unbound=NativeFrozenTickCheckpoint.bind(InitialPhysicsGroupReceipt.prepare(runtime.worldKey(),closure.requested(),ownerProjections),ownerTicks);
            var v4=claim.bindNativeBoundaryReceipt(unbound);
            var policy=realTerra?actualTerraPolicy(level,runtime.journal(),runtime.worldKey()):fixturePolicy(level,runtime.worldKey());
            int reach=realTerra?256:0;
            var receipt=InitialPhysicsNativeFrontierReceipt.bind(runtime.journal(),v4,runtime.worldKey(),claim.frontier().requested(),reach,policy,frontier(v4,members));
            var hold=hold(receipt);must(envelope(hold).equals(physical.keySet()),"hold envelope differs from native participants");
            must(!level.hasQueuedNormalUpdatesForNativeEnvelope(hold,physical.values()),"native envelope normal queue not empty");
            recorder.record(receipt,Map.copyOf(members));
            claim.beginNativeBoundaryCheckpoint(unbound,v4);
            for(var c:physical.values()){
                must(c.matchesWarmGenerationCheckpoint(pins.get(c),null),"pin lost before envelope hold");
                c.armGenerationPublicationHold(hold);c.getExtraData().putString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY,receipt.encode());
                c.getExtraData().putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,GenerationEnvelopePhaseReceipt.pending(hold).encode());c.setChanged();
            }
            // Distinct storage method refuses legacy group semantics and requires every exact warm token.
            var storage=((LevelDBProvider)level.getProvider()).getStorage();
            storage.writePrivateGenerationEnvelopeDurable(List.copyOf(physical.values()),hold,pins);
            var proof=realTerra?observePhase(level,runtime.journal(),runtime.worldKey(),claim.frontier().requested(),receipt,physical,members,pins,GenerationEnvelopePhaseReceipt.pending(hold),true)
                    :observe(level,runtime.journal(),runtime.worldKey(),claim.frontier().requested(),receipt,physical,members,pins);
            claim.verifyPinnedBoundary();
            must(runtime.journal().stats().appliedChunkCount()==0,"fixture minted ACK");
            return new WarmArmed(proof,Map.copyOf(physical),Map.copyOf(members),Map.copyOf(pins),List.copyOf(retained));
        }catch(IOException|RuntimeException|Error failure){
            if(!claim.nativeCheckpointStarted()){
                for(var c:pinned)try{c.unpinWarmGenerationCheckpoint(ownerToken);if(retained.contains(c))level.releaseGenerationTask(c.getIndex());}catch(Throwable cleanup){failure.addSuppressed(cleanup);}
                try{claim.close();}catch(Throwable cleanup){failure.addSuppressed(cleanup);}
            }
            throw failure;
        }
    }

    /** Marked same-live initialized native envelope fixture. Warm owners are
     * never demoted/reinitialized. The original Core callback owns final
     * ordinary publication after this exact independently verified chain. */
    public static final class WarmLease {
        private final Level level;
        private final PnxGenerationJournalRuntime.PreparedGroupClaim claim;
        private final ColdLease lease;
        private final List<Chunk> ownerRetains;
        private WarmLease(Level level,PnxGenerationJournalRuntime.PreparedGroupClaim claim,ColdLease lease,List<Chunk> ownerRetains){
            this.level=level;this.claim=claim;this.lease=lease;this.ownerRetains=ownerRetains;
        }
        public org.powernukkitx.level.OwnedNormalUpdateBatch start()throws Exception{
            var running=lease.markRunningForFixture();
            claim.enterNativeEnvelopeEffectOwnership(running.receipt(),running.phase());
            return lease.dispatchForFixture();
        }
        public boolean ready()throws IOException{return lease.dispatchDrainedForFixture();}
        public Observation actualPendingProof()throws IOException{
            must(lease.realTerra,"not actual mixed fixture");return lease.proof();
        }
        public List<String> captureActualMixedFixture()throws Exception{
            must(lease.realTerra&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedCapture")&&ready(),"actual mixed effects not drained");
            must(lease.journal.stats().appliedChunkCount()==0,"actual mixed capture minted ACK");
            var out=new ArrayList<String>();
            var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
            try(var snapshot=db.getSnapshot()){
                var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
                for(var e:new TreeMap<>(lease.physical).entrySet())
                    for(var delta:ColdPendingNativePreflight.captureRawLiveDifferences(e.getKey(),e.getValue(),db,opt)){
                        must(lease.proof.receipt().owners().owners().contains(e.getKey())&&out.size()<4096,"actual mixed diff escaped bounded owner scope");
                        out.add("DIFF\t"+delta);
                    }
            }
            for(var i:lease.nativeScope.capturedLiquidScheduleForFixture())out.add("SCHEDULE\t"+i.x()+"\t"+i.y()+"\t"+i.z()+"\t"+i.layer()+"\t"+i.state().getIdentifier()+"\t"+HexFormat.of().formatHex(org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(i.state()))+"\t"+i.delay()+"\t"+i.priority()+"\t"+i.checkBlockWhenUpdate());
            must(lease.journal.stats().appliedChunkCount()==0,"actual mixed capture unexpectedly applied");
            return List.copyOf(out);
        }
        public List<String> captureActualMixedTerrainDigests()throws Exception{
            must(lease.realTerra&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedCapture")&&ready(),"actual mixed terrain not drained");
            var out=new ArrayList<String>();
            for(var e:new TreeMap<>(lease.physical).entrySet()){
                var p=e.getKey();out.add(p.x()+"\t"+p.z()+"\t"+ColdPendingNativePreflight.terrainDigest(p,e.getValue(),null,null,false));
            }
            return List.copyOf(out);
        }
        public List<String> captureActualMixedCallbackTrace()throws Exception{
            must(lease.realTerra&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedCapture")&&ready(),"actual mixed callbacks not drained");
            var out=new ArrayList<String>();
            for(var c:lease.nativeScope.capturedActualMixedCallbacksForFixture())
                out.add(String.join("\t",c.origin(),""+c.tick(),""+c.x(),""+c.y(),""+c.z(),""+c.layer(),c.state().getIdentifier(),HexFormat.of().formatHex(org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(c.state())),""+c.scheduleStart(),""+c.scheduleCount()));
            return List.copyOf(out);
        }
        public List<Level.NativeLiquidScheduledIntent> verifyLiquidCaptureFixture()throws Exception{
            must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidCaptureTest")&&ready(),"marked liquid capture required");
            // No block changes or actual scheduled queue mutations are allowed
            // in this capture-only diagnostic. In particular no ACK/release.
            var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
            try(var snapshot=db.getSnapshot()){
                var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
                for(var e:lease.physical.entrySet()){
                    var c=e.getValue();var m=lease.members.get(e.getKey());
                    must(c.hasPersistentGenerationPublicationHold()&&c.hasGenerationCheckpointPin()&&!c.isAvailable()
                        &&ColdPendingNativePreflight.terrainDigest(e.getKey(),c,db,opt,false).equals(m.terrain()),"liquid capture changed live baseline "+e.getKey());
                }
            }
            try{lease.nativeScope.settleEffectsDurable("0".repeat(64),()->{throw new AssertionError("unsafe liquid seal witness entered");});
                throw new IOException("Unsealed liquid capture admitted SETTLED");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("lack a durable queue seal"),"unexpected liquid seal refusal "+refused);}
            must(lease.journal.stats().appliedChunkCount()==0,"liquid capture minted ACK");
            return lease.nativeScope.capturedLiquidScheduleForFixture();
        }
        /** Only a marked diagnostic can seal the independently matched native
         * liquid requests. Persist final schedules and final native terrain in
         * one held SETTLED sync; abort before ACK or publication. */
        public LiquidSettlement sealLiquidFixture(Map<ChunkPos,String> expected,List<Level.NativeLiquidScheduledIntent> matched)throws Exception{
            must(!lease.realTerra&&Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidSealTest")&&matched.equals(verifyLiquidCaptureFixture()),"independent matched captured liquid queue required");
            return sealMatchedLiquidFixture(expected,matched,false,Map.of());
        }
        /** Actual full-reach marked settlement only, with preexisting
         * independently predicted full terrain and twice matched ordered
         * trace-derived schedule evidence. Never grants actual ACK/release. */
        public LiquidSettlement sealActualMixedFixture(Map<ChunkPos,String> expected,List<String> expectedSchedules,List<String> independentlyPredictedDiff)throws Exception{
            must(lease.realTerra&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedSeal")
                &&expected.keySet().equals(lease.physical.keySet())&&ready(),"marked actual mixed settlement required");
            var seenTerrain=new TreeMap<ChunkPos,String>();
            for(var row:captureActualMixedTerrainDigests()){
                var f=row.split("\\t");must(f.length==3&&seenTerrain.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2])==null,"actual mixed final terrain shape");
            }
            must(seenTerrain.equals(expected),"actual live terrain differs from independent predicted full terrain");
            var observations=captureActualMixedFixture();
            var observed=observations.stream().filter(r->r.startsWith("SCHEDULE\t")).toList();
            must(observed.equals(List.copyOf(expectedSchedules))&&observed.size()==380,"actual ordered native schedule evidence differs");
            var observedDiff=observations.stream().filter(r->r.startsWith("DIFF\t")).toList();
            must(observedDiff.size()==60&&independentlyPredictedDiff.size()==60&&Set.copyOf(observedDiff).equals(Set.copyOf(independentlyPredictedDiff)),"independent actual mixed changed-state set differs");
            var protection=new HashMap<Long,Set<Integer>>();
            for(var row:independentlyPredictedDiff){
                var f=row.split("\\t");must(f.length==9&&f[0].equals("DIFF")&&f[4].equals("0"),"invalid independent metadata delta row");
                int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[3]);
                must(lease.proof.receipt().owners().owners().contains(ChunkPos.fromBlock(x,z)),"metadata protection outside effect role");
                protection.computeIfAbsent(Level.chunkHash(x>>4,z>>4),ignored->new HashSet<>()).add((z&15)*16+(x&15));
            }
            lease.nativeScope.authorizeActualMixedMetadataForFixture(protection);
            lease.nativeScope.capturedActualMixedCallbacksForFixture();
            try{lease.nativeScope.settleEffectsDurable("0".repeat(64),()->{throw new AssertionError("unsealed actual mixed witness entered");});throw new IOException("Unsealed actual mixed capture admitted SETTLED");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("lack a durable queue seal"),"unexpected mixed seal refusal "+refused);}
            return sealMatchedLiquidFixture(expected,lease.nativeScope.capturedLiquidScheduleForFixture(),true,protection);
        }
        private void sealNativeSchedules(long clock,List<Level.NativeLiquidScheduledIntent> matched,boolean actual)throws Exception{
            if(actual)lease.nativeScope.sealCapturedActualMixedScheduleForFixture(clock,matched);
            else lease.nativeScope.sealCapturedLiquidScheduleForFixture(clock,matched);
        }
        private LiquidSettlement sealMatchedLiquidFixture(Map<ChunkPos,String> expected,List<Level.NativeLiquidScheduledIntent> matched,boolean actual,Map<Long,Set<Integer>> protection)throws Exception{
            must(actual==lease.realTerra&&expected.keySet().equals(lease.physical.keySet()),"foreign exact settlement request");
            var receipt=lease.runningObservation.receipt();var clock=level.getCurrentTick();
            var grouped=new TreeMap<ChunkPos,List<NativeFrozenTickCheckpoint.ScheduledIntent>>();
            for(var i:matched)grouped.computeIfAbsent(new ChunkPos(i.x()>>4,i.z()>>4),p->new ArrayList<>()).add(
                    new NativeFrozenTickCheckpoint.ScheduledIntent(i.x(),i.y(),i.z(),i.layer(),i.priority(),i.checkBlockWhenUpdate(),i.delay(),HexFormat.of().formatHex(org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(i.state()))));
            var finalTicks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();
            for(var e:lease.physical.entrySet()){
                var p=e.getKey();var c=e.getValue();var baseline=lease.members.get(p).ticks();
                must(NativeFrozenTickCheckpoint.captureWarm(level,c).equals(baseline),"liquid baseline queue changed before seal "+p);
                var intents=grouped.getOrDefault(p,List.of());
                if(intents.isEmpty()){finalTicks.put(p,baseline);continue;}
                must(receipt.owners().owners().contains(p),"liquid seal admitted exterior "+p);
                var rows=NativeFrozenTickCheckpoint.captureScheduledBaseline(level,c);
                var predicted=NativeFrozenTickCheckpoint.predictScheduledSeal(p,c.getDimensionData().getMinHeight(),c.getDimensionData().getMaxHeight(),rows.clock(),rows.rows(),clock,intents);
                must(predicted.baseline().equals(baseline.scheduled()),"independent baseline row proof changed "+p);
                finalTicks.put(p,new NativeFrozenTickCheckpoint.Proof(predicted.sealed(),baseline.random()));
            }
            var ticks=Map.copyOf(finalTicks);var expectedCopy=Map.copyOf(expected);
            boolean durable=actual&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeDurableMemberSeal");
            var durableRows=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();
            var source=ColdBoundaryWalEvidence.readPending(lease.journal,receipt.owners(),lease.world,lease.requested,receipt.reach());
            receipt.verify(lease.journal,lease.world,lease.requested,actual?256:0,actual?actualTerraPolicy(level,lease.journal,lease.world):fixturePolicy(level,lease.world),frontier(receipt.owners(),lease.members));
            try{sealNativeSchedules(clock,matched.subList(1,matched.size()),actual);throw new IOException("Incomplete captured schedule admitted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("Unverified native liquid queue seal"),"unexpected partial liquid seal rejection "+refused);}
            try{sealNativeSchedules(Math.addExact(clock,1),matched,actual);throw new IOException("Wrong seal clock admitted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("Unverified native liquid queue seal"),"unexpected liquid seal clock rejection "+refused);}
            must((actual?(ready()?lease.nativeScope.capturedLiquidScheduleForFixture():List.<Level.NativeLiquidScheduledIntent>of()):verifyLiquidCaptureFixture()).equals(matched),"rejected liquid seal mutated baseline");
            // Same-run checksummed raw snapshot. A separate generated world
            // can have different native due times even for identical terrain.
            var rawDb=((LevelDBProvider)level.getProvider()).getStorage().getDb();var rawRows=new StringBuilder();
            try(var snapshot=rawDb.getSnapshot()){
                var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
                for(var entry:new TreeMap<>(lease.physical).entrySet()){
                    var pos=entry.getKey();var c=entry.getValue();var keys=new ArrayList<byte[]>();
                    for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(pos.x(),pos.z()));
                    for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(pos.x(),pos.z(),sy));
                    keys.add(LevelDBActorStorage.getDigestKey(pos.x(),pos.z(),c.getDimensionData()));
                    for(var key:keys){var value=rawDb.get(key,opt);rawRows.append(pos.x()).append('\t').append(pos.z()).append('\t').append(HexFormat.of().formatHex(key)).append('\t').append(value==null?"-":Base64.getEncoder().encodeToString(value)).append('\n');}
                    if(durable){
                        var rawMeta=ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(rawDb,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(pos.x(),pos.z()),1024*1024,"initial native member metadata"),false);
                        must(!rawMeta.contains(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY),"Unexpected initial durable member record");
                        var member=lease.members.get(pos);
                        var initial=new NativeEnvelopeDurableMemberProof.Snapshot(member.terrain(),member.ticks(),member.frozenExteriorActorSha256(),NativeEnvelopeDurableMemberProof.metadataIdentity(rawMeta));
                        var initialProof=new NativeEnvelopeDurableMemberProof(receipt.identity(),pos,initial,null);
                        var proved=initialProof.settlePredicted(expectedCopy.get(pos),ticks.get(pos),rawMeta,protection.getOrDefault(Level.chunkHash(pos.x(),pos.z()),Set.of()));
                        must(proved.settled().metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(c.getExtraData())),"Actual mixed native metadata differs from independent durable proof "+pos);
                        must(durableRows.put(pos,proved)==null,"Duplicate native durable member proof");
                    }
                }
            }
            Files.writeString(Path.of("native-liquid-running-raw.tsv"),rawRows,StandardOpenOption.CREATE_NEW);
            var durableProofs=Map.copyOf(durableRows);
            String digest=durable?NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,durableProofs):liquidSettledDigest(receipt,lease.members,expectedCopy,ticks);
            var phase=lease.runningObservation.phase().settle(digest);
            StringBuilder rows=new StringBuilder(phase.encode()).append('\n');
            for(var e:finalTicks.entrySet()){
                rows.append(e.getKey().x()).append('\t').append(e.getKey().z());
                for(var t:List.of(e.getValue().scheduled(),e.getValue().random()))rows.append('\t').append(t.count()).append('\t').append(t.clock()).append('\t').append(t.nativeIdentity()).append('\t').append(t.delayIdentity());
                rows.append('\n');
            }
            Files.writeString(Path.of("native-liquid-sealed.tsv"),rows,StandardOpenOption.CREATE_NEW);
            sealNativeSchedules(clock,matched,actual);
            try{sealNativeSchedules(clock,matched,actual);throw new IOException("Duplicate captured liquid seal admitted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("Unverified native liquid queue seal"),"unexpected duplicate liquid seal rejection "+refused);}
            if(durable){
                var byChunk=new HashMap<Long,String>();
                for(var e:durableProofs.entrySet())byChunk.put(Level.chunkHash(e.getKey().x(),e.getKey().z()),e.getValue().encode());
                lease.nativeScope.authorizeActualDurableMemberProofsForFixture(byChunk);
            }
            org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect witness=()->{
                must(lease.nativeScope.effectsDrained(),"liquid effects not drained after seal");
                var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
                try(var snapshot=db.getSnapshot()){
                    var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
                    for(var e:lease.physical.entrySet()){
                        var p=e.getKey();var c=e.getValue();var m=lease.members.get(p);
                        NativeFrozenTickCheckpoint.verifyRawOnly(c,db,opt,m.ticks());
                        must(NativeFrozenTickCheckpoint.captureWarm(level,c).equals(ticks.get(p)),"independent live sealed queue differs "+p);
                        must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,true).equals(m.terrain())&&ColdPendingNativePreflight.terrainDigest(p,c,db,opt,false).equals(expectedCopy.get(p)),"liquid seal terrain differs "+p);
                        if(durable){
                            var proof=durableProofs.get(p);
                            var rawMeta=ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),1024*1024,"initial native durable metadata"),false);
                            must(!rawMeta.contains(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY)&&!c.getExtraData().contains(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY)
                                    &&proof.initial().metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(rawMeta))
                                    &&proof.settled().metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(c.getExtraData())),"Durable member metadata witness changed "+p);
                        }
                    }
                }
                ColdBoundaryWalEvidence.verifyAgain(lease.journal,source);
            };
            var persisted=lease.nativeScope.settleEffectsDurable(digest,witness);
            must(persisted.equals(phase),"native liquid SETTLED identity differs");
            verifySettled(level,lease.journal,lease.world,lease.requested,receipt,lease.physical,lease.members,expectedCopy,phase,true,true,lease.warmPins,ColdBoundaryWalEvidence.AckMode.NONE,ticks,actual,durableProofs);
            if(durable)System.out.printf("ACTUAL_DURABLE_NATIVE_MEMBER_SETTLEMENT_PASS members=%d identity=%s%n",durableProofs.size(),digest);
            lease.nativeScope.requireSettledHold(phase);
            must(lease.journal.stats().appliedChunkCount()==0,"liquid seal minted ACK");
            lease.settledObservation=phase;lease.settledExpected=expectedCopy;lease.settledFinalTicks=ticks;
            return new LiquidSettlement(phase,ticks);
        }
        public GenerationEnvelopePhaseReceipt completeLiquidFixture(LiquidSettlement sealed)throws Exception{
            must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidReleaseTest")&&lease.settledFinalTicks!=null
                    &&sealed.phase().equals(lease.settledObservation)&&sealed.finalTicks().equals(lease.settledFinalTicks),"exact liquid SETTLED release required");
            return completeVerifiedSettlement(sealed.phase());
        }
        public GenerationEnvelopePhaseReceipt complete(Map<ChunkPos,String> expected)throws Exception{
            return completeVerifiedSettlement(lease.settleForFixture(expected));
        }
        private GenerationEnvelopePhaseReceipt completeVerifiedSettlement(GenerationEnvelopePhaseReceipt phase)throws Exception{
            must(!lease.realTerra,"actual mixed fixture has no ACK/release authority");
            var ack=lease.acknowledgeSettledForFixture();
            must(ack.phase().equals(phase),"warm native envelope ACK phase differs");
            lease.releaseWarmAckedFixture();
            claim.completeNativeEnvelopeCheckpoint(lease.proof.receipt(),phase);
            for(var c:ownerRetains)level.releaseGenerationTask(c.getIndex());
            return phase;
        }
    }
    public static WarmLease armWarmFixture(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
            Map<ChunkPos,Chunk> exterior,Object exteriorToken,Recorder recorder)throws IOException{
        must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest"),"marked warm envelope fixture required");
        var armed=armWarm(level,runtime,claim,exterior,exteriorToken,recorder);
        var scope=level.reserveWarmNativeEnvelope(armed.proof().hold(),armed.pins());
        var lease=new ColdLease(level,runtime.journal(),runtime.worldKey(),claim.frontier().requested(),armed.physical(),armed.members(),armed.pins(),scope,armed.proof());
        lease.verifyAgain();
        return new WarmLease(level,claim,lease,armed.ownerRetains());
    }
    public static WarmLease armActualTerraWarmFixture(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
            Map<ChunkPos,Chunk> exterior,Object exteriorToken,Recorder recorder)throws IOException{
        must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest")
            &&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedCapture"),"marked actual mixed capture required");
        var armed=armWarm(level,runtime,claim,exterior,exteriorToken,recorder,true);
        var scope=level.reserveWarmNativeEnvelope(armed.proof().hold(),armed.pins());
        var lease=new ColdLease(level,runtime.journal(),runtime.worldKey(),claim.frontier().requested(),armed.physical(),armed.members(),armed.pins(),scope,armed.proof(),true);
        lease.verifyAgain();
        return new WarmLease(level,claim,lease,armed.ownerRetains());
    }
    /** Cold exact physical retention only. Acquire before the first raw
     * proof; a failed proof rolls back all transient pins, not the disk hold. */
    public static final class ColdLease implements AutoCloseable {
        private final Level level;
        private final PlacementJournal journal;
        private final String world;
        private final List<ChunkPos> requested;
        private final Map<ChunkPos,Chunk> physical;
        private final Map<ChunkPos,Member> members;
        private final Map<Chunk,Object> warmPins;
        private final Level.ColdNativeEnvelopeReservation nativeScope;
        private final Observation proof;
        private final boolean realTerra;
        private boolean runningAttempted;
        private Observation runningObservation;
        private GenerationEnvelopePhaseReceipt settledObservation;
        private Map<ChunkPos,String> settledExpected;
        private Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> settledFinalTicks;
        private ColdLease(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<Chunk,Object> warmPins,Level.ColdNativeEnvelopeReservation nativeScope,Observation proof){
            this(level,journal,world,requested,physical,members,warmPins,nativeScope,proof,false);
        }
        private ColdLease(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<Chunk,Object> warmPins,Level.ColdNativeEnvelopeReservation nativeScope,Observation proof,boolean realTerra){
            this.level=level;this.journal=journal;this.world=world;this.requested=List.copyOf(requested);this.physical=Map.copyOf(physical);this.members=Map.copyOf(members);
            this.warmPins=Map.copyOf(warmPins);this.nativeScope=nativeScope;this.proof=proof;this.realTerra=realTerra;
        }
        public Observation proof(){nativeScope.requireExact();if(runningAttempted)throw new IllegalStateException("PENDING observation expired");return proof;}
        public void verifyAgain()throws IOException{
            nativeScope.requireExact();must(!runningAttempted,"PENDING observation expired");
            must(proof.equals(observePhase(level,journal,world,requested,proof.receipt(),physical,members,warmPins,proof.phase(),realTerra)),"cold envelope proof changed within exact lease");
            nativeScope.requireExact();
        }
        /** Marked pre-effect RUNNING checkpoint only. No effect permit or
         * activation is returned; after any attempt the PENDING proof expires. */
        public Observation markRunningForFixture()throws IOException{
            must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeRunningTest"),"marked RUNNING fixture required");
            verifyAgain();runningAttempted=true;
            var phase=nativeScope.markRunningDurable();
            must(phase.equals(proof.phase().begin()),"unexpected native RUNNING receipt");
            nativeScope.requireExact();
            var observed=observePhase(level,journal,world,requested,proof.receipt(),physical,members,warmPins,phase,realTerra);
            nativeScope.requireExact();
            runningObservation=observed;
            return observed;
        }
        /** Fixture-only role activation with no effect dispatch. A distinct
         * inspection state activates exactly the effect subset, leaves all
         * exterior members frozen, and permits no block mutation or publication.
         * Reversible only before any effects are admitted (none in this API). */
        public void inspectEffectOwnerRolesForFixture()throws IOException{
            must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeActivationTest")&&runningObservation!=null,"same-scope independently verified RUNNING inspection required");
            nativeScope.requireExact();
            var phase=runningObservation.phase();
            must(nativeScope.beginEffectOwnerInspection(phase)==runningObservation.hold().effectOwners().size(),"wrong effect-role count");
            try{
                nativeScope.requireInspection();
                int active=0,frontier=0;
                for(var e:physical.entrySet()){
                    var p=e.getKey();var c=e.getValue();
                    must(c.hasGenerationCheckpointPin()&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated()
                        &&level.getChunkIfLoaded(p.x(),p.z())==null,"inspection escaped public lifecycle");
                    if(runningObservation.receipt().owners().owners().contains(p)){
                        must(c.hasPrivateColdGenerationRuntime(),"effect role not activated");active++;
                    }else{must(!c.hasPrivateColdGenerationRuntime(),"read-only exterior activated");frontier++;}
                    // Direct mutation remains unavailable even for temporarily
                    // inspected native owners. Future dispatch needs separate permission.
                    try{c.setBlockState(0,80,0,org.powernukkitx.block.BlockAir.STATE,0);throw new IOException("inspection admitted block write");}
                    catch(IllegalStateException refused){must(refused.getMessage().contains("Held native envelope block writes"),"unexpected inspection write rejection");}
                }
                must(active==runningObservation.hold().effectOwners().size()&&active+frontier==physical.size(),"missing inspection roles");
                nativeScope.requireInspection();
            }finally{nativeScope.finishEffectOwnerInspection();}
            must(runningObservation.equals(observePhase(level,journal,world,requested,runningObservation.receipt(),physical,members,warmPins,phase,realTerra)),"role inspection changed raw/live RUNNING proof");
            nativeScope.requireExact();
        }
        /** Test-only native dispatch. Roots come only from the actual
         * revalidated WAL closure, never caller supplied positions. */
        public org.powernukkitx.level.OwnedNormalUpdateBatch dispatchForFixture()throws Exception{
            must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeDispatchTest")&&runningObservation!=null,
                    "marked same-scope RUNNING dispatch fixture required");
            var phase=runningObservation.phase();
            must(runningObservation.equals(observePhase(level,journal,world,requested,runningObservation.receipt(),physical,members,warmPins,phase,realTerra)),
                    "RUNNING observation changed before dispatch");
            var source=ColdBoundaryWalEvidence.readPending(journal,runningObservation.receipt().owners(),world,requested,runningObservation.receipt().reach());
            var boundaryPlan=InitialPhysicsOwnerClosure.planWithInboundBoundary(requested,source.projections());
            must(boundaryPlan.complete(),"exact bidirectional dispatch closure incomplete");
            var plan=boundaryPlan.direct();
            must(plan.hasCompleteDirectClosure()&&plan.owners().equals(runningObservation.receipt().owners().owners())
                    &&plan.activeRoots().size()==runningObservation.receipt().owners().activeRootCount(),"exact dispatch roots differ");
            ColdBoundaryWalEvidence.verifyAgain(journal,source);
            nativeScope.beginEffectOwnerInspection(phase);
            if(realTerra)nativeScope.enableActualMixedCaptureForFixture();
            else if(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidCaptureTest"))nativeScope.enableLiquidScheduleCaptureForFixture();
            // Reject both an exterior root and a direct crossing into an
            // exterior subject before any effect batch can be admitted.
            var outside=physical.keySet().stream().filter(p->!plan.owners().contains(p)).sorted().findFirst().orElseThrow();
            var illegal=new org.powernukkitx.level.OwnedNormalUpdateBatch.Root(outside.x()*16+8,80,outside.z()*16+8);
            try{nativeScope.enqueueEffectOwnerBatch(List.of(illegal),()->{});throw new IOException("exterior root admitted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("retained complete chunk"),"unexpected exterior root refusal "+refused);}
            var owner=plan.owners().stream().filter(p->Math.abs(p.x()-outside.x())+Math.abs(p.z()-outside.z())==1).findFirst().orElseThrow();
            int x=owner.x()*16+(outside.x()<owner.x()?0:outside.x()>owner.x()?15:8);
            int z=owner.z()*16+(outside.z()<owner.z()?0:outside.z()>owner.z()?15:8);
            // Geometric preflight must refuse before inspecting material.
            try{nativeScope.enqueueEffectOwnerBatch(List.of(new org.powernukkitx.level.OwnedNormalUpdateBatch.Root(x,80,z)),()->{});
                throw new IOException("exterior crossing admitted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("retained complete chunk"),"unexpected crossing refusal "+refused);}
            nativeScope.requireInspection();
            for(var c:physical.values()){
                try{c.setBlockState(0,80,0,org.powernukkitx.block.BlockAir.STATE,0);throw new IOException("dispatch preflight admitted write");}
                catch(IllegalStateException refused){must(refused.getMessage().contains("Held native envelope block writes"),"unexpected preflight setter refusal");}
            }
            return nativeScope.enqueueEffectOwnerBatch(plan.activeRoots().stream().map(r->new org.powernukkitx.level.OwnedNormalUpdateBatch.Root(r.x(),r.y(),r.z())).toList(),()->ColdBoundaryWalEvidence.verifyAgain(journal,source));
        }
        /** Only drained actual effects, never an ACK or settlement authority.
         * Verify the still-unchanged durable RUNNING terrain and exterior
         * live terrain from an independent native snapshot. */
        public boolean dispatchDrainedForFixture()throws IOException{
            must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeDispatchTest")&&runningObservation!=null,"marked dispatch fixture required");
            if(!nativeScope.effectsDrained())return false;
            var receipt=runningObservation.receipt();
            var source=ColdBoundaryWalEvidence.readPending(journal,receipt.owners(),world,requested,receipt.reach());
            receipt.verify(journal,world,requested,realTerra?256:0,realTerra?actualTerraPolicy(level,journal,world):fixturePolicy(level,world),frontier(receipt.owners(),members));
            var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
            try(var snapshot=db.getSnapshot()){
                var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
                ColdPendingNativePreflight.verifyRawLimbo(db,opt,physical.keySet());
                for(var e:physical.entrySet()){
                    var p=e.getKey();var c=e.getValue();var m=members.get(p);
                    var extra=ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),1024*1024,"envelope extra"),false);
                    must(extra.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(runningObservation.phase().encode())
                        &&extra.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(runningObservation.hold().encode())
                        &&extra.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode()),"dispatch changed durable metadata "+p);
                    for(var unsupported:List.of(LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.LEGACY_TERRAIN))
                        must(db.get(unsupported.getKey(p.x(),p.z()),opt)==null,"dispatch persisted unexpected actors "+p);
                    var tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(p.x(),p.z()),opt);
                    if(m.frozenExteriorActorSha256()==null)must(tiles==null&&c.getBlockEntities().isEmpty(),"dispatch unexpected native tile "+p);
                    else{
                        must(realTerra&&!receipt.owners().owners().contains(p)&&tiles!=null&&sha(tiles).equals(m.frozenExteriorActorSha256()),"dispatch changed frozen exterior tile "+p);
                        var frozen=c.getFrozenWarmExteriorBeehiveNbt(warmPins.get(c));
                        must(frozen!=null&&org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.decode(tiles).equals(frozen),"dispatch frozen raw/live actor differs "+p);
                    }
                    must(c.getEntities().isEmpty(),"dispatch leftover live actor "+p);
                    NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,m.ticks());
                    must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,true).equals(m.terrain()),"dispatch escaped durable RUNNING terrain "+p);
                    if(!receipt.owners().owners().contains(p))must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,false).equals(m.terrain()),"dispatch changed immutable exterior "+p);
                }
            }
            ColdBoundaryWalEvidence.verifyAgain(journal,source);return true;
        }
        /** Independently predicted terrain supplied by the marked warm
         * fixture, generated before any native effects. All exact members
         * remain held after the actual synchronous native SETTLED write. */
        public GenerationEnvelopePhaseReceipt settleForFixture(Map<ChunkPos,String> expected)throws Exception{
            must(!realTerra&&Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeSettledTest")&&runningObservation!=null,
                    "marked legacy SETTLED fixture required");
            var expectedCopy=Map.copyOf(expected);var receipt=runningObservation.receipt();
            String digest=settledDigest(receipt,members,expectedCopy);
            org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect witness=()->{
                must(dispatchDrainedForFixture(),"native effects not drained");
                var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
                try(var snapshot=db.getSnapshot()){
                    var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
                    for(var e:physical.entrySet())must(ColdPendingNativePreflight.terrainDigest(e.getKey(),e.getValue(),db,opt,false).equals(expectedCopy.get(e.getKey())),
                            "independent final native terrain differs "+e.getKey());
                }
            };
            var settled=nativeScope.settleEffectsDurable(digest,witness);
            must(settled.equals(runningObservation.phase().settle(digest)),"unexpected SETTLED phase identity");
            nativeScope.requireSettledHold(settled);
            verifySettled(level,journal,world,requested,receipt,physical,members,expectedCopy,settled,true,true,warmPins,ColdBoundaryWalEvidence.AckMode.NONE);
            nativeScope.requireSettledHold(settled);
            settledObservation=settled;settledExpected=expectedCopy;
            return settled;
        }
        /** Independently verified durable same-scope SETTLED, ACK all12
         * exact envelope projections while every native hold remains closed.
         * No native release or public COMPLETE follows here. */
        public Acknowledgement acknowledgeSettledForFixture()throws IOException{
            must(!realTerra&&Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeAckTest")&&settledObservation!=null,
                    "marked legacy SETTLED ACK fixture required");
            nativeScope.requireSettledHold(settledObservation);
            var receipt=runningObservation.receipt();
            var before=verifySettled(level,journal,world,requested,receipt,physical,members,settledExpected,settledObservation,true,true,warmPins,ColdBoundaryWalEvidence.AckMode.ANY,settledFinalTicks);
            var ack=acknowledge(journal,before);
            var after=verifySettled(level,journal,world,requested,receipt,physical,members,settledExpected,settledObservation,true,true,warmPins,ColdBoundaryWalEvidence.AckMode.ALL,settledFinalTicks);
            must(ColdBoundaryWalEvidence.sameInputs(before.inputs(),after.inputs())&&ack.keySet().equals(after.acknowledged()),"native ACK changed immutable envelope inputs");
            nativeScope.requireSettledHold(settledObservation);
            return new Acknowledgement(settledObservation,ack);
        }
        private void releaseWarmAckedFixture()throws Exception{
            must(!realTerra&&!warmPins.isEmpty()&&settledObservation!=null&&Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest"),"marked legacy warm release required");
            var receipt=runningObservation.receipt();
            var before=verifySettled(level,journal,world,requested,receipt,physical,members,settledExpected,settledObservation,true,true,warmPins,ColdBoundaryWalEvidence.AckMode.ALL,settledFinalTicks);
            nativeScope.releaseVerifiedAckedWarmSettlement(settledObservation,()->{
                var verified=verifySettled(level,journal,world,requested,receipt,physical,members,settledExpected,settledObservation,true,true,warmPins,ColdBoundaryWalEvidence.AckMode.ALL,settledFinalTicks);
                must(before.equals(verified),"warm ACKed SETTLED inputs changed");
            },()->{
                var verified=verifyReleased(level,journal,world,requested,receipt,physical,members,settledExpected,settledObservation,warmPins,settledFinalTicks);
                must(before.equals(verified),"released warm envelope inputs changed");
            });
        }
        @Override public void close(){nativeScope.close();}
    }
    public static ColdLease reserveFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members)throws IOException{
        marked(level);physical=Map.copyOf(physical);members=Map.copyOf(members);
        var hold=hold(receipt);must(envelope(hold).equals(physical.keySet())&&physical.keySet().equals(members.keySet()),"missing/extra physical cold lease envelope");
        var scope=level.reserveColdNativeEnvelope(hold,physical.values());
        try{
            scope.requireExact();
            var proof=observe(level,journal,world,requested,receipt,physical,members,Map.of());
            scope.requireExact();
            return new ColdLease(level,journal,world,requested,physical,members,Map.of(),scope,proof);
        }catch(IOException|RuntimeException|Error failure){
            try{scope.close();}catch(RuntimeException|Error cleanup){failure.addSuppressed(cleanup);}
            throw failure;
        }
    }

    private static String settledDigest(InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected)throws IOException{
        var hold=hold(receipt);
        must(envelope(hold).equals(expected.keySet())&&expected.keySet().equals(members.keySet()),"incomplete independent final envelope");
        try{
            var digest=MessageDigest.getInstance("SHA-256");
            digest.update("pnxterra-native-envelope-effect-settlement-v1\0".getBytes(StandardCharsets.US_ASCII));
            digest.update(HexFormat.of().parseHex(hold.groupIdentity()));
            for(var p:new TreeSet<>(expected.keySet())){
                boolean owner=receipt.owners().owners().contains(p);String hash=expected.get(p);
                must(hash!=null&&hash.matches("[0-9a-f]{64}")&&(owner||hash.equals(members.get(p).terrain())),"final exterior must equal independent baseline "+p);
                digest.update(ByteBuffer.allocate(9).putInt(p.x()).putInt(p.z()).put((byte)(owner?1:0)).array());
                digest.update(HexFormat.of().parseHex(hash));
                digest.update(HexFormat.of().parseHex(NativeFrozenTickCheckpoint.memberIdentity(members.get(p).ticks())));
            }
            return HexFormat.of().formatHex(digest.digest());
        }catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
    public record LiquidSettlement(GenerationEnvelopePhaseReceipt phase,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks){
        public LiquidSettlement{finalTicks=Map.copyOf(finalTicks);}
    }
    private static String liquidSettledDigest(InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws IOException{
        must(finalTicks.keySet().equals(members.keySet()),"incomplete settled schedule proof");
        var rows=new StringBuilder("pnxterra-native-envelope-liquid-settlement-v1\0").append(settledDigest(receipt,members,expected)).append('\n');
        for(var p:new TreeSet<>(finalTicks.keySet())){
            var base=members.get(p).ticks();var after=finalTicks.get(p);
            must(base.random().equals(after.random())&&(receipt.owners().owners().contains(p)||base.equals(after)),"liquid settlement altered random or exterior queue "+p);
            rows.append(p.x()).append('|').append(p.z()).append('|').append(NativeFrozenTickCheckpoint.memberIdentity(after)).append('\n');
        }
        return sha(rows.toString().getBytes(StandardCharsets.US_ASCII));
    }
    public static LiquidSettlement observeLiquidSettledFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws IOException{
        must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidSealTest"),"marked liquid settlement proof required");
        var phase=GenerationEnvelopePhaseReceipt.pending(hold(receipt)).begin().settle(liquidSettledDigest(receipt,members,expected,finalTicks));
        verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,false,false,Map.of(),ColdBoundaryWalEvidence.AckMode.NONE,finalTicks);
        return new LiquidSettlement(phase,finalTicks);
    }
    /** Cold independent observation of a held SETTLED checkpoint, not a lease,
     * native replay or ACK. Expected final identity is rederived, not copied
     * from the metadata under test. */
    public static GenerationEnvelopePhaseReceipt observeSettledFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected)throws IOException{
        var phase=GenerationEnvelopePhaseReceipt.pending(hold(receipt)).begin().settle(settledDigest(receipt,members,expected));
        verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,false,false,Map.of(),ColdBoundaryWalEvidence.AckMode.NONE);
        return phase;
    }
    public record Acknowledgement(GenerationEnvelopePhaseReceipt phase,Map<ChunkPos,Long> sequences){
        public Acknowledgement{Objects.requireNonNull(phase);sequences=Map.copyOf(sequences);}
    }
    private static Map<ChunkPos,Long> acknowledge(PlacementJournal journal,ColdBoundaryWalEvidence.SettledProof proof)throws IOException{
        var p=proof.inputs();var digests=new TreeMap<ChunkPos,String>();
        p.projections().forEach((pos,projection)->digests.put(pos,projection.projectionSha256()));
        var ack=journal.appendSettledEnvelopeApplied(p.world(),digests,p.sourceAnchors(),p.journalSequence());
        must(ack.keySet().equals(digests.keySet()),"incomplete exact durable native envelope ACK");
        return ack;
    }
    /** Cold idempotent ACK recovery of independently proved held SETTLED.
     * Retain the entire physical envelope without activation. A valid partial
     * ACK is repaired using the same source observation and exact digests.
     * Holds stay on disk; dropping pins does not authorize ordinary init. */
    public static Acknowledgement acknowledgeRecoveredSettledFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected)throws IOException{
        return acknowledgeRecoveredSettledFixture(level,journal,world,requested,receipt,physical,members,expected,null);
    }
    public static Acknowledgement acknowledgeRecoveredLiquidSettledFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws IOException{
        must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidRecoveredReleaseTest"),"marked cold liquid ACK required");
        return acknowledgeRecoveredSettledFixture(level,journal,world,requested,receipt,physical,members,expected,Map.copyOf(finalTicks));
    }
    private static Acknowledgement acknowledgeRecoveredSettledFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws IOException{
        marked(level);must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeAckTest"),"marked recovered SETTLED ACK required");
        var hold=hold(receipt);String digest=finalTicks==null?settledDigest(receipt,members,expected):liquidSettledDigest(receipt,members,expected,finalTicks);
        var phase=GenerationEnvelopePhaseReceipt.pending(hold).begin().settle(digest);
        try(var scope=level.reserveColdNativeEnvelope(hold,physical.values())){
            scope.requireExact();
            var before=verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,false,true,Map.of(),ColdBoundaryWalEvidence.AckMode.ANY,finalTicks);
            scope.requireExact();
            var ack=acknowledge(journal,before);
            var after=verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,false,true,Map.of(),ColdBoundaryWalEvidence.AckMode.ALL,finalTicks);
            must(ColdBoundaryWalEvidence.sameInputs(before.inputs(),after.inputs())&&ack.keySet().equals(after.acknowledged()),"recovered ACK changed immutable inputs");
            scope.requireExact();
            return new Acknowledgement(phase,ack);
        }
    }
    /** Cold exact SETTLED+ACK release, never activates native effects.
     * Independent witness called before and immediately before native sync,
     * and after raw hold removal while the shared runtime gate stays closed. */
    public static GenerationEnvelopePhaseReceipt releaseRecoveredAckedFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect afterReleaseProof)throws Exception{
        return releaseRecoveredAckedFixture(level,journal,world,requested,receipt,physical,members,expected,afterReleaseProof,null);
    }
    public static GenerationEnvelopePhaseReceipt releaseRecoveredLiquidAckedFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks,org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect afterReleaseProof)throws Exception{
        must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidRecoveredReleaseTest"),"marked cold liquid release required");
        return releaseRecoveredAckedFixture(level,journal,world,requested,receipt,physical,members,expected,afterReleaseProof,Map.copyOf(finalTicks));
    }
    private static GenerationEnvelopePhaseReceipt releaseRecoveredAckedFixture(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<ChunkPos,String> expected,
            org.powernukkitx.level.OwnedNormalUpdateBatch.BeforeFirstEffect afterReleaseProof,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws Exception{
        marked(level);must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeReleaseTest"),"marked ACKed release fixture required");
        var hold=hold(receipt);String digest=finalTicks==null?settledDigest(receipt,members,expected):liquidSettledDigest(receipt,members,expected,finalTicks);
        var phase=GenerationEnvelopePhaseReceipt.pending(hold).begin().settle(digest);
        try(var scope=level.reserveColdNativeEnvelope(hold,physical.values())){
            scope.requireExact();
            var before=verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,false,true,Map.of(),ColdBoundaryWalEvidence.AckMode.ALL,finalTicks);
            scope.releaseVerifiedAckedColdSettlement(phase,()->{
                var verified=verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,false,true,Map.of(),ColdBoundaryWalEvidence.AckMode.ALL,finalTicks);
                must(before.equals(verified),"ACKed SETTLED inputs changed before release");
            },()->{
                scope.requireReleasedPhysical();
                var verified=verifyReleased(level,journal,world,requested,receipt,physical,members,expected,phase,Map.of(),finalTicks);
                must(before.equals(verified),"ACKed native inputs changed after hold removal");
                scope.requireReleasedPhysical();afterReleaseProof.run();scope.requireReleasedPhysical();
            });
            return phase;
        }
    }
    private static ColdBoundaryWalEvidence.SettledProof verifyReleased(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,
            Map<ChunkPos,String> expected,GenerationEnvelopePhaseReceipt phase,Map<Chunk,Object> warmPins,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws IOException{
        marked(level);var hold=hold(receipt);boolean warm=!warmPins.isEmpty();
        String digest=finalTicks==null?settledDigest(receipt,members,expected):liquidSettledDigest(receipt,members,expected,finalTicks);
        must(phase.equals(GenerationEnvelopePhaseReceipt.pending(hold).begin().settle(digest))
                &&physical.keySet().equals(expected.keySet()),"independent released envelope shape or identity differs");
        var proof=receipt.verifySettled(journal,world,requested,0,fixturePolicy(level,world),frontier(receipt.owners(),members),ColdBoundaryWalEvidence.AckMode.ALL);
        var storage=((LevelDBProvider)level.getProvider()).getStorage();var db=storage.getDb();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            ColdPendingNativePreflight.verifyRawLimbo(db,opt,physical.keySet());
            for(var e:physical.entrySet()){
                var p=e.getKey();var c=e.getValue();var m=members.get(p);
                must(level.getPhysicalChunkIfLoaded(p.x(),p.z())==c&&!c.isAvailable()&&c.isInitiated()==warm&&!c.isDiscarded()
                    &&level.getChunkIfLoaded(p.x(),p.z())==null&&!c.hasPersistentGenerationPublicationHold()&&c.hasGenerationCheckpointPin()
                    &&(!warm||c.matchesWarmGenerationCheckpoint(warmPins.get(c),null))
                    &&c.isNativeEnvelopeGroupFenced()&&c.isGenerationPublicationPending()&&!c.hasPrivateColdGenerationRuntime()
                    &&!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"released native physical group gate changed "+p);
                var extra=ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),1024*1024,"released extra"),false);
                must(LevelDBMigrationVersionStore.isRuntimeCurrent(extra)&&!extra.contains("pendingNormalTickBlocks")
                    &&!extra.contains(GenerationPublicationHold.EXTRA_DATA_KEY)&&!c.getExtraData().contains(GenerationPublicationHold.EXTRA_DATA_KEY)
                    &&extra.toNetwork().equals(c.getExtraData().toNetwork())&&extra.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&extra.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode()),"released native extra/phase differs "+p);
                byte[] ver=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),1,"chunk version");
                byte[] fin=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),4,"finalization");
                byte[] av=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(p.x(),p.z()),1,"actor version");
                byte[] actors=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),c.getDimensionData()),opt);
                must(ver.length==1&&(ver[0]&255)==IChunk.VERSION&&fin.length==4&&ByteBuffer.wrap(fin).order(ByteOrder.LITTLE_ENDIAN).getInt()==2&&av.length==1&&av[0]==0&&actors!=null&&actors.length==0,"released native raw chunk/actor version "+p);
                for(var unsupported:List.of(LevelDBKeyUtil.BLOCK_ENTITIES,LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.LEGACY_TERRAIN))
                    must(db.get(unsupported.getKey(p.x(),p.z()),opt)==null,"released native unsupported actors/terrain "+p);
                NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,finalTicks==null?m.ticks():finalTicks.get(p));
                must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,true).equals(expected.get(p))&&ColdPendingNativePreflight.terrainDigest(p,c,db,opt,false).equals(expected.get(p)),
                    "released native physical state differs "+p);
            }
        }
        ColdBoundaryWalEvidence.verifySettledAgain(journal,proof,ColdBoundaryWalEvidence.AckMode.ALL);
        must(!level.hasQueuedNormalUpdatesForNativeEnvelope(hold,physical.values()),"released native queue changed");
        return proof;
    }
    private static ColdBoundaryWalEvidence.SettledProof verifySettled(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,
            Map<ChunkPos,String> expected,GenerationEnvelopePhaseReceipt phase,boolean active,boolean pinned,Map<Chunk,Object> warmPins,ColdBoundaryWalEvidence.AckMode mode)throws IOException{
        return verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,active,pinned,warmPins,mode,null);
    }
    private static ColdBoundaryWalEvidence.SettledProof verifySettled(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,
            Map<ChunkPos,String> expected,GenerationEnvelopePhaseReceipt phase,boolean active,boolean pinned,Map<Chunk,Object> warmPins,ColdBoundaryWalEvidence.AckMode mode,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks)throws IOException{
        return verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,active,pinned,warmPins,mode,finalTicks,false);
    }
    private static ColdBoundaryWalEvidence.SettledProof verifySettled(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,
            Map<ChunkPos,String> expected,GenerationEnvelopePhaseReceipt phase,boolean active,boolean pinned,Map<Chunk,Object> warmPins,ColdBoundaryWalEvidence.AckMode mode,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks,boolean actual)throws IOException{
        return verifySettled(level,journal,world,requested,receipt,physical,members,expected,phase,active,pinned,warmPins,mode,finalTicks,actual,Map.of());
    }
    private static ColdBoundaryWalEvidence.SettledProof verifySettled(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,
            Map<ChunkPos,String> expected,GenerationEnvelopePhaseReceipt phase,boolean active,boolean pinned,Map<Chunk,Object> warmPins,ColdBoundaryWalEvidence.AckMode mode,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> finalTicks,boolean actual,Map<ChunkPos,NativeEnvelopeDurableMemberProof> durableProofs)throws IOException{
        marked(level);must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeSettledTest"),"marked SETTLED proof required");
        var hold=hold(receipt);boolean warm=!warmPins.isEmpty();
        if(actual)must(warm&&active&&pinned&&mode==ColdBoundaryWalEvidence.AckMode.NONE&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedSeal"),"actual sealed readback scope only");
        boolean durable=!durableProofs.isEmpty();
        must(!durable||actual&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeDurableMemberSeal")&&durableProofs.keySet().equals(physical.keySet()),"foreign durable member proofs");
        String digest=durable?NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,durableProofs):finalTicks==null?settledDigest(receipt,members,expected):liquidSettledDigest(receipt,members,expected,finalTicks);
        must(phase.equals(GenerationEnvelopePhaseReceipt.pending(hold).begin().settle(digest))
                &&physical.keySet().equals(expected.keySet()),"independent SETTLED phase/shape differs");
        var source=receipt.verifySettled(journal,world,requested,actual?256:0,actual?actualTerraPolicy(level,journal,world):fixturePolicy(level,world),frontier(receipt.owners(),members),mode);
        var storage=((LevelDBProvider)level.getProvider()).getStorage();var db=storage.getDb();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            ColdPendingNativePreflight.verifyRawLimbo(db,opt,physical.keySet());
            for(var e:physical.entrySet()){
                var p=e.getKey();var c=e.getValue();var m=members.get(p);
                boolean owner=receipt.owners().owners().contains(p);
                must(level.getPhysicalChunkIfLoaded(p.x(),p.z())==c&&!c.isAvailable()&&c.isInitiated()==warm&&!c.isDiscarded()
                    &&(warm&&!c.isNativeEnvelopeGroupFenced()?level.getChunkIfLoaded(p.x(),p.z())==c:level.getChunkIfLoaded(p.x(),p.z())==null)&&c.requireGenerationPublicationHold().equals(hold)&&c.hasGenerationCheckpointPin()==pinned
                    &&c.hasPrivateColdGenerationRuntime()==(active&&owner&&!warm)&&(warm?c.matchesWarmGenerationCheckpoint(warmPins.get(c),hold):((active&&owner)||c.isColdHeldRuntimeContentFrozen()))
                    &&!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"settled role/hold/visibility changed "+p);
                var extra=ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),1024*1024,"settled extra"),false);
                must(LevelDBMigrationVersionStore.isRuntimeCurrent(extra)&&!extra.contains("pendingNormalTickBlocks")
                    &&extra.toNetwork().equals(c.getExtraData().toNetwork())&&extra.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
                    &&extra.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&extra.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode()),"raw/live SETTLED envelope receipt differs "+p);
                if(durable){
                    var proof=durableProofs.get(p);
                    must(extra.getString(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY).equals(proof.encode())
                            &&proof.settled().metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(extra))
                            &&proof.settled().terrain().equals(expected.get(p))&&proof.settled().ticks().equals(finalTicks.get(p))
                            &&proof.initial().terrain().equals(m.terrain())&&proof.initial().ticks().equals(m.ticks())
                            &&Objects.equals(proof.initial().frozenActor(),m.frozenExteriorActorSha256()),"native durable member readback differs "+p);
                }
                byte[] ver=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),1,"chunk version");
                byte[] fin=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),4,"finalization");
                byte[] av=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(p.x(),p.z()),1,"actor version");
                byte[] actors=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),c.getDimensionData()),opt);
                must(ver.length==1&&(ver[0]&255)==IChunk.VERSION&&fin.length==4&&ByteBuffer.wrap(fin).order(ByteOrder.LITTLE_ENDIAN).getInt()==2&&av.length==1&&av[0]==0&&actors!=null&&actors.length==0,"native SETTLED raw chunk/actor version "+p);
                for(var unsupported:List.of(LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.LEGACY_TERRAIN))
                    must(db.get(unsupported.getKey(p.x(),p.z()),opt)==null,"native SETTLED unsupported actors/terrain "+p);
                var tileBytes=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(p.x(),p.z()),opt);
                if(m.frozenExteriorActorSha256()==null)must(tileBytes==null,"native SETTLED unexpected tile "+p);
                else{
                    must(actual&&!owner&&tileBytes!=null&&sha(tileBytes).equals(m.frozenExteriorActorSha256()),"native SETTLED changed exterior tile "+p);
                    var frozen=c.getFrozenWarmExteriorBeehiveNbt(warmPins.get(c));
                    must(frozen!=null&&org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.decode(tileBytes).equals(frozen),"native SETTLED raw/live exterior tile differs "+p);
                }
                NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,finalTicks==null?m.ticks():finalTicks.get(p));
                must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,true).equals(expected.get(p))
                    &&ColdPendingNativePreflight.terrainDigest(p,c,db,opt,false).equals(expected.get(p)),"raw/live independent SETTLED terrain differs "+p);
            }
        }
        ColdBoundaryWalEvidence.verifySettledAgain(journal,source,mode);
        must(!level.hasQueuedNormalUpdatesForNativeEnvelope(hold,physical.values()),"SETTLED native queue changed");
        return source;
    }
    public static void verifyPublishedLiquidQueueFixture(Level level,Map<ChunkPos,Chunk> physical,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> expected)throws IOException{
        marked(level);must((Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidReleaseTest")||Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidRecoveredReleaseTest"))
                &&physical.keySet().equals(expected.keySet()),"marked exact published liquid queue proof required");
        var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var e:physical.entrySet()){
                var c=e.getValue();must(c.isAvailable()&&c.isInitiated()&&!c.isGenerationPublicationPending()&&!c.hasGenerationCheckpointPin()&&!c.hasPersistentGenerationPublicationHold(),"liquid queue not publicly released "+e.getKey());
                NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,expected.get(e.getKey()));
            }
        }
    }
    /** Independent exact full raw/live readback of held envelope, not a lease. */
    public static Observation observe(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<Chunk,Object> warmPins)throws IOException{
        return observePhase(level,journal,world,requested,receipt,physical,members,warmPins,GenerationEnvelopePhaseReceipt.pending(hold(receipt)));
    }
    private static Observation observePhase(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<Chunk,Object> warmPins,
            GenerationEnvelopePhaseReceipt phase)throws IOException{
        return observePhase(level,journal,world,requested,receipt,physical,members,warmPins,phase,false);
    }
    private static Observation observePhase(Level level,PlacementJournal journal,String world,Collection<ChunkPos> requested,
            InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Member> members,Map<Chunk,Object> warmPins,
            GenerationEnvelopePhaseReceipt phase,boolean realTerra)throws IOException{
        marked(level);physical=Map.copyOf(physical);members=Map.copyOf(members);warmPins=Map.copyOf(warmPins);
        var hold=hold(receipt);boolean warm=!warmPins.isEmpty();
        must(phase.matches(hold)&&phase.phase()!=GenerationEnvelopePhaseReceipt.Phase.SETTLED,"invalid envelope observation phase");
        must(envelope(hold).equals(physical.keySet())&&physical.keySet().equals(members.keySet())&&(!warm||warmPins.keySet().equals(Set.copyOf(physical.values()))),"missing/extra physical envelope");
        var source=ColdBoundaryWalEvidence.readPending(journal,receipt.owners(),world,requested,receipt.reach());
        var policy=realTerra?actualTerraPolicy(level,journal,world):fixturePolicy(level,world);
        receipt.verify(journal,world,requested,realTerra?256:0,policy,frontier(receipt.owners(),members));
        var ownerTicks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();
        var ownerNative=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
        for(var p:receipt.owners().owners()){var m=members.get(p);ownerTicks.put(p,m.ticks());ownerNative.put(p,new InitialPhysicsOwnerClosure.Projection(p,m.terrain(),source.projections().get(p).intents()));}
        must(receipt.owners().frozenTicksSha256().equals(NativeFrozenTickCheckpoint.groupIdentity(ownerTicks)),"owner frozen proof differs");
        receipt.owners().verifyInputsWithBoundary(world,requested,ownerNative,source.projections());
        must(!level.hasQueuedNormalUpdatesForNativeEnvelope(hold,physical.values()),"native envelope normal queue");
        var storage=((LevelDBProvider)level.getProvider()).getStorage();var db=storage.getDb();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            ColdPendingNativePreflight.verifyRawLimbo(db,opt,physical.keySet());
            for(var e:physical.entrySet()){
                var p=e.getKey();var c=e.getValue();var m=members.get(p);
                must(level.getPhysicalChunkIfLoaded(p.x(),p.z())==c&&!c.isAvailable()&&!c.isDiscarded()&&c.requireGenerationPublicationHold().equals(hold)
                    &&(warm?c.matchesWarmGenerationCheckpoint(warmPins.get(c),hold):c.isColdHeldRuntimeContentFrozen())&&!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"native envelope hold/physical identity changed "+p);
                var extra=ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),1024*1024,"envelope extra"),false);
                must(LevelDBMigrationVersionStore.isRuntimeCurrent(extra)&&!extra.contains("pendingNormalTickBlocks")&&!c.getExtraData().contains("pendingNormalTickBlocks")
                    &&extra.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())&&extra.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&c.getExtraData().getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode()),"raw/live envelope receipt/hold mismatch "+p);
                must(extra.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode())
                    &&c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode()),"raw/live envelope phase mismatch "+p);
                byte[] ver=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),1,"chunk version");
                byte[] fin=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),4,"finalization");
                byte[] av=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(p.x(),p.z()),1,"actor version");
                byte[] actors=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),c.getDimensionData()),opt);
                must(ver.length==1&&(ver[0]&255)==IChunk.VERSION&&fin.length==4&&ByteBuffer.wrap(fin).order(ByteOrder.LITTLE_ENDIAN).getInt()==2&&av.length==1&&av[0]==0&&actors!=null&&actors.length==0,"native envelope raw chunk/actor version "+p);
                for(var unsupported:List.of(LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.LEGACY_TERRAIN))must(db.get(unsupported.getKey(p.x(),p.z()),opt)==null,"native envelope unsupported actors/terrain "+p);
                byte[] rawTiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(p.x(),p.z()),opt);
                if(m.frozenExteriorActorSha256()==null)must(rawTiles==null,"unexpected native envelope tile "+p);
                else{
                    must(realTerra&&warm&&!receipt.owners().owners().contains(p)&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeExteriorBeehive"),"frozen actor lacks exact actual exterior scope "+p);
                    var frozen=c.getFrozenWarmExteriorBeehiveNbt(warmPins.get(c));
                    must(frozen!=null&&rawTiles!=null&&sha(rawTiles).equals(m.frozenExteriorActorSha256())
                        &&org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.decode(rawTiles).equals(frozen)
                        &&sha(org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.encode(frozen)).equals(m.frozenExteriorActorSha256()),"exact frozen exterior actor raw/live mismatch "+p);
                }
                NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,m.ticks());
                if(warm)must(NativeFrozenTickCheckpoint.captureWarm(level,c).equals(m.ticks()),"warm frontier tick identity changed "+p);
                must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,true).equals(m.terrain())&&ColdPendingNativePreflight.terrainDigest(p,c,db,opt,false).equals(m.terrain()),"raw/live envelope physical terrain differs "+p);
            }
        }
        ColdBoundaryWalEvidence.verifyAgain(journal,source);
        must(!level.hasQueuedNormalUpdatesForNativeEnvelope(hold,physical.values()),"normal queue changed during envelope proof");
        for(var e:physical.entrySet())must(level.getPhysicalChunkIfLoaded(e.getKey().x(),e.getKey().z())==e.getValue()&&e.getValue().requireGenerationPublicationHold().equals(hold),"physical envelope changed after snapshot");
        return new Observation(receipt,hold,phase,members,members.size()*24L*4096*2);
    }
}
