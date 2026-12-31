package org.powernukkitx.level.generator;
import java.util.*;
import static org.powernukkitx.level.generator.ScopedViewReadinessPriority.*;
public final class MultiDebtContracts {
 static void must(boolean ok,String n){if(!ok)throw new AssertionError(n);}
 public static void main(String[] args){
  long a=key(0,0),b=key(100,-30),shared=key(1,0),other=key(100,-29);
  var centers=Set.of(a,b);
  var urgent=Set.of(a,key(0,1),key(1,1),b,key(100,-29));
  var near=analyze(centers,urgent::contains,k->k==shared||k==other||k==key(1,1)?5:8);
  var blockers=selectBlockers(near,centers,k->k==shared||k==other||k==key(1,1)?5:8);
  must(blockers.size()==3&&blockers.stream().anyMatch(x->x.key()==other)&&blockers.stream().anyMatch(x->x.key()==shared),"two real player blockers");
  must(blockers.get(0).impact()>=2,"shared blocker weight");
  long both=key(2,2),only=key(3,3),remote=key(98,-28);
  var multi=weighted(blockers,k->k==other?Set.of(k,remote):Set.of(k,both,k==shared?only:key(3,2)));
  must(multi!=null&&multi.blockers()==3&&multi.anchors().get(both)>multi.anchors().get(only),"weighted exact shared anchor");
  Snapshot snap=new Snapshot(a,Set.of(a,b),null,near.urgent(),near.closure(),multi);
  must(snap.score(2,2,2,16)<snap.score(2,3,3,16),"shared anchor first");
  must(snap.score(2,250,250,16)==Integer.MAX_VALUE,"no synthetic source score");
  must(snap.score(2,98,-28,16)!=Integer.MAX_VALUE,"second actual player not excluded by first center");
  must(snap.score(8,0,0,16)==0,"genuine near lighting first");
  var edge=weighted(List.of(new Blocker(key(Integer.MAX_VALUE,Integer.MIN_VALUE),5,1)),k->Set.of(k));
  must(edge!=null&&edge.terrain().size()==4&&!edge.terrain().containsKey(key(Integer.MIN_VALUE,Integer.MIN_VALUE)),"no signed overflow");
  must(weighted(blockers,k->Set.of(remote))==null,"missing exact center refuses hint");
  Motion m=observe(null,key(-3,0),100);
  must(forwardRoots(m,k->true).isEmpty(),"initial stationary no prediction");
  m=observe(m,key(-2,0),1_000_000_100L);
  var front=forwardRoots(m,k->k!=key(0,1));
  must(front.size()==5&&front.contains(key(0,0))&&front.contains(key(1,-1))&&!front.contains(key(0,1))&&!front.contains(key(-3,0)),"only actual retained forward roots");
  must(forwardRoots(observe(m,m.center(),5_000_000_101L),k->true).isEmpty(),"stationary expiry");
  must(forwardRoots(observe(m,key(20,0),2_000_000_100L),k->true).isEmpty(),"teleport resets");
  Motion reverse=observe(m,key(-3,0),2_000_000_100L);
  must(forwardRoots(reverse,k->true).contains(key(-5,0))&&!forwardRoots(reverse,k->true).contains(key(0,0)),"reverse direction");
  must(forwardRoots(new Motion(key(Integer.MAX_VALUE-1,0),0,1,0),k->true).isEmpty(),"forecast signed edge");
  var fwd=List.of(new Blocker(key(3,0),5,4),new Blocker(key(103,-30),5,3));
  var combined=combinedBlockers(blockers,fwd);
  must(combined.size()==4&&combined.stream().anyMatch(x->x.key()==other)&&combined.stream().anyMatch(x->x.key()==shared)&&combined.stream().anyMatch(x->x.key()==key(3,0))&&combined.stream().anyMatch(x->x.key()==key(103,-30)),"two current and two future blocker reserve");
  var fscore=new Snapshot(a,Set.of(a),null,near.urgent(),near.closure(),multi,front,ring(front,1));
  must(fscore.score(8,0,0,16)==0&&fscore.score(8,1,-1,16)<12&&fscore.score(8,250,250,16)==Integer.MAX_VALUE,"real near ahead score no remote demand");
  System.out.println("P121_MULTI_DEBT_CONTRACT_PASS actual blockers only, two real centers, signed range; P121_REAL_FORECAST_CONTRACT_PASS");
 }
}
