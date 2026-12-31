package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;
public final class DurableLocatorContracts {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static byte[] frame(long seq,PlacementRecord record)throws IOException{
  byte[] p=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(seq,record));var c=new CRC32C();c.update(p);
  return ByteBuffer.allocate(p.length+12).putInt(0x50584a31).putInt(p.length).put(p).putInt((int)c.getValue()).array();
 }
 public static void main(String[]args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0]));String world="test|77|dimension=0";
  var key=new PlacementKey(world,77,new ChunkPos(-1,0),"feature","structure",-1,66,0,0,0);
  var first=new PlacementRecord(key,List.of(new BlockWrite(-1,66,0,0,new byte[]{1,2,3})));
  var changed=new PlacementRecord(key,List.of(new BlockWrite(-1,66,0,0,new byte[]{1,2,4})));
  byte[] a=frame(1,first),b=frame(2,first),c=frame(2,changed);
  for(boolean conflict:new boolean[]{false,true}){
   Path out=Files.createDirectory(root.resolve("conflict-"+conflict)),wal=out.resolve("source.wal");try(var w=Files.newOutputStream(wal)){w.write(a);w.write(conflict?c:b);}
   var seal=SealedRegionalWal.copyStoppedWal(wal,out.resolve("sealed"),world);
   try{
    var built=DurablePlacementLocator.build(out.resolve("sealed"),seal,out.resolve("catalog"),world);
    must(!conflict&&built.trust().count()==1,"conflicting duplicate must refuse");
    var open=DurablePlacementLocator.open(out.resolve("catalog"),built.trust());
    var reader=new DurablePlacementLocator.Reader(out.resolve("sealed"),out.resolve("catalog"),open);
    var found=reader.get(key.stableId());must(found.location().sequence()==1&&Arrays.equals(found.frame(),a),"earliest exact native placement identity");
   }catch(IOException e){must(conflict,"equal duplicate refused: "+e);System.out.println("REFUSED "+e.getMessage());}
  }
  System.out.println("DURABLE_LOCATOR_DUPLICATE_CONTRACT_PASS equal duplicate retains earliest and conflicting same key refused");
 }
}
