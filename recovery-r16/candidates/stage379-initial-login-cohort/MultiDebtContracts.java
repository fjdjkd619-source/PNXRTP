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
  var real=Set.of(key(0,0),key(1,0),key(2,0),key(4,0),key(20,0));
  var cohort=loginRoots(new JoinBudget(a,4,2),real,k->k!=a);
  must(cohort.equals(Set.of(key(1,0),key(2,0))),"actual nearest unfinished requested roots only");
  must(loginRoots(new JoinBudget(a,4,0),real,k->true).isEmpty(),"never create new spawn need");
  must(loginRoots(new JoinBudget(a,0,56),real,k->true).isEmpty(),"bad radius");
  var edgeJoin=loginRoots(new JoinBudget(key(Integer.MAX_VALUE,0),8,56),Set.of(key(Integer.MAX_VALUE-1,0),key(Integer.MIN_VALUE,0)),k->true);
  must(edgeJoin.equals(Set.of(key(Integer.MAX_VALUE-1,0))),"signed coordinate edge");
  var many=new HashSet<Long>();for(int i=-8;i<=8;i++)for(int j=-8;j<=8;j++)many.add(key(i,j));
  must(loginRoots(new JoinBudget(a,8,1000),many,k->true).size()==64,"bounded per holder");
  var cscore=new Snapshot(a,Set.of(a),null,near.urgent(),near.closure(),multi,cohort,ring(cohort,1));
  must(cscore.score(8,0,0,16)==0&&cscore.score(8,2,0,16)<12&&cscore.score(8,250,250,16)==Integer.MAX_VALUE,"near and initial actual root priority only");
  System.out.println("P121_MULTI_DEBT_CONTRACT_PASS actual blockers only; P121_INITIAL_COHORT_CONTRACT_PASS");
 }
}
