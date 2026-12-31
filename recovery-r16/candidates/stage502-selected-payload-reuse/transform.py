from pathlib import Path
P=Path("recovery-r16/candidates")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage502 exact preimage "+a[:160]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=P/"stage298-sealed-regional-segments/SealedRegionalWal.java";s=p.read_text()
s=once(s,"    static void verifySelectedNativeFrame(byte[] raw,long expected,String world)throws IOException{",'''    record VerifiedSelected(byte[] payload,PlacementJournal.CurrentPlacementHeader header){}
    static void verifySelectedNativeFrame(byte[] raw,long expected,String world)throws IOException{
        verifySelectedNativeFrame(raw,expected,world,false);
    }
    /** Return the same independently owned payload and already fully checked
     * block-only header only to the immediate selected-frame caller. */
    static VerifiedSelected verifySelectedNativeFrame(byte[] raw,long expected,String world,boolean retain)throws IOException{''')
s=once(s,'''        if(n<=8||(n&4095)==0)System.out.printf("P121_SELECTED_NATIVE_VERIFY n=%d blockOnly=%b%n",n,header!=null);
    }''','''        if(n<=8||(n&4095)==0)System.out.printf("P121_SELECTED_NATIVE_VERIFY n=%d blockOnly=%b%n",n,header!=null);
        return retain?new VerifiedSelected(payload,header):null;
    }''')
p.write_text(s)
p=P/"stage398-atomic-capacity-boundary/IncrementalEpoch.java";s=p.read_text()
s=once(s,"  synchronized byte[] readVerifiedFrame(Segment s,long sequence,long offset,int length)throws IOException{",'''  synchronized byte[] readVerifiedFrame(Segment s,long sequence,long offset,int length)throws IOException{
   return readVerifiedFrame(s,sequence,offset,length,null);
  }
  synchronized byte[] readVerifiedFrame(Segment s,long sequence,long offset,int length,SealedRegionalWal.VerifiedSelected[] retained)throws IOException{
   req(retained==null||retained.length==1&&retained[0]==null,"selected retained output ownership");''')
s=once(s,'''   if(Boolean.getBoolean("pnxterra.fixture.selectedNativeVerify"))SealedRegionalWal.verifySelectedNativeFrame(raw,sequence,p.world());
   else try''','''   if(Boolean.getBoolean("pnxterra.fixture.selectedNativeVerify")){
    if(retained==null)SealedRegionalWal.verifySelectedNativeFrame(raw,sequence,p.world());
    else retained[0]=SealedRegionalWal.verifySelectedNativeFrame(raw,sequence,p.world(),true);
   }else try''')
p.write_text(s)
p=P/"stage397-compact-locator-capacity/CompositeEpoch.java";s=p.read_text()
s=once(s," static byte[] readStablePayload(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{",''' private static final boolean REUSE_SELECTED=Boolean.getBoolean("pnxterra.fixture.reuseSelectedPayload");
 private static final java.util.concurrent.atomic.AtomicLong REUSE_N=new java.util.concurrent.atomic.AtomicLong(),REUSE_BYTES=new java.util.concurrent.atomic.AtomicLong(),REUSE_SHADOW=new java.util.concurrent.atomic.AtomicLong(),REUSE_HEADER=new java.util.concurrent.atomic.AtomicLong();
 static byte[] readStablePayload(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{''')
s=once(s,'''   byte[] raw=session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes());req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
   byte[] payload=Arrays.copyOfRange(raw,8,raw.length-4);''','''   SealedRegionalWal.VerifiedSelected[] captured=REUSE_SELECTED&&Boolean.getBoolean("pnxterra.fixture.selectedNativeVerify")?new SealedRegionalWal.VerifiedSelected[1]:null;
   byte[] raw=captured==null?session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes()):session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes(),captured);
   req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
   var verified=captured==null?null:captured[0];
   req(captured==null||verified!=null,"selected verification output missing");
   byte[] payload=verified==null?Arrays.copyOfRange(raw,8,raw.length-4):verified.payload();
   if(verified!=null){
    long n=REUSE_N.incrementAndGet(),saved=REUSE_BYTES.addAndGet(payload.length);
    if(verified.header()!=null)REUSE_HEADER.incrementAndGet();
    if(Boolean.getBoolean("pnxterra.fixture.reuseSelectedPayloadShadow")&&REUSE_SHADOW.get()<128){
     long sh=REUSE_SHADOW.incrementAndGet();if(sh<=128){
      req(Arrays.equals(payload,Arrays.copyOfRange(raw,8,raw.length-4)),"selected payload shadow mismatch");
      req(verified.header()==null||verified.header().equals(PlacementJournal.currentPlacementHeader(payload)),"selected header shadow mismatch");
      if(sh<=8||sh==128)System.out.printf("P121_SELECTED_PAYLOAD_REUSE_SHADOW n=%d%n",sh);
     }
    }
    if(n<=8||(n&4095)==0)System.out.printf("P121_SELECTED_PAYLOAD_REUSE n=%d bytes=%d header=%d%n",n,saved,REUSE_HEADER.get());
   }''')
s=once(s,'''    var header=PlacementJournal.currentPlacementHeader(payload);req(header.key().stableId().equals(id)&&header.sequence()==l.sequence(),"stable ID/sequence mismatch");''','''    var header=verified!=null&&verified.header()!=null?verified.header():PlacementJournal.currentPlacementHeader(payload);
    req(header.key().stableId().equals(id)&&header.sequence()==l.sequence(),"stable ID/sequence mismatch");''')
p.write_text(s)
