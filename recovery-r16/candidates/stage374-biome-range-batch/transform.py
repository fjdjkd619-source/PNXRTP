from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java')
s=p.read_text()
old='            for(int x=0;x<16;x++)for(int z=0;z<16;z++) {\n                final int localX=x, localZ=z;'
new='            if(!ExactBiomeBatch.apply(chunk,productionImmutableBase,biomeProvider,level.getSeed(),chunkX,chunkZ,minHeight,maxHeight))for(int x=0;x<16;x++)for(int z=0;z<16;z++) {\n                final int localX=x, localZ=z;'
assert s.count(old)==1
p.write_text(s.replace(old,new))
