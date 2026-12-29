#!/usr/bin/env python3
"""All pinned author chest literals + independent SHA entropy oracle."""
import argparse,base64,hashlib,json,pathlib,re,struct,subprocess
from native_loot_bridge import read_authoring,quote
H=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def b64(s):return base64.b64encode(s.encode()).decode()
def string(s):
 b=s.encode();return struct.pack('>I',len(b))+b
def roll(seed,root,feature,origin,rot,chest,table,entry,purpose,bound):
 prefix=b''.join(map(string,['pnxterra-structure-loot-v1',feature,root,table,entry,purpose]))
 lim=(2**32//bound)*bound
 for counter in range(20):
  h=hashlib.sha256(prefix+struct.pack('>q8i',seed,*origin,rot,*chest,counter)).digest()
  for (n,) in struct.iter_unpack('>I',h):
   if n<lim:return n%bound
 raise ValueError('entropy rejection budget')
def expected(doc,root,feature,x,y,z):
 table=doc['nativeMarker'];out=[]
 for i in range(64):
  r=i%4;ox=1024+64*(i%8);oy=100;oz=-1024-64*(i//8)
  dx,dz=[(x,z),(-z,x),(-x,-z),(z,-x)][r]
  args=(i-32,root,feature,(ox,oy,oz),r,(ox+dx,oy+y,oz+dz),table['Table'])
  selected=[]
  for e in table['Entries']:
   if roll(*args,e['Id'],'chance',10000)<e['Chance']:
    selected.append((e['Slot'],e['Min']+roll(*args,e['Id'],'count',e['Max']-e['Min']+1)))
  out.append(','.join(f'{a}:{b}' for a,b in sorted(selected)))
 return ';'.join(out)
def main():
 p=argparse.ArgumentParser()
 for n in ('core','adapter','pack','author','manifest','jdk','output'):p.add_argument(n,type=pathlib.Path)
 a=p.parse_args();a.output.mkdir();classes=a.output/'classes';classes.mkdir()
 manifest=json.loads(a.manifest.read_text())
 assert manifest['output_tree']=='ea1f9efa6ad05c2d49340bf9db14a05feaaa257055b0a85b03d30906f0d738e2'
 rows=[]
 pattern=re.compile(r'^if\(rotationDegrees\(\)==(0|90|180|270)\)\{block\((-?\d+),(-?\d+),(-?\d+),("(?:[^"\\]|\\.)*"),true\);\}$')
 for root,rec in manifest['records'].items():
  source=a.pack/rec['script'];loot=a.author/rec['loot_companion']
  assert sha(source)==rec['script_sha256'] and sha(loot)==rec['loot_sha256'],root
  authored={pos:(name,marker) for _,pos,name,marker in read_authoring(loot)}
  original={tuple(t['chest']['pos']):t for t in json.loads(loot.read_text())['tables']}
  scripts={}
  for line in source.read_text().splitlines():
   if 'PNXTerraLoot:' not in line:continue
   m=pattern.fullmatch(line.strip());assert m,line[:120]
   r,x,y,z=map(int,m.groups()[:4]);literal=json.loads(m[5]);key=(x,y,z)
   assert key in authored and r not in scripts.setdefault(key,{}),key
   scripts[key][r]=literal
  assert set(scripts)==set(authored),(root,len(scripts),len(authored))
  for pos,(name,marker) in sorted(authored.items()):
   variants=scripts[pos];assert set(variants)=={0,90,180,270}
   snbt='{CustomName:'+quote(name)+',PNXTerraLoot:'+marker+'}'
   rows.append('\t'.join([root,rec['feature'],*map(str,pos),b64(snbt),*[b64(variants[r]) for r in (0,90,180,270)],expected(original[pos],root,rec['feature'],*pos)]))
 assert len(rows)==246
 inp=a.output/'exact-loot-input.tsv';inp.write_text('\n'.join(rows)+'\n')
 cp=str(a.core.resolve())+':'+str(a.adapter.resolve())
 subprocess.run([str(a.jdk/'bin/javac'),'--release','21','-proc:none','-cp',cp,'-d',str(classes),str(H/'InitialAuthorNativeLootWitness.java')],check=True)
 subprocess.run([str(a.jdk/'bin/java'),'-Xmx1024m','-XX:ActiveProcessorCount=2','-cp',str(classes)+':'+cp,'org.powernukkitx.terra.InitialAuthorNativeLootWitness',str(inp),str(a.output/'native-loot.tsv')],check=True)
if __name__=='__main__':main()
