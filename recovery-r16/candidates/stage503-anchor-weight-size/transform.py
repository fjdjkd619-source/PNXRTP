from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/DiagnosticAnchorPlacementBuffer.java")
s=p.read_text();a="    private long retainedWeight(PlacementRecord record)throws IOException{"
assert s.count(a)==1
s=s.replace(a,a+'\n        if(Boolean.getBoolean("pnxterra.fixture.anchorWeightSize"))return AnchorPlacementWeight.retained(record);')
p.write_text(s)
