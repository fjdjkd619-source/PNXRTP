"""Only transform exact Stage680 TerraGenerator source after its three pinned patches."""
from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1])
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="16837cdb4d292dc4a61d56fb76f7ec62851a55797072f263204b47c3cd7c7baa","not exact Stage680 post-patch TerraGenerator source"
s=raw.decode()
def once(a,b):
    global s
    assert s.count(a)==1,("unexpected exact preimage", a[:120],s.count(a))
    s=s.replace(a,b)
a='    private final java.util.LinkedHashMap<Long,BaseTerrain> testBaseTerrainCache=\n'
once(a,'''    private final RleDetachedCache detachedRleCache=new RleDetachedCache(
            Boolean.getBoolean("pnxterra.detachedRleCache"),Boolean.getBoolean("pnxterra.detachedRleCache.shadow"));
'''+a)
a='''        long key=((long)cx<<32)^(cz&0xffffffffL);
        synchronized(testBaseTerrainCache) {'''
once(a,'''        long key=((long)cx<<32)^(cz&0xffffffffL);
        final var exactRuntime=journalRuntime;
        boolean useRle=productionImmutableBase&&exactRuntime!=null&&detachedRleCache.enabled()
                &&dimensionData.getDimensionId()==Level.DIMENSION_OVERWORLD;
        if(useRle){
            BaseTerrain hit=detachedRleCache.lookup(level,exactRuntime,key);
            if(hit!=null)return hit;
        }
        synchronized(testBaseTerrainCache) {''')
a='''        chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
        BaseTerrain built=chunk::getBlockState;'''
once(a,'''        chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
        // Full original detached generation remains the sole miss authority. No population has run.
        if(useRle){
            BaseTerrain hit=detachedRleCache.rememberDetached(level,exactRuntime,key,chunk);
            if(hit!=null)return hit;
        }
        BaseTerrain built=chunk::getBlockState;''')
# TerrainStage, PopulateStage, native entity/ACK and generation identity source are unchanged.
p.write_bytes(s.encode())
print("P121_STAGE688_SOURCE_EXACT",hashlib.sha256(raw).hexdigest(),hashlib.sha256(s.encode()).hexdigest())
