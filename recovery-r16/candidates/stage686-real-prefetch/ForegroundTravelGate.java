package ru.leshaxarisha.pnxrtp;

/** Pure decisions for discretionary background work, never native readiness. */
final class ForegroundTravelGate {
    private ForegroundTravelGate() {}
    // Stage680 PlayerChunkManager.getServerViewDistance() = max(client,
    // clamp(tickRadius,4,12)) + 6. Refuse out-of-profile client distances.
    static int retainedRadius(int client,int tick) {
        if(client<2||client>24)return -1;
        return Math.max(client,Math.max(4,Math.min(12,tick)))+6;
    }
    static boolean ready(boolean storage,boolean initiated,boolean complete,boolean available,
                         boolean lighting,boolean pending,boolean hold,boolean discarded,boolean sent) {
        return storage&&initiated&&complete&&available&&lighting&&!pending&&!hold&&!discarded&&sent;
    }
    static boolean targetBusy(boolean retained,int ceiling,boolean generating,boolean completeDemand) {
        // Only native -1 means absence; projection-only and anchor-only are busy too.
        return retained||ceiling!=-1||generating||completeDemand;
    }
    static boolean spare(int memory,float serverTps,float levelTps,int pending,int suspended,int inFlight) {
        return memory>=0&&memory<65&&Float.isFinite(serverTps)&&Float.isFinite(levelTps)
                &&serverTps>=19&&levelTps>=19&&pending==0&&suspended==0&&inFlight==0;
    }
    static int cap(boolean travel,int nativeCap) {
        if(nativeCap<0||nativeCap>2)throw new IllegalArgumentException("native admission cap");
        return travel?Math.min(nativeCap,1):nativeCap;
    }
}
