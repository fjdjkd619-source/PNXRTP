package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.*;
final class FreshControlAbsenceContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void same(ControlSampleScratch.Controls c){must(ControlSampleScratch.bothMissing(c)==ControlSampleScratch.referenceBothMissing(c),"fresh pair absence mismatch");}
 public static void main(String[]args)throws Exception{
  Path d=Files.createTempDirectory("control-absence");Path limit=d.resolve("memory.max"),current=d.resolve("memory.current");
  var c=new ControlSampleScratch.Controls(limit,current);
  for(int i=0;i<64;i++)Files.writeString(d.resolve("other-"+i),"0");
  for(int i=0;i<128;i++){
   same(c);Files.writeString(limit,"max");same(c);Files.writeString(current,"0");same(c);
   Files.delete(limit);same(c);Files.delete(current);same(c);
  }
  Files.createSymbolicLink(limit,d.resolve("nonexistent"));same(c);Files.delete(limit);
  same(new ControlSampleScratch.Controls(d.resolve("missing/memory.max"),d.resolve("missing/memory.current")));
  Path real=Path.of("/sys/fs/cgroup");if(Files.isDirectory(real)){
   var r=new ControlSampleScratch.Controls(real.resolve("memory.max"),real.resolve("memory.current"));same(r);
   long x=System.nanoTime();for(int i=0;i<10000;i++)ControlSampleScratch.referenceBothMissing(r);long y=System.nanoTime();for(int i=0;i<10000;i++)ControlSampleScratch.bothMissing(r);long z=System.nanoTime();
   System.out.printf("P121_REAL_CONTROL_ABSENCE absent=%s referenceMs=%.3f candidateMs=%.3f%n",ControlSampleScratch.referenceBothMissing(r),(y-x)/1e6,(z-y)/1e6);
  }
  for(int i=0;i<256;i++)same(c);
  long a=System.nanoTime();for(int i=0;i<10000;i++)ControlSampleScratch.referenceBothMissing(c);long b=System.nanoTime();
  for(int i=0;i<10000;i++)ControlSampleScratch.bothMissing(c);long end=System.nanoTime();
  System.out.printf("P121_FRESH_CONTROL_CONTRACT_PASS transitions=640 referenceMs=%.3f candidateMs=%.3f%n",(b-a)/1e6,(end-b)/1e6);
 }
}
