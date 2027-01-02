package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.lang.reflect.*;
import java.nio.*;
import java.nio.charset.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Compare exact frozen/overlay private decoder against strict original grammar. */
public final class AsciiKeyContracts745 {
    private static Method method;
    private static int cases;
    record Outcome(String value,String type,String message,String causeType,String causeMessage) {}
    static String reference(byte[] bytes)throws IOException{
        try{return StandardCharsets.UTF_8.newDecoder()
            .onMalformedInput(CodingErrorAction.REPORT)
            .onUnmappableCharacter(CodingErrorAction.REPORT)
            .decode(ByteBuffer.wrap(bytes)).toString();}
        catch(CharacterCodingException e){throw new IOException("Invalid UTF-8 key in journal shard",e);}
    }
    static Outcome failure(Throwable e){Throwable cause=e.getCause();return new Outcome(null,e.getClass().getName(),e.getMessage(),cause==null?null:cause.getClass().getName(),cause==null?null:cause.getMessage());}
    static Outcome expected(byte[] bytes){
        try{return new Outcome(reference(bytes),null,null,null,null);}
        catch(Throwable e){return failure(e);}
    }
    static Outcome actual(byte[] bytes)throws Exception{
        try{return new Outcome((String)method.invoke(null,(Object)bytes),null,null,null,null);}
        catch(InvocationTargetException e){return failure(e.getCause());}
    }
    static void req(boolean value,String what){if(!value)throw new AssertionError(what);}
    static void check(byte[] bytes)throws Exception{
        Outcome want=expected(bytes),got=actual(bytes);
        req(want.equals(got),"exact decoder disagreement "+cases+" expected="+want+" got="+got);
        cases++;
        if(bytes!=null&&bytes.length>0&&got.type()==null){
            // Input must not be retained by immutable returned key.
            bytes[0]^=127;
            req(want.value().equals(got.value()),"immutable key changed after caller write");
        }
    }
    static void decoder()throws Exception{
        method=JournalShardedIndex.class.getDeclaredMethod("decodeKey",byte[].class);method.setAccessible(true);
        check(null);check(new byte[0]);
        for(int a=0;a<256;a++)check(new byte[]{(byte)a});
        for(int a=0;a<256;a++)for(int b=0;b<256;b++)check(new byte[]{(byte)a,(byte)b});
        // Whole alphabet including NUL, DEL, controls and prefix comparisons.
        byte[] all=new byte[128];for(int i=0;i<all.length;i++)all[i]=(byte)i;
        check(all.clone());
        byte[] longAscii=new byte[4096];for(int i=0;i<longAscii.length;i++)longAscii[i]=(byte)(i&127);
        check(longAscii);
        String[] casesText={"ASCII","a\0b","\u007f","русский","árbol","A\u0301","中文","\u00ff","\u0000\u00e9","\ud83c\udf31","\udbff\udfff","\ufffd","\u07ff","\u0800","\uffff"};
        for(String text:casesText)check(text.getBytes(StandardCharsets.UTF_8));
        byte[][] malformed={{(byte)0xc0,(byte)0x80},{(byte)0xe0,(byte)0x80,(byte)0x80},{(byte)0xed,(byte)0xa0,(byte)0x80},{(byte)0xf4,(byte)0x90,(byte)0x80,(byte)0x80},{(byte)0xf0,(byte)0x9f,(byte)0x8c},{(byte)0xff,0},{65,(byte)0x80,66},{(byte)0xc2},{(byte)0xc2,65}};
        for(byte[] b:malformed)check(b.clone());
        Random r=new Random(745);
        for(int n=0;n<2048;n++){
            byte[] b=new byte[r.nextInt(257)];r.nextBytes(b);check(b);
            b=new byte[r.nextInt(257)];r.nextBytes(b);for(int i=0;i<b.length;i++)b[i]&=127;check(b);
            StringBuilder sb=new StringBuilder();for(int i=0,k=r.nextInt(64);i<k;i++){int cp;do{cp=r.nextInt(0x110000);}while(cp>=0xd800&&cp<=0xdfff);sb.appendCodePoint(cp);}
            check(sb.toString().getBytes(StandardCharsets.UTF_8));
        }
        System.out.println("CONTRACT decoder-exact cases="+cases+" all-single-and-two-byte=true full-ascii=true strict-high-bit=true immutable=true");
    }
    static void mutations()throws Exception{
        Path root=Files.createTempDirectory("stage745-native-shard-").toRealPath();
        // Match normal journal lifecycle: register this JVM's sole disposable canonical root.
        JournalCommittedDiskUsage.registerRoot(root);
        try(var idx=new JournalShardedIndex(root.resolve("index"))){
            String family="placements",a="key-\u0000\u007f",b="key-\u00e9-\ud83c\udf31";
            byte[] x={7,1},y={3,4,5};
            idx.put(family,a,x);idx.put(family,b,y);
            req(Arrays.equals(x,idx.get(family,a))&&Arrays.equals(y,idx.get(family,b)),"native ASCII/control and UTF key writes");
            req(!idx.putIfAbsent(family,a,new byte[]{9}),"native existing key collision semantics");
            idx.preflightBatch(List.of(new JournalShardedIndex.Mutation(family,a,new byte[]{2,3},false)));
            req(Arrays.equals(x,idx.get(family,a)),"preflight cannot publish");
            idx.put(family,a,new byte[]{2,3});
            req(Arrays.equals(new byte[]{2,3},idx.get(family,a))&&Arrays.equals(y,idx.get(family,b)),"native publish and fresh exact read");
            byte[] value=idx.get(family,a);value[0]=0;
            req(Arrays.equals(new byte[]{2,3},idx.get(family,a)),"native returned value copy");
            System.out.println("CONTRACT native-mutation-and-read exact");
        }finally{
            try(var walk=Files.walk(root)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
    }
    public static void main(String[] args)throws Exception{
        decoder();mutations();System.out.println("CONTRACT PASS");
    }
}
