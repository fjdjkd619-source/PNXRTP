from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java')
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1, ('preimage',a,s.count(a))
 s=s.replace(a,b)
once('            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);','''            var terrainTiming=StageTiming.start();
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            StageTiming.end("nativeTerrain",terrainTiming);''')
once('            final int minHeight=level.getMinHeight(),maxHeight=level.getMaxHeight();','''            var biomeTiming=StageTiming.start();
            final int minHeight=level.getMinHeight(),maxHeight=level.getMaxHeight();''')
once('            if (dimensionData.getDimensionId() == Level.DIMENSION_OVERWORLD && !chunk.getExtraData().contains(Chunk.SURFACE_KEY)) {','''            StageTiming.end("biomeColumns",biomeTiming);
            if (dimensionData.getDimensionId() == Level.DIMENSION_OVERWORLD && !chunk.getExtraData().contains(Chunk.SURFACE_KEY)) {''')
once('                    generationStage.populate(protoWorld);','''                    var featureTiming=StageTiming.start();
                    generationStage.populate(protoWorld);
                    StageTiming.end("feature"+completedFeatureStages,featureTiming);''')
once('                anchorSession.drainDiagnosticGrouping();','''                var drainTiming=StageTiming.start();
                anchorSession.drainDiagnosticGrouping();
                StageTiming.end("drain",drainTiming);''')
once('                serverWorld.apply(chunk);','''                var applyTiming=StageTiming.start();
                serverWorld.apply(chunk);
                StageTiming.end("applyAnchor",applyTiming);''')
once('                anchorSession.finishPopulation();','''                var markerTiming=StageTiming.start();
                anchorSession.finishPopulation();
                StageTiming.end("anchorMarker",markerTiming);''')
once('        chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);','''        var detachedTiming=StageTiming.start();
        chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
        StageTiming.end("detachedTerrain",detachedTiming);''')
p.write_text(s)
