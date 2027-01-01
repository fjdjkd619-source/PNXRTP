package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.DigestException;
import java.util.Arrays;

/** Full fresh SHA-256 for every selected object. No bytes, digest instance
 * or verification result cached across calls. Only reusable output scratch. */
final class CowHashCompare {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.cowHashCompare");
 static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.cowHashCompareTrace");
 private static final String HEX="0123456789abcdef";
 static final class Scratch {final byte[] output=new byte[32];boolean busy;}
 private static final ThreadLocal<Scratch> SCRATCH=ThreadLocal.withInitial(Scratch::new);
 private static final class Counts {
  long direct,packed,fast,legacy,shadows,providerFallback,reentrant,ns;
 }
 private static final ThreadLocal<Counts> COUNTS=ThreadLocal.withInitial(Counts::new);
 static boolean canonical(byte[] raw,String expected){
  return SealedRegionalWal.hex(SealedRegionalWal.digest().digest(raw)).equals(expected);
 }
 static boolean exactHex(byte[] sha,String expected){
  if(sha.length!=32||expected==null||expected.length()!=64)return false;
  int diff=0;
  for(int i=0;i<32;i++){
   int u=sha[i]&255;
   diff|=HEX.charAt(u>>>4)^expected.charAt(2*i);
   diff|=HEX.charAt(u&15)^expected.charAt(2*i+1);
  }
  return diff==0;
 }
 static boolean matches(byte[] raw,String expected,boolean packed)throws IOException{
  long start=TRACE?System.nanoTime():0;
  Counts c=TRACE?COUNTS.get():null;
  // Off is the exact original path; candidate still acquires a fresh
  // MessageDigest through the same provider-selection factory each time.
  boolean result=ENABLED?candidate(raw,expected,SCRATCH.get(),c):canonical(raw,expected);
  if(result&&!ENABLED&&c!=null)c.legacy++;
  if(ENABLED&&c!=null){
   long invocation=c.direct+c.packed+1;
   if(invocation<=8||(invocation&4095)==0){
    if(result!=canonical(raw,expected))throw new IOException("Fresh COW SHA comparison differs from original");
    if(result)c.shadows++;
   }
  }
  // Successful selected reads alone count. A failed hash is still rejected
  // by the original caller; trace counters are scoped to this diagnostic.
  if(result&&c!=null){
   if(packed)c.packed++;else c.direct++;
   c.ns+=System.nanoTime()-start;
   long n=c.direct+c.packed;
   if(n<=8||(n&1023)==0){
    // fast/legacy counts must reflect successful comparisons only;
    // a mismatch is itself a native fail-closed read.
    emit("P121_COW_HASH_COMPARE n="+n+" enabled="+ENABLED+" direct="+c.direct+" packed="+c.packed+
      " fast="+c.fast+" legacy="+c.legacy+" shadow="+c.shadows+" providerFallback="+c.providerFallback+
      " reentrant="+c.reentrant+" ns="+c.ns+" tid="+Thread.currentThread().threadId());
   }
  }
  return result;
 }
 /** Package-local for exact scratch lifecycle and forced-reentrancy contracts. */
 static boolean candidate(byte[] raw,String expected,Scratch s,Counts c){
  if(s.busy){boolean result=canonical(raw,expected);if(result&&c!=null){c.legacy++;c.reentrant++;}return result;}
  s.busy=true;
  try{
   // Do not retain provider objects or infer hash identity from metadata.
   var digest=SealedRegionalWal.digest();
   digest.update(raw);
   int n;
   try{n=digest.digest(s.output,0,s.output.length);}
   catch(DigestException unsupported){return fallback(raw,expected,c);}
   if(n!=s.output.length)return fallback(raw,expected,c);
   boolean result=exactHex(s.output,expected);
   if(result&&c!=null)c.fast++;
   return result;
  }finally{Arrays.fill(s.output,(byte)0);s.busy=false;}
 }
 private static boolean fallback(byte[] raw,String expected,Counts c){
  boolean result=canonical(raw,expected);
  if(result&&c!=null){c.legacy++;c.providerFallback++;}
  return result;
 }
 static boolean scratchContract(byte[] raw,String expected,Scratch s){
  return candidate(raw,expected,s,null);
 }
 private static void emit(String line){
  byte[] bytes=(line+"\n").getBytes(StandardCharsets.UTF_8);System.out.write(bytes,0,bytes.length);
 }
}
