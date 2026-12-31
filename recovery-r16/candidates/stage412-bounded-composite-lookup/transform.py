from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage412 preimage "+a[:140]+" "+str(s.count(a)))
    return s.replace(a,b)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,'''                try(var lease=JournalHeapBudget.reserve(192L*1024L*1024L)){
                    Objects.requireNonNull(lease);
                    if(family.equals("placements"))return CompositeEpoch.readStablePayload(composite.authority(),composite.session(),composite.roots(),key);
                    return CowNativeIndex.get(composite.authority().resolve("metadata"),composite.roots().metadata(),family,key);
                }''','''                // Layered exact file-bound admission instead of a nested maximum-size
                // reservation for even a small metadata row during active-tail recovery.
                if(family.equals("placements"))return CompositeEpoch.readStablePayload(composite.authority(),composite.session(),composite.roots(),key);
                return CowNativeIndex.getAdmitted(composite.authority().resolve("metadata"),composite.roots().metadata(),family,key);''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage364-packed-cow/CowNativeIndex.java");s=p.read_text()
a=''' static byte[] get(Path root,Open o,String family,String key)throws IOException{
  int id=NativeShardCatalog.shard(family,key);var k=new Key(family,id);var r=loadPage(root,o.pages().get(id&255),id&255).get(k);return r==null?null:rows(read(root,r.sha(),MAX_SHARD),k).get(key);
 }'''
s=once(s,a,''' private static final java.util.concurrent.atomic.AtomicInteger LOOKUP_LOG=new java.util.concurrent.atomic.AtomicInteger(),LOOKUP_SHADOW=new java.util.concurrent.atomic.AtomicInteger();
 /** Validate complete canonical shard framing, route, CRC and order; only copy requested row. */
 static byte[] selectedRow(byte[] raw,Key key,String wanted)throws IOException{
  req(raw.length>=20&&raw.length<=MAX_SHARD,"native shard bounds");var crc=new CRC32C();crc.update(raw,0,raw.length-4);
  req((int)crc.getValue()==ByteBuffer.wrap(raw,raw.length-4,4).getInt(),"native shard CRC");
  byte[] selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(raw,0,raw.length-4))){
   req(in.readInt()==MAGIC&&in.readInt()==1,"native shard header");int n=in.readInt(),payload=in.readInt();req(n>=0&&n<=4096&&payload==raw.length-20,"native shard counts");
   String prior=null;
   for(int i=0;i<n;i++){
    int kl=in.readInt(),vl=in.readInt();req(kl>0&&kl<=4096&&vl>=0&&vl<=64*1024*1024&&kl+(long)vl<=in.available(),"native row bounds");
    String k=utf(in.readNBytes(kl));req(NativeShardCatalog.shard(key.family(),k)==key.shard()&&(prior==null||prior.compareTo(k)<0),"native row sorted route");
    if(k.equals(wanted)){selected=in.readNBytes(vl);req(selected.length==vl,"selected native value truncation");}
    else in.skipNBytes(vl);
    prior=k;
   }
   req(in.read()==-1,"native shard trailing");
  }
  return selected;
 }
 static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){
   req(in.readInt()==PAGE&&in.readInt()==1&&in.readInt()==bucket,"COW page format");int n=in.readInt();req(n>0&&n<=65536,"COW page count");Key prior=null;
   for(int i=0;i<n;i++){Key k=new Key(family(in.readUTF()),in.readInt());long bytes=in.readLong();String sha=hash(in.readUTF());req(k.shard()>=0&&k.shard()<4096&&(k.shard()&255)==bucket&&bytes>=20&&bytes<=MAX_SHARD&&(prior==null||prior.compareTo(k)<0),"COW page index route");if(k.equals(wanted))selected=new Ref(k,bytes,sha);prior=k;}
   req(in.read()==-1,"page trailing");
  }return selected;
 }
 static byte[] get(Path root,Open o,String family,String key)throws IOException{
  int id=NativeShardCatalog.shard(family,key);var k=new Key(family,id);var r=loadPage(root,o.pages().get(id&255),id&255).get(k);return r==null?null:rows(read(root,r.sha(),MAX_SHARD),k).get(key);
 }
 static byte[] getAdmitted(Path root,Open o,String family,String key)throws IOException{
  int id=NativeShardCatalog.shard(family,key);var k=new Key(family,id);Ref r;String h=o.pages().get(id&255);
  if(h.isEmpty())return null;
  // Exact same complete page validation, no retained map of 65,536 refs.
  // 8 MiB raw page plus packed-index read and decoded key scratch.
  try(var pageLease=JournalHeapBudget.reserve(24L*1024*1024)){Objects.requireNonNull(pageLease);r=selectedPageRef(root,h,id&255,k);}
  if(r==null)return null;
  // Exact authenticated page length bounds raw bytes + one copied value and scratch.
  boolean shadow=Boolean.getBoolean("pnxterra.fixture.boundedLookupShadow")&&LOOKUP_SHADOW.get()<128&&LOOKUP_SHADOW.getAndIncrement()<128;
  long reserved=JournalHeapBudget.estimateWeight(r.bytes(),shadow?3:2,8L*1024*1024);
  try(var rowLease=JournalHeapBudget.reserve(reserved)){
   Objects.requireNonNull(rowLease);byte[] raw=read(root,r.sha(),r.bytes());req(raw.length==r.bytes(),"native selected shard length");
   byte[] selected=selectedRow(raw,k,key);
   if(shadow){req(Arrays.equals(selected,rows(raw,k).get(key)),"bounded selected native row shadow mismatch");System.out.println("P121_BOUNDED_COW_SHADOW_PASS");}
   if(LOOKUP_LOG.get()<16&&LOOKUP_LOG.getAndIncrement()<16)System.out.printf("P121_BOUNDED_COW_LOOKUP shard=%d reserve=%d selected=%d%n",r.bytes(),reserved,selected==null?0:selected.length);
   return selected;
  }
 }''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage397-compact-locator-capacity/CompositeEpoch.java");s=p.read_text()
