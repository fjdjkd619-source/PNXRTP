package org.powernukkitx.level.generator;
import java.util.*;
public final class DistinctPriorityContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){
  var book=new ScopedExplicitViewDemand.Book(16,0,0);
  var groups=List.of(List.of(1L,2L,3L),List.of(4L,1L,5L));
  must(book.reserve(1L),"existing explicit");
  var independent=Set.of(2L,4L);
  var filtered=ScopedExplicitViewDemand.distinctPriorityCandidates(groups,k->!book.owns(k)&&independent.contains(k));
  must(filtered.equals(List.of(List.of(1L,3L),List.of(1L,5L))),"exact filtered order/group");
  must(groups.equals(List.of(List.of(1L,2L,3L),List.of(4L,1L,5L))),"no mutation");
  must(book.chooseNearOrdinary(filtered)==3L&&book.size()==2,"new useful slot; skip active");
  must(book.chooseForwardOrdinary(filtered)==5L&&book.forwardSize()==1,"other group fairness");
  must(book.chooseNearOrdinary(ScopedExplicitViewDemand.distinctPriorityCandidates(List.of(List.of(2L,4L)),independent::contains))==null,"no diverted slot if all owned");
  must(book.reserve(2L),"original direct request not filtered");
  book.release(1L);book.release(2L);book.release(3L);book.release(5L);
  must(book.size()==0&&book.forwardSize()==0,"all original leases returned");
  System.out.println("P121_DISTINCT_ORDINARY_PRIORITY_CONTRACT_PASS");
 }
}
