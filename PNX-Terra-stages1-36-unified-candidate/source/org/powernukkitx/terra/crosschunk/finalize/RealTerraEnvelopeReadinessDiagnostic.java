package org.powernukkitx.terra.crosschunk.finalize;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.block.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.math.BlockFace;
import org.powernukkitx.terra.crosschunk.identity.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure;
import org.powernukkitx.terra.crosschunk.physics.NativeFrontierCheckpoint;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

/** Actual full-reach Terra storage-COMPLETE readiness on fresh bound disposable
 * world. Dynamically demand missing projections, never await own public future.
 * This is observational: no native effects, checkpoint, ACK, or release. */
public final class RealTerraEnvelopeReadinessDiagnostic implements PnxGenerationJournalRuntime.FixtureGroupPublication {
    private static final String FLAG="pnxterra.testOnly.realEnvelopeReadiness";
    private static final ChunkPos CENTER=new ChunkPos(0,0);
    private static final List<ChunkPos> REQUESTED=List.of(CENTER);
    private final Level level;private final PnxGenerationJournalRuntime runtime;private final int reach;private final GenerationPolicyReceipt.Identity policy;
    private final Map<ChunkPos,Arrival> arrivals=new TreeMap<>();private final Set<ChunkPos> demanded=new TreeSet<>();
    private final long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(420);
    private boolean started,terminal;
    private record Arrival(Chunk chunk,CompletableFuture<Void> result){}
    private record Subject(int x,int y,int z,int layer){}
    private RealTerraEnvelopeReadinessDiagnostic(Level level,PnxGenerationJournalRuntime runtime,int reach,GenerationPolicyReceipt.Identity policy){this.level=level;this.runtime=runtime;this.reach=reach;this.policy=policy;}
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    public static void requireMarked(Level level,int reach)throws IOException{
        Path cwd=Path.of("").toRealPath();Path marker=cwd.resolve(".pnxterra-real-envelope-diagnostic");
        must(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeNativeDerived")==Boolean.getBoolean("pnxterra.testOnly.groupedNativeDerivedFixture"),"real native-derived diagnostic mode mismatch");
        must(Boolean.getBoolean(FLAG)&&Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.size(marker)<8192
            &&Files.readString(marker).equals("real-envelope-readiness-v1\n"+cwd+"\n")&&level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0
            &&reach==256&&level.getPlayers().isEmpty()&&level.getServer().getOnlinePlayers().isEmpty()&&!level.getServer().isLevelThreadMode(),"marked exact Terra full-reach fixture required");
    }
    public static void install(Level level,PnxGenerationJournalRuntime runtime,int reach,LoadedGenerationInputs.Evidence evidence)throws IOException{
        requireMarked(level,reach);String worldHash;
        try{worldHash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(runtime.worldKey().getBytes(StandardCharsets.UTF_8)));}catch(java.security.NoSuchAlgorithmException e){throw new AssertionError(e);}
        var identity=new GenerationPolicyReceipt.Identity(worldHash,evidence.packSha256(),evidence.addonsSha256(),evidence.configSha256(),evidence.engineSemanticsSha256());
        GenerationPolicyReceipt.verifyBound(runtime.journal().path(),identity);
        var diagnostic=new RealTerraEnvelopeReadinessDiagnostic(level,runtime,reach,identity);runtime.installRealEnvelopeReadinessDiagnostic(diagnostic);
        level.getScheduler().scheduleDelayedTask(diagnostic::advance,1);
    }
    private static boolean window(ChunkPos p){return p.x()>=-3&&p.x()<=3&&p.z()>=-3&&p.z()<=3;}
    @Override public CompletableFuture<Void> offer(IChunk c){
        var p=new ChunkPos(c.getX(),c.getZ());if(!window(p))return null;
        try{
            must(c instanceof Chunk&&((Chunk)c).isGenerationComplete()&&((Chunk)c).isGenerationPublicationPending()&&!((Chunk)c).isAvailable(),"real Terra storage callback already visible "+p);
            runtime.retainRealEnvelopeDiagnosticTarget(this,p);
            synchronized(this){
                var previous=arrivals.get(p);if(previous!=null){must(previous.chunk()==c,"real target replaced "+p);return previous.result();}
                var a=new Arrival((Chunk)c,new CompletableFuture<>());arrivals.put(p,a);return a.result();
            }
        }catch(Exception failure){fail(failure);return CompletableFuture.failedFuture(failure);}
    }
    private void demand(ChunkPos p)throws IOException{
        must(window(p),"real diagnostic closure exceeded bounded neighborhood "+p);
        synchronized(this){if(!demanded.add(p))return;}
        level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE).whenComplete((c,e)->{
            if(e!=null)fail(e);else fail(new IllegalStateException("real diagnostic target became public before any proof "+p));
        });
    }
    private void advance(){
        try{
            synchronized(this){if(terminal)return;}
            requireMarked(level,reach);must(level.getServer().isPrimaryThread()&&!level.isClosing(),"real readiness must run on primary level");
            if(!started){started=true;demand(CENTER);}
            var closure=runtime.snapshotPreparedBoundaryClosure(REQUESTED);var plan=closure.plan();
            if(plan.direct().status()==InitialPhysicsOwnerClosure.Status.OWNER_LIMIT||plan.direct().status()==InitialPhysicsOwnerClosure.Status.ROOT_LIMIT)
                throw new IOException("real direct owner/root bound refused "+plan.direct().status()+" owners="+plan.direct().owners()+" roots="+plan.direct().activeRoots().size());
            var missing=new TreeSet<ChunkPos>(plan.direct().missing());missing.addAll(plan.missingBoundary());for(var p:missing)demand(p);
            if(System.nanoTime()-deadline>=0)throw new IOException("real readiness deadline owners="+plan.direct().owners()+" missing="+missing+" arrivals="+arrivals.keySet());
            var expected=new TreeSet<ChunkPos>(plan.direct().owners());expected.addAll(plan.examinedBoundarySha256().keySet());
            boolean ready;synchronized(this){ready=plan.complete()&&arrivals.keySet().containsAll(expected);}
            if(!ready){level.getScheduler().scheduleDelayedTask(this::advance,10);return;}
            prove(closure,expected);synchronized(this){terminal=true;}
        }catch(Throwable failure){fail(failure);}
    }
    private void prove(PnxGenerationJournalRuntime.PreparedBoundaryClosure closure,Set<ChunkPos> exact)throws Exception{
        var plan=closure.plan();var all=new TreeMap<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>>();all.putAll(closure.owners());all.putAll(closure.boundary());
        must(all.keySet().equals(exact)&&all.size()<=40&&plan.complete()&&plan.direct().activeRoots().size()>0,"incomplete real prepared envelope");
        var journal=runtime.journal();var anchors=new TreeSet<ChunkPos>();var physical=new TreeMap<ChunkPos,Chunk>();StringBuilder report=new StringBuilder();
        var claim=runtime.claimPreparedBoundaryClosure(closure);
        try{
            claim.verifyPinnedBoundary();GenerationPolicyReceipt.verifyBound(journal.path(),policy);
            for(var e:all.entrySet()){
                var p=e.getKey();var h=e.getValue();Arrival a; synchronized(this){a=arrivals.get(p);}
                var c=a.chunk();must(h.chunk() instanceof PnxChunkHandle handle&&handle.chunk()==c&&level.getPhysicalChunkIfLoaded(p.x(),p.z())==c&&c.isInitiated()&&c.isGenerationComplete()&&c.isGenerationPublicationPending()&&!c.isAvailable(),"real retained identity changed "+p);
                var sources=CrossChunkDependencyScheduler.expectedAnchors(p,reach,reach);for(var anchor:sources)must(journal.isAnchorCompleted(runtime.worldKey(),anchor),"missing actual source anchor "+anchor);
                anchors.addAll(sources);var records=journal.placementsFor(p);String digest=PlacementDigest.compute(records,p);
                must(digest.equals(h.digest())&&digest.equals(journal.placementDigestFor(p))&&!journal.isChunkApplied(runtime.worldKey(),p,digest),"real prepared projection not current/unapplied "+p);
                physical.put(p,c);report.append(p.x()).append('\t').append(p.z()).append('\t').append(closure.owners().containsKey(p)?"effect":"exterior").append('\t').append(sources.size()).append('\t').append(digest).append('\t').append(h.physicsIntents().size()).append('\n');
            }
            var subjects=new HashSet<Subject>();for(var root:plan.direct().activeRoots())for(var f:BlockFace.getValues()){
                int x=root.x()+f.getXOffset(),y=root.y()+f.getYOffset(),z=root.z()+f.getZOffset();if(y>=-64&&y<=319)for(int layer=0;layer<=1;layer++)subjects.add(new Subject(x,y,z,layer));
            }
            var materials=new TreeMap<String,Integer>();var classes=new TreeMap<String,Integer>();var secondaryHosts=new TreeMap<String,Integer>();int nativeSubjects=0;
            for(var s:subjects){var p=ChunkPos.fromBlock(s.x,s.z);must(closure.owners().containsKey(p),"direct subject escaped real effect owners "+p);var c=physical.get(p);var state=c.getBlockState(s.x&15,s.y,s.z&15,s.layer);if(s.layer==1&&state.equals(BlockAir.STATE))continue;
                nativeSubjects++;materials.merge(s.layer+":"+state.getIdentifier(),1,Integer::sum);var block=state.toBlock();var cls=block.getClass();classes.merge(cls.getMethod("onUpdate",int.class).getDeclaringClass().getSimpleName()+"/"+cls.getMethod("onNeighborChange",BlockFace.class).getDeclaringClass().getSimpleName(),1,Integer::sum);
                if(s.layer==1)secondaryHosts.merge(c.getBlockState(s.x&15,s.y,s.z&15,0).getIdentifier()+" + "+state.getIdentifier(),1,Integer::sum);
            }
            claim.verifyPinnedBoundary();GenerationPolicyReceipt.verifyBound(journal.path(),policy);
            Files.writeString(Path.of("real-terra-envelope-ready.tsv"),report.toString(),StandardOpenOption.CREATE_NEW);
            Files.writeString(Path.of("real-terra-envelope-materials.txt"),"MATERIALS "+materials+"\nCALLBACK_CLASSES "+classes+"\nSECONDARY_HOSTS "+secondaryHosts+"\n",StandardOpenOption.CREATE_NEW);
            if(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeHold")){
                var admissions=new ArrayList<String>();
                for(var e:physical.entrySet())admissions.add((closure.owners().containsKey(e.getKey())?"effect ":"exterior ")+e.getValue().warmGenerationCheckpointAdmissionDiagnostic());
                Files.write(Path.of("real-terra-envelope-pin-admission.txt"),admissions,StandardOpenOption.CREATE_NEW);
                armActualPending(claim,closure,physical);
            }else System.out.printf("ACTUAL_REAL_TERRA_ENVELOPE_READY owners=%d boundary=%d roots=%d nativeSubjects=%d sourceAnchors=%d reach=%d pack=%s ACK=0 no native effects or publication%n",closure.owners().size(),closure.boundary().size(),plan.direct().activeRoots().size(),nativeSubjects,anchors.size(),reach,policy.packSha256());
        } finally { if(!claim.nativeCheckpointStarted())claim.close(); } // irreversible holds must never fall back to ordinary publication.
    }
    private void armActualPending(PnxGenerationJournalRuntime.PreparedGroupClaim claim,PnxGenerationJournalRuntime.PreparedBoundaryClosure closure,Map<ChunkPos,Chunk> physical)throws Exception{
        Object exteriorToken=new Object();var exterior=new TreeMap<ChunkPos,Chunk>();
        try{
            for(var p:closure.boundary().keySet()){
                var c=physical.get(p);
                if(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeExteriorBeehive")&&!c.getBlockEntities().isEmpty()){
                    var winners=PlacementProjection.resolveBlockEntities(runtime.journal().placementsFor(p),p);
                    must(winners.size()==1,"exact exterior typed actor winner required "+p);var intent=winners.firstEntry().getValue().intent();
                    var frozen=org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityIntentApplier.requireFrozenExteriorBeehive(c,intent);
                    c.pinWarmGenerationCheckpointWithFrozenExteriorBeehive(exteriorToken,c.getTile(intent.x()&15,intent.y(),intent.z()&15),frozen);
                    // Independently confirm the same exact token and native actor before any storage hold.
                    try{must(frozen.equals(c.getFrozenWarmExteriorBeehiveNbt(exteriorToken)),"frozen Beehive pin does not retain exact NBT "+p);}
                    catch(Throwable failure){c.unpinWarmGenerationCheckpoint(exteriorToken);throw failure;}
                }else c.pinWarmGenerationCheckpoint(exteriorToken);
                try{level.retainGenerationTask(c.getIndex());exterior.put(p,c);}catch(Throwable failure){c.unpinWarmGenerationCheckpoint(exteriorToken);throw failure;}
            }
            NativeFrontierCheckpoint.Recorder recorder=(receipt,members)->{
                var report=new StringBuilder(receipt.encode()).append('\n');
                for(var e:new TreeMap<>(members).entrySet()){
                    var m=e.getValue();report.append(e.getKey().x()).append('\t').append(e.getKey().z()).append('\t').append(m.terrain());
                    for(var t:List.of(m.ticks().scheduled(),m.ticks().random()))report.append('\t').append(t.count()).append('\t').append(t.clock()).append('\t').append(t.nativeIdentity()).append('\t').append(t.delayIdentity());
                    report.append('\t').append(m.frozenExteriorActorSha256()==null?"-":m.frozenExteriorActorSha256()).append('\n');
                }
                Files.writeString(Path.of("real-terra-envelope-pending.tsv"),report.toString(),StandardOpenOption.CREATE_NEW);
            };
            boolean mixed=Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedCapture");
            var warm=mixed?NativeFrontierCheckpoint.armActualTerraWarmFixture(level,runtime,claim,exterior,exteriorToken,recorder):null;
            var proof=mixed?warm.actualPendingProof():NativeFrontierCheckpoint.armActualTerraFixture(level,runtime,claim,exterior,exteriorToken,recorder);
            must(proof.members().keySet().equals(physical.keySet())&&proof.receipt().reach()==reach&&proof.phase().phase()==org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.Phase.PENDING&&runtime.journal().stats().appliedChunkCount()==0,"actual native PENDING checkpoint did not stay held");
            System.out.printf("ACTUAL_REAL_TERRA_ENVELOPE_HELD owners=%d boundary=%d rawCells=%d reach=%d identity=%s ACK=0 no native effects or publication%n",closure.owners().size(),closure.boundary().size(),proof.cells(),reach,proof.receipt().identity());
            if(mixed){
                var batch=warm.start();
                System.out.printf("ACTUAL_REAL_TERRA_MIXED_RUNNING direct=%d identity=%s ACK=0%n",batch.total(),proof.receipt().identity());
                level.getScheduler().scheduleDelayedTask(()->pollMixed(warm,batch,System.nanoTime()+TimeUnit.SECONDS.toNanos(60)),1);
            }
        }catch(Throwable failure){
            if(!claim.nativeCheckpointStarted())for(var c:exterior.values())try{c.unpinWarmGenerationCheckpoint(exteriorToken);level.releaseGenerationTask(c.getIndex());}catch(Throwable cleanup){failure.addSuppressed(cleanup);}
            if(failure instanceof Exception e)throw e;if(failure instanceof Error e)throw e;throw new IllegalStateException(failure);
        }
    }
    private void pollMixed(NativeFrontierCheckpoint.WarmLease warm,org.powernukkitx.level.OwnedNormalUpdateBatch batch,long until){
        try{
            if(batch.hasFailed()){batch.drained().join();throw new IllegalStateException("actual native mixed batch failed");}
            if(!warm.ready()){
                if(System.nanoTime()-until>=0)throw new IOException("actual mixed drain deadline");
                level.getScheduler().scheduleDelayedTask(()->pollMixed(warm,batch,until),1);return;
            }
            var observations=warm.captureActualMixedFixture();
            Files.write(Path.of("real-terra-mixed-capture.tsv"),observations,StandardOpenOption.CREATE_NEW);
            var trace=warm.captureActualMixedCallbackTrace();
            Files.write(Path.of("real-terra-mixed-callback-trace.tsv"),trace,StandardOpenOption.CREATE_NEW);
            Files.write(Path.of("real-terra-mixed-terrain.tsv"),warm.captureActualMixedTerrainDigests(),StandardOpenOption.CREATE_NEW);
            System.out.printf("ACTUAL_REAL_TERRA_MIXED_TRACE callbacks=%d%n",trace.size());
            long changed=observations.stream().filter(s->s.startsWith("DIFF\t")).count(),scheduled=observations.stream().filter(s->s.startsWith("SCHEDULE\t")).count();
            System.out.printf("ACTUAL_REAL_TERRA_MIXED_CAPTURED direct=%d changed=%d capturedSchedules=%d ACK=0 no settlement or publication%n",batch.total(),changed,scheduled);
            if(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedSeal")){
                // Exact independently produced offline terrain + twice matched
                // actual callback trace sequence. This marked test does not
                // grant general settlement or ACK/publication authority.
                var terrainFile=Path.of("actual-mixed-expected-terrain.tsv");
                var scheduleFile=Path.of("actual-mixed-expected-schedules.tsv");
                var diffFile=Path.of("actual-mixed-expected-diff.tsv");
                must(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(diffFile))).equals("00cb7a18c33bd82e09591173551cab78d870841f139f73816c6a80e6783d6b8a"),"wrong exact independently predicted gravity diff");
                must(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(terrainFile))).equals("1ff14de7613e742928f0e630232b1acc6ee614179c13c49072d566dc3603afc4"),"wrong independent actual expected terrain");
                must(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(scheduleFile))).equals("67c792edd2f7f30af078a5a19e83f322088d25931e256b9baf46069ea9e49fae"),"wrong exact trace-derived schedule sequence");
                var expected=new TreeMap<ChunkPos,String>();
                for(var row:Files.readAllLines(terrainFile)){
                    var f=row.split("\\t");must(f.length==3&&f[2].matches("[0-9a-f]{64}")&&expected.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2])==null,"bad expected member terrain");
                }
                var matched=Files.readAllLines(scheduleFile);
                var sealed=warm.sealActualMixedFixture(expected,matched,Files.readAllLines(diffFile));
                System.out.printf("ACTUAL_REAL_TERRA_MIXED_SETTLED members=%d schedules=%d identity=%s ACK=0 no publication%n",sealed.finalTicks().size(),sealed.finalTicks().values().stream().mapToInt(p->p.scheduled().count()).sum(),sealed.phase().groupIdentity());
            }
        }catch(Throwable failure){
            System.err.println("ACTUAL_REAL_TERRA_MIXED_BLOCKED "+failure);failure.printStackTrace();
        }
    }
    private void fail(Throwable failure){List<Arrival> pending;synchronized(this){if(terminal)return;terminal=true;pending=List.copyOf(arrivals.values());}pending.forEach(a->a.result().completeExceptionally(failure));System.err.println("ACTUAL_REAL_TERRA_ENVELOPE_BLOCKED "+failure);failure.printStackTrace();}
    @Override public void cancelForLevelClose(){fail(new CancellationException("real readiness diagnostic closing"));}
}
