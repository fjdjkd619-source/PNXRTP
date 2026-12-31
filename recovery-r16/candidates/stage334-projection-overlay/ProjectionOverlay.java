package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Private derived projection experiment. Exact immutable base and native
 * bounded mutable overlay; no live WAL or authority publication. */
final class ProjectionOverlay implements AutoCloseable {
 private record Key(String family,String key){}
 private final Path base;
 private final NativeShardCatalog.Open root;
 private final JournalShardedIndex overlay;
 private boolean poisoned,closed;
 ProjectionOverlay(Path base,NativeShardCatalog.Open root,Path overlay)throws IOException{
  this.base=base;this.root=root;this.overlay=new JournalShardedIndex(overlay);
 }
 private void check()throws IOException{if(closed||poisoned)throw new IOException("private projection overlay unavailable");}
 synchronized byte[] get(String family,String key)throws IOException{
  check();byte[] value=overlay.get(family,key);return value!=null?value:NativeShardCatalog.get(base,root,family,key);
 }
 synchronized void apply(List<JournalShardedIndex.Mutation> mutations)throws IOException{
  check();if(mutations.isEmpty())return;
  if(mutations.size()>8192)throw new IOException("bounded overlay mutation count");
  var filtered=new ArrayList<JournalShardedIndex.Mutation>();var projected=new HashMap<Key,byte[]>();long bytes=0;
  try{
   for(var m:mutations){
    Key k=new Key(m.family(),m.key());byte[] value=m.value();bytes+=value.length;
    if(bytes>64L*1024*1024)throw new IOException("bounded overlay mutation payload");
    if(m.onlyIfAbsent()&&(projected.containsKey(k)||get(k.family,k.key)!=null))continue;
    projected.put(k,value);filtered.add(new JournalShardedIndex.Mutation(k.family,k.key,value,false));
   }
   overlay.preflightBatch(filtered);
   for(var m:filtered)overlay.put(m.family(),m.key(),m.value());
  }catch(IOException|RuntimeException|Error e){
   // Private never publish partially mutated projection. Authoritative WAL would
   // be the only recovery source in future integration.
   poisoned=true;throw e;
  }
 }
 synchronized boolean poisoned(){return poisoned;}
 @Override public synchronized void close(){if(!closed){closed=true;overlay.close();}}
}
