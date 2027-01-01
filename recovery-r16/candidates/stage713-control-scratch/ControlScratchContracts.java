package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.lang.management.ManagementFactory;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import com.sun.management.ThreadMXBean;

public final class ControlScratchContracts {
  static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
  static final Method READ;
  static {try{READ=JournalHeapBudget.class.getDeclaredMethod("readControl",Path.class);READ.setAccessible(true);}catch(Exception e){throw new ExceptionInInitializerError(e);}}
  static String read(Path p)throws Exception{
    try{return (String)READ.invoke(null,p);}catch(InvocationTargetException e){
      if(e.getCause() instanceof Exception x)throw x;
      throw new AssertionError(e.getCause());
    }
  }
  static String failure(Path p)throws Exception{
    try{read(p);throw new AssertionError("unexpected accepted "+p);}
    catch(IOException e){return e.getClass().getName()+":"+String.valueOf(e.getMessage()).replace(p.toString(),"<path>");}
  }
  static void pass(String name,Object witness){System.out.println("CONTRACT "+name+" "+witness);}
  public static void main(String[] args)throws Exception{
    Path root=Files.createTempDirectory("stage713-"),p=root.resolve("control");
    try{
      byte[][] good={new byte[0],"0::/delegated\n".getBytes(StandardCharsets.UTF_8),"max\n".getBytes(StandardCharsets.UTF_8),
        "世界😀\0é".getBytes(StandardCharsets.UTF_8),new byte[127],new byte[128],new byte[129],new byte[65535]};
      int k=0;
      for(byte[] b:good){
        Files.write(p,b);String first=read(p),expected=new String(b,StandardCharsets.UTF_8);
        req(first.equals(expected),"valid read equality");
        Files.writeString(p,"changed:"+k);
        req(read(p).equals("changed:"+k)&&first.equals(expected),"fresh value and no escaped buffer");
        pass("valid-"+k++,first.length());
      }
      byte[][] bad={{(byte)0x80},{(byte)0xc0,(byte)0xaf},{(byte)0xe2,(byte)0x82},{(byte)0xed,(byte)0xa0,(byte)0x80},new byte[65536],new byte[65537]};
      k=0;for(byte[] b:bad){
        Files.write(p,b);String f=failure(p);
        if(k<4)req(f.startsWith("java.nio.charset.MalformedInputException:"),"malformed input");
        else req(f.startsWith("java.io.IOException:Oversized cgroup control:"),"oversize");
        Files.writeString(p,"recovered");req(read(p).equals("recovered"),"decoder reset after failure");
        pass("invalid-"+k++,f);
      }
      Files.delete(p);pass("missing",failure(p));
      // Actual native public test seam: finite ancestor and child, fresh limits and
      // current usage on every call; missing pair skipped, partial pair fails.
      Path m=root.resolve("cg"),child=m.resolve("a"),leaf=child.resolve("b");Files.createDirectories(leaf);
      Files.writeString(m.resolve("memory.max"),"1000\n");Files.writeString(m.resolve("memory.current"),"400\n");
      Files.writeString(child.resolve("memory.max"),"500\n");Files.writeString(child.resolve("memory.current"),"450\n");
      req(JournalHeapBudget.v2AvailableBytes(m,"a/b")==50,"finite child");
      Files.writeString(child.resolve("memory.current"),"100\n");
      req(JournalHeapBudget.v2AvailableBytes(m,"a/b")==400,"fresh child usage");
      Files.writeString(m.resolve("memory.current"),"900\n");
      req(JournalHeapBudget.v2AvailableBytes(m,"a/b")==100,"fresh ancestor usage");
      Files.writeString(leaf.resolve("memory.max"),"10\n");
      try{JournalHeapBudget.v2AvailableBytes(m,"a/b");throw new AssertionError("partial pair accepted");}
      catch(IOException e){pass("partial-pair",e.getClass().getName());}
      Files.writeString(leaf.resolve("memory.current"),"9\n");
      req(JournalHeapBudget.v2AvailableBytes(m,"a/b")==1,"fresh newly exposed leaf");
      Files.writeString(leaf.resolve("memory.max"),"max\n");
      req(JournalHeapBudget.v2AvailableBytes(m,"a/b")==100,"unlimited leaf still ancestor bounded");
      pass("dynamic-headroom","50,400,100,1,100");
      try{JournalHeapBudget.v2AvailableBytes(m,"../bad");throw new AssertionError("bad membership");}
      catch(IOException e){pass("bad-membership",e.getMessage());}
      Files.writeString(p,"123456789012345\n");
      for(int i=0;i<2000;i++)req(read(p).length()==16,"warm");
      ThreadMXBean bean=(ThreadMXBean)ManagementFactory.getThreadMXBean();
      if(!bean.isThreadAllocatedMemoryEnabled())bean.setThreadAllocatedMemoryEnabled(true);
      int n=10000;long tid=Thread.currentThread().threadId(),start=bean.getThreadAllocatedBytes(tid),t=System.nanoTime();
      for(int i=0;i<n;i++)req(read(p).length()==16,"measure");
      long wall=System.nanoTime()-t,bytes=bean.getThreadAllocatedBytes(tid)-start;
      req(bytes>0&&wall>0,"real thread allocation metrics");
      System.out.println("P121_STAGE713_ALLOC iterations="+n+" bytes="+bytes+" wallNs="+wall);
      System.out.println("CONTRACT PASS");
    }finally{
      try(var fs=Files.walk(root)){for(Path x:fs.sorted(Comparator.reverseOrder()).toList())Files.delete(x);}
    }
  }
}
