from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage329 exact preimage mismatch: "+a[:100])
    return s.replace(a,b)
f=S/"RleBaseTerrain.java";s=f.read_text()
a="""        boolean empty=target.readBlockStates(reader->{
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++)for(int layer=0;layer<2;layer++)
                if(!BlockAir.STATE.equals(reader.getBlockState(x,y,z,layer)))return false;
            return true;
        });
        if(!empty)return false;"""
b="""        if(!isPristine(target))return false;"""
s=once(s,a,b)
s=once(s,"    boolean replayIntoIfEmpty(IChunk target){","""    static boolean isPristine(IChunk target){
        // Existing native palettes maintain exact non-air count for both layers.
        // Conservative false may regenerate normally but cannot publish a bad base.
        boolean fast=true;for(var section:target.getSections())if(section!=null&&!section.isEmpty()){fast=false;break;}
        if(Boolean.getBoolean("pnxterra.rle.base.shadow")&&fast){
            int min=target.getDimensionData().getMinHeight(),max=target.getDimensionData().getMaxHeight();
            boolean original=target.readBlockStates(reader->{
                for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++)for(int layer=0;layer<2;layer++)
                    if(!BlockAir.STATE.equals(reader.getBlockState(x,y,z,layer)))return false;
                return true;
            });
            if(!original)throw new IllegalStateException("Native empty palette shadow mismatch");
        }
        return fast;
    }
    boolean replayIntoIfEmpty(IChunk target){""")
f.write_text(s)
f=S/"TerraGenerator.java";s=f.read_text()
s=once(s,"""            if(!tryReplayNativeBase(chunk,chunkX,chunkZ)) {
                chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            }""","""            generateNativeTerrainSingleFlight(chunk,chunkX,chunkZ);""")
s=once(s,"            cacheNativeBase(chunk,chunkX,chunkZ);\n            sampleGeneratedTerrainColumns(chunk);","            sampleGeneratedTerrainColumns(chunk);")
s=once(s,"""        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;
        long n=rleReplays.incrementAndGet();""","""        return replayNativeCaptured(cached,chunk,cx,cz);
    }
    private boolean replayNativeCaptured(RleBaseTerrain cached,IChunk chunk,int cx,int cz){
        if(cached==null||!cached.replayIntoIfEmpty(chunk))return false;
        long n=rleReplays.incrementAndGet();""")
a="""    private void cacheNativeBase(IChunk chunk,int cx,int cz){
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
    }"""
b="""    private final java.util.concurrent.atomic.AtomicLong nativeFlights=new java.util.concurrent.atomic.AtomicLong(),nativeJoins=new java.util.concurrent.atomic.AtomicLong();
    private void generateNativeTerrainSingleFlight(IChunk chunk,int cx,int cz){
        if(!rleBase||!productionImmutableBase||journalRuntime==null||!RleBaseTerrain.isPristine(chunk)){
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);return;
        }
        if(tryReplayNativeBase(chunk,cx,cz))return;
        long key=((long)cx<<32)^(cz&0xffffffffL);
        var own=new RleFlight(Thread.currentThread(),new java.util.concurrent.CompletableFuture<>());
        var prior=rleFlights.putIfAbsent(key,own);
        if(prior!=null){
            long n=nativeJoins.incrementAndGet();if(n==1||(n&31L)==0)log.info("P121_NATIVE_RLE_JOINS {}",n);
            if(!replayNativeCaptured(awaitRle(prior),chunk,cx,cz))
                throw new IllegalStateException("Pristine native chunk changed during immutable terrain join");
            return;
        }
        try{
            RleBaseTerrain hit;
            synchronized(testBaseTerrainCache){hit=(RleBaseTerrain)testBaseTerrainCache.get(key);}
            if(hit!=null){
                if(!replayNativeCaptured(hit,chunk,cx,cz))throw new IllegalStateException("Pristine native chunk changed during immutable cache replay");
                own.future().complete(hit);return;
            }
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
            var captured=RleBaseTerrain.capture(chunk);
            if(rleShadow&&Math.floorMod(31*cx+cz,16)==0){
                var reference=Chunk.builder().levelProvider(level.getProvider()).emptyChunk(cx,cz);
                chunkGenerator.generateChunkData(new PNXProtoChunk(reference),worldProperties,biomeProvider,cx,cz);
                log.info("P121_RLE_CAPTURE_SHADOW_MATCH x={} z={} cells={}",cx,cz,captured.verify(reference));
            }
            synchronized(testBaseTerrainCache){putRle(key,captured);}
            long n=nativeFlights.incrementAndGet();if(n==1||(n&31L)==0)log.info("P121_NATIVE_RLE_OWNERS {}",n);
            own.future().complete(captured);
        }catch(Throwable t){
            own.future().completeExceptionally(t);
            if(t instanceof RuntimeException runtime)throw runtime;
            if(t instanceof Error error)throw error;
            throw new IllegalStateException("Native immutable terrain flight failed",t);
        }finally{rleFlights.remove(key,own);}
    }"""
s=once(s,a,b)
f.write_text(s)
