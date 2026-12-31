from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java')
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1, ('preimage',a,s.count(a))
 s=s.replace(a,b)
once('            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);','            BulkNativeTerrain.generate(chunk,productionImmutableBase,false,chunkGenerator,worldProperties,biomeProvider,chunkX,chunkZ);')
once('        chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);','        BulkNativeTerrain.generate(chunk,productionImmutableBase,true,chunkGenerator,worldProperties,biomeProvider,cx,cz);')
once('            for(int x=0;x<16;x++)for(int z=0;z<16;z++) {\n                final int localX=x, localZ=z;','            if(!BulkNativeTerrain.biomes(chunk,productionImmutableBase,biomeProvider,level.getSeed(),chunkX,chunkZ,minHeight,maxHeight))for(int x=0;x<16;x++)for(int z=0;z<16;z++) {\n                final int localX=x, localZ=z;')
p.write_text(s)
