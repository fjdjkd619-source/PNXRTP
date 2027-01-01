package org.powernukkitx.level.generator;
import java.util.*;
public final class LiveNearHolePriorityContracts {
 static long k(int x,int z){return LiveNearHolePriority.key(x,z);}
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static LiveNearHolePriority.Hole h(long root,int state,long source,int src){return new LiveNearHolePriority.Hole(root,state,source,src);}
 public static void main(String[] args)throws Exception{
  Class.forName("org.powernukkitx.level.generator.ChunkGenerationManager",false,LiveNearHolePriorityContracts.class.getClassLoader());
  long center=k(20,30),root=k(21,30),blocker=k(22,30),lead=k(22,30),old=k(-60,-60);
  Set<Long> cap=new HashSet<>();cap.add(old);for(int i=1;i<128;i++)cap.add(k(-60-i,-60));
  var base=new ScopedViewReadinessPriority.Snapshot(old,Set.copyOf(cap));
  var s=LiveNearHolePriority.select(base,Set.of(center),List.of(h(root,8,blocker,6)),false);
  check(s.ring()==1&&s.snapshot().focus()==blocker&&s.snapshot().roots().equals(Set.of(root))&&s.added().equals(Set.of(root)),"new live retained root after full old hint registry");
  check(base.roots().size()==128&&!base.roots().contains(root),"no registry mutation");
  check(LiveNearHolePriority.stronger(s,6,22,30)&&!LiveNearHolePriority.stronger(s,6,25,30),"native stage6 score changed only around actual new root");
  check(!LiveNearHolePriority.stronger(s,2,22,30),"early focus not misreported as strong stage witness");
  var empty=new ScopedViewReadinessPriority.Snapshot(0,Set.of());
  check(LiveNearHolePriority.select(empty,Set.of(center),List.of(h(root,4,root,4)),false).added().contains(root),"actual owner even when all hints expired");
  check(LiveNearHolePriority.select(base,Set.of(center),List.of(h(lead,4,lead,4)),false)==null,"no second ring while current roots not ready");
  var ahead=LiveNearHolePriority.select(base,Set.of(center),List.of(h(lead,4,lead,4)),true);
  check(ahead.ring()==2&&ahead.snapshot().roots().equals(Set.of(lead)),"one ring lead only after physical near readiness");
  check(LiveNearHolePriority.select(base,Set.of(center),List.of(h(root,4,root,4),h(lead,8,lead,7)),true).snapshot().roots().equals(Set.of(root)),"current hole always beats lead");
  check(LiveNearHolePriority.select(base,Set.of(center),List.of(h(k(23,30),4,k(23,30),4)),true)==null,"no third ring");
  var two=LiveNearHolePriority.select(base,Set.of(center,k(-4,7)),List.of(h(root,8,blocker,6),h(k(-4,7),2,k(-4,7),2)),false);
  check(two.snapshot().roots().equals(Set.of(root,k(-4,7))),"two existing owners, no synthetic center");
  check(LiveNearHolePriority.select(base,Set.of(center,k(-4,7),root),List.of(h(root,8,blocker,6)),false)==null,"third connected center not specialized");
  check(LiveNearHolePriority.select(base,Set.of(center),List.of(h(root,11,root,7)),false)==null,"publication state11 no runnable worker");
  var known=new ScopedViewReadinessPriority.Snapshot(root,Set.of(root));
  var ks=LiveNearHolePriority.select(known,Set.of(center),List.of(h(root,8,blocker,6)),false);
  check(!LiveNearHolePriority.stronger(ks,6,22,30),"no positive claim from already hinted root");
  var oldAdjacent=new ScopedViewReadinessPriority.Snapshot(root,Set.of(blocker));
  check(!LiveNearHolePriority.stronger(LiveNearHolePriority.select(oldAdjacent,Set.of(center),List.of(h(root,8,blocker,6)),false),6,22,30),"old adjacent rank blocks stronger witness");
  check(LiveNearHolePriority.offset(k(Integer.MAX_VALUE,0),1,0)==null&&LiveNearHolePriority.distance(k(Integer.MAX_VALUE,0),k(Integer.MIN_VALUE,0))==4294967295L,"signed coordinates");
  // Native interleave original age-ordered one-in-eight opportunity remains intact.
  List<Integer> preferred=new ArrayList<>(),age=new ArrayList<>();for(int i=0;i<16;i++){preferred.add(i);age.add(i);}Collections.reverse(age);
  var order=ScopedViewReadinessPriority.interleave(preferred,age,0,8);
  check(order.subList(0,7).equals(preferred.subList(0,7))&&order.get(7)==15&&new HashSet<>(order).size()==16,"native age fairness and identity conservation");
  System.out.println("P121_STAGE683_CONTRACT PASS rank-only cap/expiry/current/lead/two-player/identity/native-fairness");
 }
}
