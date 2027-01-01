from pathlib import Path
from hashlib import sha256
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
P=Path("recovery-r16/candidates/stage645-source-stage-profile/run.py")
def edit(path,changes):
 s=path.read_text();before=sha256(s.encode()).hexdigest()
 for old,new in changes:
  assert s.count(old)==1,(str(path),s.count(old),old[:150])
  s=s.replace(old,new)
 path.write_text(s)
 print("P121_STABLE_HOT_PAIR_TRANSFORM",path,before,sha256(s.encode()).hexdigest())
# After stage310 + 315 and source phase transforms. No native core or content edits.
edit(S/"delegate/PNXServerWorld.java",[
("""    private int stableViewPairs;
    private BlockState memoStableView""","""    private int stableViewPairs;
    private static final boolean HOT_PAIR=Boolean.getBoolean("pnxterra.fixture.stableHotPair");
    private static final AtomicLong HOT_PAIR_IDS=new AtomicLong();
    private final long hotPairId=HOT_PAIR?HOT_PAIR_IDS.incrementAndGet():0L;
    private final StableViewHotPair<org.powernukkitx.block.BlockState,BlockState> hotPair=HOT_PAIR?new StableViewHotPair<>():null;
    private long hotPairHits;
    private void memoHit(){
        long n=STABLE_MEMO_HITS.incrementAndGet();
        if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS "+n);
    }
    private BlockState memoStableView"""),
("""        if(Thread.currentThread()!=stableMemoOwner)return PNXBlockStateDelegate.fromLayers(base,fluid);
        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);
        if(cached!=null){
            long n=STABLE_MEMO_HITS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS "+n);
            return cached;
        }
        if(stableViewPairs>=512){stableViews.clear();stableViewPairs=0;byFluid=null;}
        if(byFluid==null){byFluid=new java.util.IdentityHashMap<>();stableViews.put(base,byFluid);}
        BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;
        return result;""","""        if(Thread.currentThread()!=stableMemoOwner)return PNXBlockStateDelegate.fromLayers(base,fluid);
        // Keep both layer reads, guard and all original cache-clear decisions.
        // On owner-thread identity hit the same authoritative map object is reused.
        if(HOT_PAIR){
            BlockState hot=hotPair.find(base,fluid);
            if(hot!=null){
                long n=++hotPairHits;
                if(n<=4||(n&4095L)==0){
                    var by=stableViews.get(base);
                    if(by==null||by.get(fluid)!=hot)throw new AssertionError("stable hot pair identity mismatch");
                    System.out.printf("P121_STABLE_HOT_PAIR id=%d n=%d exact=true skipped=%d%n",hotPairId,n,2L*(n-(n<=4?n:4+n/4096)));
                }
                memoHit();return hot;
            }
        }
        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);
        if(cached!=null){
            if(HOT_PAIR)hotPair.remember(base,fluid,cached);
            memoHit();return cached;
        }
        if(stableViewPairs>=512){if(HOT_PAIR)hotPair.clear();stableViews.clear();stableViewPairs=0;byFluid=null;}
        if(byFluid==null){byFluid=new java.util.IdentityHashMap<>();stableViews.put(base,byFluid);}
        BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;
        if(HOT_PAIR)hotPair.remember(base,fluid,result);
        return result;""")
])
r=P.read_text();old="'-Dpnxterra.fixture.sourceRootPhaseProfile='+os.getenv('PNX_SOURCE_ROOT_PHASE_PROFILE','false'),"
assert r.count(old)==2
P.write_text(r.replace(old,old+"'-Dpnxterra.fixture.stableHotPair='+os.getenv('PNX_STABLE_HOT_PAIR','false'),"))
