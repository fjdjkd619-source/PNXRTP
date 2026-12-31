package org.powernukkitx.level.generator;
import java.util.*;
public final class FairZeroDemandContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static ScopedExplicitViewDemand.FairGroup g(List<Long> h,Long... d){return new ScopedExplicitViewDemand.FairGroup(h,Set.of(d));}
 public static void main(String[]args){
  var b=new ScopedExplicitViewDemand.Book(4,0,0);
  must(b.reserve(1),"first active");
  var groups=List.of(g(List.of(1L,2L),1L),g(List.of(10L,11L)));
  var p=b.chooseStarved(groups);must(p!=null&&p.key()==10&&p.group()==1&&p.firstOutstanding()==1&&p.secondOutstanding()==0,"starved real second selected");
  must(b.chooseStarved(groups)==null,"both have actual or pending demand");
  b.release(1);p=b.chooseStarved(List.of(g(List.of(1L,2L)),g(List.of(10L,11L))));
  must(p!=null&&p.key()==1,"first is now starved");
  b.release(1);b.release(10);
  p=b.chooseStarved(List.of(g(List.of(20L,21L)),g(List.of(20L,22L))));must(p!=null&&p.key()==20,"shared hole only once");
  must(b.chooseStarved(List.of(g(List.of(20L,21L)),g(List.of(20L,22L))))==null,"shared demand satisfies both");
  b.release(20);must(b.reserve(100),"ordinary reset");
  for(long k:List.of(101L,102L,103L))must(b.reserve(k),"fill ordinary cap");
  must(b.chooseStarved(groups)==null&&b.size()==4,"cap unchanged, no eviction");
  b.release(100);b.release(101);b.release(102);b.release(103);
  must(b.chooseStarved(List.of(g(List.of(1L))))==null,"only one center not synthetic");
  must(b.chooseStarved(List.of(g(List.of(),1L),g(List.of())))==null,"no actual holes");
  var c=new ScopedExplicitViewDemand.Book(16);
  for(int i=0;i<3;i++){var q=c.chooseStarved(List.of(g(List.of(1L,2L)),g(List.of(10L,11L))));must(q!=null,"fair choose");c.release(q.key());}
  must(c.chooseStarved(groups)==null,"bounded streak, ordinary progress retained");
  must(c.reserve(99),"ordinary reset");must(c.chooseStarved(groups)!=null,"fairness resumes");
  System.out.println("P121_FAIR_ZERO_CONTRACT_PASS");
 }
}
