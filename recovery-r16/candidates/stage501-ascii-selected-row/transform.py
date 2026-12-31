from pathlib import Path
P=Path("recovery-r16/candidates")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage501 exact preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=P/"stage472-routing-scratch/NativeRoutingScratch.java";s=p.read_text()
a=" static int route(String family,String key,boolean checkKey)throws IOException{"
s=once(s,a,''' /** Caller has validated ASCII key bytes and canonical family, no decoding or data cache. */
 static int routeAsciiBytes(String family,byte[] raw,int off,int len)throws IOException{
  if(len<1||len>4096||off<0||off>raw.length-len)throw new IOException("key bytes");
  State s=LOCAL.get();if(s==null){s=new State();LOCAL.set(s);}
  MessageDigest d=s.digest;d.reset();
  try{
   int f=ascii(s,family);if(f<0)throw new IOException("family");
   d.update(s.ascii,0,f);d.update((byte)0);d.update(raw,off,len);
   if(d.digest(s.out,0,32)!=32)throw new IOException("unexpected SHA-256 output length");
   return ((s.out[0]&255)<<4)|((s.out[1]&240)>>>4);
  }catch(DigestException e){throw new IOException("SHA-256 shard routing",e);}
  finally{d.reset();}
 }
'''+a)
p.write_text(s)
p=P/"stage364-packed-cow/CowNativeIndex.java";s=p.read_text()
a=" static byte[] selectedRow(byte[] raw,Key key,String wanted)throws IOException{"
s=once(s,a,''' private static final boolean ASCII_SELECTED_ROWS=Boolean.getBoolean("pnxterra.fixture.asciiSelectedRows");
 private static final java.util.concurrent.atomic.AtomicLong ASCII_ROW_N=new java.util.concurrent.atomic.AtomicLong(),ASCII_ROW_SHADOW=new java.util.concurrent.atomic.AtomicLong(),ASCII_ROW_FALLBACK=new java.util.concurrent.atomic.AtomicLong();
 static byte[] selectedRow(byte[] raw,Key key,String wanted)throws IOException{
  if(!ASCII_SELECTED_ROWS)return selectedRowDecoded(raw,key,wanted);
  return selectedRowAscii(raw,key,wanted);
 }
 // This parser validates every ASCII row's exact framing, routing and ordering;
 // non-ASCII requests or any non-ASCII row restart the original strict UTF-8 parser.
 // The slice is ephemeral under the already admitted caller; no cached data.
 static byte[] selectedRowAscii(byte[] raw,Key key,String wanted)throws IOException{
  if(wanted==null)return selectedRowDecoded(raw,key,wanted);
  for(int i=0;i<wanted.length();i++)if(wanted.charAt(i)>127){ASCII_ROW_FALLBACK.incrementAndGet();return selectedRowDecoded(raw,key,wanted);}
  req(raw.length>=20&&raw.length<=MAX_SHARD,"native shard bounds");
  var crc=new CRC32C();crc.update(raw,0,raw.length-4);
  req((int)crc.getValue()==ByteBuffer.wrap(raw,raw.length-4,4).getInt(),"native shard CRC");
  var b=ByteBuffer.wrap(raw);b.limit(raw.length-4);
  req(b.getInt()==MAGIC&&b.getInt()==1,"native shard header");
  int n=b.getInt(),payload=b.getInt();req(n>=0&&n<=4096&&payload==raw.length-20,"native shard counts");
  int prior=-1,priorLen=0,selected=-1,selectedLen=0;
  if(n>0)family(key.family());
  for(int i=0;i<n;i++){
   req(b.remaining()>=8,"native row header");
   int kl=b.getInt(),vl=b.getInt();req(kl>0&&kl<=4096&&vl>=0&&vl<=64*1024*1024&&kl+(long)vl<=b.remaining(),"native row bounds");
   int at=b.position();
   for(int x=0;x<kl;x++)if(raw[at+x]<0){ASCII_ROW_FALLBACK.incrementAndGet();return selectedRowDecoded(raw,key,wanted);}
   req(NativeRoutingScratch.routeAsciiBytes(key.family(),raw,at,kl)==key.shard()&&(prior<0||compareAscii(raw,prior,priorLen,at,kl)<0),"native row sorted route");
   if(kl==wanted.length()){
    boolean equal=true;for(int x=0;x<kl;x++)if(raw[at+x]!=wanted.charAt(x)){equal=false;break;}
    if(equal){selected=at+kl;selectedLen=vl;}
   }
   prior=at;priorLen=kl;b.position(at+kl+vl);
  }
  req(!b.hasRemaining(),"native shard trailing");
  byte[] value=selected<0?null:Arrays.copyOfRange(raw,selected,selected+selectedLen);
  long calls=ASCII_ROW_N.incrementAndGet();
  if(Boolean.getBoolean("pnxterra.fixture.asciiSelectedRowsShadow")&&ASCII_ROW_SHADOW.get()<128){
   long shadow=ASCII_ROW_SHADOW.incrementAndGet();
   if(shadow<=128){req(Arrays.equals(value,selectedRowDecoded(raw,key,wanted)),"ASCII selected row shadow mismatch");if(shadow<=8||shadow==128)System.out.printf("P121_ASCII_SELECTED_ROW_SHADOW n=%d%n",shadow);}
  }
  if(calls<=8||(calls&4095)==0)System.out.printf("P121_ASCII_SELECTED_ROW n=%d rows=%d fallback=%d%n",calls,n,ASCII_ROW_FALLBACK.get());
  return value;
 }
 private static int compareAscii(byte[] raw,int left,int ll,int right,int rl){
  for(int i=0;i<Math.min(ll,rl);i++){int d=raw[left+i]-raw[right+i];if(d!=0)return d;}
  return Integer.compare(ll,rl);
 }
 static byte[] selectedRowDecoded(byte[] raw,Key key,String wanted)throws IOException{''')
p.write_text(s)
