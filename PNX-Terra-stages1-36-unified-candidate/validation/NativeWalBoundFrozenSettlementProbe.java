package org.powernukkitx.terra.validation;

import java.io.IOException;
import java.nio.file.Path;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.physics.*;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Actual player-free dry-native group with independent WAL binding. The
 * shared witness checks exact all-cell final terrain and ordinary callbacks. */
public final class NativeWalBoundFrozenSettlementProbe extends NativeColdPendingAdmissionProbe {
    private PlacementJournal journal;
    private final java.util.Set<ChunkPos> ackAtLoad=new java.util.TreeSet<>();
    private boolean badLoad;
    @Override protected void onObservedNativeLoad(ChunkPos pos){
        try{
            var j=journal();String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
            // The very first normal callback must observe *all four* durable ACKs.
            for(var p:OWNERS)must(j.isChunkApplied(world,p,j.placementDigestFor(p)),"missing ACK at callback");
            ackAtLoad.add(pos);
        }catch(Throwable failure){badLoad=true;getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
    private PlacementJournal journal()throws IOException{
        if(journal==null)journal=PnxGenerationJournalRuntime.open(Path.of("fixture-wal"),level,0).journal();
        return journal;
    }
    @Override protected ColdPendingNativePreflight.Proof verify()throws IOException{
        return WalBoundColdPendingPreflight.verify(level,expected,REQUESTED,chunks,frozenTicks,journal());
    }
    @Override protected ColdPendingNativePreflight.Reservation reserveRuntime()throws IOException{
        must(expected.hasWalProjections(),"v3 receipt");
        return WalBoundColdPendingPreflight.reserve(level,expected,REQUESTED,chunks,frozenTicks,journal());
    }
    @Override protected InitialPhysicsGroupReceipt commitRuntimeSettlement(java.util.Map<ChunkPos,String> expectedFinal)throws Exception{
        boolean postForce=Boolean.getBoolean("pnxterra.privategroup.failAfterAckForce");
        if(!postForce&&!Boolean.getBoolean("pnxterra.privategroup.failAck"))return super.commitRuntimeSettlement(expectedFinal);
        // Actual held native sync must occur before this deterministic WAL
        // failure. Pre-force admission and post-force derived history failure
        // exercise distinct crash windows in the two-store protocol.
        var j=journal();
        var field=PlacementJournal.class.getDeclaredField("history");field.setAccessible(true);
        var spool=field.get(j);var count=spool.getClass().getDeclaredField("eventCount");count.setAccessible(true);
        var cap=spool.getClass().getDeclaredField("MAX_EVENTS");cap.setAccessible(true);
        var output=spool.getClass().getDeclaredField("output");output.setAccessible(true);
        var originalOutput=(java.io.DataOutputStream)output.get(spool);
        int original=count.getInt(spool);
        if(postForce){
            output.set(spool,new java.io.DataOutputStream(new java.io.FilterOutputStream(originalOutput){
                @Override public void write(int a)throws IOException{throw new IOException("injected post-force spool refusal");}
                @Override public void write(byte[] a,int i,int n)throws IOException{throw new IOException("injected post-force spool refusal");}
            }));
        }else count.setInt(spool,cap.getInt(null));
        try{
            try{super.commitRuntimeSettlement(expectedFinal);throw new AssertionError("WAL failure published");}
            catch(IOException refused){
                must(refused.getMessage().contains(postForce?"injected post-force":"Event spool event-count"),"unexpected WAL refusal "+refused);
                getLogger().info("WAL_BOUND_ACK_REFUSED "+refused.getMessage());
            }
        }finally{count.setInt(spool,original);output.set(spool,originalOutput);}
        var settled=expected.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(expectedFinal));
        runtimeReceipt(settled);assertRuntimeHidden();must(finalTerrainProof(true).equals(expectedFinal),"held final terrain");
        if(postForce){
            try{j.lastSequence();throw new AssertionError("post-force poison escaped");}catch(IllegalStateException refused){}
        }else must(j.stats().appliedChunkCount()==0,"failed ACK wrote WAL");
        must(ackAtLoad.isEmpty()&&!badLoad,"failed ACK exposed native state");
        getLogger().info(postForce?"WAL_BOUND_HELD_SETTLED_POSTFORCE_REFUSAL_PASS owners=4 holds=4 poisoned=true callbacks=0"
                :"WAL_BOUND_HELD_SETTLED_ACK_REFUSAL_PASS owners=4 rawHeld=4 ACK=0 callbacks=0");
        return null;
    }
    @Override void run()throws Exception{
        if(mode.equals("cold-wal-held-wrong-wal")){
            inaccessible();var j=journal();var finalTerrain=finalTerrainProof(true);
            var settled=expected.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(finalTerrain));
            runtimeReceipt(settled);
            var p=TARGET;String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
            var state=org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(org.powernukkitx.block.BlockDirt.PROPERTIES.getDefaultState());
            j.appendPlacement(new PlacementRecord(new PlacementKey(world,20261228,p,"private_group_fixture","foreign_late_projection",p.x()*16+8,190,p.z()*16+8,0,9),
                    java.util.List.of(new BlockWrite(p.x()*16+8,190,p.z()*16+8,0,state))));
            try{WalBoundColdPendingPreflight.recoverHeldSettled(level,expected,REQUESTED,chunks,frozenTicks,finalTerrain,j);
                throw new AssertionError("altered held WAL recovered");}
            catch(IllegalStateException|IllegalArgumentException refused){getLogger().info("WAL_BOUND_CHANGED_RECOVERY_WAL_REFUSED "+refused.getMessage());}
            inaccessible();runtimeReceipt(settled);must(j.stats().appliedChunkCount()==0,"altered held WAL ACK escaped");
            getLogger().info("WAL_BOUND_HELD_WRONG_WAL_RECOVERY_REFUSED");return;
        }
        if(mode.equals("cold-wal-held-recover")||mode.equals("cold-wal-pending-recovery-refusal")){
            inaccessible();var j=journal();long oldCount=j.stats().appliedChunkCount();
            boolean pending=mode.equals("cold-wal-pending-recovery-refusal");
            var finalTerrain=finalTerrainProof(!pending);
            if(pending){
                try{WalBoundColdPendingPreflight.recoverHeldSettled(level,expected,REQUESTED,chunks,frozenTicks,finalTerrain,j);
                    throw new AssertionError("PENDING entered settled recovery");}
                catch(IllegalStateException refused){must(refused.getMessage().contains("held final terrain"),"wrong PENDING refusal "+refused);}
                inaccessible();runtimeReceipt(expected);must(j.stats().appliedChunkCount()==0,"PENDING ACK escaped");
                getLogger().info("WAL_BOUND_PENDING_SETTLEMENT_RECOVERY_REFUSED");return;
            }
            var settled=expected.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(finalTerrain));
            runtimeReceipt(settled);
            var wrong=new java.util.TreeMap<>(finalTerrain);wrong.put(TARGET,"0".repeat(64));
            try{WalBoundColdPendingPreflight.recoverHeldSettled(level,expected,REQUESTED,chunks,frozenTicks,wrong,j);
                throw new AssertionError("incorrect held final proof accepted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("held final terrain")||refused.getMessage().contains("held SETTLED effect receipt"),"wrong held final refusal "+refused);}
            inaccessible();must(j.stats().appliedChunkCount()==oldCount,"wrong held proof appended ACK");
            var actual=WalBoundColdPendingPreflight.recoverHeldSettled(level,expected,REQUESTED,chunks,frozenTicks,finalTerrain,j);
            must(actual.equals(settled),"recovered final receipt changed");verifySettled(actual);
            getLogger().info("WAL_BOUND_HELD_RECOVERY_PASS initialACK="+oldCount+" finalACK=4 nativeEffectsReplayed=0");
            return;
        }
        boolean postForce=mode.equals("cold-wal-held-settled-acked");
        if(!postForce&&!mode.equals("cold-wal-held-settled")){super.run();return;}
        inaccessible();
        var settled=expected.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(finalTerrainProof(true)));
        runtimeReceipt(settled);
        var j=journal();
        must(j.stats().appliedChunkCount()==(postForce?4:0)&&ackAtLoad.isEmpty()&&!badLoad,"cold held ACK or callback escaped");
        if(postForce){
            var digests=new java.util.TreeMap<ChunkPos,String>();
            String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
            for(var p:OWNERS){
                var digest=j.placementDigestFor(p);digests.put(p,digest);
                must(j.isChunkApplied(world,p,digest),"recovered held group lacks actual ACK");
            }
            settled.verifyWalProjections(digests);
        }
        try{reserveRuntime();throw new AssertionError("SETTLED hold reactivated as PENDING");}
        catch(IllegalStateException refused){getLogger().info("WAL_BOUND_HELD_REPLAY_REFUSED "+refused.getMessage());}
        getLogger().info(postForce?"WAL_BOUND_HELD_SETTLED_ACKED_COLD_PASS owners=4 rawHeld=4 ACK=4 public=0"
                :"WAL_BOUND_HELD_SETTLED_COLD_PASS owners=4 rawHeld=4 ACK=0 public=0");
    }
    @Override protected void verifySettled(InitialPhysicsGroupReceipt settled)throws Exception{
        super.verifySettled(settled);
        var j=journal();var world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
        var digests=new java.util.TreeMap<ChunkPos,String>();
        for(var p:OWNERS){
            String digest=j.placementDigestFor(p);digests.put(p,digest);
            must(j.isChunkApplied(world,p,digest),"public native owner escaped before durable exact WAL ACK");
        }
        settled.verifyWalProjections(digests);must(j.stats().appliedChunkCount()==4&&!badLoad&&ackAtLoad.equals(java.util.Set.copyOf(OWNERS)),"exact four ACKs at every callback");
        getLogger().info("WAL_BOUND_NATIVE_SETTLED_ACK_PASS owners=4 exact current WAL ACKs=4");
    }
}
