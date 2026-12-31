package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.nio.file.*;
import java.util.*;
/** Reusable scratch and syntactic path topology only. No open descriptor,
 * quota, usage, filesystem-existence result or headroom sample is cached. */
final class ControlSampleScratch {
 private static final ThreadLocal<ControlSampleScratch> LOCAL=ThreadLocal.withInitial(ControlSampleScratch::new);
 private byte[] bytes=new byte[128];
 private CharBuffer chars=CharBuffer.allocate(128);
 private final CharsetDecoder decoder=StandardCharsets.UTF_8.newDecoder();
 private Path previousRoot;private String previousMembership;private List<Controls> previousControls;
 record Controls(Path limit,Path current){}
 static String read(Path path)throws IOException{return LOCAL.get().readFresh(path);}
 static List<Controls> topology(Path root,String membership)throws IOException{return LOCAL.get().paths(root,membership);}
 private String readFresh(Path path)throws IOException{
  int used=0;
  try(var in=Files.newInputStream(path)){
   for(;;){
    if(used==bytes.length){if(used>=65536)throw new IOException("Oversized cgroup control: "+path);bytes=Arrays.copyOf(bytes,used*2);}
    int n=in.read(bytes,used,bytes.length-used);
    if(n<0)break;if(n==0)throw new IOException("Stalled cgroup read: "+path);used+=n;
   }
  }
  if(chars.capacity()<bytes.length)chars=CharBuffer.allocate(bytes.length);
  chars.clear();decoder.reset();var input=ByteBuffer.wrap(bytes,0,used);
  var status=decoder.decode(input,chars,true);if(status.isError())status.throwException();if(!status.isUnderflow())throw new IOException("UTF8 control buffer overflow");
  status=decoder.flush(chars);if(status.isError())status.throwException();if(!status.isUnderflow())throw new IOException("UTF8 control flush overflow");
  chars.flip();return chars.toString();
 }
 private List<Controls> paths(Path root,String membership)throws IOException{
  if(root.equals(previousRoot)&&membership.equals(previousMembership)&&previousControls!=null)return previousControls;
  Path group=root.resolve(membership).normalize();if(!group.startsWith(root))throw new IOException("Invalid cgroup v2 membership");
  var out=new ArrayList<Controls>();
  for(;group!=null&&group.startsWith(root);group=group.getParent())out.add(new Controls(group.resolve("memory.max"),group.resolve("memory.current")));
  previousRoot=root;previousMembership=membership;previousControls=List.copyOf(out);
  return previousControls;
 }
}
