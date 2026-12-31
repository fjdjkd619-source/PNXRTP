package org.powernukkitx.level.generator;
import java.util.*;
public final class RetainedRootContracts{
 public static void main(String[] ignored){
  long a=ScopedViewReadinessPriority.key(0,0),b=ScopedViewReadinessPriority.key(8,9),c=ScopedViewReadinessPriority.key(1,0),d=ScopedViewReadinessPriority.key(-1,0);
  var before=new ScopedViewReadinessPriority.Snapshot(b,Set.of(b,c,d));
  var after=ScopedViewReadinessPriority.retainedRoots(before,Set.of(a),k->k==c||k==d);
  if(!after.roots().equals(Set.of(c,d))||after.focus()!=Math.min(c,d)||!before.roots().equals(Set.of(b,c,d)))throw new AssertionError("exact subset and nearest tie");
  if(ScopedViewReadinessPriority.retainedRoots(before,Set.of(a),k->true)!=before)throw new AssertionError("unchanged");
  if(ScopedViewReadinessPriority.retainedRoots(before,Set.of(a),k->false)!=before)throw new AssertionError("empty fallback");
  if(ScopedViewReadinessPriority.retainedRoots(before,Set.of(),k->true)!=before)throw new AssertionError("no player fallback");
  var current=new ScopedViewReadinessPriority.Snapshot(c,Set.of(b,c,d));
  var kept=ScopedViewReadinessPriority.retainedRoots(current,Set.of(a),k->k!=b);
  if(kept.focus()!=c)throw new AssertionError("keep real oldest focus");
  System.out.println("P121_RETAINED_ROOT_CONTRACTS PASS");
 }
}
