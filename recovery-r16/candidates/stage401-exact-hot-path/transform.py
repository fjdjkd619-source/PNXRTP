from pathlib import Path
root=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
p=root/"delegate/PNXServerWorld.java";s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a[:110],s.count(a))
 s=s.replace(a,b)
once('    private int stableViewPairs;','''    private int stableViewPairs;
    private static final boolean FAST_STABLE_MEMO=Boolean.getBoolean("pnxterra.stable.memo.fastPair");
    private org.powernukkitx.block.BlockState memoLastBase,memoLastFluid;
    private BlockState memoLastView;
    private long pendingMemoHits,pendingShadowChecks,pairHits;
    private static void publishMetric(AtomicLong counter,long increment,String marker){
        if(increment==0)return;
        long before=counter.getAndAdd(increment),after=before+increment;
        if(before==0||(before>>>20)!=(after>>>20))System.out.println(marker+after);
    }
    private void countMemoHit(boolean pair){
        if(!FAST_STABLE_MEMO){long n=STABLE_MEMO_HITS.incrementAndGet();if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS "+n);return;}
        if(pair)pairHits++;
        if(++pendingMemoHits>=4096)flushStableMemoMetrics();
    }
    private void countShadow(){
        if(!FAST_STABLE_MEMO||Thread.currentThread()!=stableMemoOwner){long n=STABLE_SHADOW_CHECKS.incrementAndGet();if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_SHADOW_MATCH "+n);return;}
        if(++pendingShadowChecks>=4096)flushStableMemoMetrics();
    }
    private static final AtomicLong FAST_PAIR_HITS=new AtomicLong();
    public void flushStableMemoMetrics(){
        if(!FAST_STABLE_MEMO||Thread.currentThread()!=stableMemoOwner)return;
        publishMetric(STABLE_MEMO_HITS,pendingMemoHits,"P121_STABLE_MEMO_HITS ");pendingMemoHits=0;
        publishMetric(STABLE_SHADOW_CHECKS,pendingShadowChecks,"P121_STABLE_MEMO_SHADOW_MATCH ");pendingShadowChecks=0;
        publishMetric(FAST_PAIR_HITS,pairHits,"P121_STABLE_DIRECT_PAIR_HITS ");pairHits=0;
    }
    private BlockState rememberStablePair(org.powernukkitx.block.BlockState base,org.powernukkitx.block.BlockState fluid,BlockState view){
        if(FAST_STABLE_MEMO){memoLastBase=base;memoLastFluid=fluid;memoLastView=view;}return view;
    }''')
once('        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);','''        if(FAST_STABLE_MEMO&&memoLastView!=null&&memoLastBase==base&&memoLastFluid==fluid){countMemoHit(true);return memoLastView;}
        var byFluid=stableViews.get(base);BlockState cached=byFluid==null?null:byFluid.get(fluid);''')
once('''            long n=STABLE_MEMO_HITS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_HITS "+n);
            return cached;''','''            countMemoHit(false);return rememberStablePair(base,fluid,cached);''')
once('BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;\n        return result;', 'BlockState result=PNXBlockStateDelegate.fromLayers(base,fluid);byFluid.put(fluid,result);stableViewPairs++;\n        return rememberStablePair(base,fluid,result);')
once('''            long n=STABLE_SHADOW_CHECKS.incrementAndGet();
            if(n==1||(n&1048575L)==0)System.out.println("P121_STABLE_MEMO_SHADOW_MATCH "+n);''','''            countShadow();''')
p.write_text(s)
p=root/"TerraGenerator.java";s=p.read_text()
once('''                for (var generationStage : configPack.getStages()) {
                    generationStage.populate(protoWorld);
                    completedFeatureStages++;
                }''','''                try{
                    for(var generationStage:configPack.getStages()){
                        generationStage.populate(protoWorld);
                        completedFeatureStages++;
                    }
                }finally{serverWorld.flushStableMemoMetrics();}''')
p.write_text(s)
