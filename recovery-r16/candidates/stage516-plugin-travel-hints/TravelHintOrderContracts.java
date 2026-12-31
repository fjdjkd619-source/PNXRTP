package org.powernukkitx.level.generator;
import java.util.*;
final class TravelHintOrderContracts{
 static void req(boolean ok){if(!ok)throw new AssertionError("travel hint ordering");}
 public static void main(String[] args){
  var b=new ScopedExplicitViewDemand.Book(16,0,0);long now=10;
  b.publishHints(Set.of(3L,99L),now);req(b.size()==0);
  req(ScopedExplicitViewDemand.prioritizeHints(List.of(1L,2L,3L),b.hints(now)).equals(List.of(3L,1L,2L)));
  req(ScopedExplicitViewDemand.prioritizeHints(List.of(1L,2L),b.hints(now)).equals(List.of(1L,2L)));
  req(b.hints(now+2_500_000_001L).isEmpty());
  b.publishHints(Set.of(2L),now);b.clearHints();req(b.hints(now).isEmpty());
  req(b.size()==0&&b.forwardSize()==0);
  System.out.println("P121_TRAVEL_HINT_CONTRACTS actual_only=true no_capacity=true expiration=true");
 }
}
