package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.io.*;
/** Rebuild the ordinary authoritative journal indexes on an explicitly new copy. */
public final class FullDerivedIndexNativeReferenceWitness {
    private static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());}
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("stopped WAL exactSha freshDir");Path src=Path.of(args[0]).toRealPath(),out=Path.of(args[2]).toAbsolutePath();if(!sha(src).equals(args[1]))throw new IOException("source SHA differs");Files.createDirectory(out);Path copy=out.resolve("fixture.wal");Files.copy(src,copy);
        long t=System.nanoTime();try(var p=new PlacementJournal(copy)){System.out.println("NATIVE_REFERENCE_READY millis="+(System.nanoTime()-t)/1000000+" "+p.stats());}
        if(!sha(src).equals(args[1])||!sha(copy).equals(args[1]))throw new IOException("WAL changed during native reference recovery");System.out.println("NATIVE_REFERENCE_WAL_UNCHANGED");
    }
}
