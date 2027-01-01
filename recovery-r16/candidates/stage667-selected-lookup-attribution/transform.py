from pathlib import Path
from hashlib import sha256
import subprocess,sys
BASE=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
P=Path("recovery-r16/candidates")
T="SelectedLookupAttribution."
def pin(p,expected):
 got=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
 assert got==expected,(p,got,expected)
def once(s,a,b):
 assert s.count(a)==1,("Stage667 exact anchor",s.count(a),a)
 return s.replace(a,b)
def modify(p,edits,expected=None):
 s=p.read_text();before=sha256(s.encode()).hexdigest()
 if expected: assert before==expected,("Stage667 exact post-overlay preimage",p,before,expected)
 for a,b in edits:s=once(s,a,b)
 p.write_text(s)
 print("P121_STAGE667_SOURCE",p,before,sha256(s.encode()).hexdigest(),"anchors",len(edits))
if "--pins" in sys.argv:
 pin(BASE/"PlacementJournal.java","eb02198f1c46933a9561bc710f9e398052304d29")
 pin(P/"stage364-packed-cow/CowNativeIndex.java","27f2df759115c381ed0944c74de937fc6b277488")
 pin(P/"stage397-compact-locator-capacity/CompositeEpoch.java","6455e7be397a1cd978dcc7203ecd81070ab50cfb")
 pin(P/"stage502-selected-payload-reuse/transform.py","236ec8e43f4782a32369aef7bd8fcee07e7fe681")
 pin(P/"stage661-target-directory-digest/transform.py","d4512fdf49981c2b330fb3257d738b922cd50b06")
 for n,h in (("NativeTerraOfflineSpawnProbe.java","ae6d53b5966fd9e98814c6ce88d1dec966811ba2"),
             ("R16NetworkReadinessProbe.java","256f7fe421283261babb5551fbc60755a44a8a51"),
             ("run.py","8b979b54b17890bd15c0691cd11fba89a0dc4050"),
             ("cold_mount.py","9473e68eb08fd38d9e3006bea82d6aa44722e101")):
  pin(P/"stage659-native-survival-edge-motion"/n,h)
 print("P121_STAGE667_PINS exact=9")
elif "--fixture" in sys.argv:
 p=Path("network-exp/run.py");s=p.read_text()
 a="'-Dpnxterra.fixture.persistTiming=true',"
 assert s.count(a)==2
 b=a+"'-Dpnxterra.fixture.ownerPersistTrace=true','-Dpnxterra.fixture.singleDigestDirectory=true','-Dpnxterra.fixture.selectedLookupAttribution='+os.environ['PNX_LOOKUP_ATTRIBUTION'],"
 assert b not in s;p.write_text(s.replace(a,b))
 p=Path("network-exp/R16NetworkReadinessProbe.java")
 a="double interval=(now-lastSampleNanos)/1e6;"
 modify(p,[(a,a+'\n   System.out.println("P121_OWNER_HEARTBEAT tid="+Thread.currentThread().threadId()+" wallMs="+System.currentTimeMillis()+" intervalNs="+(now-lastSampleNanos));')])
