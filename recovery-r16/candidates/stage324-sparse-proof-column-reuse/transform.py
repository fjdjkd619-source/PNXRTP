from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
def replace_once(s,old,new):
    if s.count(old)!=1: raise SystemExit("Exact stage324 preimage mismatch: "+old[:100])
    return s.replace(old,new)
f=S/"TerraGenerator.java";s=f.read_text()
s=replace_once(s,"P121SparseReach.create(configPack);","P121SparseReach.create(configPack,biomeProvider);")
f.write_text(s)
f=S/"crosschunk/bounds/P121SparseReach.java";s=f.read_text()
s=replace_once(s,"import com.dfsek.terra.api.world.biome.Biome;","import com.dfsek.terra.api.world.biome.Biome;\nimport com.dfsek.terra.api.world.biome.generation.BiomeProvider;")
s=replace_once(s,"private record SampleKey(long seed,int stage,int baseX,int baseZ){}","private record SampleKey(long seed,int resolution,int sampleX,int sampleZ){}")
s=replace_once(s,"private final ConfigPack pack;private final List<Info> info=new ArrayList<>();","private final ConfigPack pack;private final BiomeProvider sampleProvider;\n    private final boolean shadow=Boolean.getBoolean(\"pnxterra.shared.column.shadow\");\n    private final List<Info> info=new ArrayList<>();")
s=replace_once(s,"private P121SparseReach(ConfigPack pack)throws Exception{\n        this.pack=pack;for(var biome:pack.getBiomeProvider().getBiomes())knownBiomes.add(biome);","private P121SparseReach(ConfigPack pack,BiomeProvider sampleProvider)throws Exception{\n        this.pack=pack;this.sampleProvider=Objects.requireNonNull(sampleProvider);\n        if(sampleProvider!=pack.getBiomeProvider()&&!sampleProvider.getClass().getName().equals(\"org.powernukkitx.terra.SharedColumnMemo\"))throw new IllegalStateException(\"Unknown exact sample provider\");\n        for(var biome:pack.getBiomeProvider().getBiomes())knownBiomes.add(biome);\n        Set<Biome> observed=Collections.newSetFromMap(new IdentityHashMap<>());for(var biome:sampleProvider.getBiomes())observed.add(biome);if(!observed.equals(knownBiomes))throw new IllegalStateException(\"Sample provider identity inventory drift\");")
a="""        var k=new SampleKey(seed,stage.id,baseX,baseZ);var cached=sampleCache.get(k);if(cached!=null){hits++;return cached;}
        samples++;
        int sx=baseX,sz=baseZ;if(stage.blend){sx+=(int)(stage.sampler.noise(seed,baseX,baseZ)*stage.amplitude);sz+=(int)(stage.sampler.noise(seed+1,baseX,baseZ)*stage.amplitude);}
        Set<Biome> result=Collections.newSetFromMap(new IdentityHashMap<>());
        pack.getBiomeProvider().getColumn(sx,sz,seed,-64,319).forRanges(r,(from,to,biome)->{
            if(!knownBiomes.contains(biome))throw new IllegalStateException("unknown provider biome in sparse sample");
            result.add(biome);
        });
        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;"""
b="""        int sx=baseX,sz=baseZ;if(stage.blend){sx+=(int)(stage.sampler.noise(seed,baseX,baseZ)*stage.amplitude);sz+=(int)(stage.sampler.noise(seed+1,baseX,baseZ)*stage.amplitude);}
        var k=new SampleKey(seed,r,sx,sz); // exact sampling input, independent of identical stage identity
        var cached=sampleCache.get(k);if(cached!=null){
            hits++;if(shadow&&!cached.equals(collectSample(pack.getBiomeProvider(),sx,sz,seed,r)))throw new IllegalStateException("Sparse proof native sample identity mismatch");
            if(hits==1||(hits&65535L)==0)System.out.printf("P121_SPARSE_SAMPLE_HITS %d misses=%d shadow=%s%n",hits,samples,shadow);
            return cached;
        }
        samples++;
        Set<Biome> result=collectSample(sampleProvider,sx,sz,seed,r);
        if(shadow&&!result.equals(collectSample(pack.getBiomeProvider(),sx,sz,seed,r)))throw new IllegalStateException("Sparse proof native sample identity mismatch");
        if(samples==1||(samples&65535L)==0)System.out.printf("P121_SPARSE_SAMPLE_MISSES %d hits=%d shadow=%s%n",samples,hits,shadow);
        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;
    }
    private Set<Biome> collectSample(BiomeProvider provider,int sx,int sz,long seed,int r){
        Set<Biome> result=Collections.newSetFromMap(new IdentityHashMap<>());
        provider.getColumn(sx,sz,seed,-64,319).forRanges(r,(from,to,biome)->{
            if(!knownBiomes.contains(biome))throw new IllegalStateException("unknown provider biome in sparse sample");
            result.add(biome);
        });
        return result;"""
s=replace_once(s,a,b)
s=replace_once(s,"public static P121SparseReach create(ConfigPack pack) {\n        try { return new P121SparseReach(pack); }","public static P121SparseReach create(ConfigPack pack) {return create(pack,pack.getBiomeProvider());}\n    public static P121SparseReach create(ConfigPack pack,BiomeProvider sampleProvider) {\n        try { return new P121SparseReach(pack,sampleProvider); }")
f.write_text(s)
