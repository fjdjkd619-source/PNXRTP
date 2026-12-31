package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.*;
final class NativeControlAccessContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void same(Path p){must(NativeControlAccessProbe.notExists(p)==Files.notExists(p),"fresh access mismatch "+p.getFileName());}
 public static void main(String[]args)throws Exception{
  Path dir=Files.createTempDirectory("native-control-access");Path a=dir.resolve("memory.max"),b=dir.resolve("memory.current");
  for(int i=0;i<256;i++){
   same(a);same(b);Files.writeString(a,"max");same(a);same(b);Files.writeString(b,"0");same(a);same(b);
   Files.delete(a);same(a);same(b);Files.delete(b);same(a);same(b);
  }
  Files.createSymbolicLink(a,b);same(a);Files.writeString(b,"0");same(a);Files.delete(a);Files.delete(b);
  Files.writeString(a,"0");same(a.resolve("not-a-directory"));Files.delete(a);
  same(dir.resolve("é"));same(Path.of("not-absolute-control"));same(dir.resolve("missing-directory/memory.max"));
  Path real=Path.of("/sys/fs/cgroup/memory.max");same(real);
  for(int i=0;i<2000;i++){NativeControlAccessProbe.notExists(a);Files.notExists(a);}
  long q=System.nanoTime();for(int i=0;i<100000;i++)Files.notExists(a);long r=System.nanoTime();for(int i=0;i<100000;i++)NativeControlAccessProbe.notExists(a);long s=System.nanoTime();
  must(NativeControlAccessProbe.calls()>100000&&NativeControlAccessProbe.missing()>100000,"actual native ENOENT path not exercised");
  System.out.printf("P121_NATIVE_CONTROL_ACCESS_CONTRACT_PASS calls=%d missing=%d fallback=%d syntheticReferenceMs=%.3f nativeMs=%.3f%n",NativeControlAccessProbe.calls(),NativeControlAccessProbe.missing(),NativeControlAccessProbe.fallback(),(r-q)/1e6,(s-r)/1e6);
  q=System.nanoTime();for(int i=0;i<100000;i++)Files.notExists(real);r=System.nanoTime();for(int i=0;i<100000;i++)NativeControlAccessProbe.notExists(real);s=System.nanoTime();
  System.out.printf("P121_REAL_NATIVE_CONTROL_ACCESS absent=%s referenceMs=%.3f nativeMs=%.3f%n",Files.notExists(real),(r-q)/1e6,(s-r)/1e6);
 }
}
