package org.powernukkitx.level.generator;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;

/** Scoped-anchor retention no longer grants autonomous population for every
 * retained outer halo coordinate. Every real send request uses native bounded
 * COMPLETE demand, which drives its mandatory dependencies normally.
 * No view or dependency is removed; no generation, lighting or publication is fabricated. */
public final class ScopedExplicitViewDemand {
 private static final int ANCHOR=ChunkGenerationState.NEEDS_POPULATION.getNativeId(),PROJECTION=ChunkGenerationState.NEEDS_LIGHTING.getNativeId(),FULL=ChunkGenerationState.COMPLETE.getNativeId();
 private static final int CAP=Math.max(1,Math.min(48,Integer.getInteger("pnxterra.explicit.view.cap",16)));
 private static final Map<Level,Book> books=Collections.synchronizedMap(new WeakHashMap<>());
 private static final AtomicLong skipped=new AtomicLong(),issued=new AtomicLong(),done=new AtomicLong(),failed=new AtomicLong();
 static final class Book {
  private final int cap;private final Set<Long> active=new HashSet<>();
  Book(int cap){if(cap<=0)throw new IllegalArgumentException();this.cap=cap;}
  synchronized boolean reserve(long key){if(active.contains(key)||active.size()>=cap)return false;return active.add(key);}
  synchronized void release(long key){active.remove(key);}
  synchronized int size(){return active.size();}
 }
 public static boolean grantView(int ceiling,int state){
  if((ceiling==ANCHOR||ceiling==PROJECTION)&&ceiling>state){
   long n=skipped.incrementAndGet();if(n==1||(n&65535L)==0)System.out.printf("P121_LAZY_ANCHOR_VIEW_SKIP n=%d%n",n);
   return false;
  }
  return ceiling>state;
 }
 // Only player scoped geometry: keep the entire native simulation square full.
 // Outer visible roots retain physical anchor role and request real COMPLETE on send.
 public static int playerCeiling(int original,int dx,int dz,int view,int tick){
  if(original!=FULL||view<0||view>12||tick<0||tick>12)return original;
  long x=Math.abs((long)dx),z=Math.abs((long)dz);
  if(x<=tick&&z<=tick)return original;
  if(x<=2&&z<=2)return original;
  return ANCHOR;
 }
 public static void note(Level level,int x,int z){
  if(level.isClosing()||!level.usesScopedPlayerViewStages())return;
  long key=Level.chunkHash(x,z);
  int role=level.getChunkViewProgressCeiling(key);
  if(role!=FULL&&role!=PROJECTION&&role!=ANCHOR)return;
  Book book;
  synchronized(books){book=books.computeIfAbsent(level,k->new Book(CAP));}
  if(!book.reserve(key))return;
  try{
   var future=level.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE);
   long n=issued.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_DEMAND issued=%d cap=%d active=%d target=%d,%d%n",n,CAP,book.size(),x,z);
   future.whenComplete((chunk,err)->{
    book.release(key);
    if(err==null){long completed=done.incrementAndGet();if(completed==1||(completed&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_COMPLETE n=%d active=%d%n",completed,book.size());}
    else{long failures=failed.incrementAndGet();if(failures==1||(failures&31L)==0)System.out.printf("P121_EXPLICIT_VIEW_FAILURE n=%d type=%s%n",failures,err.getClass().getName());}
   });
  }catch(RuntimeException|Error e){
   book.release(key);throw e; // original native fail-closed behavior
  }
 }
}
