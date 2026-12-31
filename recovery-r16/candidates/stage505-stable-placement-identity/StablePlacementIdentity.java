package org.powernukkitx.terra.crosschunk.journal;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.HexFormat;
/** Pure exact canonical SHA-256 placement identity, no memoized IDs or mutable data. */
final class StablePlacementIdentity{
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.stablePlacementIdentity");
 private static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.stablePlacementIdentityShadow");
 private static final java.util.concurrent.atomic.AtomicLong calls=new java.util.concurrent.atomic.AtomicLong(),shadows=new java.util.concurrent.atomic.AtomicLong();
 private static final byte SEP=0x1f;
 private static final ThreadLocal<State> LOCAL=new ThreadLocal<>();
 private static final class State{
  final MessageDigest digest;
  final byte[] text=new byte[4096],number=new byte[20],out=new byte[32];
  State(){try{digest=MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new IllegalStateException("JVM does not provide SHA-256",e);}}
 }
 static boolean shouldShadow(){return SHADOW&&shadows.get()<128;}
 static void verify(String actual,String legacy){
  if(!actual.equals(legacy))throw new IllegalStateException("Canonical placement stable ID differs");
  long n=shadows.incrementAndGet();if(n<=8||n==128)System.out.printf("P121_PLACEMENT_IDENTITY_SHADOW n=%d%n",n);
 }
 private static void text(State s,String value){
  int n=value.length();
  if(n<=s.text.length){
   int i=0;for(;i<n;i++){char c=value.charAt(i);if(c>127)break;s.text[i]=(byte)c;}
   if(i==n){s.digest.update(s.text,0,n);return;}
  }
  // Same UTF-8 encoding and replacement as String.join(...).getBytes;
  // the ASCII field separators prevent adjacent surrogate pairing.
  s.digest.update(value.getBytes(StandardCharsets.UTF_8));
 }
 private static void number(State s,long value){
  boolean negative=value<0;long remaining=negative?value:-value;int p=s.number.length;
  do{s.number[--p]=(byte)('0'-(remaining%10));remaining/=10;}while(remaining!=0);
  if(negative)s.number[--p]=(byte)'-';
  s.digest.update(s.number,p,s.number.length-p);
 }
 private static void sep(State s){s.digest.update(SEP);}
 static String compute(PlacementKey k){
  State s=LOCAL.get();if(s==null){s=new State();LOCAL.set(s);}
  var d=s.digest;d.reset();
  try{
   text(s,k.worldKey());sep(s);number(s,k.worldSeed());sep(s);
   number(s,k.anchor().x());sep(s);number(s,k.anchor().z());sep(s);
   text(s,k.featureId());sep(s);text(s,k.structureId());sep(s);
   number(s,k.originX());sep(s);number(s,k.originY());sep(s);number(s,k.originZ());sep(s);
   number(s,k.rotationQuarterTurns());sep(s);number(s,k.placementOrdinal());
   if(d.digest(s.out,0,32)!=32)throw new IllegalStateException("SHA-256 output length");
   String result=HexFormat.of().formatHex(s.out);
   long n=calls.incrementAndGet();if(n<=8||(n&65535)==0)System.out.printf("P121_PLACEMENT_IDENTITY n=%d%n",n);
   return result;
  }catch(DigestException e){throw new IllegalStateException("SHA-256 placement identity",e);}
  finally{d.reset();}
 }
}
