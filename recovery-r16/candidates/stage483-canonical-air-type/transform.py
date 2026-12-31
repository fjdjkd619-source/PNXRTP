from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockType.java")
s=p.read_text()
a='''    @Override
    public boolean isSolid() {
        return innerBlockState.toBlock().isSolid();
    }'''
b='''    private static final boolean FAST_CANONICAL_AIR=Boolean.getBoolean("pnxterra.fixture.fastCanonicalAirType");
    private static final boolean SHADOW_AIR=Boolean.getBoolean("pnxterra.fixture.fastCanonicalAirTypeShadow");
    private static volatile int airProof; // 0 unobserved, 1 exact registry proof, -1 fallback
    private static final ThreadLocal<long[]> airCounts=ThreadLocal.withInitial(()->new long[1]);
    private static final java.util.concurrent.atomic.AtomicInteger airShadows=new java.util.concurrent.atomic.AtomicInteger();
    private static boolean proveAir(){
        int known=airProof;if(known!=0)return known==1;
        synchronized(PNXBlockType.class){
            if(airProof==0){
                var block=org.powernukkitx.block.BlockAir.STATE.toBlock();
                boolean exact=block!=null&&block.getClass()==org.powernukkitx.block.BlockAir.class
                    &&BlockID.AIR.equals(block.getId())&&!block.isSolid();
                airProof=exact?1:-1;
                if(exact)System.out.println("P121_AIR_TYPE_PROOF nativeClass=BlockAir solid=false");
            }
            return airProof==1;
        }
    }
    @Override
    public boolean isSolid() {
        // Only the exact canonical singleton registered vanilla air. No ID
        // aliases, no arbitrary solidity cache, no custom or state-dependent
        // blocks. The detached BlockAir definition is immutable and nonsolid.
        if(FAST_CANONICAL_AIR&&innerBlockState==org.powernukkitx.block.BlockAir.STATE&&proveAir()){
            if(SHADOW_AIR&&airShadows.get()<128&&airShadows.incrementAndGet()<=128){
                if(innerBlockState.toBlock().isSolid())throw new AssertionError("canonical air solidity shadow mismatch");
                if(airShadows.get()==128)System.out.println("P121_AIR_TYPE_SHADOW n=128");
            }
            long n=++airCounts.get()[0];if(n==1||(n&65535)==0)System.out.printf("P121_AIR_TYPE_FAST n=%d thread=%s%n",n,Thread.currentThread().getName());
            return false;
        }
        return innerBlockState.toBlock().isSolid();
    }'''
assert s.count(a)==1
p.write_text(s.replace(a,b))
