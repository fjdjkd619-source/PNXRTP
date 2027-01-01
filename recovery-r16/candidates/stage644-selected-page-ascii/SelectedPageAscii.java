package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.BufferUnderflowException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

/** Full fresh page read and SHA remain in CowNativeIndex.read. Only replace
 * the parser of those exact authenticated bytes, never cache a result. */
final class SelectedPageAscii {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.selectedPageAscii");
 static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.selectedPageAsciiTrace");
 private static final class Counts {
  long n,rows,fast,legacy,fallback,shadow,shadowSelected,fastRows,fastSelected,avoided,ns;
 }
 private static final ThreadLocal<Counts> COUNTS=ThreadLocal.withInitial(Counts::new);
 private record Parsed(CowNativeIndex.Ref ref,boolean fast){}
 static void req(boolean value,String what)throws IOException{if(!value)throw new IOException(what);}
 static CowNativeIndex.Ref select(byte[] raw,int bucket,CowNativeIndex.Key wanted)throws IOException{
  long start=TRACE?System.nanoTime():0;
  Counts c=TRACE?COUNTS.get():null;
  Parsed parsed=ENABLED?parse(raw,bucket,wanted):new Parsed(CowNativeIndex.selectedPageDecoded(raw,bucket,wanted),false);
  if(c!=null){
   // The parser has admitted the complete page; its header count is authentic.
   int n=ByteBuffer.wrap(raw,12,4).getInt();
   long inv=c.n+1;
   if(ENABLED&&parsed.fast()&&(inv<=8||(inv&4095)==0)){
    req(Objects.equals(parsed.ref(),CowNativeIndex.selectedPageDecoded(raw,bucket,wanted)),"selected ASCII page shadow mismatch");
    c.shadow++;if(parsed.ref()!=null)c.shadowSelected++;
   }
   c.n=inv;c.rows+=n;
   if(parsed.fast()){c.fast++;c.fastRows+=n;if(parsed.ref()!=null)c.fastSelected++;c.avoided+=n-(parsed.ref()==null?0:1);}
   else{c.legacy++;if(ENABLED)c.fallback++;}
   c.ns+=System.nanoTime()-start;
   if(inv<=8||(inv&1023)==0){
    String line="P121_SELECTED_PAGE_ASCII n="+c.n+" enabled="+ENABLED+" rows="+c.rows+" fast="+c.fast+
     " legacy="+c.legacy+" fallback="+c.fallback+" shadow="+c.shadow+" shadowSelected="+c.shadowSelected+" fastRows="+c.fastRows+" fastSelected="+c.fastSelected+" avoided="+c.avoided+" ns="+c.ns+
     " tid="+Thread.currentThread().threadId()+"\n";
    byte[] b=line.getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);
   }
  }
  return parsed.ref();
 }
 private static Parsed legacy(byte[] raw,int bucket,CowNativeIndex.Key wanted)throws IOException{
  return new Parsed(CowNativeIndex.selectedPageDecoded(raw,bucket,wanted),false);
 }
 private static boolean ascii(byte[] raw,int at,int len){
  for(int j=0;j<len;j++)if(raw[at+j]<0)return false;return true;
 }
 private static boolean lower(int v){return v>='a'&&v<='z';}
 private static boolean digit(int v){return v>='0'&&v<='9';}
 private static boolean family(byte[] raw,int at,int len){
  if(len<1||len>32||!lower(raw[at]))return false;
  for(int i=1;i<len;i++){int v=raw[at+i];if(!lower(v)&&!digit(v)&&v!='_'&&v!='-')return false;}
  return true;
 }
 private static boolean hash(byte[] raw,int at,int len){
  if(len!=64)return false;
  for(int i=0;i<len;i++){int v=raw[at+i];if(!digit(v)&&(v<'a'||v>'f'))return false;}
  return true;
 }
 private static int cmp(byte[] raw,int a,int al,int b,int bl){
  for(int i=0;i<Math.min(al,bl);i++){int d=raw[a+i]-raw[b+i];if(d!=0)return d;}
  return Integer.compare(al,bl);
 }
 private static boolean equal(byte[] raw,int at,int len,String s){
  if(s==null||s.length()!=len)return false;
  for(int i=0;i<len;i++)if(raw[at+i]!=s.charAt(i))return false;
  return true;
 }
 /** A non-ASCII modified UTF input restarts the original full parser over
  * the same raw bytes. No prefix result is exposed. Malformed ASCII fails
  * closed with the equivalent original IOException condition. */
 private static Parsed parse(byte[] raw,int bucket,CowNativeIndex.Key wanted)throws IOException{
  try{
   var b=ByteBuffer.wrap(raw);
   req(b.getInt()==CowNativeIndex.PAGE&&b.getInt()==1&&b.getInt()==bucket,"COW page format");
   int n=b.getInt();req(n>0&&n<=65536,"COW page count");
   int prior=-1,priorLen=0,priorShard=0,selectedFamily=-1,selectedFamilyLen=0,selectedHash=-1,selectedShard=0;
   long selectedBytes=0;
   for(int i=0;i<n;i++){
    int len=Short.toUnsignedInt(b.getShort()),at=b.position();
    req(len<=b.remaining(),"truncated page family");
    if(!ascii(raw,at,len))return legacy(raw,bucket,wanted);
    req(family(raw,at,len),"family");b.position(at+len);
    int shard=b.getInt();long bytes=b.getLong();
    int hl=Short.toUnsignedInt(b.getShort()),h=b.position();
    req(hl<=b.remaining(),"truncated page digest");
    if(!ascii(raw,h,hl))return legacy(raw,bucket,wanted);
    req(hash(raw,h,hl),"digest");b.position(h+hl);
    int order=prior<0?-1:cmp(raw,prior,priorLen,at,len);
    req(shard>=0&&shard<4096&&(shard&255)==bucket&&bytes>=20&&bytes<=CowNativeIndex.MAX_SHARD&&
        (order<0||order==0&&priorShard<shard),"COW page index route");
    if(wanted!=null&&shard==wanted.shard()&&equal(raw,at,len,wanted.family())){
     selectedFamily=at;selectedFamilyLen=len;selectedHash=h;selectedShard=shard;selectedBytes=bytes;
    }
    prior=at;priorLen=len;priorShard=shard;
   }
   req(!b.hasRemaining(),"page trailing");
   CowNativeIndex.Ref result=selectedFamily<0?null:new CowNativeIndex.Ref(
    new CowNativeIndex.Key(new String(raw,selectedFamily,selectedFamilyLen,StandardCharsets.US_ASCII),selectedShard),
    selectedBytes,new String(raw,selectedHash,64,StandardCharsets.US_ASCII));
   return new Parsed(result,true);
  }catch(BufferUnderflowException invalid){throw new IOException("truncated COW page",invalid);}
 }
 static CowNativeIndex.Ref candidateContract(byte[] raw,int bucket,CowNativeIndex.Key wanted)throws IOException{
  return parse(raw,bucket,wanted).ref();
 }
}
