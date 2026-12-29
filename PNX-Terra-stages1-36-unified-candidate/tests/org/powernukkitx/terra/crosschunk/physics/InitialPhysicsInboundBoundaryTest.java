package org.powernukkitx.terra.crosschunk.physics;
import java.util.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import static org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure.*;
public final class InitialPhysicsInboundBoundaryTest {
    static int checks;
    static void yes(boolean v,String m){checks++;if(!v)throw new AssertionError(m);}
    static ChunkPos p(int x,int z){return new ChunkPos(x,z);}
    static Projection pr(ChunkPos p,PhysicsIntent... roots){return new Projection(p,"a".repeat(64),List.of(roots));}
    static PhysicsIntent r(int x,int z){return new PhysicsIntent(x,100,z,true);}
    public static void main(String[] args){
        var c=p(0,0);var e=p(1,0);var w=p(-1,0);var n=p(0,-1);var s=p(0,1);
        var available=new HashMap<ChunkPos,Projection>();available.put(c,pr(c));
        var a=planWithInboundBoundary(List.of(c),available);yes(a.direct().hasCompleteDirectClosure()&&!a.complete(),"unknown exterior not empty");yes(a.missingBoundary().size()==4,"all four faces");
        for(var x:List.of(e,w,n,s))available.put(x,pr(x));a=planWithInboundBoundary(List.of(c),available);yes(a.complete()&&a.examinedBoundarySha256().size()==4,"explicit empty external evidence");
        available.put(w,pr(w,r(-1,8)));a=planWithInboundBoundary(List.of(c),available);yes(a.direct().owners().contains(w)&&a.direct().activeRoots().contains(r(-1,8)),"inbound root from negative chunk");yes(!a.complete()&&a.missingBoundary().contains(p(-2,0)),"expanded neighbor envelope");
        available.put(p(-2,0),pr(p(-2,0)));available.put(p(-1,-1),pr(p(-1,-1)));available.put(p(-1,1),pr(p(-1,1)));a=planWithInboundBoundary(List.of(c),available);yes(a.complete()&&a.direct().owners().equals(List.of(w,c)),"reverse closure fixed point");
        available.put(p(-2,0),pr(p(-2,0),r(-17,8)));a=planWithInboundBoundary(List.of(c),available);yes(a.direct().owners().size()==3&&!a.complete(),"transitive inbound root");
        available.put(w,pr(w,new PhysicsIntent(-1,100,8,false),r(-8,8)));a=planWithInboundBoundary(List.of(c),available);yes(a.complete()&&a.direct().owners().equals(List.of(c)),"inactive and interior don't join");
        // Boundary projection identity is part of proof, even with no active root.
        var before=a;available.put(e,new Projection(e,"b".repeat(64),List.of()));a=planWithInboundBoundary(List.of(c),available);yes(a.complete()&&!a.equals(before),"changed exterior identity invalidates proof");
        var east=r(16,8);var south=r(8,16);available.put(e,pr(e,east));available.put(s,pr(s,south));
        var overlap=planWithInboundBoundary(List.of(c),available);yes(overlap.direct().owners().containsAll(List.of(c,e,s)),"two independent incoming owners merge");
        yes(overlap.direct().activeRoots().containsAll(List.of(east,south)),"reverse roots both included");
        var ordered=new TreeMap<ChunkPos,Projection>(available);yes(overlap.equals(planWithInboundBoundary(List.of(c),ordered)),"deterministic input order");
        var chain=new HashMap<ChunkPos,Projection>();chain.put(c,pr(c));for(int i=1;i<=9;i++)chain.put(p(-i,0),pr(p(-i,0),r(-i*16+15,8)));
        a=planWithInboundBoundary(List.of(c),chain);yes(a.direct().status()==Status.OWNER_LIMIT&&!a.complete(),"ninth inbound owner fails closed");
        System.out.println("INITIAL_PHYSICS_INBOUND_BOUNDARY_PASS checks="+checks+" geometric only; immutable boundary evidence/overlap arbitration required");
    }
}
