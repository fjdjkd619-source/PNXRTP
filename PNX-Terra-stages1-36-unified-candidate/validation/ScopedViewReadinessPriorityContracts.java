package org.powernukkitx.level.generator;
import java.util.*;
public final class ScopedViewReadinessPriorityContracts {
 static long k(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 static void must(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  var q=new ScopedViewReadinessPriority();long a=k(-11,9),b=k(20,-30),now=10_000_000_000L;
  Set<Long> live=new HashSet<>(List.of(a,b));
  q.note(a,now,live::contains);q.note(b,now+1,live::contains);q.note(a,now+2,live::contains);
  var s=q.live(now+3,live::contains);must(s.focus()==a&&s.roots().size()==2);
  must(s.score(8,-11,9,16)==0&&s.score(4,21,-31,16)==1&&s.score(6,-12,8,16)==1);
  must(s.score(2,-28,9,16)==19&&s.score(2,-29,9,16)==Integer.MAX_VALUE);
  must(s.score(0,-28,9,16)==49&&s.score(2,-11,9,16)==2);
  must(s.score(2,-28,9,16)<s.score(0,-11,9,16));
  must(s.score(4,-28,9,16)==Integer.MAX_VALUE&&s.score(6,-28,9,16)==Integer.MAX_VALUE);
  must(s.score(0,20,-30,16)==Integer.MAX_VALUE);
  live.remove(a);q.dropUnless(a,live::contains);must(q.live(now+4,live::contains).focus()==b);
  for(int i=0;i<300;i++){long x=k(40,i);live.add(x);q.note(x,now+5+i,live::contains);}
  must(q.size()==128);must(q.live(now+ScopedViewReadinessPriority.TTL+400,live::contains).empty());
  long edge=k(Integer.MIN_VALUE,Integer.MAX_VALUE);live.add(edge);q.note(edge,now+ScopedViewReadinessPriority.TTL+401,live::contains);
  s=q.live(now+ScopedViewReadinessPriority.TTL+402,live::contains);must(s.score(8,Integer.MIN_VALUE,Integer.MAX_VALUE,16)==0);must(s.score(8,Integer.MAX_VALUE,Integer.MIN_VALUE,16)==Integer.MAX_VALUE);
  var tokens=new ArrayList<Object>();for(int i=0;i<64;i++)tokens.add(new Object());var old=new ArrayList<>(tokens);Collections.reverse(old);
  var take=ScopedViewReadinessPriority.interleave(tokens,old,0,64);must(take.size()==64&&new HashSet<>(take).size()==64);
  for(int j=0;j<8;j++)must(take.get(j*8+7)==old.get(j));
  q.close();q.note(b,now+1000,live::contains);must(q.size()==0);
  System.out.println("SCOPED_READINESS_PRIORITY_CONTRACT_PASS focus/refresh/expiry/cap/release/signed-edge/1-of-8/close");
 }
}
