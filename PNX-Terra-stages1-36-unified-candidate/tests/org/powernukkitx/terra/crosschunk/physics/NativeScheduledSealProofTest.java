package org.powernukkitx.terra.crosschunk.physics;

import java.util.*;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import static org.powernukkitx.terra.crosschunk.physics.NativeFrozenTickCheckpoint.*;

/** Numerical/canonical witness only; no native callback or storage claim. */
public final class NativeScheduledSealProofTest {
    private static int checks;
    private static void yes(boolean condition){if(!condition)throw new AssertionError("check "+checks);checks++;}
    private static void refuses(Runnable action){try{action.run();throw new AssertionError("accepted invalid seal");}catch(IllegalArgumentException|IllegalStateException|ArithmeticException expected){checks++;}}
    public static void main(String[] args){
        var owner=new ChunkPos(-2,3);
        var old=new Row(-31,70,50,1,3,false,105,"aa");
        var due=new Row(-30,71,51,0,0,true,99,"bb");
        var water=new ScheduledIntent(-29,72,52,0,0,true,5,"cc");
        var inputs=List.of(old,old,due);var intents=List.of(water,water);
        var a=predictScheduledSeal(owner,-64,319,100,inputs,200,intents);
        yes(a.baseline().count()==3&&a.sealed().count()==5&&a.sealed().clock()==200);
        yes(a.exactRows().get(0).time()==205&&a.exactRows().get(2).time()==201&&a.exactRows().get(3).time()==205);
        yes(a.exactRows().get(0).equals(a.exactRows().get(1))&&a.exactRows().get(3).equals(a.exactRows().get(4)));
        yes(a.exactRows().get(0).layer()==1&&!a.exactRows().get(0).check()&&a.exactRows().get(0).order()==3);
        var b=predictScheduledSeal(owner,-64,319,100,List.of(due,old,old),300,intents);
        yes(a.baseline().equals(b.baseline())&&a.sealed().delayIdentity().equals(b.sealed().delayIdentity())&&!a.sealed().nativeIdentity().equals(b.sealed().nativeIdentity()));
        yes(!a.sealed().equals(predictScheduledSeal(owner,-64,319,100,inputs,200,List.of(water)).sealed()));
        yes(!a.sealed().equals(predictScheduledSeal(owner,-64,319,100,inputs,200,List.of(water,new ScheduledIntent(-29,72,52,0,0,true,6,"cc"))).sealed()));
        refuses(()->predictScheduledSeal(owner,-64,319,100,inputs,99,intents));
        refuses(()->predictScheduledSeal(owner,-64,319,100,inputs,200,List.of(new ScheduledIntent(-16,72,52,0,0,true,5,"cc"))));
        refuses(()->predictScheduledSeal(owner,-64,319,100,inputs,200,List.of(new ScheduledIntent(-29,320,52,0,0,true,5,"cc"))));
        refuses(()->predictScheduledSeal(owner,-64,319,100,Collections.nCopies(8192,old),200,intents));
        refuses(()->predictScheduledSeal(owner,-64,319,100,inputs,Long.MAX_VALUE,intents));
        refuses(()->new ScheduledIntent(-29,72,52,0,0,true,0,"cc"));
        refuses(()->new ScheduledIntent(-29,72,52,0,0,true,5,"x"));
        System.out.println("NATIVE_SCHEDULED_SEAL_WITNESS_PASS checks="+checks);
    }
}
