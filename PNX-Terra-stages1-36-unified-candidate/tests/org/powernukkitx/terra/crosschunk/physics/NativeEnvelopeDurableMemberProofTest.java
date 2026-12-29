package org.powernukkitx.terra.crosschunk.physics;

import java.util.*;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;

/** Standalone bounded encoding/commitment contract; no native storage or
 * publication permission is exercised here. */
public final class NativeEnvelopeDurableMemberProofTest {
    private static int checks;
    private static String h(int i){return String.format("%064x",i);}
    private static void must(boolean v){checks++;if(!v)throw new AssertionError();}
    @FunctionalInterface interface Action{void run()throws Exception;}
    private static void refuses(Action a)throws Exception{checks++;try{a.run();}catch(IllegalArgumentException|IllegalStateException|java.io.IOException expected){return;}throw new AssertionError("invalid proof accepted");}
    private static NativeFrozenTickCheckpoint.Proof tick(int n){
        return new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(n,n==0?0:100,h(20+n),h(30+n)),new NativeFrozenTickCheckpoint.QueueProof(0,0,h(40),h(41)));
    }
    public static void main(String[] args)throws Exception{
        var meta=new CompoundTag().putString("fixture","metadata").putIntArray("terra:seasonal_surface_v1",new int[256]);
        String initialMetadata=NativeEnvelopeDurableMemberProof.metadataIdentity(meta);
        var tagged=meta.copy().putString(GenerationPublicationHold.EXTRA_DATA_KEY,"ignored protocol").putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,"ignored protocol").putString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY,"ignored protocol").putString(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY,"ignored protocol");
        must(initialMetadata.equals(NativeEnvelopeDurableMemberProof.metadataIdentity(tagged)));
        var edited=meta.copy();int[] surface=edited.getIntArray("terra:seasonal_surface_v1");surface[17]=-1;edited.putIntArray("terra:seasonal_surface_v1",surface);
        String changedMetadata=NativeEnvelopeDurableMemberProof.metadataIdentity(edited);
        must(!initialMetadata.equals(changedMetadata));
        must(initialMetadata.equals(NativeEnvelopeDurableMemberProof.metadataIdentity(meta)));
        must(!initialMetadata.equals(NativeEnvelopeDurableMemberProof.metadataIdentity(meta.copy().putString("fixture","changed data"))));
        var coords=new TreeSet<>(List.of(new ChunkPos(0,0),new ChunkPos(0,1),new ChunkPos(1,0),new ChunkPos(1,1)));
        var ownerTicks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();var groupMembers=new ArrayList<InitialPhysicsGroupReceipt.Member>();
        int i=0;for(var p:coords){ownerTicks.put(p,tick(0));groupMembers.add(new InitialPhysicsGroupReceipt.Member(p,h(++i),1));}
        var owners=new InitialPhysicsGroupReceipt(h(50),groupMembers,4,h(51),InitialPhysicsGroupReceipt.Phase.PENDING,"-",NativeFrozenTickCheckpoint.groupIdentity(ownerTicks),h(52),h(53));
        var receipt=new InitialPhysicsNativeFrontierReceipt(owners,h(54),256,h(55),h(56));
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),coords.stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var initial=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();var finalState=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();
        for(var c:hold.owners()){
            var p=new ChunkPos(c.x(),c.z());boolean effect=coords.contains(p);
            String terrain=effect?groupMembers.stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256():h(100+initial.size());
            var snap=new NativeEnvelopeDurableMemberProof.Snapshot(terrain,tick(0),p.equals(new ChunkPos(0,-1))?h(99):null,initialMetadata);
            var member=new NativeEnvelopeDurableMemberProof(receipt.identity(),p,snap,null);initial.put(p,member);
            var after=effect?new NativeEnvelopeDurableMemberProof.Snapshot(h(200+initial.size()),tick(3),null,changedMetadata):snap;
            finalState.put(p,member.settle(after));
            must(NativeEnvelopeDurableMemberProof.decode(member.encode()).equals(member));
            must(NativeEnvelopeDurableMemberProof.decode(member.settle(after).encode()).equals(member.settle(after)));
        }
        var a=NativeEnvelopeDurableMemberProof.verifyInitialShape(receipt,initial);var b=NativeEnvelopeDurableMemberProof.verifyInitialShape(receipt,finalState);
        must(a.equals(b)&&a.frontier().size()==8);
        var digest=NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,finalState);
        var phase=GenerationEnvelopePhaseReceipt.pending(hold).begin().settle(digest);must(phase.effectsSha256().equals(digest));
        var owner=new ChunkPos(0,0);var m=finalState.get(owner);
        var predicted=m.pendingOnly().settlePredicted(m.settled().terrain(),m.settled().ticks(),meta,Set.of(17));
        must(predicted.settled().metadata().equals(changedMetadata));
        must(NativeEnvelopeDurableMemberProof.metadataIdentity(meta).equals(initialMetadata));
        refuses(()->m.pendingOnly().settlePredicted(m.settled().terrain(),m.settled().ticks(),meta,Set.of(-1)));
        refuses(()->m.pendingOnly().settlePredicted(m.settled().terrain(),m.settled().ticks(),edited,Set.of(17)));
        var emptyPrediction=m.pendingOnly().settlePredicted(m.settled().terrain(),m.settled().ticks(),meta,Set.of());
        must(emptyPrediction.settled().metadata().equals(initialMetadata));

        var changed=new TreeMap<>(finalState);changed.put(owner,m.pendingOnly().settle(new NativeEnvelopeDurableMemberProof.Snapshot(m.settled().terrain(),m.settled().ticks(),null,initialMetadata)));
        must(!digest.equals(NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,changed)));
        var missing=new TreeMap<>(finalState);missing.remove(owner);refuses(()->NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,missing));
        refuses(()->NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,initial));
        var exterior=new ChunkPos(0,-1);var ex=finalState.get(exterior);
        var bad=new TreeMap<>(finalState);bad.put(exterior,ex.pendingOnly().settle(new NativeEnvelopeDurableMemberProof.Snapshot(ex.initial().terrain(),ex.initial().ticks(),ex.initial().frozenActor(),changedMetadata)));
        refuses(()->NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,bad));
        refuses(()->ex.pendingOnly().settle(new NativeEnvelopeDurableMemberProof.Snapshot(ex.initial().terrain(),ex.initial().ticks(),null,initialMetadata)));
        refuses(()->NativeEnvelopeDurableMemberProof.decode(m.encode()+"|extra"));
        refuses(()->NativeEnvelopeDurableMemberProof.decode(m.encode().replace("|0|0|","|+0|0|")));
        refuses(()->NativeEnvelopeDurableMemberProof.decode("x".repeat(3000)));
        refuses(()->m.settle(m.settled()));
        var wrongInitial=new TreeMap<>(initial);wrongInitial.put(owner,new NativeEnvelopeDurableMemberProof(receipt.identity(),owner,new NativeEnvelopeDurableMemberProof.Snapshot(h(999),m.initial().ticks(),null,initialMetadata),null));
        refuses(()->NativeEnvelopeDurableMemberProof.verifyInitialShape(receipt,wrongInitial));
        System.out.printf("NATIVE_DURABLE_MEMBER_PROOF_CONTRACT_PASS checks=%d members=%d frontier=%d metadataSensitivity=true encodingCanonical=true noNativeAuthority%n",checks,initial.size(),a.frontier().size());
    }
}
