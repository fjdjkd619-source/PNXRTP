package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;

public final class LiveShardBatchContracts{
 static final String W="world|999|dimension=0";
 static final ChunkPos A=new ChunkPos(0,0);
 static final UUID UUID1=new UUID(42,17);
 static String hash(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 static String sha(Path p)throws Exception{var d=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}return HexFormat.of().formatHex(d.digest());}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static PlacementRecord row(int i,int value,UUID actor){
  var key=new PlacementKey(W,999,A,"batch","root",0,64,0,0,i);
  var writes=List.of(new BlockWrite(0,64+(i%40),0,0,new byte[]{(byte)value}),new BlockWrite(16,65+(i%40),0,1,new byte[]{(byte)(value+1)}),new BlockWrite(-1,66,0,0,new byte[]{1}));
  var entities=actor==null?List.<EntitySpawnIntent>of():List.of(new EntitySpawnIntent(actor,"minecraft:zombie",1.25,65.1,1,0,0,new byte[]{1,2}));
  return new PlacementRecord(key,writes,List.of(),List.of(),entities);
 }
 interface IO {void run()throws IOException;}
 static void refused(IO f)throws IOException{try{f.run();throw new AssertionError("Accepted conflicting group");}catch(IOException expected){}}
 public static void main(String[] args)throws Exception{
  var root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();
  var ident=new GenerationPolicyReceipt.Identity(hash(W),hash("pack"),hash("addons"),hash("config"),hash("engine"));
  var wal=root.resolve(ident.worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(wal,ident,true);
  long ns=System.nanoTime();String live;
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,ident)){
   must(j.appendAnchorStarted(W,A)==1,"start");
   for(int g=0;g<16;g++){
    var list=new ArrayList<PlacementRecord>();for(int i=g*32;i<(g+1)*32;i++)list.add(row(i,i,i==0?UUID1:null));
    var seq=j.appendPlacementGroupForTest(list);
    must(seq.size()==32&&seq.getFirst()==2+g*32L&&seq.getLast()==33+g*32L,"ordered group");
   }
   String before=sha(wal);must(j.appendPlacementGroupForTest(List.of(row(0,0,UUID1),row(511,511,null))).equals(List.of(2L,513L)),"duplicate exact");
   refused(()->j.appendPlacementGroupForTest(List.of(row(0,7,UUID1))));
   refused(()->j.appendPlacementGroupForTest(List.of(row(512,512,UUID1))));
   must(before.equals(sha(wal)),"pre-force conflict modified authority");
   for(var target:List.of(A,new ChunkPos(1,0),new ChunkPos(-1,0)))must(j.placementsFor(target).size()==512,"target fanout");
   must(j.appendAnchorCompleted(W,A)==514,"finish");
   live=sha(wal);
  }
  long liveMillis=(System.nanoTime()-ns)/1000000;
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,ident)){
   must(j.lastSequence()==514&&j.placementsFor(A).size()==512,"cold");
   must(sha(wal).equals(live),"cold authority");
   j.compact();
   must(j.placementsFor(new ChunkPos(-1,0)).size()==512,"compact target");
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,ident)){
   must(j.lastSequence()==514&&j.placementsFor(A).size()==512,"compact cold");
  }
  System.out.printf("LIVE_SHARD_BATCH_PASS frames514 placements512 cross-target3 duplicate/conflict/actor/cold/compact PASS liveMillis=%d WAL_SHA=%s CHECKPOINT_SHA=%s%n",liveMillis,live,sha(Path.of(wal+".checkpoint")));
 }
}
