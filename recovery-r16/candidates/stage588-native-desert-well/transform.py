from pathlib import Path
p=Path("src/main/java/org/powernukkitx/level/generator/object/structures/utils/NativeStructureReservations.java")
s=p.read_text()
a='        collect(p,"minecraft:ruined_portal",org.powernukkitx.level.generator.populator.generic.PopulatorRuinedPortal.protectedPieceBounds(level,generator,cx,cz));'
assert s.count(a)==1,"exact portal reservation preimage"
p.write_text(s.replace(a,a+'\n        collect(p,"minecraft:desert_well",DesertWellPopulator.protectedPieceBounds(level,generator,cx,cz));'))
