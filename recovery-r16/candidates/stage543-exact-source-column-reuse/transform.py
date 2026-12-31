from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage543 exact preimage "+a[:100]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('    private record SampleKey(long seed,int stage,int baseX,int baseZ){}','''    private record SampleKey(long seed,int stage,int baseX,int baseZ){}
    // Provider is owned by this exact immutable pack; range bounds are constant.
    // Stage ID has already done its job choosing the final blended coordinates.
    private record ColumnKey(long seed,int x,int z,int resolution){}
    private static final boolean COLUMN_REUSE=Boolean.getBoolean("pnxterra.fixture.exactSourceColumnReuse");
    private final LinkedHashMap<ColumnKey,Set<Biome>> columnCache=new LinkedHashMap<>(256,.75f,true);
    private long columnHits,columnMisses,columnShadows;''')
once('''        Set<Biome> result=Collections.newSetFromMap(new IdentityHashMap<>());
        pack.getBiomeProvider().getColumn(sx,sz,seed,-64,319).forRanges(r,(from,to,biome)->{
            if(!knownBiomes.contains(biome))throw new IllegalStateException("unknown provider biome in sparse sample");
            result.add(biome);
        });
        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;''','''        Set<Biome> result;
        if(COLUMN_REUSE){
            var ck=new ColumnKey(seed,sx,sz,r);result=columnCache.get(ck);
            if(result!=null){
                long n=++columnHits;
                if(columnShadows<256||(n&1023L)==0){
                    var exact=sampleColumn(sx,sz,seed,r);
                    if(result.size()!=exact.size()||!result.containsAll(exact)||!exact.containsAll(result))
                        throw new IllegalStateException("source-column identity mismatch");
                    columnShadows++;
                }
                if(n<=8||(n&255L)==0)System.out.printf("P121_SOURCE_COLUMN_REUSE hits=%d misses=%d shadow=%d%n",n,columnMisses,columnShadows);
            }else{
                columnMisses++;result=sampleColumn(sx,sz,seed,r);
                columnCache.put(ck,result);
                if(columnCache.size()>4096)columnCache.remove(columnCache.firstEntry().getKey());
            }
        }else result=sampleColumn(sx,sz,seed,r);
        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;
    }
    private Set<Biome> sampleColumn(int sx,int sz,long seed,int r){
        Set<Biome> result=Collections.newSetFromMap(new IdentityHashMap<>());
        pack.getBiomeProvider().getColumn(sx,sz,seed,-64,319).forRanges(r,(from,to,biome)->{
            if(!knownBiomes.contains(biome))throw new IllegalStateException("unknown provider biome in sparse sample");
            result.add(biome);
        });
        return result;''')
p.write_text(s)
