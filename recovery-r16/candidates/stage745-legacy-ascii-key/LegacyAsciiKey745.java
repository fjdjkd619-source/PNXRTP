package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;

/**
 * Exact seven-bit UTF-8 shortcut. No byte array escapes; String copies the
 * supplied array. Null or any sign bit set returns to the intact old decoder.
 * Default-off, candidate-only.
 */
final class LegacyAsciiKey745 {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.stage745.asciiKey");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.stage745.asciiKeyTrace");
    // Bounded diagnostics only: one successful path witness each on owner
    // main. Native analyzer checks the actual owner thread ID independently.
    private static volatile int reported;
    private LegacyAsciiKey745() {}
    static String tryAscii(byte[] bytes) {
        if (bytes==null) return null;
        for (byte b : bytes) if (b<0) return null;
        String result=new String(bytes,StandardCharsets.ISO_8859_1);
        if(TRACE) mark(1,"ascii");
        return result;
    }
    static void legacySuccess() {
        if(TRACE) mark(2,"legacy");
    }
    private static void mark(int bit,String path) {
        if ((reported&bit)!=0 || !Thread.currentThread().getName().equals("main")) return;
        synchronized(LegacyAsciiKey745.class){
            if((reported&bit)!=0)return;
            reported|=bit;
        }
        // One atomic line, no payload or key identity. Trace false is the
        // normal candidate mode; no per-call counter or retained key.
        System.out.println("P121_STAGE745_KEY_DECODE path="+path+" enabled="+ENABLED+" tid="+Thread.currentThread().threadId());
    }
}
