from pathlib import Path
import subprocess
P=Path('recovery-r16/candidates/stage711-proven-expression-scratch-pair')
p=P/'ExpressionScratch711.java'
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='72ae1af500706e44e5e29f152f88d8c1d5d1933d'
s=p.read_text()
assert s.count('org.objectweb.asm')==2 and 'com.dfsek.terra.lib.asm' not in s
t=s.replace('org.objectweb.asm','com.dfsek.terra.lib.asm')
assert t.replace('com.dfsek.terra.lib.asm','org.objectweb.asm')==s
root=Path('stage725-src');root.mkdir()
(root/'ExpressionScratch711.java').write_text(t)
print('P121_STAGE725_SOURCE strict helper byte-for-byte identical after inverse ASM import relocation, no verifier changes')
