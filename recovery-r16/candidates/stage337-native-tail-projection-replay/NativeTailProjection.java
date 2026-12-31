package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** Private, copy-only authoritative event replay into existing native target planner
 * plus immutable projection + native overlay. Not yet the live journal constructor.
 * Native full replay remains the independent comparison oracle. */
final class NativeTailProjection {
 private final ProjectionOverlay store;
 private final JournalTargetIndex index;
 private final String world;
 private long next,lastApplied,events;
 private boolean failed;
 NativeTailProjection(ProjectionOverlay store,String world,long prefixFrames){this.store=store;this.index=new JournalTargetIndex(store::get);this.world=world;next=prefixFrames+1;lastApplied=prefixFrames;}
 static String key(String world,ChunkPos c){
  byte[] w=world.getBytes(StandardCharsets.UTF_8);
  return Base64.getUrlEncoder().withoutPadding().encodeToString(ByteBuffer.allocate(12+w.length).putInt(w.length).put(w).putInt(c.x()).putInt(c.z()).array());
 }
 private static byte[] longBytes(long n){return ByteBuffer.allocate(8).putLong(n).array();}
 private void check()throws IOException{if(failed||store.poisoned())throw new IOException("private tail projection unavailable");}
 private long sequence(String family,ChunkPos pos)throws IOException{byte[] x=store.get(family,key(world,pos));if(x==null)return 0;if(x.length!=8||ByteBuffer.wrap(x).getLong()<=0)throw new IOException("invalid native anchor sequence");return ByteBuffer.wrap(x).getLong();}
 private PlacementRecord load(String id)throws IOException{
  byte[] raw=store.get("placements",id);if(raw==null)return null;var e=PlacementJournal.decode(raw);
  if(!(e instanceof JournalEvent.PlacementCommitted p)||!p.record().key().stableId().equals(id))throw new IOException("raw native placement identity");
  return p.record();
 }
 void accept(SealedRegionalWal.Frame f)throws IOException{
  check();try{
   if(f.seq()!=next||!f.route().owner().worldKey().equals(world))throw new IOException("tail sequence/world");
   byte[] raw=f.raw();int n=ByteBuffer.wrap(raw,4,4).getInt();byte[] encoded=Arrays.copyOfRange(raw,8,8+n);
   var e=PlacementJournal.decode(encoded);var mutations=new ArrayList<JournalShardedIndex.Mutation>();
   switch(e){
    case JournalEvent.PlacementCommitted p->{
     var rec=p.record();String id=rec.key().stableId();var previous=load(id);
     if(previous!=null){if(!previous.equals(rec))throw new IOException("duplicate placement collision");break;}
     mutations.add(new JournalShardedIndex.Mutation("placements",id,encoded,false));
     for(var spawn:rec.entitySpawns()){
      String uuid=spawn.stableUuid().toString();byte[] owner=store.get("entity-owners",uuid);
      if(owner!=null&&!new String(owner,StandardCharsets.US_ASCII).equals(id))throw new IOException("actor owner collision");
      if(owner==null)mutations.add(new JournalShardedIndex.Mutation("entity-owners",uuid,id.getBytes(StandardCharsets.UTF_8),true));
     }
     mutations.addAll(index.plan(id,rec.targetChunks()));
    }
    case JournalEvent.AnchorStarted a->{if(sequence("started-anchors",a.anchor())==0)mutations.add(new JournalShardedIndex.Mutation("started-anchors",key(world,a.anchor()),longBytes(a.sequence()),true));}
    case JournalEvent.AnchorCompleted a->{
     if(sequence("started-anchors",a.anchor())==0)mutations.add(new JournalShardedIndex.Mutation("started-anchors",key(world,a.anchor()),longBytes(a.sequence()),true));
     if(sequence("completed-anchors",a.anchor())==0)mutations.add(new JournalShardedIndex.Mutation("completed-anchors",key(world,a.anchor()),longBytes(a.sequence()),true));
    }
    case JournalEvent.ChunkApplied a->{
     if(!PlacementJournal.isLowerHexSha256(a.digest()))throw new IOException("invalid ACK");
     mutations.add(new JournalShardedIndex.Mutation("applied-chunks",key(world,a.target()),ByteBuffer.allocate(72).put(a.digest().getBytes(StandardCharsets.US_ASCII)).putLong(a.sequence()).array(),false));
    }
   }
   store.apply(mutations);lastApplied=f.seq();next++;events++;
  }catch(IOException|RuntimeException|Error e){failed=true;throw e;}
 }
 List<PlacementRecord> placements(ChunkPos t)throws IOException{
  check();var result=new ArrayList<PlacementRecord>();index.forEach(t,id->{var p=load(id);if(p==null)throw new IOException("missing target placement");result.add(p);});if(result.size()!=index.count(t))throw new IOException("target count changed");
  return List.copyOf(result);
 }
 String digest(ChunkPos t)throws IOException{
  check();return PlacementDigest.computeStreaming(t,index.count(t),consumer->index.forEach(t,id->{var p=load(id);if(p==null)throw new IOException("missing target placement");consumer.accept(p);}));
 }
 boolean started(ChunkPos p)throws IOException{check();return sequence("started-anchors",p)>0;}
 boolean completed(ChunkPos p)throws IOException{check();return sequence("completed-anchors",p)>0;}
 boolean applied(ChunkPos p,String digest)throws IOException{check();byte[] b=store.get("applied-chunks",key(world,p));if(b==null)return false;if(b.length!=72)throw new IOException("invalid ACK");return new String(b,0,64,StandardCharsets.US_ASCII).equals(digest);}
 long events(){return events;}long lastApplied(){return lastApplied;}
}
