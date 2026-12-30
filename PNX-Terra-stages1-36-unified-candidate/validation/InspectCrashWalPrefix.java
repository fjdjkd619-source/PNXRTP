import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.HexFormat;
import java.util.zip.CRC32C;

/** Read-only CRC/sequence scanner for a stopped v4 experimental WAL, including torn tail. */
public final class InspectCrashWalPrefix {
    public static void main(String[] args)throws Exception{
        Path wal=Path.of(args[0]);long total=Files.size(wal),prefix=0,seq=0;long[] counts=new long[5];var digest=MessageDigest.getInstance("SHA-256");
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
            while(prefix<total){
                byte[] header=in.readNBytes(8);if(header.length<8)break;
                var h=new DataInputStream(new ByteArrayInputStream(header));int magic=h.readInt(),n=h.readInt();
                if(magic!=0x50584a31||n<10||n>64*1024*1024)throw new IOException("invalid complete header at "+prefix);
                if(total-prefix<12L+n)break;
                byte[] payload=in.readNBytes(n),tail=in.readNBytes(4);if(payload.length!=n||tail.length!=4)throw new IOException("file changed during stopped read");
                var crc=new CRC32C();crc.update(payload);if((int)crc.getValue()!=java.nio.ByteBuffer.wrap(tail).getInt())throw new IOException("complete CRC mismatch at "+prefix);
                var b=java.nio.ByteBuffer.wrap(payload);int version=b.get()&255,type=b.get()&255;long sequence=b.getLong();
                if(version!=4||type<1||type>4||sequence!=++seq)throw new IOException("invalid v4 type/sequence");
                counts[type]++;digest.update(header);digest.update(payload);digest.update(tail);prefix+=12L+n;
            }
        }
        System.out.printf("valid_prefix_bytes=%d%nraw_bytes=%d%ntorn_tail_bytes=%d%nframes=%d%nplacements=%d%ncompleted=%d%nstarted=%d%nacks=%d%nvalid_prefix_sha256=%s%n",prefix,total,total-prefix,seq,counts[1],counts[2],counts[3],counts[4],HexFormat.of().formatHex(digest.digest()));
    }
}
