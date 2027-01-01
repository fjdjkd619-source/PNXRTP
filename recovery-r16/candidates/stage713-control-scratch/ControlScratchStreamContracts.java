package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.nio.file.Path;
import java.util.*;

public final class ControlScratchStreamContracts {
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 static final Path PATH=Path.of("synthetic-control");
 // Exact original stream loop, including EOF/oversize/stall/error and close.
 static String old(InputStream input)throws IOException{
  byte[] bytes=new byte[128];int used=0;
  try(input){while(true){
   if(used==bytes.length){if(used>=65536)throw new IOException("Oversized cgroup control: "+PATH);bytes=Arrays.copyOf(bytes,used*2);}
   int n=input.read(bytes,used,bytes.length-used);
   if(n<0)break;if(n==0)throw new IOException("Stalled cgroup read: "+PATH);used+=n;
  }}
  return StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes,0,used)).toString();
 }
 static final class Stream extends InputStream{
  final byte[] b;final int n;final int zeroAt;final boolean closeFail;int pos,calls;boolean closed;
  Stream(byte[] b,int n,int zeroAt,boolean closeFail){this.b=b;this.n=n;this.zeroAt=zeroAt;this.closeFail=closeFail;}
  public int read(){throw new AssertionError("unexpected single-byte read");}
  public int read(byte[] dst,int off,int len){if(calls++==zeroAt)return 0;if(pos==b.length)return -1;int k=Math.min(n,Math.min(len,b.length-pos));System.arraycopy(b,pos,dst,off,k);pos+=k;return k;}
  public void close()throws IOException{closed=true;if(closeFail)throw new IOException("synthetic close failure");}
 }
 interface Read{String run(Stream s)throws IOException;}
 static String result(Read r,Stream s){
  try{return "ok:"+r.run(s);}
  catch(IOException e){return e.getClass().getName()+":"+e.getMessage()+":suppressed="+Arrays.toString(e.getSuppressed());}
 }
 public static void main(String[] args)throws Exception{
  int n=0;
  for(byte[] bytes:new byte[][]{new byte[0],"short世界😀".getBytes(StandardCharsets.UTF_8),new byte[127],new byte[128],new byte[129],new byte[65535],new byte[65536],{(byte)0xe2,(byte)0x82}})
   for(int step:new int[]{1,7,128})for(int zero:new int[]{-1,0,1,4})for(boolean closeFail:new boolean[]{false,true}){
    Stream a=new Stream(bytes,step,zero,closeFail),b=new Stream(bytes,step,zero,closeFail);
    req(result(ControlScratchStreamContracts::old,a).equals(result(x->JournalControlScratch.readStreamForTest(PATH,x),b)),"stream exact");
    req(a.closed&&b.closed&&a.pos==b.pos&&a.calls==b.calls,"EOF/close/read-call exact");
    n++;
   }
  // Reentrant read on the same thread while the outer stream has occupied
  // scratch. The nested read must take independent legacy scratch, not clobber.
  InputStream reentrant=new InputStream(){
   boolean done;
   public int read(){throw new AssertionError();}
   public int read(byte[] dst,int off,int len)throws IOException{
    if(done)return -1;done=true;
    req(JournalControlScratch.readStreamForTest(PATH,new ByteArrayInputStream("inner🌍".getBytes(StandardCharsets.UTF_8))).equals("inner🌍"),"nested value");
    byte[] b="outer🌙".getBytes(StandardCharsets.UTF_8);System.arraycopy(b,0,dst,off,b.length);return b.length;
   }
  };
  req(JournalControlScratch.readStreamForTest(PATH,reentrant).equals("outer🌙"),"outer value");
  System.out.println("P121_STAGE713_STREAM_CONTRACT_PASS cases="+n+" reentrant=true");
 }
}
