package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
/** Pure canonical SHA-256 family/NUL/key shard routing. No result, data, or quota cache. */
final class NativeRoutingScratch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.routingScratch");
 private static final ThreadLocal<State> LOCAL=new ThreadLocal<>();
 private static final class State {
  final MessageDigest digest;
  final byte[] ascii=new byte[4096],out=new byte[32];
  long calls,fast;
  State()throws IOException{
   try{digest=MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new IOException("SHA-256 is unavailable",e);}
  }
 }
 private static int ascii(State s,String value){
  int n=value.length();if(n>s.ascii.length)return -1;
  for(int i=0;i<n;i++){char c=value.charAt(i);if(c>127)return -1;s.ascii[i]=(byte)c;}
  return n;
 }
 static int route(String family,String key,boolean checkKey)throws IOException{
  State s=LOCAL.get();if(s==null){s=new State();LOCAL.set(s);}
  MessageDigest d=s.digest;d.reset();
  try{
   int f=ascii(s,family);if(f<0)d.update(family.getBytes(StandardCharsets.UTF_8));else d.update(s.ascii,0,f);
   d.update((byte)0);
   int k=ascii(s,key);
   if(k<0){
    byte[] bytes=key.getBytes(StandardCharsets.UTF_8);
    if(checkKey&&(bytes.length==0||bytes.length>4096))throw new IOException("key bytes");
    d.update(bytes);
   }else{
    if(checkKey&&k==0)throw new IOException("key bytes");
    d.update(s.ascii,0,k);
   }
   if(d.digest(s.out,0,32)!=32)throw new IOException("unexpected SHA-256 output length");
   int result=((s.out[0]&255)<<4)|((s.out[1]&240)>>>4);
   long n=++s.calls;if(f>=0&&k>=0)s.fast++;
   if(n==1||(n&65535)==0)System.out.printf("P121_ROUTING_SCRATCH n=%d ascii=%d thread=%s%n",n,s.fast,Thread.currentThread().getName());
   return result;
  }catch(DigestException e){throw new IOException("SHA-256 shard routing",e);}
  finally{d.reset();}
 }
}
