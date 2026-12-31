package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;
public final class DurablePlacementLocatorWitness {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected refusal");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static byte[] resequence(byte[] original,long sequence){
  byte[] f=original.clone();ByteBuffer.wrap(f).putLong(10,sequence);var crc=new CRC32C();crc.update(f,8,f.length-12);ByteBuffer.wrap(f).putInt(f.length-4,(int)crc.getValue());return f;
 }
 static void duplicate(Path root,String world,String id,byte[] sample)throws IOException{
  Files.createDirectory(root);Path wal=root.resolve("duplicate.wal");byte[] first=resequence(sample,1),second=resequence(sample,2);
  try(var out=Files.newOutputStream(wal)){out.write(first);out.write(second);}
  var seal=SealedRegionalWal.copyStoppedWal(wal,root.resolve("sealed"),world);
  var built=DurablePlacementLocator.build(root.resolve("sealed"),seal,root.resolve("catalog"),world);
  must(built.trust().count()==1,"duplicate stable identity not deduplicated");
  var reader=new DurablePlacementLocator.Reader(root.resolve("sealed"),root.resolve("catalog"),DurablePlacementLocator.open(root.resolve("catalog"),built.trust()));
  var located=reader.get(id);must(located.location().sequence()==1&&Arrays.equals(located.frame(),first),"duplicate must preserve first authoritative placement");
  System.out.println("DURABLE_PLACEMENT_DUPLICATE_PASS earliest exact native frame retained");
 }
 public static void main(String[]args)throws Exception{
  Path wal=Path.of(args[0]),idx=Path.of(args[1]),root=Files.createDirectory(Path.of(args[2]));String world=args[3],sha=SealedRegionalWal.sha(wal);
  var seal=SealedRegionalWal.copyStoppedWal(wal,root.resolve("sealed"),world);var built=DurablePlacementLocator.build(root.resolve("sealed"),seal,root.resolve("catalog"),world);
  long start=System.nanoTime();var opened=DurablePlacementLocator.open(root.resolve("catalog"),built.trust());double rootMs=(System.nanoTime()-start)/1e6;
  var reader=new DurablePlacementLocator.Reader(root.resolve("sealed"),root.resolve("catalog"),opened);var selected=new HashSet<>(built.samples());var exact=new HashMap<String,byte[]>();
  long sequence=0,placements=0;
  try(var authority=FileChannel.open(wal,StandardOpenOption.READ,StandardOpenOption.WRITE);var lock=authority.tryLock()){
   must(lock!=null&&lock.isValid()&&!lock.isShared(),"source lock");
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
    for(var frame=SealedRegionalWal.next(in,1,world);frame!=null;frame=SealedRegionalWal.next(in,sequence+1,world)){
      sequence++;byte[] f=frame.raw();if(f[9]!=1)continue;placements++;
      int len=ByteBuffer.wrap(f,4,4).getInt();var p=(JournalEvent.PlacementCommitted)PlacementJournal.decode(Arrays.copyOfRange(f,8,len+8));String id=p.record().key().stableId();
      if(selected.contains(id))exact.putIfAbsent(id,f);
    }
   }
   must(sequence==seal.frames()&&selected.size()==exact.size()&&placements>=built.trust().count(),"native exact placement coverage");
   int n=0;for(String id:built.samples()){
    var found=reader.get(id);must(found!=null&&Arrays.equals(found.frame(),exact.get(id)),"native frame bytes differ");
    byte[] locator=NativeShardCatalog.getDirectReadOnly(idx,"placements",id);must(locator!=null&&locator.length==32,"native ephemeral location missing");
    ByteBuffer location=ByteBuffer.wrap(locator);long generation=location.getLong(),offset=location.getLong();int len=location.getInt(),crc=location.getInt();long seq=location.getLong();
    byte[] f=found.frame();var expected=new CRC32C();expected.update(f,9,f.length-13);
    must(generation>0&&offset>=0&&seq==found.location().sequence()&&len==f.length-13&&crc==(int)expected.getValue(),"native spool pointer disagrees with durable replacement");n++;
    must(Arrays.equals(reader.get(id).frame(),f),"second exact locator read");
   }
   must(reader.get("0".repeat(64))==null,"unknown stable identity");
   duplicate(root.resolve("duplicate-proof"),world,built.samples().getFirst(),exact.get(built.samples().getFirst()));
   refuse(()->DurablePlacementLocator.open(root.resolve("catalog"),new DurablePlacementLocator.Trust("0".repeat(64),seal,world,built.trust().count())));
   var first=DurablePlacementLocator.lookup(root.resolve("catalog"),opened,built.samples().getFirst());
   var p=SealedRegionalWal.segmentPath(root.resolve("sealed"),first.segment());
   try(var ch=FileChannel.open(p,StandardOpenOption.WRITE)){ch.write(ByteBuffer.wrap(new byte[]{0}),0);}
   refuse(()->new DurablePlacementLocator.Reader(root.resolve("sealed"),root.resolve("catalog"),opened).get(first.id()));
   must(SealedRegionalWal.sha(wal).equals(sha),"native authority changed");
   System.out.printf(Locale.ROOT,"DURABLE_PLACEMENT_LOCATOR_PASS frames=%d placementEvents=%d unique=%d samples=%d rootBytes=%d rootOpenMs=%.3f segmentLoads=%d cacheHits=%d exactRequests=%d sourceSHA=%s nativeSpoolLocationMatch=true%n",sequence,placements,built.trust().count(),n,Files.size(root.resolve("catalog/root.bin")),rootMs,reader.loads(),reader.hits(),reader.requests(),sha);
  }
 }
}
