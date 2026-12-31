from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java')
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1, ('preimage',a,s.count(a))
 s=s.replace(a,b)
once('this.biomeProvider = this.configPack.getBiomeProvider();','this.biomeProvider = SharedColumnMemo.wrap(this.configPack.getBiomeProvider(),productionImmutableBase && this.packName.equals("overworld"));')
once('testBaseTerrainCache.size()>=512','testBaseTerrainCache.size()>=2048')
once('    private long rleBytes;','''    private record RleFlight(Thread owner,java.util.concurrent.CompletableFuture<RleBaseTerrain> future){}
    private final java.util.concurrent.ConcurrentHashMap<Long,RleFlight> rleFlights=new java.util.concurrent.ConcurrentHashMap<>();
    private final java.util.concurrent.atomic.AtomicLong rleBuilds=new java.util.concurrent.atomic.AtomicLong(),rleJoins=new java.util.concurrent.atomic.AtomicLong();
    private RleBaseTerrain awaitRle(RleFlight flight){
        if(flight.owner()==Thread.currentThread())throw new IllegalStateException("Recursive immutable terrain construction");
        return flight.future().join();
    }
    private BaseTerrain immutableRleBase(long key,int cx,int cz){
        synchronized(testBaseTerrainCache){
            BaseTerrain hit=testBaseTerrainCache.get(key);
            if(hit!=null){long n=rleHits.incrementAndGet();if(n==1||(n&65535L)==0)log.info("P121_RLE_HITS {} bytes={} entries={}",n,rleBytes,testBaseTerrainCache.size());return hit;}
        }
        var own=new RleFlight(Thread.currentThread(),new java.util.concurrent.CompletableFuture<>());
        var previous=rleFlights.putIfAbsent(key,own);
        if(previous!=null){
            long n=rleJoins.incrementAndGet();if(n==1||(n&31L)==0)log.info("P121_RLE_SINGLE_FLIGHT_JOINS {}",n);
            return awaitRle(previous);
        }
        try{
            synchronized(testBaseTerrainCache){
                var hit=(RleBaseTerrain)testBaseTerrainCache.get(key);
                if(hit!=null){own.future().complete(hit);return hit;}
            }
            var chunk=Chunk.builder().levelProvider(level.getProvider()).emptyChunk(cx,cz);
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
            var built=RleBaseTerrain.capture(chunk);
            synchronized(testBaseTerrainCache){
                var existing=(RleBaseTerrain)testBaseTerrainCache.get(key);
                if(existing!=null)built=existing;else putRle(key,built);
            }
            long n=rleBuilds.incrementAndGet();if(n==1||(n&63L)==0)log.info("P121_RLE_DETACHED_BUILDS {}",n);
            own.future().complete(built);return built;
        }catch(Throwable t){
            own.future().completeExceptionally(t);
            if(t instanceof RuntimeException runtime)throw runtime;
            if(t instanceof Error error)throw error;
            throw new IllegalStateException("Immutable detached terrain failed",t);
        }finally{rleFlights.remove(key,own);}
    }
    private long rleBytes;''')
once('        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;','''        if(cached==null){
            var flight=rleFlights.get(key);
            if(flight!=null)cached=awaitRle(flight);
        }
        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;''')
once('        if(productionImmutableBase&&journalRuntime==null)throw new IllegalStateException("Immutable terrain read before verified WAL policy open");\n        long key=((long)cx<<32)^(cz&0xffffffffL);','''        if(productionImmutableBase&&journalRuntime==null)throw new IllegalStateException("Immutable terrain read before verified WAL policy open");
        long key=((long)cx<<32)^(cz&0xffffffffL);
        if(rleBase)return immutableRleBase(key,cx,cz);''')
p.write_text(s)
