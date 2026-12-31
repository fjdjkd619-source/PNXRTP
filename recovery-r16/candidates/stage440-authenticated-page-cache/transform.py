from pathlib import Path
p=Path("recovery-r16/candidates/stage364-packed-cow/CowNativeIndex.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage440 exact preimage "+a[:150]+" count="+str(s.count(a)))
 s=s.replace(a,b)
# One authoritative decoder shared by original full page reader and bounded
# decoded cache. Every selected lookup STILL freshly reads and SHA-checks bytes.
once(''' static TreeMap<Key,Ref> loadPage(Path root,String h,int bucket)throws IOException{
  var m=new TreeMap<Key,Ref>();if(h.isEmpty())return m;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){''',
''' static TreeMap<Key,Ref> loadPage(Path root,String h,int bucket)throws IOException{
  return h.isEmpty()?new TreeMap<>():loadPageRaw(read(root,h,MAX_PAGE),bucket);
 }
 static TreeMap<Key,Ref> loadPageRaw(byte[] raw,int bucket)throws IOException{
  var m=new TreeMap<Key,Ref>();
  try(var in=new DataInputStream(new ByteArrayInputStream(raw))){''')
once(''' static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){''',
''' private static final boolean DECODED_PAGE_CACHE=Boolean.getBoolean("pnxterra.fixture.authenticatedPageCache");
 private static final boolean DECODED_PAGE_SHADOW=Boolean.getBoolean("pnxterra.fixture.authenticatedPageCacheShadow");
 private static final long DECODED_PAGE_MAX_WEIGHT=4L*1024*1024;
 private static final int DECODED_PAGE_MAX_RAW=64*1024,DECODED_PAGE_MAX_COUNT=128;
 private record DecodedPageKey(String digest,int bucket){}
 private record DecodedPage(Map<Key,Ref> rows,long weight){}
 private static final LinkedHashMap<DecodedPageKey,DecodedPage> DECODED_PAGES=new LinkedHashMap<>(16,0.75f,true);
 private static long decodedPageWeight;
 private static final java.util.concurrent.atomic.AtomicLong PAGE_HIT=new java.util.concurrent.atomic.AtomicLong(),PAGE_MISS=new java.util.concurrent.atomic.AtomicLong(),PAGE_SHADOW=new java.util.concurrent.atomic.AtomicLong();
 static long[] decodedPageCacheState(){synchronized(DECODED_PAGES){return new long[]{DECODED_PAGES.size(),decodedPageWeight,PAGE_HIT.get(),PAGE_MISS.get()};}}
 static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;
  byte[] raw=read(root,h,MAX_PAGE); // mandatory fresh object read + SHA equality, even cache hit
  if(!DECODED_PAGE_CACHE||raw.length>DECODED_PAGE_MAX_RAW)return selectedPageRefRaw(raw,bucket,wanted);
  DecodedPageKey key=new DecodedPageKey(h,bucket);DecodedPage page;
  synchronized(DECODED_PAGES){page=DECODED_PAGES.get(key);}
  if(page==null){
   // Copy the fully validated immutable metadata only; never cache selected
   // shard payloads, path authority, negative disk presence or current quotas.
   var rows=loadPageRaw(raw,bucket);
   long weight=512L+4L*raw.length+128L*rows.size();
   var fresh=new DecodedPage(Collections.unmodifiableMap(rows),weight);
   if(weight<=DECODED_PAGE_MAX_WEIGHT)synchronized(DECODED_PAGES){
    page=DECODED_PAGES.get(key);
    if(page==null){
     while(!DECODED_PAGES.isEmpty()&&(DECODED_PAGES.size()>=DECODED_PAGE_MAX_COUNT||decodedPageWeight>DECODED_PAGE_MAX_WEIGHT-weight)){
      var i=DECODED_PAGES.entrySet().iterator();var oldest=i.next();decodedPageWeight-=oldest.getValue().weight();i.remove();
     }
     DECODED_PAGES.put(key,fresh);decodedPageWeight+=weight;page=fresh;
    }
   }
   if(page==null)page=fresh;PAGE_MISS.incrementAndGet();
  }else{
   long n=PAGE_HIT.incrementAndGet();
   if(n<=8||(n&4095)==0){long[] state=decodedPageCacheState();System.out.printf("P121_AUTH_PAGE_CACHE hits=%d miss=%d pages=%d weight=%d%n",n,state[3],state[0],state[1]);}
  }
  Ref result=page.rows().get(wanted);
  if(DECODED_PAGE_SHADOW&&PAGE_SHADOW.get()<32768&&PAGE_SHADOW.getAndIncrement()<32768){
   req(Objects.equals(result,selectedPageRefRaw(raw,bucket,wanted)),"authenticated decoded page shadow mismatch");
   long n=PAGE_SHADOW.get();if(n<=8||(n&4095)==0)System.out.printf("P121_AUTH_PAGE_SHADOW n=%d%n",n);
  }
  return result;
 }
 static Ref selectedPageRefRaw(byte[] raw,int bucket,Key wanted)throws IOException{
  Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(raw))){''')
p.write_text(s)
