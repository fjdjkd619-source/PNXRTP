package org.powernukkitx.level.generator;
import java.util.*;
public final class LiveMissingPriorityContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){
  long k=ScopedViewReadinessPriority.key(2,2),a=ScopedViewReadinessPriority.key(3,2),b=ScopedViewReadinessPriority.key(2,3),other=ScopedViewReadinessPriority.key(99,99);
  var full=Set.of(k,a,b);
  must(ScopedViewReadinessPriority.selectLiveSubset(full,null).equals(full),"missing unavailable");
  must(ScopedViewReadinessPriority.selectLiveSubset(full,Set.of(other)).equals(full),"invalid expansion");
  must(ScopedViewReadinessPriority.selectLiveSubset(full,Set.of(a)).equals(Set.of(a)),"valid incomplete only");
  must(ScopedViewReadinessPriority.selectLiveSubset(full,Set.of()).isEmpty(),"no remaining debt");
  var blockers=List.of(new ScopedViewReadinessPriority.Blocker(k,5,4));
  must(ScopedViewReadinessPriority.weighted(blockers,x->Set.of(a))==null,"old full certificate still strict");
  var live=ScopedViewReadinessPriority.weighted(blockers,x->Set.of(a),false);
  must(live.anchors().equals(Map.of(a,4))&&live.terrain().size()==9,"actual missing source only");
  must(ScopedViewReadinessPriority.weighted(blockers,x->Set.of(),false)==null,"empty subset no priority");
  System.out.println("P121_LIVE_MISSING_PRIORITY_CONTRACTS PASS valid subset, unavailable/invalid fallback, no invented demand");
 }
}
