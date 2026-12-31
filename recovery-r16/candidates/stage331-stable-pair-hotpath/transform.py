from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage331 exact preimage mismatch: "+a[:100])
 s=s.replace(a,b)
once("    private static final AtomicLong STABLE_MEMO_HITS=new AtomicLong(),STABLE_SHADOW_CHECKS=new AtomicLong();","""    private static final AtomicLong STABLE_MEMO_HITS=new AtomicLong(),STABLE_SHADOW_CHECKS=new AtomicLong();
    private static final java.util.concurrent.atomic.AtomicBoolean STABLE_HIT_WITNESS=new java.util.concurrent.atomic.AtomicBoolean(),STABLE_SHADOW_WITNESS=new java.util.concurrent.atomic.AtomicBoolean(),STABLE_PAIR_WITNESS=new java.util.concurrent.atomic.AtomicBoolean();
    // Hot counters are anchor-local under the existing owner-thread condition.
    // Aggregate only full batches, so reported totals are explicitly lower bounds.
    private long stableHitLocal,stableShadowLocal;
    private void noteStableHit(){
        long local=++stableHitLocal;
        if(local==1&&STABLE_HIT_WITNESS.compareAndSet(false,true))System.out.println("P121_STABLE_MEMO_HITS witness=true");
        if((local&65535L)==0){long total=STABLE_MEMO_HITS.addAndGet(65536L);
            if((total&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS lowerBound="+total);
        }
    }
    private void noteStableShadow(){
        if(Thread.currentThread()!=stableMemoOwner){
            if(STABLE_SHADOW_WITNESS.compareAndSet(false,true))System.out.println("P121_STABLE_MEMO_SHADOW_MATCH witness=true");
            return;
        }
        long local=++stableShadowLocal;
        if(local==1&&STABLE_SHADOW_WITNESS.compareAndSet(false,true))System.out.println("P121_STABLE_MEMO_SHADOW_MATCH witness=true");
        if((local&65535L)==0){long total=STABLE_SHADOW_CHECKS.addAndGet(65536L);
            if((total&1048575L)==0)System.out.println("P121_STABLE_MEMO_SHADOW_MATCH lowerBound="+total);
        }
    }""")
once("""    private int stableViewPairs;
    private BlockState memoStableView(org.powernukkitx.block.BlockState base,org.powernukkitx.block.BlockState fluid){
        if(Thread.currentThread()!=stableMemoOwner)return PNXBlockStateDelegate.fromLayers(base,fluid);
        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);
        if(cached!=null){
            long n=STABLE_MEMO_HITS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS "+n);
            return cached;
        }
        if(stableViewPairs>=512){stableViews.clear();stableViewPairs=0;byFluid=null;}
        if(byFluid==null){byFluid=new java.util.IdentityHashMap<>();stableViews.put(base,byFluid);}
        BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;
        return result;
    }""","""    private int stableViewPairs;
    private org.powernukkitx.block.BlockState lastStableBase,lastStableFluid;
    private BlockState lastStableView;\n    private boolean pairWitnessChecked;
    private BlockState rememberStable(org.powernukkitx.block.BlockState base,org.powernukkitx.block.BlockState fluid,BlockState view){
        lastStableBase=base;lastStableFluid=fluid;lastStableView=view;return view;
    }
    private BlockState memoStableView(org.powernukkitx.block.BlockState base,org.powernukkitx.block.BlockState fluid){
        if(Thread.currentThread()!=stableMemoOwner)return PNXBlockStateDelegate.fromLayers(base,fluid);
        if(lastStableView!=null&&base==lastStableBase&&fluid==lastStableFluid){
            if(!pairWitnessChecked){pairWitnessChecked=true;if(STABLE_PAIR_WITNESS.compareAndSet(false,true))System.out.println("P121_STABLE_PAIR_HIT witness=true");}
            noteStableHit();return lastStableView;
        }
        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);
        if(cached!=null){noteStableHit();return rememberStable(base,fluid,cached);}
        if(stableViewPairs>=512){stableViews.clear();stableViewPairs=0;byFluid=null;}
        if(byFluid==null){byFluid=new java.util.IdentityHashMap<>();stableViews.put(base,byFluid);}
        BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;
        return rememberStable(base,fluid,result);
    }""")
once("""            long n=STABLE_SHADOW_CHECKS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_SHADOW_MATCH "+n);""","            noteStableShadow();")
p.write_text(s)
