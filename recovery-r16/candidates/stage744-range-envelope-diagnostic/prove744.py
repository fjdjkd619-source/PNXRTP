"""Independent disassembly strip proof for the exact entry/return observer only."""
import re,subprocess,sys
def code(cp):
 s=subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-cp',cp,'-p','-c','com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider'],text=True)
 body=s.split('public com.dfsek.terra.api.world.biome.Biome extrude(',1)[1].split('public com.dfsek.terra.api.util.Column',1)[0]
 assert 'Exception table' not in body
 return [(int(a),b.strip()) for a,b in re.findall(r'^\s*(\d+):\s*(.+)$',body,re.M)]
old,new=code(sys.argv[1]),code(sys.argv[2])
assert len(old)==22 and len(new)==32,(len(old),len(new))
assert [a for a,_ in new[:6]]==[0,1,4,5,6,9]
assert [a for a,_ in new[-5:]]==[63,64,66,67,70]
assert 'RangeEnvelope744.begin:' in new[4][1] and 'RangeEnvelope744.end:' in new[-2][1]
left=new[6:-5]+[new[-1]]
by={a:b for (a,_),(b,_) in zip(left,old)}
def norm(s):return re.sub(r'\s+',' ',s).strip()
for (n,a),(o,b) in zip(left,old):
 if a.startswith(('ifeq ','goto ')):
    p,q=a.split();a=p+' '+str(by[int(q)])
 assert norm(a)==norm(b),(n,o,a,b)
print('P121_STAGE744_INVERSE_CODE_EXACT original branch targets and original all instructions unchanged')
