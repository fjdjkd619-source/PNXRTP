from pathlib import Path
p=Path("recovery-r16/candidates/stage364-packed-cow/CowNativeIndex.java")
s=p.read_text()
a=""" static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){"""
b=""" private static final boolean ASCII_SELECTED_PAGES=Boolean.getBoolean("pnxterra.fixture.asciiSelectedPages");
 private static final java.util.concurrent.atomic.AtomicLong ASCII_PAGE_N=new java.util.concurrent.atomic.AtomicLong(),ASCII_PAGE_SHADOW=new java.util.concurrent.atomic.AtomicLong(),ASCII_PAGE_FALLBACK=new java.util.concurrent.atomic.AtomicLong(),ASCII_PAGE_AVOIDED=new java.util.concurrent.atomic.AtomicLong();
 private record AsciiPage(Ref ref,int refs){}
 static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;
  // Same authenticated complete object read; no retained lookup data.
  byte[] raw=read(root,h,MAX_PAGE);
  return ASCII_SELECTED_PAGES?selectedPageRefRaw(raw,bucket,wanted):selectedPageRefDecoded(raw,bucket,wanted);
 }
 static Ref selectedPageRefRaw(byte[] raw,int bucket,Key wanted)throws IOException{
  AsciiPage parsed;
  try{parsed=selectedPageAscii(raw,bucket,wanted);}
  catch(IOException|BufferUnderflowException|IllegalArgumentException notCanonical){
   // DataInputStream.readUTF accepts some noncanonical MUTF encodings of
   // ASCII. Preserve original acceptance and failure semantics exactly.
   ASCII_PAGE_FALLBACK.incrementAndGet();
   return selectedPageRefDecoded(raw,bucket,wanted);
  }
  long calls=ASCII_PAGE_N.incrementAndGet(),avoided=ASCII_PAGE_AVOIDED.addAndGet(parsed.refs()-(parsed.ref()==null?0:1));
  if(Boolean.getBoolean("pnxterra.fixture.asciiSelectedPagesShadow")&&ASCII_PAGE_SHADOW.get()<128){
   long sh=ASCII_PAGE_SHADOW.incrementAndGet();
   if(sh<=128){
    req(Objects.equals(parsed.ref(),selectedPageRefDecoded(raw,bucket,wanted)),"ASCII selected page shadow mismatch");
    if(sh<=8||sh==128)System.out.printf("P121_ASCII_SELECTED_PAGE_SHADOW n=%d refs=%d%n",sh,parsed.refs());
   }
  }
  if(calls<=8||(calls&4095)==0)System.out.printf("P121_ASCII_SELECTED_PAGE n=%d refs=%d avoided=%d fallback=%d%n",calls,parsed.refs(),avoided,ASCII_PAGE_FALLBACK.get());
  return parsed.ref();
 }
 private static AsciiPage selectedPageAscii(byte[] raw,int bucket,Key wanted)throws IOException{
  req(raw.length>=16&&raw.length<=MAX_PAGE,"native page bounds");
  var b=ByteBuffer.wrap(raw);
  req(b.getInt()==PAGE&&b.getInt()==1&&b.getInt()==bucket,"COW page format");
  int n=b.getInt();req(n>0&&n<=65536,"COW page count");
  int prior=-1,priorLen=0,priorShard=-1,selectedHash=-1;long selectedBytes=0;
  String familyWanted=wanted==null?null:wanted.family();
  for(int i=0;i<n;i++){
   req(b.remaining()>=2,"native page family length");
   int fl=Short.toUnsignedInt(b.getShort());
   req(fl>=1&&fl<=32&&b.remaining()>=fl+14,"native page family bounds");
   int fa=b.position();
   for(int x=0;x<fl;x++){
    int c=raw[fa+x]&255;
    req((c>='a'&&c<='z')||(x>0&&((c>='0'&&c<='9')||c=='_'||c=='-')),"native page noncanonical family");
   }
   b.position(fa+fl);
   int shard=b.getInt();long bytes=b.getLong();
   int hl=Short.toUnsignedInt(b.getShort());req(hl==64&&b.remaining()>=hl,"native page hash length");
   int ha=b.position();
   for(int x=0;x<hl;x++){int c=raw[ha+x]&255;req((c>='0'&&c<='9')||(c>='a'&&c<='f'),"native page noncanonical hash");}
   int order=prior<0?-1:compareAscii(raw,prior,priorLen,fa,fl);
   req(shard>=0&&shard<4096&&(shard&255)==bucket&&bytes>=20&&bytes<=MAX_SHARD&&(order<0||order==0&&priorShard<shard),"COW page index route");
   if(wanted!=null&&familyWanted!=null&&wanted.shard()==shard&&familyWanted.length()==fl){
    boolean match=true;for(int x=0;x<fl;x++)if(raw[fa+x]!=familyWanted.charAt(x)){match=false;break;}
    if(match){selectedHash=ha;selectedBytes=bytes;}
   }
   prior=fa;priorLen=fl;priorShard=shard;b.position(ha+hl);
  }
  req(!b.hasRemaining(),"page trailing");
  Ref selected=selectedHash<0?null:new Ref(wanted,selectedBytes,new String(raw,selectedHash,64,StandardCharsets.US_ASCII));
  return new AsciiPage(selected,n);
 }
 static Ref selectedPageRefDecoded(byte[] raw,int bucket,Key wanted)throws IOException{
  Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(raw))){"""
if s.count(a)!=1:raise SystemExit("Stage598 exact selected page preimage count="+str(s.count(a)))
if s.count("private static int compareAscii(byte[] raw,int left,int ll,int right,int rl)")!=1:raise SystemExit("Stage598 Stage501 compare helper missing")
p.write_text(s.replace(a,b))
