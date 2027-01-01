from pathlib import Path
import subprocess,sys
D=Path("recovery-r16/candidates/stage662-secondary-hot-pair")
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
P=Path("recovery-r16/candidates/stage651-stable-view-hot-pair")
def pin(path,sha):
    assert subprocess.check_output(["git","hash-object",str(path)],text=True).strip()==sha,(path,sha)
def replace_once(s,old,new):
    assert s.count(old)==1 and new not in s,(s.count(old),old[:150])
    return s.replace(old,new)
if sys.argv[1:]==["--fixture"]:
    src=Path("network-exp/run.py")
    pin(src,"b5eee75b7befefdff305ce52d51f0017df9a3779")
    s=src.read_text()
    old="'-Dpnxterra.stable.memo=true',"
    new=old+"'-Dpnxterra.fixture.stableHotPair=true','-Dpnxterra.fixture.stableHotPairSecondary='+os.environ['PNX_SECONDARY_HOT_PAIR'],"
    assert s.count(old)==2 and new not in s
    src.write_text(s.replace(old,new))
    print("P121_STAGE662_NATIVE_FLAGS bothFreshCold=2 stablePrimary=true secondaryByArm=true")
elif not sys.argv[1:]:
    pin(P/"StableViewHotPair.java","3095e0cc7f184dc23757b611416674a87bf2d665")
    pin(Path("recovery-r16/candidates/stage656-hot-pair-serialized/transform.py"),"e213d0553224409d1c78aa346a8c2f8a04076b13")
    s=S.read_text()
    old='''    private final StableViewHotPair<org.powernukkitx.block.BlockState,BlockState> hotPair=HOT_PAIR?new StableViewHotPair<>():null;
    private long hotPairHits;'''
    new='''    private static final boolean SECOND_HOT_PAIR=Boolean.getBoolean("pnxterra.fixture.stableHotPairSecondary");
    private final StableViewHotPair<org.powernukkitx.block.BlockState,BlockState> hotPair=HOT_PAIR?new StableViewHotPair<>(SECOND_HOT_PAIR):null;
    private long hotPairHits, hotPairShadowed, secondaryHits, secondaryShadowed;
    private static boolean sampledHotPair(long n){return n<=4||(n&4095L)==0;}
    private void hotPairWitness(String label,long n,long shadowed){
        System.out.println(label+" id="+hotPairId+" n="+n+" exact=true shadowed="+shadowed+" skipped="+(2L*(n-shadowed))+" secondary="+SECOND_HOT_PAIR);
    }'''
    s=replace_once(s,old,new)
    old='''                long n=++hotPairHits;
                if(n<=4||(n&4095L)==0){
                    var by=stableViews.get(base);
                    if(by==null||by.get(fluid)!=hot)throw new AssertionError("stable hot pair identity mismatch");
                    System.out.println("P121_STABLE_HOT_PAIR id="+hotPairId+" n="+n+" exact=true skipped="+(2L*(n-(n<=4?n:4+n/4096))));
                }
                memoHit();return hot;'''
    new='''                long n=++hotPairHits;
                boolean second=hotPair.wasSecondary();
                long secondaryN=second?++secondaryHits:0;
                boolean primarySample=sampledHotPair(n), secondarySample=second&&sampledHotPair(secondaryN);
                if(primarySample||secondarySample){
                    var by=stableViews.get(base);
                    if(by==null||by.get(fluid)!=hot)throw new AssertionError("stable hot pair identity mismatch");
                    hotPairShadowed++;
                    if(second)secondaryShadowed++;
                }
                if(primarySample)hotPairWitness("P121_STAGE662_PAIR",n,hotPairShadowed);
                if(secondarySample)hotPairWitness("P121_STAGE662_PAIR_SECOND",secondaryN,secondaryShadowed);
                memoHit();return hot;'''
    s=replace_once(s,old,new)
    # Both original owner check and bounded map clear must remain exactly once.
    assert s.count("if(Thread.currentThread()!=stableMemoOwner)return PNXBlockStateDelegate.fromLayers(base,fluid);")==1
    assert s.count("if(stableViewPairs>=512){if(HOT_PAIR)hotPair.clear();stableViews.clear();stableViewPairs=0;byFluid=null;}")==1
    S.write_text(s)
    (P/"StableViewHotPair.java").write_text((D/"StableViewHotPair.java").read_text())
    print("P121_STAGE662_SECONDARY_NATIVE_TRANSFORM exactAnchors=4")
else: raise SystemExit("use no args or --fixture")