s=once(s,'byte[] value=CowNativeIndex.get(dir.resolve("locator"),roots.locator(),FAMILY,id);','byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id);')
a='''  var seg=session.segmentFor(l.sequence());req((l.file()==null||seg.file().equals(l.file()))&&seg.sha().equals(l.segmentSha())&&l.offset()<=seg.bytes()-l.bytes(),"locator/authority segment binding");
  byte[] raw=session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes());req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
  var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"selected native placement");
  var p=(JournalEvent.PlacementCommitted)event;req(p.record().key().stableId().equals(id)&&p.sequence()==l.sequence(),"stable ID/sequence mismatch");return Arrays.copyOfRange(raw,8,raw.length-4);'''
s=once(s,a,'''  var seg=session.segmentFor(l.sequence());req((l.file()==null||seg.file().equals(l.file()))&&seg.sha().equals(l.segmentSha())&&l.offset()<=seg.bytes()-l.bytes(),"locator/authority segment binding");
  // Selected immutable locator supplies an exact bounded frame length; keep a
  // conservative decoded expansion allowance and do not reserve 192 MiB for
  // each tiny historical leaf beneath existing recovery admission.
  long reserved=JournalHeapBudget.estimateWeight(l.bytes(),5,16L*1024*1024);
  if(Boolean.getBoolean("pnxterra.fixture.directLocatorShadow"))reserved=Math.max(reserved,192L*1024*1024);
  try(var lease=JournalHeapBudget.reserve(reserved)){
   Objects.requireNonNull(lease);
   byte[] raw=session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes());req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
   var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"selected native placement");
   var p=(JournalEvent.PlacementCommitted)event;req(p.record().key().stableId().equals(id)&&p.sequence()==l.sequence(),"stable ID/sequence mismatch");return Arrays.copyOfRange(raw,8,raw.length-4);
  }''')
p.write_text(s)
