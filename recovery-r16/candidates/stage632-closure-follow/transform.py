from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
old="return PnxCrossChunkFinalizer.afterLighting(getJournalRuntime(chunk.getLevel()), chunk.getLevel(), chunk);"
new="return org.powernukkitx.level.generator.ClosureFollowTrace.afterLighting(chunk.getLevel(), chunk.getX(), chunk.getZ(), () -> PnxCrossChunkFinalizer.afterLighting(getJournalRuntime(chunk.getLevel()), chunk.getLevel(), chunk));"
assert s.count(old)==1,"exact native afterInitialLighting source anchor"
p.write_text(s.replace(old,new))
print("P121_CLOSURE_AFTER_LIGHT_EXACT_SOURCE")
