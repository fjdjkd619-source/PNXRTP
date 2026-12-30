package org.powernukkitx.terra.crosschunk.physics;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import java.util.*;
import static org.powernukkitx.terra.crosschunk.physics.InitialPhysicsGroupReceipt.*;
public final class InitialPhysicsGroupReceiptTest {
    static int checks=0;
    static final String A="a".repeat(64),B="b".repeat(64);
    static final ChunkPos C=new ChunkPos(0,0),N=new ChunkPos(0,1),E=new ChunkPos(1,0),D=new ChunkPos(1,1);
    static void yes(boolean v,String msg){checks++;if(!v)throw new AssertionError(msg);}
    static void reject(Runnable r){try{r.run();throw new AssertionError("incorrectly accepted");}catch(IllegalArgumentException|IllegalStateException expected){checks++;}}
    static InitialPhysicsOwnerClosure.Projection p(ChunkPos p,String hash,PhysicsIntent... roots){return new InitialPhysicsOwnerClosure.Projection(p,hash,List.of(roots));}
    static Map<ChunkPos,String> copies(InitialPhysicsGroupReceipt receipt){Map<ChunkPos,String> all=new TreeMap<>();for(var p:receipt.owners())all.put(p,receipt.encode());return all;}
    public static void main(String[] args){
        var available=Map.of(C,p(C,A,new PhysicsIntent(15,100,15,true)),N,p(N,A,new PhysicsIntent(15,100,16,true)),
            E,p(E,A,new PhysicsIntent(16,100,15,true)),D,p(D,A));
        var pending=prepare("world",List.of(C),available);
        yes(pending.owners().equals(List.of(C,N,E,D)),"four closed owners");
        yes(pending.activeRootCount()==3&&pending.members().getLast().activeRoots()==0,"zero-root owner participates");
        yes(pending.equals(decode(pending.encode())),"roundtrip");
        yes(prepare("world",List.of(C),new TreeMap<>(available)).equals(pending),"canonical order");
        pending.verifyInputs("world",List.of(C),available);checks++;
        reject(()->pending.verifyInputs("different",List.of(C),available));
        reject(()->prepare("world",List.of(C),Map.of(C,available.get(C))));
        reject(()->prepare("world",List.of(C),Map.of(C,p(C,A))));
        var changed=new HashMap<>(available);changed.put(D,p(D,B));
        reject(()->pending.verifyInputs("world",List.of(C),changed));
        yes(recover(pending,copies(pending))==Recovery.DISPATCH_NOT_STARTED,"all pending");
        var running=pending.beginNativeEffects();
        yes(recover(pending,copies(running))==Recovery.EFFECT_RECOVERY_REQUIRED,"all running uncertain");
        reject(running::beginNativeEffects);reject(()->pending.settleWithNativeEffects(B));
        var settled=running.settleWithNativeEffects(B);
        yes(recover(pending,copies(settled))==Recovery.NATIVE_EFFECTS_SETTLED,"all settled");
        reject(()->settled.settleWithNativeEffects(A));
        var mixed=copies(pending);mixed.put(D,running.encode());
        yes(recover(pending,mixed)==Recovery.INCOMPLETE_OR_DIVERGENT,"mixed phase");
        mixed=copies(settled);mixed.put(D,running.settleWithNativeEffects(A).encode());
        yes(recover(pending,mixed)==Recovery.INCOMPLETE_OR_DIVERGENT,"mixed effects hash");
        mixed=copies(pending);mixed.remove(D);yes(recover(pending,mixed)==Recovery.INCOMPLETE_OR_DIVERGENT,"missing participant");
        mixed=copies(pending);mixed.put(D,"");yes(recover(pending,mixed)==Recovery.INCOMPLETE_OR_DIVERGENT,"missing metadata");
        mixed.replaceAll((k,v)->"");yes(recover(pending,mixed)==Recovery.LEGACY_UNKNOWN,"all absent unknown");
        mixed=copies(pending);mixed.put(D,"tamper");yes(recover(pending,mixed)==Recovery.INCOMPLETE_OR_DIVERGENT,"bad metadata");
        mixed=copies(prepare("different",List.of(C),available));yes(recover(pending,mixed)==Recovery.INCOMPLETE_OR_DIVERGENT,"foreign identity");
        reject(()->decode(pending.encode().replace("|3|","|03|")));
        reject(()->decode(pending.encode()+"|garbage"));
        reject(()->new InitialPhysicsGroupReceipt(A,List.of(pending.members().getFirst(),pending.members().getFirst()),2,A,Phase.PENDING,"-"));
        yes(pending.encode().startsWith("pnxterra-initial-physics-group-v1|"),"legacy encoding unchanged");
        var bound=pending.bindFrozenTicks(B);
        yes(bound.hasFrozenTicks()&&bound.encode().startsWith("pnxterra-initial-physics-group-v2|"),"versioned frozen binding");
        yes(bound.equals(decode(bound.encode())),"bound roundtrip");
        bound.verifyInputs("world",List.of(C),available);checks++;
        reject(()->bound.bindFrozenTicks(A));reject(()->running.bindFrozenTicks(A));
        var br=bound.beginNativeEffects();var bs=br.settleWithNativeEffects(A);
        yes(br.frozenTicksSha256().equals(B)&&bs.frozenTicksSha256().equals(B),"binding immutable across phases");
        yes(recover(bound,copies(br))==Recovery.EFFECT_RECOVERY_REQUIRED,"bound running uncertain");
        yes(recover(bound,copies(bs))==Recovery.NATIVE_EFFECTS_SETTLED,"bound settled");
        yes(recover(bound,copies(pending))==Recovery.INCOMPLETE_OR_DIVERGENT,"legacy is not bound");
        yes(recover(bound,copies(pending.bindFrozenTicks(A)))==Recovery.INCOMPLETE_OR_DIVERGENT,"different tick binding");
        reject(()->decode(bound.encode().replace(B,"-")));
        var wal=Map.of(C,A,N,A,E,B,D,B);var w=bound.bindWalProjections(wal);
        yes(w.hasWalProjections()&&w.encode().startsWith("pnxterra-initial-physics-group-v3|"),"v3 WAL identity");
        yes(w.equals(decode(w.encode())),"v3 roundtrip");w.verifyWalProjections(wal);checks++;
        reject(()->bound.bindWalProjections(Map.of(C,A)));reject(()->pending.bindWalProjections(wal));
        reject(()->w.bindWalProjections(wal));reject(()->w.verifyWalProjections(Map.of(C,B,N,A,E,B,D,B)));
        yes(recover(w,copies(bound))==Recovery.INCOMPLETE_OR_DIVERGENT,"v2 is not WAL bound");
        yes(recover(w,copies(w.beginNativeEffects().settleWithNativeEffects(A)))==Recovery.NATIVE_EFFECTS_SETTLED,"v3 phases preserve binding");
        System.out.println("INITIAL_PHYSICS_GROUP_RECEIPT_PASS checks="+checks+" metadata only");
    }
}
