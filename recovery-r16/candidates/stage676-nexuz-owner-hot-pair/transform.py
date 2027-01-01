"""Stage676 exact operator-shaped hot pair; no coordinate cache or fixture dependency."""
from pathlib import Path
import subprocess,sys

S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
D=S.parent/"PNXBlockStateDelegate.java"
B=Path("src/main/java/org/powernukkitx/block/BlockState.java")
I=Path("src/main/java/org/powernukkitx/block/BlockStateImpl.java")
PATCH=Path("recovery-r16/candidates/stage285-adaptive-reach/adaptive64-128.patch")
def pin(p,expected):
    actual=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
    if actual!=expected:raise SystemExit(f"Stage676 preimage mismatch {p}: {actual} != {expected}")

if sys.argv[1:]==["--pins"]:
    pin(S,"7b1e4f1049f6204c43698862becfbb2b8c78dfbe")
    pin(D,"adee0f12d334aeeb6a8c8b81183021d3e607ca5c")
    pin(B,"1b0ff28292feecbe4d2cab4fb6a29ee2f337456b")
    pin(I,"58d9affd93a7ab6019eb3b124d7e3e24ea322eed")
    pin(PATCH,"c3f503209e9528e73d4e1df29810e9e37cbd797a")
    raise SystemExit(0)
if sys.argv[1:]:raise SystemExit("use --pins or no arguments")
# Exact independently reconstructed original + Stage285's three source hunks.
# No other Stage671b source patch touches this class.
pin(S,"f77cf6e0a2e1885c590530ca5da8547953df3387")
s=S.read_text()
a="    private final AtomicLong unavailableTerrainReads = new AtomicLong();"
b="""    // Stable anchor path only, native immutable BlockStateImpl exact class guard.
    // The existing stableLayer calls (and all source/target read guards) stay unchanged.
    private static final boolean STABLE_HOT_PAIR=Boolean.getBoolean("pnxterra.stable.hotPair");
    private static final boolean STABLE_HOT_TRACE=Boolean.getBoolean("pnxterra.stable.hotPairTrace");
    private final OwnerStableViews<org.powernukkitx.block.BlockState,BlockState> stableHotViews =
            STABLE_HOT_PAIR ? new OwnerStableViews<>(PNXBlockStateDelegate::fromLayers,PNXServerWorld::verifyStableHotView,STABLE_HOT_TRACE) : null;

    private static void verifyStableHotView(org.powernukkitx.block.BlockState base,
                                            org.powernukkitx.block.BlockState fluid,
                                            BlockState view,BlockState fresh){
        if(view.getClass()!=fresh.getClass() || view.getHandle()!=base || fresh.getHandle()!=base ||
                !view.matches(fresh)||!fresh.matches(view))
            throw new IllegalStateException("Stage676 native stable view mismatch");
        if(view instanceof PNXBlockStateDelegate.Waterlogged old &&
                fresh instanceof PNXBlockStateDelegate.Waterlogged check &&
                (old.waterlogged()!=check.waterlogged() || old.waterState()!=check.waterState()))
            throw new IllegalStateException("Stage676 native stable fluid identity mismatch");
    }

    private BlockState wrapStableLayers(org.powernukkitx.block.BlockState base,
                                        org.powernukkitx.block.BlockState fluid){
        if(!STABLE_HOT_PAIR || base.getClass()!=org.powernukkitx.block.BlockStateImpl.class ||
                fluid.getClass()!=org.powernukkitx.block.BlockStateImpl.class)
            return PNXBlockStateDelegate.fromLayers(base,fluid);
        return stableHotViews.lookup(base,fluid);
    }

"""+a
old="            return PNXBlockStateDelegate.fromLayers(stableLayer(tx,x,y,z,0),stableLayer(tx,x,y,z,1));"
new="            return wrapStableLayers(stableLayer(tx,x,y,z,0),stableLayer(tx,x,y,z,1));"
assert s.count(a)==s.count(old)==1 and b not in s and new not in s
updated=s.replace(a,b).replace(old,new)
assert updated.replace(b,a).replace(new,old)==s
S.write_text(updated)
pin(S,"8dcb05af78c9692d5c1682a77ea6687efd28932a")
print("P121_STAGE676_EXACT_OPERATOR_HOT_SOURCE",subprocess.check_output(["git","hash-object",str(S)],text=True).strip())
