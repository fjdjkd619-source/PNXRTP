from pathlib import Path
P=Path("recovery-r16/candidates")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage575 exact preimage "+a[:150]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=P/"stage386-selected-cow-retire/PackedCowObjects.java";s=p.read_text()
s=once(s,' static byte[] readCommitted(Path root,String digest,long limit)throws IOException{',''' @FunctionalInterface interface SelectedReader<T>{T read(byte[] raw)throws IOException;}
 private static final java.util.concurrent.atomic.AtomicLong SCRATCH_HITS=new java.util.concurrent.atomic.AtomicLong(),SCRATCH_BYTES=new java.util.concurrent.atomic.AtomicLong(),SCRATCH_SHADOW=new java.util.concurrent.atomic.AtomicLong();
 /** Only immediate selected-page/row parsers call this. Raw owned scratch
  * cannot escape; a read still checks pathname, file length, exact bytes and
  * SHA on every call, including reuse. Staged and unpacked path unchanged. */
 static <T>T withSelected(Path root,String digest,long limit,SelectedReader<T> reader)throws IOException{
  root=canon(root);
  Scope scope=ACTIVE.get();
  if(scope!=null){Builder b=scope.builders.get(root);if(b!=null&&b.objects.containsKey(digest))return reader.read(Objects.requireNonNull(read(root,digest,limit)));}
  Ref ref=find(root,digest);req(ref!=null,"object missing from packed store");
  req(ref.length()>=0&&ref.length()<=limit&&Files.isRegularFile(ref.path(),LinkOption.NOFOLLOW_LINKS)&&Files.size(ref.path())==ref.fileBytes(),"packed object path/size");
  var slot=SelectedPackedScratch.borrow(ref.length());
  if(slot==null)return reader.read(Objects.requireNonNull(readCommitted(root,digest,limit)));
  try(slot){
   byte[] raw=slot.raw;
   try(var channel=FileChannel.open(ref.path(),StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){readExact(channel,ByteBuffer.wrap(raw),ref.offset());}
   req(sha(raw).equals(digest),"selected packed object SHA");
   if(slot.reused){
    long n=SCRATCH_HITS.incrementAndGet(),saved=SCRATCH_BYTES.addAndGet(raw.length);
    long sh=SCRATCH_SHADOW.get();
    if((sh<128||(n&4095)==0)&&Boolean.getBoolean("pnxterra.fixture.selectedPackedScratchShadow")){
     req(Arrays.equals(raw,readCommitted(root,digest,limit)),"selected scratch independent raw shadow mismatch");
     sh=SCRATCH_SHADOW.incrementAndGet();if(sh<=8||sh==128||(sh&127)==0)System.out.println("P121_PACKED_SCRATCH_SHADOW n="+sh);
    }
    if(n<=8||(n&4095)==0)System.out.println("P121_PACKED_SCRATCH_REUSE n="+n+" savedBytes="+saved+" slots="+SelectedPackedScratch.allocated());
   }
   T result=reader.read(raw);req(result!=raw,"selected scratch escaped");return result;
  }
 }
 static byte[] readCommitted(Path root,String digest,long limit)throws IOException{''')
p.write_text(s)
p=P/"stage364-packed-cow/CowNativeIndex.java";s=p.read_text()
s=once(s,' static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{',''' private static final boolean PACKED_SCRATCH=Boolean.getBoolean("pnxterra.fixture.selectedPackedScratch");
 private static <T>T withSelectedObject(Path root,String h,long limit,PackedCowObjects.SelectedReader<T> reader)throws IOException{
  if(!PACKED_SCRATCH||Files.exists(object(root,h),LinkOption.NOFOLLOW_LINKS))return reader.read(read(root,h,limit));
  return PackedCowObjects.withSelected(root,h,limit,reader);
 }
 static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{''')
s=once(s,'''  if(h.isEmpty())return null;Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){''','''  if(h.isEmpty())return null;
  return withSelectedObject(root,h,MAX_PAGE,raw->selectedPageRefBytes(raw,bucket,wanted));
 }
 private static Ref selectedPageRefBytes(byte[] raw,int bucket,Key wanted)throws IOException{
  Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(raw))){''')
s=once(s,'''   Objects.requireNonNull(rowLease);byte[] raw=read(root,r.sha(),r.bytes());req(raw.length==r.bytes(),"native selected shard length");
   byte[] selected=selectedRow(raw,k,key);''','''   Objects.requireNonNull(rowLease);
   return withSelectedObject(root,r.sha(),r.bytes(),raw->{
   req(raw.length==r.bytes(),"native selected shard length");
   byte[] selected=selectedRow(raw,k,key);''')
s=once(s,'''   return selected;
  }
 }''','''   return selected;
   });
  }
 }''')
p.write_text(s)
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java");s=p.read_text()
s=once(s,'''closeResources(()->{
                if(closed||poisoned||!nativeResourcesOpen||channel.size()==0)return;''','''closeResources(()->{
                SelectedPackedScratch.clearIdle();
                if(closed||poisoned||!nativeResourcesOpen||channel.size()==0)return;''')
s=once(s,'''            if(!ROLL_HEAP_RELIEF)throw pressure;
            boolean trimmed;''','''            if(!ROLL_HEAP_RELIEF)throw pressure;
            SelectedPackedScratch.clearIdle();
            boolean trimmed;''')
p.write_text(s)
