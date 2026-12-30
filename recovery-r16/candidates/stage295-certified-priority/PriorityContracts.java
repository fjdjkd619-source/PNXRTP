package org.powernukkitx.level.generator;
import java.util.Set;
public final class PriorityContracts {
 static long k(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 static void must(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] a){
 var full=new ScopedViewReadinessPriority.Snapshot(k(0,0),Set.of(k(0,0)));
 var sparse=new ScopedViewReadinessPriority.Snapshot(k(0,0),Set.of(k(0,0)),Set.of(k(0,0),k(4,4)));
 must(sparse.score(2,0,0,8)==2);must(sparse.score(2,4,4,8)==6);
 must(full.score(2,3,3,8)!=Integer.MAX_VALUE&&sparse.score(2,3,3,8)==Integer.MAX_VALUE);
 must(sparse.score(0,3,3,8)!=Integer.MAX_VALUE&&sparse.score(0,2,2,8)==Integer.MAX_VALUE);
 must(sparse.score(4,1,1,8)==1&&sparse.score(8,0,0,8)==0);
 must(sparse.score(4,5,5,8)==Integer.MAX_VALUE);
 var edge=new ScopedViewReadinessPriority.Snapshot(k(Integer.MAX_VALUE,0),Set.of(k(Integer.MAX_VALUE,0)),Set.of(k(Integer.MAX_VALUE,0)));
 must(edge.score(0,Integer.MIN_VALUE,0,8)==Integer.MAX_VALUE);
 System.out.println("CERTIFIED_PRIORITY_CONTRACT_PASS exact source, terrain halo, finalization and signed edge; ordering only");
 }
}
