from pathlib import Path
import subprocess
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='e009b5298dd00f7d2ca2d10c1733d09bdaee7c7c'
s=p.read_text()
a='    private static String readControl(Path path) throws IOException {'
b=a+' if (JournalControlScratch.ENABLED) return JournalControlScratch.read(path);'
assert s.count(a)==1
for mode,value in [('baseline',s),('candidate',s.replace(a,b))]:
    q=Path('build713/src')/mode/p.name;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(value)
