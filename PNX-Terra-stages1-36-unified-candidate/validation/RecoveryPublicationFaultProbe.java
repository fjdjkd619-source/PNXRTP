package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
/** Exercises IOException propagation adjacent to real force/rename operations. Does not simulate faulty hardware. */
public class RecoveryPublicationFaultProbe {
 public static void main(String[] args)throws Exception{
    if(args.length!=2)throw new IllegalArgumentException("separately verified stopped WAL, NEW fixture root");
    Path dir=Files.createDirectory(Path.of(args[1])).toRealPath(),wal=dir.resolve("fixture.pnxterra.wal");
    try(var input=new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(args[0]))));
        var out=new DataOutputStream(Files.newOutputStream(wal,StandardOpenOption.CREATE_NEW))){
      for(int i=1;i<=128;i++){
        int magic=input.readInt(),n=input.readInt();if(magic!=0x50584a31||n<10||n>65536)throw new AssertionError("unexpected source frame "+i);
        byte[] bytes=new byte[n];input.readFully(bytes);var header=java.nio.ByteBuffer.wrap(bytes);
        if(header.get()!=4||header.getLong(2)!=i)throw new AssertionError("wrong version or sequence");
        int checksum=input.readInt();var crc=new CRC32C();crc.update(bytes);
        if(checksum!=(int)crc.getValue())throw new AssertionError("bad source crc");
        out.writeInt(magic);out.writeInt(n);out.write(bytes);out.writeInt(checksum);
      }
    }
    byte[] initial=Files.readAllBytes(wal);
    var phases=List.of("shard-force","shard-directory-force","family-directory-force","staging-root-force","atomic-move","index-container-force","journal-parent-force","ready-open","final-reconcile");
    for(String step:phases){
      boolean[] reached={false};
      try(var ignored=new PlacementJournal(wal,true,(barrier,path)->{
        if(step.equals(barrier)){reached[0]=true;throw new IOException("injected "+step);}
      })){throw new AssertionError("failed-open journal returned: "+step);}
      catch(IOException e){if(!reached[0]||!e.getMessage().equals("injected "+step))throw e;}
      boolean ready=Files.exists(dir.resolve("fixture.pnxterra.wal.indexes/.ready"),LinkOption.NOFOLLOW_LINKS);
      if(ready!=(phases.indexOf(step)>phases.indexOf("atomic-move")))throw new AssertionError("published too early/late at "+step);
      if(!Arrays.equals(initial,Files.readAllBytes(wal)))throw new AssertionError("WAL changed on failed "+step);
      // Same process, same root and same path. Verifies process lock released, old derived tree
      // actually discarded, repeated reservations do not block healthy reopen.
      try(var recovered=new PlacementJournal(wal,false)){
        if(recovered.stats().lastSequence()!=128||recovered.stats().eventCount()!=128||Files.exists(dir.resolve("fixture.pnxterra.wal.indexes/.ready")))throw new AssertionError(step);
      }
      if(!Arrays.equals(initial,Files.readAllBytes(wal)))throw new AssertionError("WAL changed on recovery");
      System.out.println("PASS "+step+" rejected without returning a journal, 128/128 recovered, WAL unchanged");
    }
 }
}
