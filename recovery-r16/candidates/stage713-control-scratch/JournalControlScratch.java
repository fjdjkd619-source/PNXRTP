package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.nio.file.*;
import java.util.Arrays;
import java.util.concurrent.atomic.AtomicLong;

/** Reuse only bounded empty scratch; never retain membership, control text, quota,
 * parsed number or available headroom. Every read opens its original Path and
 * consumes EOF with the same bound, short-read and stalled-read checks. */
final class JournalControlScratch {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.heap.controlScratch713");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.heap.controlScratchTrace713");
    private static final ThreadLocal<Scratch> LOCAL=ThreadLocal.withInitial(Scratch::new);
    private static final AtomicLong SHORT=new AtomicLong(),LONG=new AtomicLong(),REENTRANT=new AtomicLong();
    private JournalControlScratch(){}
    private static final class Scratch {
        final byte[] bytes=new byte[128];
        final char[] chars=new char[128];
        final ByteBuffer in=ByteBuffer.wrap(bytes);
        final CharBuffer out=CharBuffer.wrap(chars);
        final CharsetDecoder decoder=StandardCharsets.UTF_8.newDecoder();
        boolean busy;
        void clear(){
            // No old proc/cgroup contents survive a read, successful or failed.
            Arrays.fill(bytes,(byte)0);Arrays.fill(chars,'\0');
            in.clear();out.clear();decoder.reset();busy=false;
        }
    }
    static String read(Path path)throws IOException{return read0(path,null);}
    /** Test seam uses the exact same loop, including close and reentrancy. */
    static String readStreamForTest(Path path,InputStream input)throws IOException{
        return read0(path,java.util.Objects.requireNonNull(input));
    }
    private static String read0(Path path,InputStream provided)throws IOException{
        Scratch s=LOCAL.get();
        if(s.busy){
            if(TRACE)REENTRANT.incrementAndGet();
            return original(path,provided);
        }
        s.busy=true;
        try{
            byte[] bytes=s.bytes;int used=0;
            try(InputStream input=provided==null?Files.newInputStream(path):provided){
                while(true){
                    if(used==bytes.length){
                        if(used>=65536)throw new IOException("Oversized cgroup control: "+path);
                        bytes=Arrays.copyOf(bytes,used*2);
                    }
                    int n=input.read(bytes,used,bytes.length-used);
                    if(n<0)break;
                    if(n==0)throw new IOException("Stalled cgroup read: "+path);
                    used+=n;
                }
            }
            if(bytes!=s.bytes){
                String result=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes,0,used)).toString();
                if(TRACE)LONG.incrementAndGet();
                return result;
            }
            // UTF-8 produces at most one UTF-16 code unit per input byte (a
            // supplementary code point produces two units from four bytes).
            // Output capacity 128 therefore cannot overflow for this short path.
            s.in.clear();s.in.limit(used);s.out.clear();s.decoder.reset();
            CoderResult r=s.decoder.decode(s.in,s.out,true);
            if(r.isError())r.throwException();
            if(r.isOverflow())throw new AssertionError("bounded UTF8 output overflow");
            r=s.decoder.flush(s.out);
            if(r.isError())r.throwException();
            if(r.isOverflow())throw new AssertionError("bounded UTF8 flush overflow");
            String result=new String(s.chars,0,s.out.position()); // copies; no escaped scratch
            if(TRACE){
                long n=SHORT.incrementAndGet();
                if(n==1||(n&1023L)==0)System.out.println("P121_STAGE713_CONTROL shortReads="+n+" longReads="+LONG.get()+" reentrantReads="+REENTRANT.get());
            }
            return result;
        }finally{s.clear();}
    }
    // Same native original loop/decoder for a reentrant custom provider or input
    // stream. No shared scratch touched until the outer owner completes.
    private static String original(Path path,InputStream provided)throws IOException{
        byte[] bytes=new byte[128];int used=0;
        try(InputStream input=provided==null?Files.newInputStream(path):provided){
            while(true){
                if(used==bytes.length){
                    if(used>=65536)throw new IOException("Oversized cgroup control: "+path);
                    bytes=Arrays.copyOf(bytes,used*2);
                }
                int n=input.read(bytes,used,bytes.length-used);
                if(n<0)break;
                if(n==0)throw new IOException("Stalled cgroup read: "+path);
                used+=n;
            }
        }
        return StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes,0,used)).toString();
    }
}
