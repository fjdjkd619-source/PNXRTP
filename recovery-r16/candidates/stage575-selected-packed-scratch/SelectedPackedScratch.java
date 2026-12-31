package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
import java.util.*;
/** Independently admitted exact-size scratch only, never a byte-content cache.
 * Max 16 arrays of <=64KiB, including borrowed entries. No owner blocks
 * for an occupied slot; fall back to already admitted original read.
 * Retire idle storage at close or pressure; in-use buffers retire on return. */
final class SelectedPackedScratch {
 private static final int MAX=16,LIMIT=64*1024;
 private static final ArrayList<Slot> idle=new ArrayList<>();
 private static int allocated;private static long generation;
 static final class Slot implements AutoCloseable{
  final byte[] raw;final JournalHeapBudget.Lease retention;final long born;Thread owner;boolean reused;
  Slot(int n,JournalHeapBudget.Lease lease,long epoch){raw=new byte[n];retention=lease;born=epoch;owner=Thread.currentThread();}
  public void close(){release(this);}
 }
 static synchronized Slot borrow(int n)throws IOException{
  if(n<=0||n>LIMIT)return null;
  for(int i=idle.size()-1;i>=0;i--){Slot s=idle.get(i);if(s.raw.length==n){idle.remove(i);s.owner=Thread.currentThread();s.reused=true;return s;}}
  if(allocated>=MAX){if(idle.isEmpty())return null;retire(idle.removeFirst());}
  JournalHeapBudget.Lease lease;
  try{lease=JournalHeapBudget.tryRetainThinEnvelope(n+256L);}
  catch(JournalHeapBudget.HeapAdmissionDeniedException denied){clearIdle();return null;}
  try{Slot s=new Slot(n,lease,generation);allocated++;return s;}
  catch(RuntimeException|Error fail){lease.close();throw fail;}
 }
 private static void retire(Slot s){if(allocated<=0)throw new IllegalStateException("scratch accounting");allocated--;s.retention.close();}
 private static synchronized void release(Slot s){
  if(s.owner!=Thread.currentThread())throw new IllegalStateException("scratch owner/close mismatch");
  s.owner=null;
  // No previous selected bytes survive to be observed by another reader.
  Arrays.fill(s.raw,(byte)0);
  if(s.born!=generation)retire(s);else idle.add(s);
 }
 static synchronized void clearIdle(){generation++;for(Slot s:idle)retire(s);idle.clear();}
 static synchronized int allocated(){return allocated;}
}
