from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage528 exact preimage "+a[:100]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once("    private final ConfigPack pack;private final List<Info> info=new ArrayList<>();",'''    private static final boolean REFINED=Boolean.getBoolean("pnxterra.fixture.refinedRootReach");
    private final ConfigPack pack;private final List<Info> info=new ArrayList<>();
    private final List<Info> originalInfo=new ArrayList<>();
    private final java.util.concurrent.atomic.AtomicLong refinedChecks=new java.util.concurrent.atomic.AtomicLong();
    private long oldTotal,newTotal,removedTargets;''')
once("        this.pack=pack;for(var biome:pack.getBiomeProvider().getBiomes())knownBiomes.add(biome);",'''        this.pack=pack;
        if(REFINED)RefinedRootReach.verify(java.nio.file.Path.of("plugins/PNX-Terra/packs/OVERWORLD"));
        for(var biome:pack.getBiomeProvider().getBiomes())knownBiomes.add(biome);''')
once('''            var coll=(ProbabilityCollection<?>)field(f.getClass(),"structures").get(f);int max=0;
            for(var root:coll.getContents())max=Math.max(max,radius(f.getID(),(Structure)root));''','''            var coll=(ProbabilityCollection<?>)field(f.getClass(),"structures").get(f);int max=0,refined=0;
            for(var root:coll.getContents()){
                Structure structure=(Structure)root;
                int old=radius(f.getID(),structure);max=Math.max(max,old);
                if(REFINED){
                    var profile=OrigenBoundsCatalog.resolveRuntimeProfile(f.getID(),id(structure));
                    if(profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK"))
                        old=RefinedRootReach.refine(profile.structureId().toLowerCase(Locale.ROOT),old);
                }
                refined=Math.max(refined,old);
            }''')
once('''            var a=allowed.get(f);if(a!=null){active++;info.add(new Info(f,max,grid,a));}''','''            var a=allowed.get(f);if(a!=null){
                active++;
                if(REFINED)originalInfo.add(new Info(f,max,grid,a));
                if(refined>32)info.add(new Info(f,refined,grid,a));
            }''')
once('''        System.out.printf("SPARSE_INVENTORY long=%d grid=%d nongrid=%d active=%d%n",longCount,gridCount,nonGrid,active);''','''        System.out.printf("SPARSE_INVENTORY long=%d grid=%d nongrid=%d active=%d%n",longCount,gridCount,nonGrid,active);
        if(REFINED){
            if(info.size()>=originalInfo.size())throw new IllegalStateException("refined long root inventory did not reduce");
            System.out.printf("P121_REFINED_ROOT_INVENTORY old=%d selected=%d%n",originalInfo.size(),info.size());
        }''')
once('''    private Set<ChunkPos> compute(long seed,int cx,int cz){
        var result=new TreeSet<ChunkPos>();''','''    private Set<ChunkPos> compute(long seed,int cx,int cz){
        Set<ChunkPos> selected=compute(seed,cx,cz,info);
        if(REFINED&&refinedChecks.get()<128){
            Set<ChunkPos> original=compute(seed,cx,cz,originalInfo);
            if(!original.containsAll(selected)||!selected.contains(new ChunkPos(cx,cz)))throw new IllegalStateException("refined source subset contradiction");
            long n=refinedChecks.incrementAndGet();
            oldTotal+=original.size();newTotal+=selected.size();if(selected.size()<original.size())removedTargets++;
            if(n<=8||(n&31L)==0)System.out.printf("P121_REFINED_ROOT_SHADOW n=%d old=%d selected=%d reducedTargets=%d%n",n,oldTotal,newTotal,removedTargets);
        }
        return selected;
    }
    private Set<ChunkPos> compute(long seed,int cx,int cz,List<Info> selectedInfo){
        var result=new TreeSet<ChunkPos>();''')
once("        for(var f:info){","        for(var f:selectedInfo){")
p.write_text(s)