else:
 # Run only AFTER the unchanged complete Stage661 source overlays. Exact
 # observed Stage661 final PlacementJournal and Stage644 Cow hashes.
 p=BASE/"PlacementJournal.java"
 modify(p,[
 ('''    private byte[] readPlacementBytes(String id)throws IOException {
        if(readOnlyMount!=null&&spoolLocations()){
            byte[] local=placementStore.getLocalForMountedFixture("placements",id);
            return local==null?readOnlyMount.get("placements",id):history.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(local));
        }
        byte[] value=recoveryPlacementBatch == null ? placementStore.get("placements",id)
                : recoveryPlacementBatch.get(id);
        if(value==null||!spoolLocations())return value;
        return history.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(value));
    }''','''    private byte[] readPlacementBytes(String id)throws IOException {
        SelectedLookupAttribution.enterRead();
        try{
        if(readOnlyMount!=null&&spoolLocations()){
            long localStarted=SelectedLookupAttribution.tick();
            byte[] local=placementStore.getLocalForMountedFixture("placements",id);
            SelectedLookupAttribution.elapsed(SelectedLookupAttribution.LOCAL,localStarted);
            long bodyStarted=SelectedLookupAttribution.tick();
            byte[] raw=local==null?readOnlyMount.get("placements",id):history.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(local));
            SelectedLookupAttribution.elapsed(local==null?SelectedLookupAttribution.HISTORY:SelectedLookupAttribution.SPOOL,bodyStarted);
            return raw;
        }
        long fallbackStarted=SelectedLookupAttribution.tick();
        byte[] value=recoveryPlacementBatch == null ? placementStore.get("placements",id)
                : recoveryPlacementBatch.get(id);
        SelectedLookupAttribution.elapsed(SelectedLookupAttribution.FALLBACK_INDEX,fallbackStarted);
        if(value==null||!spoolLocations())return value;
        long spoolStarted=SelectedLookupAttribution.tick();
        byte[] raw=history.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(value));
        SelectedLookupAttribution.elapsed(SelectedLookupAttribution.FALLBACK_SPOOL,spoolStarted);
        return raw;
        }finally{SelectedLookupAttribution.leaveRead();}
    }'''),
 ('''        boolean single=Boolean.getBoolean("pnxterra.fixture.singleDigestDirectory");
        long started=System.nanoTime();''','''        boolean single=Boolean.getBoolean("pnxterra.fixture.singleDigestDirectory");
        try(var lookupTrace=SelectedLookupAttribution.begin()){
        long started=System.nanoTime();'''),
 ('''        System.out.println("P121_STAGE661_DIGEST_DIR n="+FIXTURE_DIGEST_DIR_COUNT.incrementAndGet()+" tid="+Thread.currentThread().threadId()+" single="+single+" x="+target.x()+" z="+target.z()+''','''        long digestSequence=FIXTURE_DIGEST_DIR_COUNT.incrementAndGet();
        System.out.println("P121_STAGE661_DIGEST_DIR n="+digestSequence+" tid="+Thread.currentThread().threadId()+" single="+single+" x="+target.x()+" z="+target.z()+'''),
 ('''        return visit.value();
    }''','''        if(lookupTrace!=null)lookupTrace.emit(digestSequence,target.x(),target.z(),observed[0],observed[1]);
        return visit.value();
        }
    }''')
 ],"8e652bb1276df3e6514c4c97d464903f5e5790d155af143d53862d345ef81a38")
 p=P/"stage364-packed-cow/CowNativeIndex.java"
 modify(p,[
 ('''try(var pageLease=JournalHeapBudget.lookupPhase(envelope,24L*1024*1024)){Objects.requireNonNull(pageLease);r=selectedPageRef(root,h,id&255,k);}''','''long pageStarted=SelectedLookupAttribution.tick();
  try(var pageLease=JournalHeapBudget.lookupPhase(envelope,24L*1024*1024)){Objects.requireNonNull(pageLease);r=selectedPageRef(root,h,id&255,k);}
  SelectedLookupAttribution.elapsed(SelectedLookupAttribution.PAGE,pageStarted);'''),
 ('''Objects.requireNonNull(rowLease);byte[] raw=read(root,r.sha(),r.bytes());req(raw.length==r.bytes(),"native selected shard length");
   byte[] selected=selectedRow(raw,k,key);''','''Objects.requireNonNull(rowLease);long readStarted=SelectedLookupAttribution.tick();
   byte[] raw=read(root,r.sha(),r.bytes());req(raw.length==r.bytes(),"native selected shard length");
   SelectedLookupAttribution.elapsed(SelectedLookupAttribution.ROW_READ,readStarted);
   long rowStarted=SelectedLookupAttribution.tick();
   byte[] selected=selectedRow(raw,k,key);
   SelectedLookupAttribution.elapsed(SelectedLookupAttribution.ROW_PARSE,rowStarted);''')
 ],"4b6cb6e1ddc3f0c91b17c35539eb751ce07d7e3b490c9825b2f6b1ea48da21f1")
 p=P/"stage397-compact-locator-capacity/CompositeEpoch.java"
 modify(p,[
 ('''  byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id,envelope);if(value==null)return null;var l=decode(value);''','''  long locatorStarted=SelectedLookupAttribution.tick();
  byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id,envelope);
  SelectedLookupAttribution.elapsed(SelectedLookupAttribution.LOCATOR,locatorStarted);
  if(value==null)return null;var l=decode(value);'''),
 ('''   byte[] raw=captured==null?session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes()):session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes(),captured);
   req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");''','''   long frameStarted=SelectedLookupAttribution.tick();
   byte[] raw=captured==null?session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes()):session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes(),captured);
   SelectedLookupAttribution.elapsed(SelectedLookupAttribution.FRAME,frameStarted);
   long semanticStarted=SelectedLookupAttribution.tick();
   req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
   SelectedLookupAttribution.elapsed(SelectedLookupAttribution.SEMANTIC,semanticStarted);''')
 ],"1ed379a6c54157fd00d15983e022a8d12cdec3468435b296650c0248b0fd7b42")
