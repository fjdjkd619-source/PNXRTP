package org.powernukkitx.terra.crosschunk.physics;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import java.util.*;
import static org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure.*;
public final class InitialPhysicsOwnerClosureTest {
    static int checks=0;
    static final String HASH="a".repeat(64);
    static void yes(boolean value,String what){checks++;if(!value)throw new AssertionError(what);}
    static ChunkPos p(int x,int z){return new ChunkPos(x,z);}
    static PhysicsIntent r(int x,int y,int z){return new PhysicsIntent(x,y,z,true);}
    static Projection projection(ChunkPos p,PhysicsIntent... roots){return new Projection(p,HASH,List.of(roots));}
    static void reject(Runnable fn){try{fn.run();throw new AssertionError("incorrectly accepted");}catch(IllegalArgumentException|ArithmeticException expected){checks++;}}
    public static void main(String[] args){
        var c=p(0,0);var e=p(1,0);var s=p(0,1);var d=p(1,1);
        var cProj=projection(c,r(15,100,8),r(8,100,15),r(8,100,15),new PhysicsIntent(0,100,0,false));
        var eProj=projection(e,r(20,100,15));var sProj=projection(s,r(15,100,20));
        var missing=plan(List.of(c),Map.of(c,cProj,e,eProj,s,sProj));
        yes(missing.status()==Status.MISSING_PROJECTION,"unknown diagonal not treated as empty");
        yes(missing.owners().equals(List.of(c,s,e,d)),"transitive owner closure");
        yes(missing.missing().equals(List.of(d)),"exact missing diagonal");
        yes(missing.activeRoots().size()==4,"dedup active roots, no inactive");
        yes(missing.examinedProjectionSha256().size()==3,"exact identities");
        var done=plan(List.of(c),Map.of(c,cProj,e,eProj,s,sProj,d,projection(d)));
        yes(done.hasCompleteDirectClosure(),"empty projection explicitly provided");
        yes(done.owners().equals(missing.owners()),"same complete four owners");
        yes(done.examinedProjectionSha256().size()==4,"every participant projection bound");
        var expand=plan(List.of(c),Map.of(c,cProj,e,eProj,s,sProj,d,projection(d,r(31,130,31))));
        yes(expand.status()==Status.MISSING_PROJECTION,"new diagonal roots expand closure");
        yes(expand.missing().equals(List.of(p(1,2),p(2,1))),"next actual neighbors");
        var neg=p(-1,-1);
        var negResult=plan(List.of(neg),Map.of(neg,projection(neg,r(-16,120,-16),r(-1,121,-1))));
        yes(negResult.missing().equals(List.of(p(-2,-1),p(-1,-2),p(-1,0),p(0,-1))),"negative coordinates");
        var none=plan(List.of(c),Map.of(c,projection(c)));
        yes(none.hasCompleteDirectClosure()&&none.owners().size()==1&&none.activeRoots().isEmpty(),"empty valid projection");
        var absent=plan(List.of(c),Map.of());
        yes(!absent.hasCompleteDirectClosure()&&absent.missing().equals(List.of(c)),"unavailable root");
        Map<ChunkPos,Projection> chain=new HashMap<>();
        for(int i=0;i<9;i++){var t=p(i,0);chain.put(t,projection(t,r(i*16+15,100,8)));}
        var overflow=plan(List.of(c),chain);
        yes(overflow.status()==Status.OWNER_LIMIT&&overflow.owners().size()==9,"bounded closure refuses ninth, not truncates");
        var many=new ArrayList<PhysicsIntent>();
        for(int y=0;y<40;y++)for(int x=1;x<15;x++)for(int z=1;z<15;z++)many.add(r(x,y,z));
        yes(plan(List.of(c),Map.of(c,new Projection(c,HASH,many))).status()==Status.ROOT_LIMIT,"4097th root refused");
        reject(()->plan(List.of(),Map.of()));
        reject(()->projection(c,r(16,100,8)));
        reject(()->projection(c,r(1,320,8)));
        reject(()->new Projection(c,"bad",List.of()));
        reject(()->plan(List.of(c),Map.of(c,projection(e))));
        var edge=p(Integer.MAX_VALUE>>4,0);
        reject(()->plan(List.of(edge),Map.of(edge,projection(edge,r(Integer.MAX_VALUE,100,8)))));
        yes(plan(List.of(c),Map.of(c,cProj,e,eProj,d,projection(d),s,sProj)).equals(done),"deterministic map order");
        System.out.println("INITIAL_PHYSICS_OWNER_CLOSURE_PASS checks="+checks+" direct geometry only");
    }
}
