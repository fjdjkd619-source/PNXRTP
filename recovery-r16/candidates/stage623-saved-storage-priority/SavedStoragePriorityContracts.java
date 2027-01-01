package org.powernukkitx.level.generator;

import java.util.*;

final class SavedStoragePriorityContracts {
    static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
    public static void main(String[] args){
        long origin=ScopedViewReadinessPriority.key(0,0),neighbor=ScopedViewReadinessPriority.key(1,0),
            login=ScopedViewReadinessPriority.key(4,0),outside=ScopedViewReadinessPriority.key(7,0),
            other=ScopedViewReadinessPriority.key(2,1);
        var roots=Set.of(origin,neighbor,login,outside);
        var urgent=Set.of(origin);var closure=Set.of(origin,neighbor,other);
        var snap=new ScopedViewReadinessPriority.Snapshot(origin,roots,null,urgent,closure,null,Set.of(login),Set.of(login,other));
        require(SavedStoragePriority.tier(snap,origin)==3&&SavedStoragePriority.tier(snap,neighbor)==3,"actual near root");
        require(SavedStoragePriority.tier(snap,login)==4&&SavedStoragePriority.tier(snap,outside)==-1&&SavedStoragePriority.tier(snap,other)==-1,"only existing retained root");
        require(SavedStoragePriority.ordered(snap,Set.of(origin)).equals(List.of(origin,neighbor,login)),"near first then existing login");
        long now=System.nanoTime();var hints=Map.of(origin,new SavedStoragePriority.Hint(3,1,now,1),
            login,new SavedStoragePriority.Hint(4,2,now,1));
        var s=snap.withSaved(hints);
        require(s.score(8,0,0,16)==snap.score(8,0,0,16)&&s.score(4,1,0,16)==snap.score(4,1,0,16),"urgent native tiers unchanged");
        // TTL test uses explicit times to avoid relying on wall-clock scheduling.
        var h=hints.get(origin);
        require(SavedStoragePriority.fresh(h,now)&&!SavedStoragePriority.fresh(h,now-1)&&
            !SavedStoragePriority.fresh(h,now+SavedStoragePriority.SAMPLE_NS*2+1),"bounded positive observation lifetime");
        var fresh=snap.withSaved(Map.of(origin,new SavedStoragePriority.Hint(3,1,System.nanoTime(),1)));
        require(fresh.score(0,0,0,16)==(SavedStoragePriority.ENABLED?3:snap.score(0,0,0,16)),"candidate tier only");
        require(s.score(2,0,0,16)==snap.score(2,0,0,16)&&s.score(0,7,0,16)==snap.score(0,7,0,16),"no non-storage candidate promotion");
        var preferred=new ArrayList<>(List.of(new Object(),new Object(),new Object()));
        var oldest=new ArrayList<>(preferred);Collections.reverse(oldest);
        require(ScopedViewReadinessPriority.interleave(preferred,oldest,7,3).getFirst()==oldest.getFirst(),"oldest one in eight retained");
        require(SavedStoragePriority.CAP==16&&SavedStoragePriority.BUDGET_NS==4_000_000L,"native observation bounded");
        System.out.println("P121_SAVED_STORAGE_CONTRACT enabled="+SavedStoragePriority.ENABLED);
    }
}
