from pathlib import Path
import shutil

root = Path("/workspace")
p = root / "probe/Probe.java"
s = p.read_text()
old = '(k.toString()+"\\n").getBytes(java.nio.charset.StandardCharsets.UTF_8)'
new = ('(k.getIdentifier()+" "+new java.util.TreeMap<>(k.getBlockStateTag().getCompound("states"))+"\\n")'
       '.getBytes(java.nio.charset.StandardCharsets.UTF_8)')
assert old in s
s = s.replace(old, new)
s = s.replace("y<lv.getMaxHeight();y++", "y<=lv.getMaxHeight();y++")
s = s.replace("for(int y=lv.getMaxHeight()-1;", "for(int y=lv.getMaxHeight();")
p.write_text(s)
shutil.copy2(p, root / "bench-results/Probe.java")
