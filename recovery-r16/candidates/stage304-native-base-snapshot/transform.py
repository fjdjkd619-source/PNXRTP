from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java')
s=p.read_text()
def once(a,b):
    global s
    assert s.count(a)==1, ('unexpected source preimage',a,s.count(a))
    s=s.replace(a,b)
once('            sampleGeneratedTerrainColumns(chunk);','            rememberImmutableNativeBase(chunk,chunkX,chunkZ);\n            sampleGeneratedTerrainColumns(chunk);')
once('    private final java.util.LinkedHashMap<Long,BaseTerrain> testBaseTerrainCache=', '''    private final boolean snapshotBase=Boolean.getBoolean("pnxterra.native.base.snapshot");
    private final boolean snapshotShadow=Boolean.getBoolean("pnxterra.native.base.snapshot.shadow");
    private final java.util.concurrent.atomic.LongAdder nativeSnapshots=new java.util.concurrent.atomic.LongAdder();
    private final java.util.concurrent.atomic.LongAdder nativeSnapshotHits=new java.util.concurrent.atomic.LongAdder();
    private int immutableCacheLimit(){return snapshotBase ? 64 : 16;}
    private void rememberImmutableNativeBase(IChunk chunk,int cx,int cz){
        if(!snapshotBase||!productionImmutableBase||journalRuntime==null)return;
        long key=((long)cx<<32)^(cz&0xffffffffL);
        synchronized(testBaseTerrainCache){if(testBaseTerrainCache.containsKey(key))return;}
        NativeBaseSnapshot captured=NativeBaseSnapshot.capture(chunk);
        if(snapshotShadow && Math.floorMod(31*cx+cz,8)==0){
            var reference=Chunk.builder().levelProvider(level.getProvider()).emptyChunk(cx,cz);
            chunkGenerator.generateChunkData(new PNXProtoChunk(reference),worldProperties,biomeProvider,cx,cz);
            int checked=captured.verify(reference);
            log.info("P121_NATIVE_SNAPSHOT_SHADOW_MATCH x={} z={} cells={}",cx,cz,checked);
        }
        synchronized(testBaseTerrainCache){
            if(testBaseTerrainCache.containsKey(key))return;
            testBaseTerrainCache.put(key,captured);
            if(testBaseTerrainCache.size()>immutableCacheLimit())testBaseTerrainCache.remove(testBaseTerrainCache.keySet().iterator().next());
        }
        nativeSnapshots.increment();
        long n=nativeSnapshots.sum();
        if(n==1||(n&31L)==0)log.info("P121_NATIVE_SNAPSHOTS {}",n);
    }
    private final java.util.LinkedHashMap<Long,BaseTerrain> testBaseTerrainCache=''')
once('BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;','''BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null){
                if(snapshotBase&&hit instanceof NativeBaseSnapshot){nativeSnapshotHits.increment();long n=nativeSnapshotHits.sum();if(n==1||(n&65535L)==0)log.info("P121_NATIVE_SNAPSHOT_HITS {}",n);}
                return hit;
            }''') if s.count('BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;')==1 else None
# Both cache checks are identical preimages; intentionally replace both.
if 'BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;' in s:
    assert s.count('BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;')==2
    s=s.replace('BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;','''BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null){
                if(snapshotBase&&hit instanceof NativeBaseSnapshot){nativeSnapshotHits.increment();long n=nativeSnapshotHits.sum();if(n==1||(n&65535L)==0)log.info("P121_NATIVE_SNAPSHOT_HITS {}",n);}
                return hit;
            }''')
once('BaseTerrain built=chunk::getBlockState;', 'BaseTerrain built=snapshotBase?NativeBaseSnapshot.capture(chunk):chunk::getBlockState;')
once('if(testBaseTerrainCache.size()>16)', 'if(testBaseTerrainCache.size()>immutableCacheLimit())')
p.write_text(s)
