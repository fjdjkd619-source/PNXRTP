package org.powernukkitx.level.generator;
import java.util.*;
public final class LightingDebtContracts {
 static void must(boolean x,String m){if(!x)throw new AssertionError(m);}
 public static void main(String[]args){
  long center=ScopedViewReadinessPriority.key(0,0),hole=ScopedViewReadinessPriority.key(1,0),blocker=ScopedViewReadinessPriority.key(2,0),remote=ScopedViewReadinessPriority.key(8,0);
  var n=ScopedViewReadinessPriority.analyze(Set.of(center),k->k==hole,k->k==blocker?6:8);
  must(n.urgent().equals(Set.of(hole))&&n.closure().size()==9&&n.focused()&&n.focus()==blocker,"only actual near hole closure selects blocking projection");
  var p=new ScopedViewReadinessPriority.Snapshot(n.focus(),Set.of(hole,remote),Set.of(blocker),n.urgent(),n.closure());
  must(p.score(8,1,0,8)==0&&p.score(6,2,0,8)==2&&p.score(8,8,0,8)==12,"urgent lighting/projected neighbor before remote");
  must(p.score(2,2,0,8)==3&&p.score(2,3,0,8)==Integer.MAX_VALUE,"exact missing source only");
  var q=ScopedViewReadinessPriority.analyze(Set.of(ScopedViewReadinessPriority.key(Integer.MIN_VALUE,Integer.MAX_VALUE)),k->true,k->8);
  must(q.urgent().size()==4&&!q.focused(),"signed edge no coordinate wrap");
  var tokens=new ArrayList<Object>();for(int i=0;i<16;i++)tokens.add(new Object());
  var oldest=new ArrayList<>(tokens);Collections.reverse(oldest);var mix=ScopedViewReadinessPriority.interleave(tokens,oldest,0,8);
  must(mix.get(7)==oldest.getFirst()&&new HashSet<>(mix).size()==16,"oldest fairness retained");
  System.out.println("P121_LIGHTING_DEBT_CONTRACT_PASS");
 }
}