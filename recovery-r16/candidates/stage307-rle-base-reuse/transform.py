from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java')
s=p.read_text()
def once(a,b):
    global s
    assert s.count(a)==1, ('unexpected source preimage',a,s.count(a))
    s=s.replace(a,b)
old='            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);'
once(old,'''            if(!tryReplayNativeBase(chunk,chunkX,chunkZ)) {
                chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            }''')
once('            sampleGeneratedTerrainColumns(chunk);','            cacheNativeBase(chunk,chunkX,chunkZ);\n            sampleGeneratedTerrainColumns(chunk);')
old='    private final java.util.LinkedHashMap<Long,BaseTerrain> testBaseTerrainCache='
once(old,'''    private final boolean rleBase=Boolean.getBoolean("pnxterra.rle.base");
    private final boolean rleShadow=Boolean.getBoolean("pnxterra.rle.base.shadow");
    private long rleBytes;
    private static final long RLE_BUDGET=64L*1024*1024;
    private final java.util.concurrent.atomic.AtomicLong rleReplays=new java.util.concurrent.atomic.AtomicLong();
    private final java.util.concurrent.atomic.AtomicLong rleHits=new java.util.concurrent.atomic.AtomicLong();
    private void putRle(long key,RleBaseTerrain base){
        // Caller owns the cache lock. Strict byte and entry cap; no global retained mutable chunks.
        long weight=base.retainedBytes();
        if(weight>RLE_BUDGET)return;
        if(testBaseTerrainCache.containsKey(key))return;
        while(!testBaseTerrainCache.isEmpty()&&(rleBytes+weight>RLE_BUDGET||testBaseTerrainCache.size()>=512)){
            var first=testBaseTerrainCache.pollFirstEntry();
            rleBytes-=((RleBaseTerrain)first.getValue()).retainedBytes();
        }
        testBaseTerrainCache.put(key,base);rleBytes+=weight;
    }
    private boolean tryReplayNativeBase(IChunk chunk,int cx,int cz){
        if(!rleBase||!productionImmutableBase||journalRuntime==null)return false;
        long key=((long)cx<<32)^(cz&0xffffffffL);
        RleBaseTerrain cached;
        synchronized(testBaseTerrainCache){cached=(RleBaseTerrain)testBaseTerrainCache.get(key);}
        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;
        long n=rleReplays.incrementAndGet();
        if(n==1||(n&31L)==0)log.info("P121_RLE_REPLAYS {}",n);
        if(rleShadow){
            var reference=Chunk.builder().levelProvider(level.getProvider()).emptyChunk(cx,cz);
            chunkGenerator.generateChunkData(new PNXProtoChunk(reference),worldProperties,biomeProvider,cx,cz);
            int checked=cached.verify(reference);
            cached.verify(chunk);
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)
                if(chunk.getHeightMap(x,z)!=reference.getHeightMap(x,z))throw new IllegalStateException("RLE native heightmap mismatch");
            log.info("P121_RLE_REPLAY_SHADOW_MATCH x={} z={} cells={} heightColumns=256",cx,cz,checked);
        }
        return true;
    }
    private void cacheNativeBase(IChunk chunk,int cx,int cz){
        if(!rleBase||!productionImmutableBase||journalRuntime==null)return;
        long key=((long)cx<<32)^(cz&0xffffffffL);
        synchronized(testBaseTerrainCache){if(testBaseTerrainCache.containsKey(key))return;}
        var captured=RleBaseTerrain.capture(chunk);
        if(rleShadow&&Math.floorMod(31*cx+cz,16)==0){
            var reference=Chunk.builder().levelProvider(level.getProvider()).emptyChunk(cx,cz);
            chunkGenerator.generateChunkData(new PNXProtoChunk(reference),worldProperties,biomeProvider,cx,cz);
            log.info("P121_RLE_CAPTURE_SHADOW_MATCH x={} z={} cells={}",cx,cz,captured.verify(reference));
        }
        synchronized(testBaseTerrainCache){putRle(key,captured);}
    }
    private final java.util.LinkedHashMap<Long,BaseTerrain> testBaseTerrainCache=''')
old='BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;'
assert s.count(old)==2
s=s.replace(old,'''BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null){
                if(rleBase){long n=rleHits.incrementAndGet();if(n==1||(n&65535L)==0)log.info("P121_RLE_HITS {} bytes={} entries={}",n,rleBytes,testBaseTerrainCache.size());}
                return hit;
            }''')
once('BaseTerrain built=chunk::getBlockState;','BaseTerrain built=rleBase?RleBaseTerrain.capture(chunk):chunk::getBlockState;')
once('testBaseTerrainCache.put(key,built);\n            if(testBaseTerrainCache.size()>16)testBaseTerrainCache.remove(testBaseTerrainCache.keySet().iterator().next());','''if(rleBase)putRle(key,(RleBaseTerrain)built);
            else {
                testBaseTerrainCache.put(key,built);
                if(testBaseTerrainCache.size()>16)testBaseTerrainCache.remove(testBaseTerrainCache.keySet().iterator().next());
            }''')
p.write_text(s)
