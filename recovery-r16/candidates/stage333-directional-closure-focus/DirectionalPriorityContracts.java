package org.powernukkitx.level.generator;
import java.util.*;
public class DirectionalPriorityContracts{
 static void must(boolean b){if(!b)throw new AssertionError("directional focus contract");}
 static long k(int x,int z){return ScopedViewReadinessPriority.key(x,z);}
 public static void main(String[]args){
  long center=k(0,0),ahead=k(2,0),behind=k(-2,0),side=k(0,2),near=k(-1,0);
  must(ScopedViewReadinessPriority.chooseRoot(Set.of(ahead,behind,side),center,1,0)==ahead);
  must(ScopedViewReadinessPriority.chooseRoot(Set.of(ahead,behind,near),center,1,0)==near);
  must(ScopedViewReadinessPriority.chooseRoot(Set.of(ahead,behind),center,-1,0)==behind);
  must(!ScopedViewReadinessPriority.keepRoot(ahead,Set.of(ahead,near),center,1,0));
  must(ScopedViewReadinessPriority.keepRoot(ahead,Set.of(ahead,side),center,1,0));
  must(!ScopedViewReadinessPriority.keepRoot(ahead,Set.of(side),center,1,0));
  must(ScopedViewReadinessPriority.chooseRoot(Set.of(k(Integer.MIN_VALUE,0)),k(Integer.MAX_VALUE,0),1,0)==null);
  must(ScopedViewReadinessPriority.chooseRoot(Set.of(k(Integer.MIN_VALUE,0)),k(Integer.MIN_VALUE,0),1,0)==Long.MIN_VALUE);
  var snapshot=new ScopedViewReadinessPriority.Snapshot(ahead,Set.of(ahead,behind),Set.of(ahead,k(3,0)),Set.of(center));
  must(snapshot.score(2,3,0,8)!=Integer.MAX_VALUE&&snapshot.score(2,-2,0,8)==Integer.MAX_VALUE);
  must(snapshot.score(4,2,0,8)<snapshot.score(2,3,0,8));
  var a=new Object();var b=new Object();var c=new Object();var preferred=List.of(a,b,c);var oldest=List.of(c,b,a);
  must(ScopedViewReadinessPriority.interleave(preferred,oldest,7,2).getFirst()==c);
  System.out.println("P121_DIRECTIONAL_PRIORITY_CONTRACT_PASS real roots only, signed edges, near safety before ahead, sticky focus, exact source and oldest lane");
 }
}
