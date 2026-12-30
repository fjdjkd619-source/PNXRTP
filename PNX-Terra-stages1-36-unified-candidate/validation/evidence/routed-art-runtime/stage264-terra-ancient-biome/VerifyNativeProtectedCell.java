package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.CRC32C;
public final class VerifyNativeProtectedCell {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String hash(Path p)throws Exception{try(var in=Files.newInputStream(p)){return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(in.readAllBytes()));}}
 static String id(byte[] raw)throws IOException{try(var i=new DataInputStream(new ByteArrayInputStream(raw))){must(i.readUnsignedByte()==1,"state version");return i.readUTF();}}
 public static void main(String[] args)throws Exception{
  Path wal=Path.of(args[0]);int x=Integer.parseInt(args[1]),y=Integer.parseInt(args[2]),z=Integer.parseInt(args[3]);var target=new ChunkPos(x>>4,z>>4);String before=hash(wal);
  Path cp=wal.resolveSibling(wal.getFileName()+".checkpoint");String cpBefore=Files.exists(cp)?hash(cp):"-";long[] count={0,0,0};
  java.util.function.Consumer<JournalEvent> scan=event->{count[0]++;if(event instanceof JournalEvent.ChunkApplied a&&a.target().equals(target)){count[2]++;System.out.println("TARGET_ACK "+a.target()+" "+a.digest());}
   if(event instanceof JournalEvent.PlacementCommitted c){var r=c.record();if(r.targetChunks().contains(target))for(var w:r.writes())if(w.x()==x&&w.y()==y&&w.z()==z){count[1]++;try{System.out.printf("NATIVE_CELL_TERRA_INTENT feature=%s root=%s layer=%d state=%s sequence=%d%n",r.key().featureId(),r.key().structureId(),w.layer(),id(w.canonicalState()),c.sequence());}catch(Exception e){throw new IllegalStateException(e);}}}};
  long seq=Files.exists(cp)?JournalCheckpoint.readEach(cp,scan::accept):0;var crc=new CRC32C();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024,"length");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt(),"CRC");must(b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"sequence");scan.accept(PlacementJournal.decode(b));}}
  must(before.equals(hash(wal))&&cpBefore.equals(Files.exists(cp)?hash(cp):"-"),"authority modified");System.out.printf("NATIVE_CELL_WAL_SCAN frames=%d competingWrites=%d targetACK=%d authorityUnchanged=true%n",count[0],count[1],count[2]);
 }
}
