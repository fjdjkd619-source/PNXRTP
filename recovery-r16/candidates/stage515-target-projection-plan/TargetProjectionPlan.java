package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.security.*;
import java.util.*;

/** One immutable target-local stable ordering, used only by finalization.
 * Digest, winners, actors and physics retain their original exact rules. */
public final class TargetProjectionPlan {
 private record Entry(String id,PlacementRecord record){}
 private final ChunkPos target;
 private final List<Entry> ordered;
 private static final java.util.concurrent.atomic.AtomicLong PLANS=new java.util.concurrent.atomic.AtomicLong(),BLOCK_SHADOWS=new java.util.concurrent.atomic.AtomicLong(),PREPARE_SHADOWS=new java.util.concurrent.atomic.AtomicLong();
 public TargetProjectionPlan(Collection<PlacementRecord> records,ChunkPos target){
  this.target=Objects.requireNonNull(target);var sorted=new TreeMap<String,PlacementRecord>();
  for(var record:records){
   String id=Objects.requireNonNull(record).key().stableId();var old=sorted.putIfAbsent(id,record);
   if(old!=null&&!old.equals(record))throw new IllegalStateException("Conflicting placement records share stable identity "+id);
  }
  var list=new ArrayList<Entry>(sorted.size());sorted.forEach((id,record)->list.add(new Entry(id,record)));
  ordered=List.copyOf(list);
  long n=PLANS.incrementAndGet();if(n<=8||(n&255L)==0)System.out.printf("P121_TARGET_PROJECTION_PLAN n=%d records=%d%n",n,ordered.size());
 }
 private boolean in(int x,int z){return (x>>4)==target.x()&&(z>>4)==target.z();}
 public String digest(){
  try{
   var md=MessageDigest.getInstance("SHA-256");
   try(var out=new DataOutputStream(new DigestOutputStream(OutputStream.nullOutputStream(),md))){
    out.writeInt(3);out.writeInt(target.x());out.writeInt(target.z());
    int count=0;for(var e:ordered)if(PlacementDigest.affectsTarget(e.record(),target))count++;
    out.writeInt(count);
    for(var e:ordered)if(PlacementDigest.affectsTarget(e.record(),target))PlacementDigest.writeRecord(out,e.record(),target,e.id());
   }
   return HexFormat.of().formatHex(md.digest());
  }catch(IOException|NoSuchAlgorithmException impossible){throw new IllegalStateException("Target plan digest failed",impossible);}
 }
 public NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> blocks(){
  var winners=new TreeMap<PlacementProjection.Position,PlacementProjection.Winner>();
  for(var e:ordered)for(var w:e.record().writes())if(in(w.x(),w.z())){
   var pos=new PlacementProjection.Position(w.x(),w.y(),w.z(),w.layer());
   var previous=winners.get(pos);
   // Stable ids ascending. Within same placement last-write-wins;
   // different later placements can never replace the existing winner.
   if(previous==null||previous.placementId().equals(e.id()))winners.put(pos,new PlacementProjection.Winner(e.id(),w));
  }
  return Collections.unmodifiableNavigableMap(winners);
 }
 public NavigableMap<PlacementProjection.Position,PlacementProjection.EntityWinner> tiles(){
  var tileCells=new HashSet<PlacementProjection.Position>();
  for(var e:ordered)for(var i:e.record().blockEntities())if(in(i.x(),i.z()))tileCells.add(new PlacementProjection.Position(i.x(),i.y(),i.z(),0));
  if(tileCells.isEmpty())return Collections.emptyNavigableMap();
  var baseOwners=new HashMap<PlacementProjection.Position,String>();
  var winners=new TreeMap<PlacementProjection.Position,PlacementProjection.EntityWinner>();
  for(var e:ordered){
   var losing=new HashSet<PlacementProjection.Position>();
   for(var w:e.record().writes()){
    if(w.layer()!=0||!in(w.x(),w.z()))continue;
    var cell=new PlacementProjection.Position(w.x(),w.y(),w.z(),0);if(!tileCells.contains(cell))continue;
    String owner=baseOwners.putIfAbsent(cell,e.id());if(owner!=null&&!owner.equals(e.id()))losing.add(cell);
   }
   for(var i:e.record().blockEntities()){
    if(!in(i.x(),i.z()))continue;
    var cell=new PlacementProjection.Position(i.x(),i.y(),i.z(),0);
    if(!losing.contains(cell))winners.putIfAbsent(cell,new PlacementProjection.EntityWinner(e.id(),i));
   }
  }
  return Collections.unmodifiableNavigableMap(winners);
 }
 public List<EntitySpawnIntent> spawns(){
  var result=new TreeMap<String,EntitySpawnIntent>();
  for(var e:ordered)for(var i:e.record().entitySpawns())if(i.chunk().equals(target)){
   String id=i.stableUuid().toString();var previous=result.putIfAbsent(id,i);
   if(previous!=null&&!previous.equals(i))throw new IllegalStateException("Entity UUID collision with different spawn payload: "+id);
  }
  return List.copyOf(result.values());
 }
 public List<PhysicsIntent> physics(){
  var merged=new TreeMap<PlacementProjection.Position,Boolean>();
  for(var e:ordered)for(var i:e.record().physics())if(in(i.x(),i.z()))merged.merge(new PlacementProjection.Position(i.x(),i.y(),i.z(),0),i.applyPhysics(),Boolean::logicalOr);
  return merged.entrySet().stream().map(e->new PhysicsIntent(e.getKey().x(),e.getKey().y(),e.getKey().z(),e.getValue())).toList();
 }
 public void shadow(Collection<PlacementRecord> records,String digest,
   NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> blocks,
   NavigableMap<PlacementProjection.Position,PlacementProjection.EntityWinner> tiles,
   List<EntitySpawnIntent> spawns,List<PhysicsIntent> physics){
  boolean prepare=tiles!=null||spawns!=null||physics!=null;
  if(!prepare&&blocks==null)return;
  var counter=prepare?PREPARE_SHADOWS:BLOCK_SHADOWS;
  if(!Boolean.getBoolean("pnxterra.fixture.targetProjectionPlanShadow")||counter.get()>=128)return;
  if(!digest.equals(PlacementDigest.compute(records,target))
    ||blocks!=null&&!blocks.equals(PlacementProjection.resolve(records,target))
    ||tiles!=null&&!tiles.equals(PlacementProjection.resolveBlockEntities(records,target))
    ||spawns!=null&&!spawns.equals(PlacementProjection.resolveEntitySpawns(records,target))
    ||physics!=null&&!physics.equals(PlacementProjection.resolvePhysics(records,target)))
   throw new IllegalStateException("Target projection plan differs from exact old path "+target);
  long n=counter.incrementAndGet();if(n<=8||n==128)System.out.printf("P121_TARGET_PROJECTION_PLAN_SHADOW n=%d phase=%s%n",n,prepare?"prepare":"blocks");
 }
}
