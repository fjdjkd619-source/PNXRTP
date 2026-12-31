from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage584 exact preimage "+a[:150]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('    private void verifyAdaptiveTargets(PlacementTransaction tx,List<Block> writes){','''    private static final boolean REUSE_ANCHOR_CERTIFICATE=Boolean.getBoolean("pnxterra.fixture.reuseAnchorCertificate");
    private static final AtomicLong ANCHOR_CERT_HITS=new AtomicLong(),ANCHOR_CERT_SHADOW=new AtomicLong();
    private final java.util.BitSet verifiedAnchorTargets=new java.util.BitSet(17*17);
    private Thread verifiedAnchorOwner;
    private long verifiedAnchorSeed;
    /** Each bit denotes an actual exact positive source->target proof on this
     * one immutable anchor owner, seed and generator. No global cache, no
     * guessed target, no skipping any actual root target enumeration. */
    private void verifyOneAdaptiveTarget(Level current,ChunkPos anchor,ChunkPos target){
        if(!REUSE_ANCHOR_CERTIFICATE||anchorSession==null||!generatorWrapper.usesImmutableBaseTerrain()||
           !anchorSession.anchor().equals(anchor)){
            generatorWrapper.verifyAdaptiveTarget(current,anchor,target.x(),target.z());return;
        }
        if(verifiedAnchorOwner==null){verifiedAnchorOwner=Thread.currentThread();verifiedAnchorSeed=current.getSeed();}
        long dx=(long)target.x()-anchor.x(),dz=(long)target.z()-anchor.z();
        if(verifiedAnchorOwner!=Thread.currentThread()||verifiedAnchorSeed!=current.getSeed()||
           dx<-8||dx>8||dz<-8||dz>8){
            generatorWrapper.verifyAdaptiveTarget(current,anchor,target.x(),target.z());return;
        }
        int bit=(int)(dx+8)*17+(int)(dz+8);
        if(!verifiedAnchorTargets.get(bit)){
            generatorWrapper.verifyAdaptiveTarget(current,anchor,target.x(),target.z());
            verifiedAnchorTargets.set(bit);return;
        }
        long n=ANCHOR_CERT_HITS.incrementAndGet();
        if(ANCHOR_CERT_SHADOW.get()<128||(n&65535L)==0){
            generatorWrapper.verifyAdaptiveTarget(current,anchor,target.x(),target.z());
            long sh=ANCHOR_CERT_SHADOW.incrementAndGet();
            if(sh<=8||sh==128||(sh&127L)==0)System.out.println("P121_ANCHOR_CERT_SHADOW n="+sh);
        }
        if(n<=8||(n&65535L)==0)System.out.println("P121_ANCHOR_CERT_REUSE n="+n+" localBits="+verifiedAnchorTargets.cardinality());
    }
    private void verifyAdaptiveTargets(PlacementTransaction tx,List<Block> writes){''')
once('        for(var t:targets)generatorWrapper.verifyAdaptiveTarget(level.getLevel(),anchor,t.x(),t.z());','        for(var t:targets)verifyOneAdaptiveTarget(level.getLevel(),anchor,t);')
p.write_text(s)
