package org.powernukkitx.level.generator;
import java.util.*;
public final class RootSnapshotContracts{
 public static void main(String[] args){
  var p=new ScopedViewReadinessPriority();var valid=new HashSet<Long>();long t=1;valid.add(1L);valid.add(2L);
  var empty=p.live(t,valid::contains);if(!empty.roots().isEmpty())throw new AssertionError();
  p.note(1,t,valid::contains);p.note(2,t,valid::contains);var one=p.live(t,valid::contains);
  if(one.focus()!=1||!one.roots().equals(Set.of(1L,2L)))throw new AssertionError();
  p.note(1,t+1,valid::contains);if(p.live(t+1,valid::contains)!=one)throw new AssertionError("timestamp refresh changes immutable roots");
  for(int i=0;i<256;i++)if(p.live(t+2,valid::contains)!=one)throw new AssertionError("unchanged roots");
  valid.remove(1L);var two=p.live(t+3,valid::contains);if(two==one||two.focus()!=2||!two.roots().equals(Set.of(2L)))throw new AssertionError("prune");
  valid.add(1L);p.note(1,t+4,valid::contains);var three=p.live(t+4,valid::contains);if(three.focus()!=2||!three.roots().equals(Set.of(1L,2L)))throw new AssertionError("insertion order");
  valid.remove(2L);p.dropUnless(2L,valid::contains);if(p.live(t+5,valid::contains).focus()!=1)throw new AssertionError("drop");
  if(!p.live(ScopedViewReadinessPriority.TTL+t+5,valid::contains).roots().isEmpty())throw new AssertionError("TTL");
  p.note(1,t,valid::contains);p.close();p.note(1,t,valid::contains);if(!p.live(t,valid::contains).roots().isEmpty())throw new AssertionError("close");
  if(!one.roots().equals(Set.of(1L,2L)))throw new AssertionError("old snapshot mutated");
  System.out.println("P121_VIEW_ROOT_SNAPSHOT_CONTRACT identity=true order=true prune=true TTL=true close=true");
 }
}
