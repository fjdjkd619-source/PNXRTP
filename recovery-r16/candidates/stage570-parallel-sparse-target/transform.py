from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage570 exact preimage "+a[:160]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('    private long samples, hits, comparisons;', '''    private final java.util.concurrent.atomic.LongAdder samples=new java.util.concurrent.atomic.LongAdder(), hits=new java.util.concurrent.atomic.LongAdder(), comparisons=new java.util.concurrent.atomic.LongAdder();
    private static final boolean PARALLEL=Boolean.getBoolean("pnxterra.fixture.parallelSparseTarget");
    private final ParallelBoundedMemo<TargetKey,Set<ChunkPos>> parallelTargets=new ParallelBoundedMemo<>(4096,"target");
    private final ParallelBoundedMemo<SampleKey,Set<Biome>> parallelSamples=new ParallelBoundedMemo<>(32768,"sample");
    private final ParallelBoundedMemo<TargetKey,Boolean> parallelMedium=new ParallelBoundedMemo<>(4096,"medium");
    private final Object shadowLock=new Object();
    private int shadowClaims;
    private final Set<TargetKey> digestSeen=new HashSet<>();
    private void recordTarget(long seed,int cx,int cz,Set<ChunkPos> result){
        synchronized(digestSeen){
            var k=new TargetKey(seed,cx,cz);
            if(digestSeen.size()>=128||!digestSeen.add(k))return;
        }
        try{
            var d=java.security.MessageDigest.getInstance("SHA-256");
            var b=java.nio.ByteBuffer.allocate(8);
            for(var q:new TreeSet<>(result)){b.clear();b.putInt(q.x()).putInt(q.z());d.update(b.array());}
            System.out.println("P121_SPARSE_TARGET_DIGEST seed="+seed+" x="+cx+" z="+cz+" n="+result.size()+" sha="+HexFormat.of().formatHex(d.digest()));
        }catch(java.security.NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    }''')
s=s.replace('comparisons++;','comparisons.increment();')
once('''        var k=new SampleKey(seed,stage.id,baseX,baseZ);var cached=sampleCache.get(k);if(cached!=null){hits++;return cached;}
        samples++;
        int sx=baseX,sz=baseZ;''','''        var k=new SampleKey(seed,stage.id,baseX,baseZ);
        if(PARALLEL)return parallelSamples.getOrCompute(k,()->sampleUncached(stage,baseX,baseZ,seed));
        var cached=sampleCache.get(k);if(cached!=null){hits.increment();return cached;}
        var result=sampleUncached(stage,baseX,baseZ,seed);
        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;
    }
    private Set<Biome> sampleUncached(Stage stage,int baseX,int baseZ,long seed){
        int r=stage.resolution;
        samples.increment();
        int sx=baseX,sz=baseZ;''')
once('''        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;
    }
    private boolean mayAt''','''        return Collections.unmodifiableSet(result);
    }
    private boolean mayAt''')
once('''        var k=new TargetKey(seed,cx,cz);Boolean hit=mediumSourceCache.get(k);if(hit!=null)return hit;
        boolean found=false;''','''        var k=new TargetKey(seed,cx,cz);
        if(PARALLEL)return parallelMedium.getOrCompute(k,()->mediumSourceUncached(seed,cx,cz));
        Boolean hit=mediumSourceCache.get(k);if(hit!=null)return hit;
        boolean found=mediumSourceUncached(seed,cx,cz);
        mediumSourceCache.put(k,found);
        if(mediumSourceCache.size()>4096)mediumSourceCache.remove(mediumSourceCache.firstEntry().getKey());
        return found;
    }
    private boolean mediumSourceUncached(long seed,int cx,int cz){
        boolean found=false;''')
once('''        mediumSourceCache.put(k,found);
        if(mediumSourceCache.size()>4096)mediumSourceCache.remove(mediumSourceCache.firstEntry().getKey());
        return found;
    }
    private void gridSources''','''        return found;
    }
    private void gridSources''')
once('''        if(PRECISE&&sourceChecks<128){
            var original=compute(seed,cx,cz,originalInfo,false);
            if(!original.containsAll(selected)||!selected.contains(new ChunkPos(cx,cz)))throw new IllegalStateException("precise source subset contradiction");
            long n=++sourceChecks;oldTotal+=original.size();newTotal+=selected.size();if(selected.size()<original.size())reducedTargets++;
            if(n<=8||(n&31L)==0)System.out.printf("P121_PRECISE_GRID_SHADOW n=%d old=%d selected=%d reducedTargets=%d%n",n,oldTotal,newTotal,reducedTargets);
        }''','''        boolean audit=false;
        if(PRECISE)synchronized(shadowLock){if(shadowClaims<128){shadowClaims++;audit=true;}}
        if(audit){
            var original=compute(seed,cx,cz,originalInfo,false);
            if(!original.containsAll(selected)||!selected.contains(new ChunkPos(cx,cz)))throw new IllegalStateException("precise source subset contradiction");
            synchronized(shadowLock){
                long n=++sourceChecks;oldTotal+=original.size();newTotal+=selected.size();if(selected.size()<original.size())reducedTargets++;
                if(n<=8||(n&31L)==0)System.out.println("P121_PRECISE_GRID_SHADOW n="+n+" old="+oldTotal+" selected="+newTotal+" reducedTargets="+reducedTargets);
            }
        }''')
once('''        if(FAST_TARGET){
            var hit=fastTargets.getIfPresent(key);''','''        if(PARALLEL)return parallelTargets.getOrCompute(key,()->computeTarget(seed,cx,cz));
        if(FAST_TARGET){
            var hit=fastTargets.getIfPresent(key);''')
once('''        return result;
    }

    public void verifyTarget''','''        result=Collections.unmodifiableSet(result);recordTarget(seed,cx,cz,result);
        return result;
    }

    public void verifyTarget''')
p.write_text(s)
