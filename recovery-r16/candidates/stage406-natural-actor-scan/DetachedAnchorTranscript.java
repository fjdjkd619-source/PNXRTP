package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.security.*;import java.util.*;
/** Fixture transcript only. Normalizes journal sequence, not any placement fields. */
public final class DetachedAnchorTranscript {
 public static String of(PlacementJournal journal,String world,ChunkPos anchor,boolean completed)throws Exception{
  if(journal.stats().placementCount()>100000)throw new IllegalStateException("bounded transcript fixture");
  if(!journal.isAnchorStarted(world,anchor)||journal.isAnchorCompleted(world,anchor)!=completed)throw new IllegalStateException("anchor marker mismatch");
  var records=new ArrayList<PlacementRecord>();
  for(var e:journal.events())if(e instanceof JournalEvent.PlacementCommitted p&&p.record().key().anchor().equals(anchor)&&p.record().key().worldKey().equals(world))records.add(p.record());
  records.sort(Comparator.comparingLong((PlacementRecord p)->p.key().placementOrdinal()).thenComparing(p->p.key().stableId()));
  var d=MessageDigest.getInstance("SHA-256");long writes=0,local=0,tiles=0,physics=0,entities=0;var targets=new HashSet<ChunkPos>();long previous=-1;
  int actors=0;long largest=0;PlacementRecord largestRoot=null;
  for(var r:records){
   if(r.key().placementOrdinal()<=previous)throw new IllegalStateException("duplicate/out-of-order anchor ordinal");previous=r.key().placementOrdinal();
   byte[] payload=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,r));d.update(ByteBuffer.allocate(4).putInt(payload.length).array());d.update(payload);
   writes+=r.writes().size();for(var w:r.writes())if(w.chunk().equals(anchor))local++;
   if(r.writes().size()>largest){largest=r.writes().size();largestRoot=r;}
   if(!r.blockEntities().isEmpty()||!r.physics().isEmpty()||!r.entitySpawns().isEmpty()){
    if(actors++<40)System.out.printf(Locale.ROOT,"P121_ACTOR_ROOT x=%d z=%d feature=%s structure=%s writes=%d tiles=%d physics=%d entities=%d%n",anchor.x(),anchor.z(),r.key().featureId(),r.key().structureId(),r.writes().size(),r.blockEntities().size(),r.physics().size(),r.entitySpawns().size());
   }
   tiles+=r.blockEntities().size();physics+=r.physics().size();entities+=r.entitySpawns().size();targets.addAll(r.targetChunks());
  }
  if(largestRoot!=null)System.out.printf(Locale.ROOT,"P121_LARGEST_ROOT x=%d z=%d feature=%s structure=%s writes=%d%n",anchor.x(),anchor.z(),largestRoot.key().featureId(),largestRoot.key().structureId(),largest);
  return "digest="+HexFormat.of().formatHex(d.digest())+" roots="+records.size()+" writes="+writes+" local="+local+" tiles="+tiles+" physics="+physics+" entities="+entities+" targets="+targets.size()+" completed="+completed;
 }
}
