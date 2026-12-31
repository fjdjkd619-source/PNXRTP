package org.powernukkitx.level.generator;
import java.util.*;
public final class NearFirstContracts {
 static void eq(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){
  var book=new ScopedExplicitViewDemand.Book(4,0,0);
  var groups=List.of(List.of(10L,11L,12L),List.of(20L,21L,22L));
  eq(book.chooseNearOrdinary(groups)==10L,"first");
  eq(book.chooseNearOrdinary(groups)==20L,"fair second");
  eq(book.chooseNearOrdinary(groups)==11L,"third");
  eq(book.chooseNearOrdinary(groups)==null,"bounded streak reserves normal opportunity");
  eq(book.reserve(99L,false),"ordinary request");
  eq(book.chooseNearOrdinary(groups)==null,"native cap");
  book.release(10L);eq(book.chooseNearOrdinary(groups)==21L,"fair continuation");
  eq(book.size()==4,"no extra admission");
  book.release(20L);book.release(11L);book.release(21L);book.release(99L);eq(book.size()==0,"release");
  var selective=new ScopedExplicitViewDemand.Book(2,0,0);
  eq(selective.chooseNearOrdinary(List.of(List.of(),List.of(30L)))==30L,"empty group skipped");
  eq(selective.chooseNearOrdinary(List.of(List.of(30L),List.of()))==null,"same key dedup");
  System.out.println("P121_ORDINARY_NEAR_CONTRACTS exact=11 fair=true streak=true cap=true dedup=true");
 }
}
