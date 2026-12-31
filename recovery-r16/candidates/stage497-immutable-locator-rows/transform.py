from pathlib import Path
P=Path("recovery-r16/candidates")
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage497 exact preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=P/"stage386-selected-cow-retire/PackedCowObjects.java";s=p.read_text()
s=once(s,''' static byte[] read(Path root,String digest,long limit)throws IOException{''',''' record CommittedLocation(Path path,int offset,int length,long fileBytes){}
 /** For the optional immutable selected-row read cache only. A staging
  * transaction never participates, since staged objects are not immutable. */
 static CommittedLocation committedLocation(Path root,String digest,long limit)throws IOException{
  if(ACTIVE.get()!=null)return null;
  Ref ref=find(canon(root),digest);if(ref==null)return null;
  req(ref.offset()>=0&&ref.length()>=0&&ref.length()<=limit&&ref.offset()<=ref.fileBytes()-ref.length(),"selected packed identity bounds");
  return new CommittedLocation(ref.path(),ref.offset(),ref.length(),ref.fileBytes());
 }
 static byte[] read(Path root,String digest,long limit)throws IOException{''')
p.write_text(s)
p=P/"stage364-packed-cow/CowNativeIndex.java";s=p.read_text()
s=once(s,''' static byte[] getAdmitted(Path root,Open o,String family,String key,JournalHeapBudget.LookupEnvelope envelope)throws IOException{
  int id=NativeShardCatalog.shard''',''' static byte[] getAdmitted(Path root,Open o,String family,String key,JournalHeapBudget.LookupEnvelope envelope)throws IOException{
  return getAdmitted(root,o,family,key,envelope,null);
 }
 static byte[] getAdmitted(Path root,Open o,String family,String key,JournalHeapBudget.LookupEnvelope envelope,ImmutableLocatorRows selectedCache)throws IOException{
  int id=NativeShardCatalog.shard''')
s=once(s,'''   byte[] selected=selectedRow(raw,k,key);''','''   byte[] selected=selectedRow(raw,k,key);''') if False else s
# Replace only the actual admitted raw read, retain full shadow checks.
a='''   Objects.requireNonNull(rowLease);byte[] raw=read(root,r.sha(),r.bytes());req(raw.length==r.bytes(),"native selected shard length");
   byte[] selected=selectedRow(raw,k,key);
   if(shadow){req(Arrays.equals(selected,rows(raw,k).get(key)),"bounded selected native row shadow mismatch");System.out.println("P121_BOUNDED_COW_SHADOW_PASS");}'''
b='''   Objects.requireNonNull(rowLease);
   byte[] selected;
   if(selectedCache!=null&&!shadow)selected=selectedCache.select(root,r,k,key);
   else{
    byte[] raw=read(root,r.sha(),r.bytes());req(raw.length==r.bytes(),"native selected shard length");
    selected=selectedRow(raw,k,key);
    if(shadow){req(Arrays.equals(selected,rows(raw,k).get(key)),"bounded selected native row shadow mismatch");System.out.println("P121_BOUNDED_COW_SHADOW_PASS");}
   }'''
s=once(s,a,b);p.write_text(s)
p=P/"stage397-compact-locator-capacity/CompositeEpoch.java";s=p.read_text()
s=once(s,'''  byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id,envelope);''','''  byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id,envelope,session.selectedLocatorRows());''')
p.write_text(s)
p=P/"stage398-atomic-capacity-boundary/IncrementalEpoch.java";s=p.read_text()
a='''  @Override public void close()throws IOException{try{if(tail!=null)tail.close();}finally{try{lock.close();}finally{lockChannel.close();}}}'''
b='''  private ImmutableLocatorRows selectedRows;
  private boolean selectedRowsDeclined;
  synchronized ImmutableLocatorRows selectedLocatorRows()throws IOException{
   if(!ImmutableLocatorRows.ENABLED||selectedRowsDeclined)return null;
   if(selectedRows==null){
    selectedRows=ImmutableLocatorRows.open();
    if(selectedRows==null)selectedRowsDeclined=true;
   }
   return selectedRows;
  }
  synchronized void releaseSelectedLocatorRows(){
   if(selectedRows!=null){selectedRows.close();selectedRows=null;}
   selectedRowsDeclined=false;
  }
  @Override public void close()throws IOException{
   try{try{if(tail!=null)tail.close();}finally{try{lock.close();}finally{lockChannel.close();}}}
   finally{releaseSelectedLocatorRows();}
  }'''
s=once(s,a,b);p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
a='''        boolean alreadyLocked=lock.isHeldByCurrentThread();
        JournalMaintenanceGate.Lease admitted=admitRollMaintenance(maintenancePath,alreadyLocked);'''
b='''        boolean alreadyLocked=lock.isHeldByCurrentThread();
        if(alreadyLocked&&readOnlyMount!=null&&readOnlyMount.composite()!=null)
            readOnlyMount.composite().session().releaseSelectedLocatorRows();
        JournalMaintenanceGate.Lease admitted=admitRollMaintenance(maintenancePath,alreadyLocked);'''
s=once(s,a,b);p.write_text(s)
