package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;
import java.io.IOException;
/** Journal-budget admission for fixture epoch publication. No secret, no synthetic
 * free-space credit; an uncertain operation invalidates/reconciles the full
 * native root and retains reservations if that reconciliation fails. */
final class EpochPublicationBudget {
 static final ThreadLocal<Integer> ACTIVE=ThreadLocal.withInitial(()->0);
 static final class Scope implements AutoCloseable{boolean closed;Scope(){ACTIVE.set(ACTIVE.get()+1);}@Override public void close(){if(!closed){closed=true;ACTIVE.set(ACTIVE.get()-1);}}}
 static Scope activate(){return new Scope();}
 static final class Reservation implements AutoCloseable{
  final Path target;final long delta;final JournalDiskBudget.Lease committed,temporary;boolean done;
  Reservation(Path t,long d,JournalDiskBudget.Lease c,JournalDiskBudget.Lease p){target=t;delta=d;committed=c;temporary=p;}
  void commit()throws IOException{if(committed!=null){JournalCommittedDiskUsage.adjustCommitted(target,delta);}done=true;}
  @Override public void close()throws IOException{
   if(committed==null)return;
   boolean retain=false;try{if(!done)JournalCommittedDiskUsage.reconcileRoot();}
   catch(IOException e){retain=true;throw e;}
   finally{if(temporary!=null){if(retain)temporary.retain();else temporary.close();}if(retain)committed.retain();else committed.close();}
  }
 }
 static Reservation reserve(Path target,long bytes,boolean temp)throws IOException{
  if(ACTIVE.get()==0)return new Reservation(target,0,null,null);
  long old=Files.exists(target,LinkOption.NOFOLLOW_LINKS)?Files.size(target):0,delta=bytes-old;
  var c=JournalDiskBudget.reserveCommitted(target,Math.max(0,delta));JournalDiskBudget.Lease t=null;
  try{if(temp)t=JournalDiskBudget.reserveTransient(target,bytes);return new Reservation(target,delta,c,t);}
  catch(IOException|RuntimeException|Error e){c.close();throw e;}
 }
}
