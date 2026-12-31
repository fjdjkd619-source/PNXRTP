package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
import java.util.regex.Pattern;
import java.lang.management.ManagementFactory;
final class NativeAsciiContracts {
 static final Pattern H=Pattern.compile("[0-9a-f]{64}"),F=Pattern.compile("[a-z][a-z0-9_-]{0,31}");
 static long checks;
 static void same(String s){
  if(NativeAsciiValidation.hex64(s)!=(s!=null&&H.matcher(s).matches()))throw new AssertionError("hash grammar");
  if(NativeAsciiValidation.family(s)!=(s!=null&&F.matcher(s).matches()))throw new AssertionError("family grammar");
  for(String k:new String[]{"root","page","tail"})if(NativeAsciiValidation.knownName(s,k)!=NativeAsciiValidation.originalName(s,k))throw new AssertionError("name grammar");
  checks+=5;
 }
 public static void main(String[] args){
  var rnd=new Random(420);same(null);same("");same("a".repeat(64));same("a".repeat(32));same("a".repeat(33));
  for(int i=0;i<65536;i++){
   char c=(char)i;same("a".repeat(31)+c);same("a".repeat(63)+c);same("root-"+"a".repeat(31)+c+".bin");
  }
  var chars="0123456789abcdefABCDEFghijk-_. /\\\t\n";
  for(int i=0;i<20000;i++){
   var b=new StringBuilder();for(int j=rnd.nextInt(80);j>0;j--)b.append(chars.charAt(rnd.nextInt(chars.length())));
   same(b.toString());same("tail-"+b+".wal");
  }
  var mx=(com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();mx.setThreadAllocatedMemoryEnabled(true);long tid=Thread.currentThread().getId();
  String hash="a".repeat(64),family="source_completed",name="tail-"+"a".repeat(32)+".wal";int sum=0;
  for(int i=0;i<20000;i++){if(NativeAsciiValidation.hex64(hash)&&NativeAsciiValidation.family(family)&&NativeAsciiValidation.knownName(name,"tail"))sum++;}
  long before=mx.getThreadAllocatedBytes(tid),start=System.nanoTime();
  for(int i=0;i<100000;i++)if(hash.matches("[0-9a-f]{64}")&&family.matches("[a-z][a-z0-9_-]{0,31}")&&NativeAsciiValidation.originalName(name,"tail"))sum++;
  long oldNs=System.nanoTime()-start,oldBytes=mx.getThreadAllocatedBytes(tid)-before;
  before=mx.getThreadAllocatedBytes(tid);start=System.nanoTime();
  for(int i=0;i<100000;i++)if(NativeAsciiValidation.hex64(hash)&&NativeAsciiValidation.family(family)&&NativeAsciiValidation.knownName(name,"tail"))sum++;
  long fastNs=System.nanoTime()-start,fastBytes=mx.getThreadAllocatedBytes(tid)-before;
  if(sum!=220000)throw new AssertionError("bench results");
  System.out.println("P121_ASCII_CONTRACTS checks="+checks+" oldNs="+oldNs+" fastNs="+fastNs+" oldBytes="+oldBytes+" fastBytes="+fastBytes);
 }
}
