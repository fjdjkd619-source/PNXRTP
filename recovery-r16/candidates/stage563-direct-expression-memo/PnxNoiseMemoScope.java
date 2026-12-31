package com.dfsek.paralithic.eval;
import java.util.*;
import java.util.concurrent.atomic.*;
/** Scoped to one native exact immutable terrain/population call. Nothing is
 * cached outside that scope; no references survive its outer close. */
public final class PnxNoiseMemoScope {
 private static final ThreadLocal<State> LOCAL=new ThreadLocal<>();
 private static final AtomicLong VERSION=new AtomicLong();
 private static final AtomicInteger MUTATORS=new AtomicInteger();
 public static final int SLOTS=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoLarger")?32768:8192;
 public static final int DIRECT_SLOTS=8192;
 public static final class State {
  int depth;
  public int bypass;
  public long version=-1,calls,hits,shadows,admissions,rejections;
  public final Object[] owners=new Object[SLOTS];
  public final long[] seeds=new long[SLOTS],xs=new long[SLOTS],zs=new long[SLOTS],values=new long[SLOTS];
  public final IdentityHashMap<Object,Boolean> admitted=new IdentityHashMap<>();
  public final Object[] directOwners=new Object[DIRECT_SLOTS];
  public final long[] directSeeds=new long[DIRECT_SLOTS],directXs=new long[DIRECT_SLOTS],directZs=new long[DIRECT_SLOTS],directYs=new long[DIRECT_SLOTS],directValues=new long[DIRECT_SLOTS];
  public final IdentityHashMap<Object,Boolean> directAdmitted=new IdentityHashMap<>();
  public long directCalls,directHits,directShadows,directChangedY,directAdmits,directRejects;
  public void reset(long v){Arrays.fill(owners,null);admitted.clear();Arrays.fill(directOwners,null);directAdmitted.clear();version=v;}
 }
 public static Scope enter(boolean enabled){if(!enabled)return null;State s=LOCAL.get();if(s==null){s=new State();LOCAL.set(s);}if(s.depth++==0)s.reset(VERSION.get());return new Scope(s);}
 public static State current(){State s=LOCAL.get();return s!=null&&s.depth>0?s:null;}
 public static long version(){return VERSION.get();}
 public static boolean mutating(){return MUTATORS.get()!=0;}
 public static void beginMutation(){MUTATORS.incrementAndGet();VERSION.incrementAndGet();}
 public static void endMutation(){VERSION.incrementAndGet();MUTATORS.decrementAndGet();}
 public static final class Scope implements AutoCloseable{
  private final State s;private final Thread owner=Thread.currentThread();private boolean closed;
  Scope(State s){this.s=s;}
  public void close(){if(closed||Thread.currentThread()!=owner||s.depth<=0)throw new IllegalStateException("noise memo scope ownership");closed=true;if(--s.depth==0){s.reset(-1);s.bypass=0;}}
 }
}
