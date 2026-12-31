package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.lang.management.ManagementFactory;
final class ControlScratchContracts {
 interface Read{Object get()throws Exception;}
 static Object result(Read read){try{return read.get();}catch(Exception failure){return failure.getClass().getName();}}
 static long n;
 static void same(Read a,Read b){Object first=result(a),second=result(b);if(!Objects.equals(first,second))throw new AssertionError("control semantics "+first+" vs "+second);n++;}
 static void set(Path p,String limit,String current)throws Exception{Files.createDirectories(p);Files.writeString(p.resolve("memory.max"),limit);Files.writeString(p.resolve("memory.current"),current);}
 static void compare(Path root,String membership){same(()->JournalHeapBudget.v2AvailableBytesReference(root,membership),()->JournalHeapBudget.v2AvailableBytesScratch(root,membership));}
 public static void main(String[] args)throws Exception{
  Path t=Files.createTempDirectory("pnx-control-scratch-test"),f=t.resolve("control");var rng=new Random(423);
  for(int size:new int[]{0,1,127,128,129,255,256,1024,4095,4096,65535,65536,65537}){
   byte[] a=new byte[size];Arrays.fill(a,(byte)'x');Files.write(f,a);same(()->JournalHeapBudget.readControlReference(f),()->ControlSampleScratch.read(f));
  }
  for(int i=0;i<500;i++){
   byte[] a=new byte[rng.nextInt(300)];rng.nextBytes(a);Files.write(f,a);same(()->JournalHeapBudget.readControlReference(f),()->ControlSampleScratch.read(f));
  }
  Files.writeString(f,"привет 😃\n");same(()->JournalHeapBudget.readControlReference(f),()->ControlSampleScratch.read(f));
  Path root=t.resolve("cg");set(root,"max\n","400\n");set(root.resolve("p"),"1000","300");set(root.resolve("p/a"),"800","200");set(root.resolve("p/b"),"900","100");
  for(int i=0;i<500;i++){set(root.resolve("p"),""+(500+i),""+(200+i%50));set(root.resolve("p/a"),""+(700+i),""+(i%800));compare(root,"p/a");compare(root,"p/b");}
  compare(root,"../outside");Files.delete(root.resolve("p/a/memory.current"));compare(root,"p/a");
  set(root.resolve("p/a"),"max","truncated");compare(root,"p/a");
  set(root.resolve("p/a"),"800","-1");compare(root,"p/a");
  set(root.resolve("p/a"),"800","900");compare(root,"p/a");
  set(root.resolve("p/a"),"800","200");var mx=(com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();mx.setThreadAllocatedMemoryEnabled(true);long tid=Thread.currentThread().getId();
  for(int i=0;i<500;i++)JournalHeapBudget.v2AvailableBytesScratch(root,"p/a");
  long b=mx.getThreadAllocatedBytes(tid),s=System.nanoTime(),v=0;
  for(int i=0;i<3000;i++)v+=JournalHeapBudget.v2AvailableBytesReference(root,"p/a");
  long oldBytes=mx.getThreadAllocatedBytes(tid)-b,oldNs=System.nanoTime()-s;b=mx.getThreadAllocatedBytes(tid);s=System.nanoTime();long z=0;
  for(int i=0;i<3000;i++)z+=JournalHeapBudget.v2AvailableBytesScratch(root,"p/a");
  long fastBytes=mx.getThreadAllocatedBytes(tid)-b,fastNs=System.nanoTime()-s;
  if(v!=z)throw new AssertionError("sample totals");
  System.out.println("P121_CONTROL_SCRATCH_CONTRACTS checks="+n+" oldBytes="+oldBytes+" fastBytes="+fastBytes+" oldNs="+oldNs+" fastNs="+fastNs);
 }
}
