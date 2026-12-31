from pathlib import Path
p=Path("recovery-r16/candidates/stage398-atomic-capacity-boundary/IncrementalEpoch.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage471 exact preimage "+a[:120]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('''  Segment segmentFor(long seq)throws IOException{
   req(seq>0&&seq<=p.sealedFrames(),"historical sequence outside sealed root");
   for(var ref:root.pages())if(seq>=ref.first()&&seq<=ref.last())for(var seg:readPage(dir,ref))if(seq>=seg.first()&&seq<=seg.last())return seg;
   throw new IOException("missing historical segment");
  }''','''  private static final boolean PAGE_IDENTITY_CACHE=Boolean.getBoolean("pnxterra.fixture.pageIdentityCache");
  private static final int PAGE_CACHE_LIMIT=4;
  private static final long PAGE_CACHE_BYTES=256*1024L;
  private record VerifiedPage(VerifiedStamp stamp,List<Segment> records){}
  private final LinkedHashMap<PageRef,VerifiedPage> verifiedPages=new LinkedHashMap<>(8,.75f,true);
  private JournalHeapBudget.Lease pageCacheLease;
  private boolean pageCacheDeclined;
  private long pageCacheHits,pageCacheMisses,pageCacheShadows;
  long pageCacheHits(){return pageCacheHits;}long pageCacheMisses(){return pageCacheMisses;}
  int pageCacheEntries(){return verifiedPages.size();}
  Segment segmentFor(long seq)throws IOException{
   req(seq>0&&seq<=p.sealedFrames(),"historical sequence outside sealed root");
   for(var ref:root.pages())if(seq>=ref.first()&&seq<=ref.last()){
    if(PAGE_IDENTITY_CACHE)return selectedVerifiedPage(ref,seq);
    for(var seg:readPage(dir,ref))if(seq>=seg.first()&&seq<=seg.last())return seg;
   }
   throw new IOException("missing historical segment");
  }
  /** Only immutable page metadata authenticated against CURRENT's bound SHA.
   * Fresh inode/device/ctime/mtime/size on every hit; never cache absence,
   * quota, row data, frame bytes, or selected target digests. 4x32 compact
   * records fit an independent 256 KiB lease, no borrowed recovery scope.
   * Non-Unix or optional heap denial uses the original exact decoder. */
  private synchronized Segment selectedVerifiedPage(PageRef ref,long seq)throws IOException{
   if(pageCacheLease==null&&!pageCacheDeclined){
    try{pageCacheLease=JournalHeapBudget.tryRetainThinEnvelope(PAGE_CACHE_BYTES);}
    catch(JournalHeapBudget.HeapAdmissionDeniedException denied){pageCacheDeclined=true;}
   }
   if(pageCacheDeclined){
    for(var seg:readPage(dir,ref))if(seq>=seg.first()&&seq<=seg.last())return seg;
    throw new IOException("missing historical segment");
   }
   Path file=dir.resolve(ref.file());VerifiedStamp before;
   try{before=stamp(file);}catch(UnsupportedOperationException unsupported){
    for(var seg:readPage(dir,ref))if(seq>=seg.first()&&seq<=seg.last())return seg;
    throw new IOException("missing historical segment");
   }
   req(before.bytes()>=12&&before.bytes()<=MAX_PAGE,"page stamp bounds");
   var entry=verifiedPages.get(ref);List<Segment> records;
   if(entry==null||!entry.stamp().equals(before)){
    verifiedPages.remove(ref);records=List.copyOf(readPage(dir,ref));
    req(before.equals(stamp(file)),"page identity changed during verification");
    verifiedPages.put(ref,new VerifiedPage(before,records));pageCacheMisses++;
    while(verifiedPages.size()>PAGE_CACHE_LIMIT)verifiedPages.remove(verifiedPages.keySet().iterator().next());
   }else{records=entry.records();pageCacheHits++;}
   Segment selected=null;for(var seg:records)if(seq>=seg.first()&&seq<=seg.last()){selected=seg;break;}
   if(!before.equals(stamp(file))){verifiedPages.remove(ref);throw new IOException("page changed during selected lookup");}
   req(selected!=null,"missing historical segment");
   if(Boolean.getBoolean("pnxterra.fixture.pageIdentityShadow")&&pageCacheShadows<64){
    req(records.equals(readPage(dir,ref)),"selected page shadow differs");
    pageCacheShadows++;
   }
   long n=pageCacheHits+pageCacheMisses;if(n<=8||(n&4095)==0)
    System.out.printf("P121_PAGE_IDENTITY n=%d hits=%d misses=%d entries=%d shadow=%d%n",n,pageCacheHits,pageCacheMisses,verifiedPages.size(),pageCacheShadows);
   return selected;
  }
  private synchronized void closeVerifiedPageCache(){
   verifiedPages.clear();
   if(pageCacheLease!=null){pageCacheLease.close();pageCacheLease=null;}
  }''')
once('''  @Override public void close()throws IOException{try{if(tail!=null)tail.close();}finally{try{lock.close();}finally{lockChannel.close();}}}''','''  @Override public void close()throws IOException{
   try{try{if(tail!=null)tail.close();}finally{try{lock.close();}finally{lockChannel.close();}}}
   finally{closeVerifiedPageCache();}
  }''')
p.write_text(s)
