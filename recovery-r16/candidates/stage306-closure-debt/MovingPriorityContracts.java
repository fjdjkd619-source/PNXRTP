package org.powernukkitx.level.generator;
import java.util.*;

public final class MovingPriorityContracts {
 static long k(int x,int z){return ScopedViewReadinessPriority.key(x,z);}
 static void must(boolean x,String m){if(!x)throw new AssertionError(m);}
 public static void main(String[] args){
  long stale=k(-40,0), old=k(3,2), closest=k(12,0), second=k(80,80);
  var initial=new ScopedViewReadinessPriority.Snapshot(stale,Set.of(stale,old,closest,second));
  var focused=ScopedViewReadinessPriority.focusFor(initial,Set.of(k(12,1),k(80,81)));
  must(!focused.roots().contains(stale)&&focused.roots().contains(second),"stale hint cannot monopolize while two current neighborhoods retained");
  must(focused.focus()==closest||focused.focus()==second,"closest real request");
  must(focused.score(8,12,0,8)<focused.score(8,3,2,8),"near publication first");
  must(focused.score(4,12,0,8)<focused.score(2,(int)(focused.focus()>>32),(int)focused.focus(),8),"near finalization before new source");
  var stable=ScopedViewReadinessPriority.focusFor(new ScopedViewReadinessPriority.Snapshot(k(12,2),Set.of(k(12,2),k(12,1))),Set.of(k(12,1)));
  must(stable.focus()==k(12,2),"near focus hysteresis");
  must(ScopedViewReadinessPriority.focusFor(initial,Set.of(k(1000,1000)))==initial,"no nearby hint ordinary fallback");
  must(ScopedViewReadinessPriority.focusFor(initial,Set.of())==initial,"no player fallback");
  must(ScopedViewReadinessPriority.distance(k(Integer.MIN_VALUE,Integer.MIN_VALUE),k(Integer.MAX_VALUE,Integer.MAX_VALUE))==4294967295L,"signed extreme");
  var exact=new ScopedViewReadinessPriority.Snapshot(k(12,0),Set.of(k(12,0)),Set.of(k(12,0)),Set.of(k(12,0)));
  must(exact.score(2,12,0,8)!=Integer.MAX_VALUE&&exact.score(2,13,0,8)==Integer.MAX_VALUE,"source membership exact");
  must(exact.score(0,13,1,8)!=Integer.MAX_VALUE&&exact.score(0,14,0,8)==Integer.MAX_VALUE,"terrain halo exact");
  var a=new ArrayList<Object>();for(int i=0;i<32;i++)a.add(new Object());var reverse=new ArrayList<>(a);Collections.reverse(reverse);
  var out=ScopedViewReadinessPriority.interleave(a,reverse,0,16);
  must(out.get(7)==reverse.getFirst()&&out.get(15)==reverse.get(1)&&new HashSet<>(out).size()==32,"oldest one in eight stays");
  var hints=new ScopedViewReadinessPriority();
  for(int i=0;i<ScopedViewReadinessPriority.CAP;i++)hints.note(k(i,0),i,x->true);
  hints.note(k(500,0),1000,x->true);
  var turnover=hints.live(1001,x->true);
  must(turnover.roots().size()==ScopedViewReadinessPriority.CAP&&turnover.roots().contains(k(500,0))&&!turnover.roots().contains(k(0,0)),"new request takes a hint slot without touching actual demand");
  hints.note(k(1,0),1002,x->true);hints.note(k(501,0),1003,x->true);
  must(hints.live(1004,x->true).roots().contains(k(1,0)),"refreshed hint is retained as recent");
  must(ScopedViewReadinessPriority.debtScore(2,0,1)<ScopedViewReadinessPriority.debtScore(1,12,12),"near low-debt completion preferred");
  System.out.println("MOVING_VIEW_PRIORITY_CONTRACT_PASS current view focus, two player neighborhoods, signed coordinates, exact source, fairness");
 }
}
