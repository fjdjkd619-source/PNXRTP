package org.powernukkitx.terra.crosschunk.journal;
import java.lang.foreign.*;
import java.lang.invoke.*;
import java.nio.file.*;
import java.util.*;
/** Optional Java-25 Linux diagnostic for fresh existence access. No cached result,
 * no file descriptors, no read/write of control values. Unknown errno/path or
 * unavailable native access delegates to the original Files.notExists. */
final class NativeControlAccessProbe {
 private static final int MAX_PATH=4096,F_OK=0,LINUX_ENOENT=2;
 private static final class Link {
  final MethodHandle access;final StructLayout layout;final long errno;
  Link(){
   Linker linker=Linker.nativeLinker();layout=Linker.Option.captureStateLayout();
   errno=layout.byteOffset(MemoryLayout.PathElement.groupElement("errno"));
   access=linker.downcallHandle(linker.defaultLookup().find("access").orElseThrow(),
       FunctionDescriptor.of(ValueLayout.JAVA_INT,ValueLayout.ADDRESS,ValueLayout.JAVA_INT),Linker.Option.captureCallState("errno"));
  }
 }
 private static Link link(){
  if(!System.getProperty("os.name","").equals("Linux")||!NativeControlAccessProbe.class.getModule().isNativeAccessEnabled())return null;
  try{return new Link();}catch(RuntimeException|LinkageError unavailable){return null;}
 }
 private static final Link LINK=link();
 private static final class Scratch{
  final Arena arena=Arena.ofAuto();final MemorySegment path=arena.allocate(MAX_PATH+1),state=arena.allocate(LINK.layout);long calls,missing,fallback;
 }
 private static final ThreadLocal<Scratch> LOCAL=ThreadLocal.withInitial(Scratch::new);
 static boolean notExists(Path p){
  if(LINK==null||p.getFileSystem()!=FileSystems.getDefault()||!p.isAbsolute())return Files.notExists(p);
  String path=p.toString();int n=path.length();if(n<1||n>MAX_PATH)return Files.notExists(p);
  Scratch s=LOCAL.get();
  for(int i=0;i<n;i++){char c=path.charAt(i);if(c==0||c>127)return Files.notExists(p);s.path.set(ValueLayout.JAVA_BYTE,i,(byte)c);}
  s.path.set(ValueLayout.JAVA_BYTE,n,(byte)0);
  int result,errno;
  try{
   result=(int)LINK.access.invokeExact(s.state,s.path,F_OK);
   errno=s.state.get(ValueLayout.JAVA_INT,LINK.errno);
  }catch(VirtualMachineError|ThreadDeath fatal){throw fatal;}
  catch(Throwable unavailable){s.fallback++;return Files.notExists(p);}
  long calls=++s.calls;boolean answer;
  if(result==0)answer=false;
  else if(result==-1&&errno==LINUX_ENOENT){s.missing++;answer=true;}
  else{s.fallback++;answer=Files.notExists(p);}
  if(Boolean.getBoolean("pnxterra.fixture.nativeControlAccessShadow")&&calls<=128){
   if(answer!=Files.notExists(p))throw new AssertionError("fresh native control access shadow mismatch");
   if(calls==128)System.out.printf("P121_NATIVE_CONTROL_ACCESS_SHADOW n=128 thread=%s%n",Thread.currentThread().getName());
  }
  if(calls==1||(calls&65535)==0)System.out.printf("P121_NATIVE_CONTROL_ACCESS n=%d missing=%d fallback=%d thread=%s%n",calls,s.missing,s.fallback,Thread.currentThread().getName());
  return answer;
 }
 static long calls(){return LINK==null?0:LOCAL.get().calls;}
 static long missing(){return LINK==null?0:LOCAL.get().missing;}
 static long fallback(){return LINK==null?0:LOCAL.get().fallback;}
}
