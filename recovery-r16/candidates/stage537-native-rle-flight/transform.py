from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage537 exact preimage "+a[:120]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('''            if(!tryReplayNativeBase(chunk,chunkX,chunkZ)) {
                chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            }''','''            generateNativeBaseShared(chunk,chunkX,chunkZ);''')
once('''    private record RleFlight(Thread owner,java.util.concurrent.CompletableFuture<RleBaseTerrain> future){}''','''    private record RleFlight(Thread owner,java.util.concurrent.CompletableFuture<RleBaseTerrain> future,boolean nativeOwner){}
    private final boolean nativeRleFlight=Boolean.getBoolean("pnxterra.fixture.nativeRleFlight");
    private final java.util.concurrent.atomic.AtomicLong nativeFlights=new java.util.concurrent.atomic.AtomicLong(),nativeFlightJoins=new java.util.concurrent.atomic.AtomicLong();
    /** Only an actual private, storage-resolved GENERATING chunk with no allocated
     * block section may own a native flight. Do not reuse mutable/saved terrain,
     * do not alter explicit independent shadow/diagnostic paths. */
    private boolean canOwnNativeFlight(IChunk chunk){
        if(!nativeRleFlight||!rleBase||!productionImmutableBase||journalRuntime==null||rleShadow||diagnosticStableTerrain
                ||Boolean.getBoolean("pnxterra.testOnly.verifyImmutableBaseNative"))return false;
        if(!(chunk instanceof Chunk c)||!c.isStorageResolved()||c.getGenerationState()!=ChunkGenerationState.GENERATING||c.isDiscarded())return false;
        for(var section:c.getSections())if(section!=null)return false;
        return true;
    }
    private void generateNativeBaseShared(IChunk chunk,int cx,int cz){
        if(!canOwnNativeFlight(chunk)){
            if(!tryReplayNativeBase(chunk,cx,cz))chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
            return;
        }
        long key=((long)cx<<32)^(cz&0xffffffffL);RleBaseTerrain cached;
        synchronized(testBaseTerrainCache){cached=(RleBaseTerrain)testBaseTerrainCache.get(key);}
        if(replayNativeBase(chunk,cx,cz,cached))return;
        var own=new RleFlight(Thread.currentThread(),new java.util.concurrent.CompletableFuture<>(),true);
        var prior=rleFlights.putIfAbsent(key,own);
        if(prior!=null){
            // An independently admitted terrain owner runs inline, never on
            // this waiting worker's queue. No cache lock while awaiting.
            if(!replayNativeBase(chunk,cx,cz,awaitRle(prior)))
                chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
            return;
        }
        try{
            synchronized(testBaseTerrainCache){cached=(RleBaseTerrain)testBaseTerrainCache.get(key);}
            if(cached!=null){
                own.future().complete(cached);
                if(!replayNativeBase(chunk,cx,cz,cached))chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
                return;
            }
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
            // Capture before native biome/structure/population mutations, as
            // the established immutable native cache already does. Publication
            // of the privately generated immutable RLE is not chunk completion.
            RleBaseTerrain built=RleBaseTerrain.capture(chunk);
            synchronized(testBaseTerrainCache){
                RleBaseTerrain old=(RleBaseTerrain)testBaseTerrainCache.get(key);
                if(old!=null)built=old;else putRle(key,built);
            }
            long n=nativeFlights.incrementAndGet();if(n<=8||(n&63L)==0)log.info("P121_NATIVE_RLE_FLIGHT n={}",n);
            own.future().complete(built);
        }catch(Throwable failure){
            own.future().completeExceptionally(failure);
            if(failure instanceof RuntimeException r)throw r;
            if(failure instanceof Error e)throw e;
            throw new IllegalStateException("Native immutable terrain flight failed",failure);
        }finally{rleFlights.remove(key,own);}
    }''')
once('''        var own=new RleFlight(Thread.currentThread(),new java.util.concurrent.CompletableFuture<>());''','''        var own=new RleFlight(Thread.currentThread(),new java.util.concurrent.CompletableFuture<>(),false);''')
once('''            return awaitRle(previous);''','''            if(previous.nativeOwner()){long q=nativeFlightJoins.incrementAndGet();if(q<=8||(q&31L)==0)log.info("P121_NATIVE_RLE_JOIN n={}",q);}
            return awaitRle(previous);''')
once('''        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;''','''        return replayNativeBase(chunk,cx,cz,cached);
    }
    private boolean replayNativeBase(IChunk chunk,int cx,int cz,RleBaseTerrain cached){
        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;''')
p.write_text(s)
