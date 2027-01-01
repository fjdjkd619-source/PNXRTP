"""Stage705 original read-only probe + one exact scratch flag witness; Stage709 atomic transform follows."""
from pathlib import Path
import subprocess
p=Path('recovery-r16/candidates/stage705-combined-close-grounded-pair/probe.py')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='4db6a70883ae65369efecc7ced1c0acf55b4048e'
p=Path('build705/R16NetworkReadinessProbe.java')
s=p.read_text()
a='    System.out.printf("P121_STAGE705_CACHE_MODE enabled=%s shadow=%s header=%s closeOwner=%s%n",enabled,shadow,header,closeOwner);'
b=a+' Class<?> scratch=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalControlScratch",false,cl); if(scratch.getClassLoader()!=cl)throw new IllegalStateException("wrong scratch classloader"); boolean active=f(scratch,"ENABLED").getBoolean(null),trace=f(scratch,"TRACE").getBoolean(null); if(active!=Boolean.getBoolean("pnxterra.heap.controlScratch713")||trace!=Boolean.getBoolean("pnxterra.heap.controlScratchTrace713"))throw new IllegalStateException("wrong scratch flags"); System.out.println("P121_STAGE716_SCRATCH_MODE enabled="+active+" trace="+trace);'
assert s.count(a)==1
p.write_text(s.replace(a,b))
print('P121_STAGE716_READ_ONLY_SCRATCH_WITNESS')
