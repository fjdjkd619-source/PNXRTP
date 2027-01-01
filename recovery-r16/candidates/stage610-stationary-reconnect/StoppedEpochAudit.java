package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.channels.*;import java.nio.file.*;import java.util.*;
/** Independently inspect the stopped selected CURRENT/root/page chain and each exact raw WAL.
 * No repair, writes, or generation; only the existing lock is acquired exclusively. */
public final class StoppedEpochAudit {
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static String rel(Path top,Path file){return top.relativize(file).toString();}
 static void exactAck(Path path,long first,long expectedLast,long expectedBytes,String world)throws IOException{
  long last=first-1,bytes=0;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)))){
   for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,last+1,world))!=null;){
    byte[] raw=frame.raw();last=frame.seq();bytes+=raw.length;
    // Pinned v4 header, type 4 is native CHUNK_APPLIED; next already
    // validated native decode, CRC32C, world and contiguous sequence.
    if(raw[9]==4){
     var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));
     req(event instanceof JournalEvent.ChunkApplied,"ACK event type");
     var ack=(JournalEvent.ChunkApplied)event;
     req(ack.sequence()==last&&world.equals(ack.worldKey())&&ack.digest().matches("[0-9a-f]{64}"),"ACK event identity");
     System.out.printf("ACK_TARGET\t%s\t%d\t%d\t%d\t%s%n",world,ack.target().x(),ack.target().z(),last,ack.digest());
    }
   }
  }
  req(last==expectedLast&&bytes==expectedBytes&&bytes==Files.size(path),"ACK scan coverage");
 }
 public static void main(String[] args)throws Exception{
  Path top=Path.of(args[0]).toRealPath();List<Path> dirs;
  try(var walk=Files.walk(top)){dirs=walk.filter(p->p.getFileName().toString().endsWith(".wal.epochs")).sorted().toList();}
  req(dirs.size()==1,"single fixture authority root required");
  for(Path dir:dirs){
   req(Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS),"epoch directory type");
   Path lockPath=dir.resolve("authority.lock");req(Files.isRegularFile(lockPath,LinkOption.NOFOLLOW_LINKS),"existing authority lock");
   try(var channel=FileChannel.open(lockPath,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);var lock=channel.tryLock()){
    req(lock!=null&&lock.isValid(),"exclusive stopped authority required");
    String world,receipt;try(var in=IncrementalEpoch.decode(dir.resolve("CURRENT"),IncrementalEpoch.PTR,IncrementalEpoch.MAX_POINTER,null)){world=in.readUTF();receipt=in.readUTF();}
    var current=IncrementalEpoch.readPointer(dir,world,receipt);var root=IncrementalEpoch.readRoot(dir,current);
    Set<String> selected=new HashSet<>();long next=1,bytes=0;
    for(var ref:root.pages())for(var seg:IncrementalEpoch.readPage(dir,ref)){
     req(selected.add(seg.file())&&seg.first()==next&&!seg.file().equals(current.active()),"duplicate/noncontiguous sealed authority");
     Path p=dir.resolve(seg.file());req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==seg.bytes()&&SealedRegionalWal.sha(p).equals(seg.sha()),"sealed WAL SHA/size");
     exactAck(p,seg.first(),seg.last(),seg.bytes(),world);
     next=Math.addExact(seg.last(),1);bytes=Math.addExact(bytes,seg.bytes());
     System.out.printf("SEALED\t%s\t%d\t%d\t%d\t%s%n",rel(top,p),seg.first(),seg.last(),seg.bytes(),seg.sha());
     for(String suffix:List.of(".indexes",".scratch")){
      Path derived=Path.of(p+suffix);
      if(Files.exists(derived,LinkOption.NOFOLLOW_LINKS))System.out.println("SEALED_DERIVED\t"+rel(top,derived));
     }
    }
    req(next-1==current.sealedFrames()&&bytes==current.sealedBytes(),"selected root coverage");
    Path active=dir.resolve(current.active());var scan=IncrementalEpoch.scan(active,next,world,-1);
    req(scan.last()>=current.sealedFrames()&&scan.bytes()<=IncrementalEpoch.MAX_TAIL&&selected.add(current.active()),"exact active WAL");
    exactAck(active,next,scan.last(),scan.bytes(),world);
    System.out.printf("ACTIVE\t%s\t%d\t%d\t%d\t%s%n",rel(top,active),next,scan.last(),scan.bytes(),SealedRegionalWal.sha(active));
    try(var files=Files.list(dir)){for(Path p:files.toList())if(p.getFileName().toString().endsWith(".wal")){
     req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected WAL type");
     req(Files.size(p)==0||selected.contains(p.getFileName().toString()),"unselected nonempty WAL");
    }}
   }
  }
  System.out.printf("P121_STOPPED_EPOCH_AUDIT_PASS roots=%d%n",dirs.size());
 }
}
