from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
a="    private final int dependencyReach;"
assert s.count(a)==1;s=s.replace(a,a+"\n    private final BiomePipelineCacheProbe biomeCacheProbe;")
a='        this.biomeProvider = SharedColumnMemo.wrap(this.configPack.getBiomeProvider(),productionImmutableBase && this.packName.equals("overworld"));'
assert s.count(a)==1;s=s.replace(a,a+"\n        this.biomeCacheProbe=BiomePipelineCacheProbe.attach(this.configPack.getBiomeProvider(),productionImmutableBase && this.packName.equals(\"overworld\"));")
a="            int generated = terrainChunkCount.incrementAndGet();"
assert s.count(a)==1;s=s.replace(a,a+"\n            biomeCacheProbe.sample(generated);")
p.write_text(s)
