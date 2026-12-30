package org.powernukkitx.terra.crosschunk.physics;
import java.util.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import static org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure.*;
import static org.powernukkitx.terra.crosschunk.physics.InitialPhysicsGroupReceipt.*;
public final class InitialPhysicsBoundaryReceiptTest {
    static int checks;
    static String h(char c){return String.valueOf(c).repeat(64);}
    static void yes(boolean v,String m){checks++;if(!v)throw new AssertionError(m);}
    static void reject(Runnable fn){try{fn.run();throw new AssertionError("unexpected permission");}catch(IllegalArgumentException|IllegalStateException good){checks++;}}
    static ChunkPos p(int x,int z){return new ChunkPos(x,z);}
    static Map<ChunkPos,String> stored(InitialPhysicsGroupReceipt receipt){var m=new TreeMap<ChunkPos,String>();for(var p:receipt.owners())m.put(p,receipt.encode());return m;}
    public static void main(String[] args){
        var c=p(0,0);var e=p(1,0);var west=p(-1,0);var outside=p(2,0);var owners=List.of(c,e);var requested=List.of(e);
        var root=new PhysicsIntent(15,100,8,true);
        var raw=Map.of(c,new Projection(c,h('a'),List.of(root)),e,new Projection(e,h('b'),List.of()));
        var wal=new TreeMap<ChunkPos,Projection>();wal.put(c,new Projection(c,h('c'),List.of(root)));wal.put(e,new Projection(e,h('d'),List.of()));
        for(var q:List.of(west,p(0,-1),p(0,1),outside,p(1,-1),p(1,1)))wal.put(q,new Projection(q,h('e'),List.of()));
        var legacy=InitialPhysicsGroupReceipt.prepare("world",owners,raw).bindFrozenTicks(h('f')).bindWalProjections(Map.of(c,h('c'),e,h('d')));
        yes(!legacy.hasBoundaryProjections()&&legacy.encode().startsWith("pnxterra-initial-physics-group-v3|"),"v3 unchanged");
        var pending=legacy.bindBoundaryProjections(requested,wal);yes(pending.hasBoundaryProjections()&&pending.encode().startsWith("pnxterra-initial-physics-group-v4|"),"new v4 receipt");
        yes(pending.equals(InitialPhysicsGroupReceipt.decode(pending.encode())),"canonical v4 round trip");
        pending.verifyBoundaryProjections(requested,wal);checks++;
        pending.verifyInputsWithBoundary("world",requested,raw,wal);checks++;
        yes(pending.equals(legacy.bindBoundaryProjections(requested,new HashMap<>(wal))),"canonical map ordering");
        reject(()->pending.bindBoundaryProjections(requested,wal));reject(()->legacy.bindBoundaryProjections(requested,Map.of()));
        reject(()->pending.verifyInputs("world",owners,raw));
        yes(InitialPhysicsGroupReceipt.recover(pending,stored(pending))==Recovery.INCOMPLETE_OR_DIVERGENT,"legacy recovery must refuse v4 without independent proof");
        yes(InitialPhysicsGroupReceipt.recover(legacy,stored(pending))==Recovery.INCOMPLETE_OR_DIVERGENT,"v4 can't masquerade as v3");
        var running=pending.beginNativeEffects();var settled=running.settleWithNativeEffects(h('a'));
        for(var r:List.of(running,settled)){yes(r.hasBoundaryProjections()&&r.boundaryProjectionsSha256().equals(pending.boundaryProjectionsSha256()),"boundary bound across phase");yes(r.equals(InitialPhysicsGroupReceipt.decode(r.encode())),"phase roundtrip");}
        yes(InitialPhysicsGroupReceipt.recoverWithBoundary(pending,stored(pending),"world",requested,raw,wal)==Recovery.DISPATCH_NOT_STARTED,"v4 exact metadata classification");
        yes(InitialPhysicsGroupReceipt.recoverWithBoundary(pending,stored(running),"world",requested,raw,wal)==Recovery.EFFECT_RECOVERY_REQUIRED,"v4 RUNNING never replay");
        yes(InitialPhysicsGroupReceipt.recoverWithBoundary(pending,stored(settled),"world",requested,raw,wal)==Recovery.NATIVE_EFFECTS_SETTLED,"v4 SETTLED metadata classification");
        var changed=new TreeMap<>(wal);changed.put(outside,new Projection(outside,h('1'),List.of()));
        reject(()->pending.verifyBoundaryProjections(requested,changed));yes(InitialPhysicsGroupReceipt.recoverWithBoundary(pending,stored(settled),"world",requested,raw,changed)==Recovery.INCOMPLETE_OR_DIVERGENT,"changed exterior digest refused even SETTLED");
        changed.remove(outside);reject(()->pending.verifyBoundaryProjections(requested,changed));
        changed.put(outside,new Projection(outside,h('e'),List.of(new PhysicsIntent(32,100,8,true))));reject(()->pending.verifyBoundaryProjections(requested,changed));
        var badOwner=new TreeMap<>(wal);badOwner.put(e,new Projection(e,h('1'),List.of()));reject(()->legacy.bindBoundaryProjections(requested,badOwner));
        reject(()->pending.verifyInputsWithBoundary("wrong-world",requested,raw,wal));
        var mixed=stored(pending);mixed.put(e,running.encode());yes(InitialPhysicsGroupReceipt.recoverWithBoundary(pending,mixed,"world",requested,raw,wal)==Recovery.INCOMPLETE_OR_DIVERGENT,"mixed phase owner refused");
        reject(()->InitialPhysicsGroupReceipt.decode(pending.encode().replaceFirst("v4","v3")));reject(()->InitialPhysicsGroupReceipt.decode(pending.encode()+"|extra"));
        System.out.println("INITIAL_PHYSICS_BOUNDARY_RECEIPT_PASS checks="+checks+" metadata only; independent physical frontier lease still required");
    }
}
