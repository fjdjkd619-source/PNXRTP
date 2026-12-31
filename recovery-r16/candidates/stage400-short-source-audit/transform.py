from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b)
once("    private long samples, hits, comparisons;",'''    private long samples, hits, comparisons;
    private static final boolean SHORT_AUDIT=Boolean.getBoolean("pnxterra.shortSourceAudit");
    private final List<Info> shortGrid=new ArrayList<>();
    private final Map<Stage,Set<Biome>> shortNonGrid=new HashMap<>();
    private final Map<TargetKey,Set<ChunkPos>> shortObserved=new HashMap<>();
    private long shortProbes,shortOld,shortNew,shortRemoved,shortWrites,shortContradictions;
    private int shortActive,shortNonGridFeatures;
    private void inventoryShort(Feature f,int max,Map<Stage,Set<Biome>> allowed)throws Exception{
        if(!SHORT_AUDIT||max<=16||allowed==null)return;
        shortActive++;
        var d=f.getDistributor();
        if(d.getClass().getName().equals("com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor")){
            var c=d.getClass();var grid=new Grid(field(c,"width").getInt(d),field(c,"cellWidth").getInt(d),field(c,"salt").getInt(d));
            shortGrid.add(new Info(f,max,grid,allowed));
        }else{
            shortNonGridFeatures++;
            for(var e:allowed.entrySet())shortNonGrid.computeIfAbsent(e.getKey(),k->Collections.newSetFromMap(new IdentityHashMap<>())).addAll(e.getValue());
        }
    }
    private boolean shortNonGridMayInAnchor(int cx,int cz,long seed){
        for(var e:shortNonGrid.entrySet()){int r=e.getKey().resolution;
            for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r)for(var biome:sample(e.getKey(),(cx<<4)+x,(cz<<4)+z,seed))if(e.getValue().contains(biome))return true;
        }return false;
    }
    private void auditShort(TargetKey key,Set<ChunkPos> baseline){
        if(!SHORT_AUDIT||shortProbes>=128)return;
        var candidate=new TreeSet<ChunkPos>();int cx=key.x,cz=key.z;long seed=key.seed;
        for(int x=cx-1;x<=cx+1;x++)for(int z=cz-1;z<=cz+1;z++)candidate.add(new ChunkPos(x,z));
        // Existing exact long path unchanged, including origins falling in the second ring.
        addFeatures(candidate,info,seed,cx,cz);addFeatures(candidate,shortGrid,seed,cx,cz);
        for(int x=cx-2;x<=cx+2;x++)for(int z=cz-2;z<=cz+2;z++){
            var a=new ChunkPos(x,z);if(!candidate.contains(a)&&shortNonGridMayInAnchor(x,z,seed))candidate.add(a);
        }
        if(!baseline.containsAll(candidate))throw new IllegalStateException("short audit must be subset of original closure");
        shortObserved.put(key,Set.copyOf(candidate));shortProbes++;shortOld+=baseline.size();shortNew+=candidate.size();shortRemoved+=baseline.size()-candidate.size();
        if(shortProbes==1||shortProbes%8==0)System.out.printf("P121_SHORT_AUDIT probes=%d old=%d proposed=%d removed=%d shortFeatures=%d grid=%d nonGrid=%d%n",shortProbes,shortOld,shortNew,shortRemoved,shortActive,shortGrid.size(),shortNonGridFeatures);
    }''')
once("            if(max<=32)continue;longCount++;","            if(max<=32){inventoryShort(f,max,allowed.get(f));continue;}longCount++;")
once("        long x=(long)cx*16,z=(long)cz*16;\n        for(var f:info){","        addFeatures(result,info,seed,cx,cz);return result;\n    }\n    private void addFeatures(Set<ChunkPos> result,List<Info> features,long seed,int cx,int cz){\n        long x=(long)cx*16,z=(long)cz*16;\n        for(var f:features){")
once("        return result;\n    }\n    public static P121SparseReach create","    }\n    public static P121SparseReach create")
once("            try { result=Collections.unmodifiableSet(compute(seed,cx,cz)); }","            try { result=Collections.unmodifiableSet(compute(seed,cx,cz)); auditShort(key,result); }")
# Only compare actual native placements to diagnostic candidate; do not alter scheduling.
# Keep original verify path; add bounded observation after check.
a='            throw new IllegalStateException("Certified sparse source exclusion contradicted by actual placement: anchor="+anchor+" target="+tx+","+tz);'
once(a,a+'''
        if(SHORT_AUDIT)synchronized(this){
            var candidate=shortObserved.get(new TargetKey(seed,tx,tz));
            if(candidate!=null){shortWrites++;if(!candidate.contains(anchor)){shortContradictions++;if(shortContradictions<=16)System.out.printf("P121_SHORT_AUDIT_CONTRADICTION anchor=%s target=%d,%d%n",anchor,tx,tz);}
                if(shortWrites==1||(shortWrites&8191)==0)System.out.printf("P121_SHORT_AUDIT_WRITES checked=%d contradictions=%d%n",shortWrites,shortContradictions);}
        }''')
p.write_text(s)
