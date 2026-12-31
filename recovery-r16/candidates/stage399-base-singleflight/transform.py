from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1, (a[:120],s.count(a))
 s=s.replace(a,b)
once('    private final boolean rleBase=Boolean.getBoolean("pnxterra.rle.base");','''    private final boolean baseFlight=Boolean.getBoolean("pnxterra.base.singleFlight");
    private final BaseTerrainBuildGate baseBuildGate=new BaseTerrainBuildGate();
    private void generateNativeBaseWithFlight(IChunk chunk,int cx,int cz){
        if(tryReplayNativeBase(chunk,cx,cz))return;
        if(!baseFlight||!rleBase||!productionImmutableBase||journalRuntime==null){
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);return;
        }
        long key=((long)cx<<32)^(cz&0xffffffffL);
        try(var permit=baseBuildGate.acquire(key)){
            if(tryReplayNativeBase(chunk,cx,cz)){permit.reused();return;}
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
            cacheNativeBase(chunk,cx,cz);
        }
    }
    private final boolean rleBase=Boolean.getBoolean("pnxterra.rle.base");''')
once('''            if(!tryReplayNativeBase(chunk,chunkX,chunkZ)) {
                chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            }''','''            generateNativeBaseWithFlight(chunk,chunkX,chunkZ);''')
# Detached path: the original cache miss work stays exactly the same, except
# a second lookup after acquisition. The fallback can still duplicate safely.
a='''        // Build outside the cache lock. Duplicate races do bounded work rather than waiting'''
i=s.index(a);end=s.index('\n    }\n\n    @Override public ChunkGenerator getHandle()',i)
old=s[i:end]
s=s[:i]+'''        if(!baseFlight||!rleBase||!productionImmutableBase||journalRuntime==null)return buildDetachedBase(cx,cz,key);
        try(var permit=baseBuildGate.acquire(key)){
            synchronized(testBaseTerrainCache){
                BaseTerrain ready=testBaseTerrainCache.get(key);
                if(ready!=null){permit.reused();return ready;}
            }
            return buildDetachedBase(cx,cz,key);
        }
    }
    private BaseTerrain buildDetachedBase(int cx,int cz,long key){
'''+old+s[end:]
p.write_text(s)
