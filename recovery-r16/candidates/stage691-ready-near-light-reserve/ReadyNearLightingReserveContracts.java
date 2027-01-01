package org.powernukkitx.level.generator;

/** Gate/age rule only. Native physical/dependency and worker witnesses are separate actual tests. */
public final class ReadyNearLightingReserveContracts {
    static void req(boolean v,String m){if(!v)throw new AssertionError(m);}
    public static void main(String[] args)throws Exception{
        req(ReadyNearLightingReserve.canReserve(4,4,12,0),"middle interval");
        req(ReadyNearLightingReserve.canReserve(11,4,12,6),"last free cap");
        req(!ReadyNearLightingReserve.canReserve(3,4,12,0),"below low ordinary refill only");
        req(!ReadyNearLightingReserve.canReserve(12,4,12,0),"at high no reserve");
        req(!ReadyNearLightingReserve.canReserve(4,4,4,0),"fixed queue no borrowed capacity");
        for(long n:new long[]{7,15,Long.MAX_VALUE,-1})req(!ReadyNearLightingReserve.canReserve(4,4,12,n),"native eighth age opportunity "+n);
        req(ReadyNearLightingReserve.canReserve(4,4,12,Long.MIN_VALUE),"wrap preserves modulo fairness");
        req(!ReadyNearLightingReserve.eligibleAge(249)&&ReadyNearLightingReserve.eligibleAge(250),"age threshold exact");
        req(!ReadyNearLightingReserve.oldEnough(249999999L)&&ReadyNearLightingReserve.oldEnough(250000000L),"native monotonic age exact");
        req(ReadyNearLightingReserve.better(200,0,20,6000,1,1),"closest actual hole priority");
        req(ReadyNearLightingReserve.better(800,1,20,100,1,1),"older same distance");
        req(ReadyNearLightingReserve.better(800,1,1,800,1,20),"deterministic tie");
        req(!ReadyNearLightingReserve.better(800,1,20,800,0,1),"never rank farther over current center");
        // Resolve all modified native declared methods/constructors with full verifier;
        // the donor and its nested stub classes must NOT be on this runtime classpath.
        Class<?> c=Class.forName("org.powernukkitx.level.generator.ChunkGenerationManager",false,ReadyNearLightingReserveContracts.class.getClassLoader());
        c.getDeclaredMethods();c.getDeclaredFields();c.getDeclaredConstructors();
        System.out.println("P121_STAGE691_NATIVE_LINK_AND_GATE_CONTRACT_PASS cap age-slot stale-age nearest-owner");
    }
}
