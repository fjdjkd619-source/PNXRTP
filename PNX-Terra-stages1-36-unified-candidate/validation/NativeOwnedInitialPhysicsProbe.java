package org.powernukkitx.terra.validation;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsTicket;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

/** Diagnostic exact retained normal queue before-first-effect boundary.
 * No Terra production integration. Direct drained != native effects settled. */
public final class NativeOwnedInitialPhysicsProbe extends NativeInitialPhysicsTicketProbe {
    private Level.ChunkPrewarmView retain;
    private OwnedNormalUpdateBatch batch;
    private volatile boolean directDrained;

    @Override public void onDisable(){
        if(batch!=null)batch.close();
        if(retain!=null)retain.close();
        super.onDisable();
    }
    @Override void runMode(Level level,IChunk chunk)throws Exception{
        String mode=System.getProperty("pnxterra.ticket.mode","");
        if(mode.equals("inspect")||mode.equals("uncertain")||mode.equals("running-only")){
            super.runMode(level,chunk);return;
        }
        require(Files.readString(Path.of(".pnxterra-ticket-fixture")).equals("ticket-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked diagnostic only");
        require(level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0,"fixture world");
        require(chunk==level.getChunkIfLoaded(0,0)&&chunk.getGenerationState()==ChunkGenerationState.COMPLETE,"exact COMPLETE fixture");
        if(mode.equals("pending-owned"))preparePending(chunk);
        var state=ticket(chunk);
        require(state.phase()==InitialPhysicsTicket.Phase.PENDING&&digest(chunk,true,false).equals(state.projectionSha256()),"not exact unstarted input");
        retain=level.beginChunkPrewarm();require(retain.retainLoadedChunk(0,0)&&level.isChunkInUse(Level.chunkHash(0,0)),"target retains");
        Map<Long,IChunk> owned=Map.of(Level.chunkHash(0,0),chunk);
        List<OwnedNormalUpdateBatch.Root> roots=INTENTS.stream().map(i->new OwnedNormalUpdateBatch.Root(i.x(),i.y(),i.z())).toList();
        if(mode.equals("scope-negative")){
            int before=level.getNormalUpdateQueue().size();
            try{
                level.enqueueOwnedNormalUpdates(List.of(roots.getFirst(),new OwnedNormalUpdateBatch.Root(15,195,8)),owned,()->{throw new AssertionError("invalid scope callback");});
                throw new AssertionError("unretained adjacent chunk accepted");
            }catch(IllegalStateException expected){
                require(level.getNormalUpdateQueue().size()==before,"partial invalid batch enqueue");
                require(ticket(chunk).phase()==InitialPhysicsTicket.Phase.PENDING,"invalid scope changed ticket");
                getLogger().info("TICKET_OWNED_SCOPE_REFUSED");return;
            }
        }
        batch=level.enqueueOwnedNormalUpdates(roots,owned,()->{
            require(ticket(chunk).phase()==InitialPhysicsTicket.Phase.PENDING,"before-first phase");
            if(mode.equals("before-failure"))throw new java.io.IOException("isolated before-effect durability failure");
            store(chunk,state.beginNativeEffects());
            getLogger().info("TICKET_OWNED_RUNNING_BEFORE_FIRST_EFFECT");
        });
        require(!batch.hasStarted()&&!batch.drained().isDone(),"batch ran before owning Level tick");
        // Consumers cannot resolve authoritative drain by completing the returned copy.
        require(batch.drained().complete(-1)&&!batch.drained().isDone(),"authoritative drain escaped");
        batch.drained().whenComplete((count,failure)->{
            try{
                if(mode.equals("before-failure")||mode.equals("cancel-queued")){
                    require(failure!=null&&!batch.hasStarted()&&ticket(chunk).phase()==InitialPhysicsTicket.Phase.PENDING,"failed/cancelled durability callback was not isolated");
                    getLogger().info(mode.equals("before-failure")?"TICKET_OWNED_BEFORE_FAILURE_REFUSED":"TICKET_OWNED_QUEUED_CANCELLED");return;
                }
                if(failure!=null){getLogger().error("PHYSICS_PROBE_FAILURE",failure);return;}
                require(count==batch.total()&&batch.hasStarted(),"direct batch drain mismatch");
                directDrained=true;
                getLogger().info("TICKET_OWNED_DIRECT_DRAIN count="+count+" NOT_NATIVE_SETTLEMENT");
            }catch(Throwable failure2){getLogger().error("PHYSICS_PROBE_FAILURE",failure2);}
        });
        if(mode.equals("pending-owned")){
            require(ticket(chunk).phase()==InitialPhysicsTicket.Phase.PENDING,"enqueue prematurely started ticket");
            getLogger().info("TICKET_PENDING_QUEUED_DURABLE count="+batch.total());
            // Verified external SIGKILL before the Level can advance to first owned subject.
            Thread.sleep(10000);throw new AssertionError("diagnostic SIGKILL controller did not arrive");
        }
        if(mode.equals("before-failure"))return;
        if(mode.equals("cancel-queued")){batch.close();return;}
        require(mode.equals("resume-owned")||mode.equals("mid-effect-owned"),"unknown mode");
        if(mode.equals("mid-effect-owned")){
            getServer().getScheduler().scheduleDelayedTask(this,()->observeInFlight(chunk,0),1);return;
        }
        getServer().getScheduler().scheduleDelayedTask(this,()->observeAfterDrain(level,chunk,0),20);
    }
    private void observeAfterDrain(Level level,IChunk chunk,int round){
        try{
            if(!directDrained){
                require(round<20,"owned direct drain timed out");
                getServer().getScheduler().scheduleDelayedTask(this,()->observeAfterDrain(level,chunk,round+1),20);return;
            }
            observe(level,chunk,0);
        }catch(Throwable failure){getLogger().error("PHYSICS_PROBE_FAILURE",failure);}
    }
}
