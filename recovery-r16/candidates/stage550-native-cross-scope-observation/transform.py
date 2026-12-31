from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage541 exact preimage "+a[:100]+" count="+str(s.count(a)))
 s=s.replace(a,b)
for stage in ("TerrainStage","PopulateStage"):
 once("    class "+stage+" extends GenerateStage {\n        @Override public void apply(ChunkGenerateContext context) {",
      "    class "+stage+" extends GenerateStage {\n        @Override public void apply(ChunkGenerateContext context) {\n            try(var noiseMemoScope=com.dfsek.paralithic.eval.PnxNoiseMemoScope.enter(productionImmutableBase&&sparseReach!=null&&(Boolean.getBoolean(\"pnxterra.fixture.exactNoiseMemo\")||Boolean.getBoolean(\"pnxterra.fixture.memoCrossScopeAudit\")))){")
for name in ("terra_terrain","terra_populate"):
 once('        }\n        @Override public String name(){return "'+name+'";}',
      '            }\n        }\n        @Override public String name(){return "'+name+'";}')
p.write_text(s)
