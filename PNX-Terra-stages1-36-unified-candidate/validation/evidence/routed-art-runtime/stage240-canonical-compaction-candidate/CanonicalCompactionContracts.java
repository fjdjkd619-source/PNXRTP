package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.CRC32C;
public final class CanonicalCompactionContracts {
 static final String WORLD="world|42|dimension=0";static final ChunkPos TARGET=new ChunkPos(0,0);
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String hash(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 static PlacementRecord record(long ordinal,int value){return new PlacementRecord(new PlacementKey(WORLD,42,TARGET,"test","canonical",0,70,0,0,ordinal),List.of(new BlockWrite(0,70+(int)ordinal,0,0,new byte[]{(byte)value})));}
 static JournalEventSpool spool(PlacementJournal j)throws Exception{var f=PlacementJournal.class.getDeclaredField("history");f.setAccessible(true);return (JournalEventSpool)f.get(j);}
 static boolean dirty(PlacementJournal j)throws Exception{var f=PlacementJournal.class.getDeclaredField("historyNeedsIdentityDedup");f.setAccessible(true);return f.getBoolean(j);}
 static void compareExternal(PlacementJournal j,Path dir,Path checkpoint,boolean expectedFast)throws Exception{
  var old=spool(j);var ref=dir.resolve("external-"+j.lastSequence()+".checkpoint");
  try(var sorted=JournalEventExternalCompactor.compact(old,dir,dir.resolve("external-"+j.lastSequence()+".spool"));var prepared=JournalCheckpoint.prepareCompressedPayload(ref,j.lastSequence(),sorted)){prepared.publish();}
  j.compact();must(expectedFast==(old==spool(j)),"incorrect maintenance route");must(!dirty(j),"canonicality flag not cleared");
  must(Arrays.equals(Files.readAllBytes(ref),Files.readAllBytes(checkpoint)),"checkpoint differs from full sort");
  Files.delete(ref);System.out.println("EXTERNAL_CHECKPOINT_BYTE_EXACT watermark="+j.lastSequence()+" fast="+expectedFast);
 }
 static void rawAppend(Path wal,JournalEvent e)throws Exception{
  byte[] b=PlacementJournal.encodeCurrentEvent(e);var crc=new CRC32C();crc.update(b);try(var out=new DataOutputStream(Files.newOutputStream(wal,StandardOpenOption.APPEND))){out.writeInt(0x50584A31);out.writeInt(b.length);out.write(b);out.writeInt((int)crc.getValue());}
 }
 public static void main(String[] args)throws Exception{
  Path dir=Files.createDirectory(Path.of(args[0])).toAbsolutePath();var id=new GenerationPolicyReceipt.Identity(hash(WORLD),hash("pack"),hash("addons"),hash("config"),hash("engine"));
  Path wal=dir.resolve(id.worldKeySha256()+".pnxterra.wal"),cp=Path.of(wal+".checkpoint");
  GenerationPolicyReceipt.bind(wal,id,true);
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   j.appendAnchorStarted(WORLD,TARGET);j.appendPlacement(record(0,1));j.appendAnchorCompleted(WORLD,TARGET);
   j.appendChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET));
   must(!dirty(j),"unique live history");compareExternal(j,dir,cp,true);must(Files.size(wal)==0,"WAL must rotate");
   // Use a different active target projection to exercise a repeated ACK.
   j.appendPlacement(record(1,2));j.appendChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET));
   must(dirty(j),"changed ACK must require identity dedup");compareExternal(j,dir,cp,false);
  }
  long watermark;try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   must(!dirty(j),"sorted checkpoint replay canonical");watermark=j.lastSequence();must(j.placementsFor(TARGET).size()==2,"recovered placement data");
  }
  // Inject a valid exact duplicate identity into a disposable WAL directly;
  // ordered CRC-valid input must select conservative external sort after recovery.
  rawAppend(wal,new JournalEvent.PlacementCommitted(watermark+1,record(0,1)));
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   must(dirty(j),"duplicate recovered placement must require external sort");compareExternal(j,dir,cp,false);
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   must(!dirty(j)&&j.placementsFor(TARGET).size()==2,"post-fallback exact recovery");
   compareExternal(j,dir,cp,true);
  }
  System.out.println("CANONICAL_COMPACTION_CONTRACTS_PASS live unique, changed ACK fallback, duplicate WAL fallback, repeated cold readback and byte-exact external oracle");
 }
}
