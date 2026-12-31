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
  try{
   int result=(int)LINK.access.invokeExact(s.state,s.path,F_OK);s.calls++;
   if(result==0)return false;
   if(result==-1&&s.state.get(ValueLayout.JAVA_INT,LINK.errno)==LINUX_ENOENT){s.missing++;return true;}
   s.fallback++;return Files.notExists(p);
  }catch(VirtualMachineError|ThreadDeath fatal){throw fatal;}
  catch(Throwable unavailable){s.fallback++;return Files.notExists(p);}
 }
 static long calls(){return LINK==null?0:LOCAL.get().calls;}
 static long missing(){return LINK==null?0:LOCAL.get().missing;}
 static long fallback(){return LINK==null?0:LOCAL.get().fallback;}
}
