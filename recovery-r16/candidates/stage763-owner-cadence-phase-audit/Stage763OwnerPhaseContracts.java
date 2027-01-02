package org.powernukkitx.terra.probe;

import java.util.Arrays;

/** Actual Java25 build contracts using frozen core classpath, never starts a Server or a Level. */
public final class Stage763OwnerPhaseContracts {
    private static void require(boolean value,String reason) {
        if (!value) throw new AssertionError(reason);
    }
    public static void main(String[] args) {
        require(args.length==1 && ("true".equals(args[0])||"false".equals(args[0])),"expected enabled");
        boolean want=Boolean.parseBoolean(args[0]);
        Stage763OwnerPhaseProbe guard=Stage763OwnerPhaseProbe.create();
        require(guard.availableForContract()==want,"exact flag/layout/Level class guard");
        guard.close();
        require(!guard.availableForContract(),"idempotent default/close");
        guard.close();
        long[] avg=new long[10],max=new long[10];
        Arrays.fill(avg,1_000_000L);Arrays.fill(max,12_000_000L);
        require(Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,15,avg,max),"valid throttled window");
        require(Stage763OwnerPhaseProbe.validWindow(1,2,20_000_000L,1,avg,max),"one completed tick");
        require(!Stage763OwnerPhaseProbe.validWindow(1,1,1_000_000_000L,1,avg,max),"no server progression");
        require(!Stage763OwnerPhaseProbe.validWindow(2,1,1_000_000_000L,1,avg,max),"reversed tick span");
        require(!Stage763OwnerPhaseProbe.validWindow(1,202,1_000_000_000L,1,avg,max),"tick span cap");
        require(!Stage763OwnerPhaseProbe.validWindow(1,21,0,1,avg,max),"no elapsed time");
        require(!Stage763OwnerPhaseProbe.validWindow(1,21,10_000_000_001L,1,avg,max),"elapsed cap");
        require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,0,avg,max),"empty window");
        require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,21,avg,max),"count exceeds tick span");
        require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,10,new long[9],max),"wrong phase schema");
        require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,10,avg,new long[9]),"wrong max schema");
        avg[3]=-1;require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,10,avg,max),"negative duration");
        avg[3]=max[3]+1;require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,10,avg,max),"avg greater than max");
        avg[3]=1;max[3]=1_000_000_001L;require(!Stage763OwnerPhaseProbe.validWindow(1,21,1_000_000_000L,10,avg,max),"max outside owner wall window");
        require(Stage763OwnerPhaseProbe.MAX_WINDOWS==80 && Stage763OwnerPhaseProbe.MAX_COARSE_CALLS==200,"bounded observation");
        System.out.println("P121_STAGE763_OWNER_PHASE_CONTRACTS expected="+want+" windows=2positive+12negative noServerOrLevelStarted=true");
    }
}
