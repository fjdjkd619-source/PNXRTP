package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;

import java.util.List;

public final class InitialPhysicsTicketTest {
    private static final String WORLD="world|20261228|dimension=0";
    private static final String PROJECTION="a".repeat(64),EFFECTS="b".repeat(64);
    private static final ChunkPos TARGET=new ChunkPos(-1,0);
    private static final PhysicsIntent FIRST=new PhysicsIntent(-1,-64,0,true),SECOND=new PhysicsIntent(-16,319,15,true),
            FALSE=new PhysicsIntent(-2,1,1,false);
    private static int checks;
    private static void check(boolean value){checks++;if(!value)throw new AssertionError("check "+checks);}
    private static void refuses(Runnable action){checks++;try{action.run();throw new AssertionError("accepted invalid transition/input "+checks);}catch(IllegalArgumentException|IllegalStateException expected){}}
    public static void main(String[] args){
        var ticket=InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(FIRST,FALSE,SECOND,FIRST));
        check(ticket.activeCount()==2);
        check(ticket.equals(InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(SECOND,FIRST))));
        check(ticket.equals(InitialPhysicsTicket.decode(ticket.encode())));
        check(InitialPhysicsTicket.recovery(null)==InitialPhysicsTicket.Recovery.LEGACY_UNKNOWN);
        check(InitialPhysicsTicket.recovery(ticket)==InitialPhysicsTicket.Recovery.DISPATCH_NOT_STARTED);
        ticket.verifyInputs(WORLD,TARGET,PROJECTION,List.of(SECOND,FIRST,FALSE));
        refuses(()->ticket.verifyInputs(WORLD+"-other",TARGET,PROJECTION,List.of(FIRST,SECOND)));
        refuses(()->ticket.verifyInputs(WORLD,TARGET,EFFECTS,List.of(FIRST,SECOND)));
        refuses(()->ticket.verifyInputs(WORLD,TARGET,PROJECTION,List.of(FIRST,new PhysicsIntent(-16,318,15,true))));
        refuses(()->ticket.verifyInputs(WORLD,TARGET,PROJECTION,List.of(FIRST)));
        refuses(()->InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(FALSE)));
        refuses(()->InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(new PhysicsIntent(0,0,0,true))));
        refuses(()->InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(new PhysicsIntent(0,0,0,false))));
        refuses(()->InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(new PhysicsIntent(-1,-65,0,true))));
        refuses(()->InitialPhysicsTicket.prepare(WORLD,TARGET,PROJECTION,List.of(new PhysicsIntent(-1,320,0,true))));
        refuses(()->ticket.settleAfterNativeDurability(EFFECTS));
        var running=ticket.beginNativeEffects();
        check(running.equals(InitialPhysicsTicket.decode(running.encode())));
        check(InitialPhysicsTicket.recovery(running)==InitialPhysicsTicket.Recovery.EFFECT_RECOVERY_REQUIRED);
        refuses(running::beginNativeEffects);
        refuses(()->running.settleAfterNativeDurability("-"));
        var settled=running.settleAfterNativeDurability(EFFECTS);
        check(settled.equals(InitialPhysicsTicket.decode(settled.encode())));
        check(InitialPhysicsTicket.recovery(settled)==InitialPhysicsTicket.Recovery.NATIVE_EFFECTS_SETTLED);
        settled.verifyInputs(WORLD,TARGET,PROJECTION,List.of(FIRST,SECOND));
        refuses(settled::beginNativeEffects);
        refuses(()->settled.settleAfterNativeDurability(EFFECTS));
        refuses(()->InitialPhysicsTicket.decode(ticket.encode().replace("|-1|0|","|-01|0|")));
        refuses(()->InitialPhysicsTicket.decode(ticket.encode().replace("|PENDING|-","|PENDING|"+EFFECTS)));
        refuses(()->InitialPhysicsTicket.decode(ticket.encode().replace("|PENDING|-","|SETTLED|-")));
        refuses(()->InitialPhysicsTicket.decode(ticket.encode()+"|hidden"));
        refuses(()->InitialPhysicsTicket.decode(ticket.encode().replace("initial-physics-v1","initial-physics-v2")));
        refuses(()->InitialPhysicsTicket.decode("x".repeat(381)));
        refuses(()->InitialPhysicsTicket.decode(null));
        System.out.println("InitialPhysicsTicketTest: PASS "+checks+" checks; metadata only");
    }
}
