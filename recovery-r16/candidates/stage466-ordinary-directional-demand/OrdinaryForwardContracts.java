package org.powernukkitx.level.generator;
import java.util.*;
public final class OrdinaryForwardContracts {
 static void eq(boolean x,String m){if(!x)throw new AssertionError(m);}
 public static void main(String[] args){
  var book=new ScopedExplicitViewDemand.Book(4,0,0);
  var groups=List.of(List.of(10L,11L,12L),List.of(20L,21L,22L));
  eq(book.chooseForwardOrdinary(groups)==10L,"first forward");
  eq(book.chooseForwardOrdinary(groups)==20L,"fair second forward");
  eq(book.chooseForwardOrdinary(groups)==null,"forward pending limit 2");
  eq(book.chooseNearOrdinary(List.of(List.of(30L)))==30L,"near still admitted");
  eq(book.chooseForwardOrdinary(groups)==null,"bounded streak");
  eq(book.reserve(99L,false),"ordinary far fairness");
  book.release(10L);eq(book.chooseForwardOrdinary(groups)==21L,"release and next fair forward");
  eq(book.size()==4,"unchanged ordinary cap");
  System.out.println("P121_ORDINARY_FORWARD_CONTRACTS exact=8 fair=true forwardCap=true ordinaryCap=true");
 }
}
