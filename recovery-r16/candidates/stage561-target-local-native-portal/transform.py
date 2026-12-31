from pathlib import Path
p=Path("src/main/java/org/powernukkitx/level/generator/object/structures/utils/NativeStructureReservations.java")
s=p.read_text()
a='''        collect(p,"minecraft:ocean_ruin",OceanRuinPopulator.protectedPieceBounds(level,generator,cx,cz));'''
b=a+'''
        collect(p,"minecraft:ruined_portal",org.powernukkitx.level.generator.populator.generic.PopulatorRuinedPortal.protectedPieceBounds(level,generator,cx,cz));'''
if s.count(a)!=1:raise SystemExit("portal reservation exact preimage")
p.write_text(s.replace(a,b))
