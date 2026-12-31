from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java")
s=p.read_text()
a='            System.out.println("P121_ANCHOR_STAGING_WAIT n="+n+" requested="+bytes);'
b=a+'\n            SelectedPackedScratch.clearIdle();'
assert s.count(a)==1,"exact Stage572 staging wait preimage"
p.write_text(s.replace(a,b))
