from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
a='    public synchronized Set<ChunkPos> target(long seed,int cx,int cz){'
b='        var key=new TargetKey(seed,cx,cz);\n        var hit=targetCache.get(key);if(hit!=null)return hit;'
c='        targetCache.put(key,result);if(targetCache.size()>4096)targetCache.remove(targetCache.firstEntry().getKey());\n        return result;'
for x in (a,b,c):
 if s.count(x)!=1:raise SystemExit("Stage424 preimage failure "+x[:100])
s=s.replace(a,'''    private static final boolean FAST_TARGET=Boolean.getBoolean("pnxterra.fixture.fastSparseTarget");
    private final FastSparseTargetCache<TargetKey,Set<ChunkPos>> fastTargets=new FastSparseTargetCache<>(4096);
    public Set<ChunkPos> target(long seed,int cx,int cz){
        var key=new TargetKey(seed,cx,cz);
        if(FAST_TARGET){
            var hit=fastTargets.getIfPresent(key);if(hit!=null)return hit;
            return fastTargets.getOrCompute(key,()->computeTarget(seed,cx,cz));
        }
        synchronized(this){return targetReference(key,seed,cx,cz);}
    }
    private Set<ChunkPos> targetReference(TargetKey key,long seed,int cx,int cz){''')
s=s.replace(b,'''        var hit=targetCache.get(key);if(hit!=null)return hit;
        Set<ChunkPos> result=computeTarget(seed,cx,cz);
        targetCache.put(key,result);if(targetCache.size()>4096)targetCache.remove(targetCache.firstEntry().getKey());
        return result;
    }
    private Set<ChunkPos> computeTarget(long seed,int cx,int cz){''')
s=s.replace(c,'        return result;')
p.write_text(s)
