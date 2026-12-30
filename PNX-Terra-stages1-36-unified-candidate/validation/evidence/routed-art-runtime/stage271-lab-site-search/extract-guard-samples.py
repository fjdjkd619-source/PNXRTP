"""Extract exact deterministic coarse preflight sample constraints from canonical P121.
Sampling only filters candidate altitudes; never overrides complete native guard.
"""
import zipfile,re,hashlib,collections,sys
from pathlib import Path
s=Path(__file__).parent;p=s.parent;zpath=p/'pass121-final-art/Fantasy-R16-Pass121-CANONICAL.zip';assert hashlib.sha256(zpath.read_bytes()).hexdigest()=='a8f454836fc0d1e3fcacb78a8773559bf06e7cd6b0a4d74c3553c300c2b97873'
roots=[l.split('\t')[0] for l in (p/'stage269-lab-native-site-panel/routes.tsv').read_text().splitlines()[1:]]
loop=re.compile(r'for\(num ([xyz])=(-?\d+);\1<=(-?\d+);\1=\1\+1\)');get=re.compile(r'getBlock\(([^,]+),([^,]+),([^\)]+)\)');allowed=re.compile(r'if\(material=="([^"]+)"\)allowed=true;');air=re.compile(r'if\(getBlock\([^)]*\)!="([^"]+)"\)fail;')
rows=[]
with zipfile.ZipFile(zpath) as z:
 for root in roots:
  text=z.read('structures/fantasy/'+root+'.tesf').decode();groups=collections.defaultdict(set)
  for line in text.splitlines():
   if 'getBlock(' not in line:continue
   m=get.search(line);assert m,(root,line[:150]);lo={k:(int(a),int(b)) for k,a,b in loop.findall(line)};opts=[]
   for tok in m.groups():
    if tok in lo:
     a,b=lo[tok];opts.append(sorted({a,b,(a+b)//2}))
    else:opts.append([int(tok)])
   mats=tuple(allowed.findall(line))
   if not mats:
    a=air.search(line);assert a,(root,line[:150]);mats=(a.group(1),)
   import itertools
   for xyz in itertools.product(*opts):groups[mats].add(xyz)
  assert groups,root
  # Only sample known exact positive constraints. Prefer solid supports and strict air to large permissive interiors.
  for mats,pts in sorted(groups.items(),key=lambda x:len(x[0])):
   v=sorted(pts);k=24 if len(mats)==1 or 'minecraft:air' not in mats else 8
   # Spatial extrema and reproducible spread, selecting real source cells only.
   chosen=set()
   for axis in range(3):
    chosen.add(min(v,key=lambda a:(a[axis],a)));chosen.add(max(v,key=lambda a:(a[axis],a)))
   for i in range(k):chosen.add(v[(len(v)-1)*i//max(1,k-1)])
   for x,y,z0 in sorted(chosen):rows.append((root,x,y,z0,','.join(mats)))
(s/'guard-samples.tsv').write_text('root\tx\ty\tz\tallowed\n'+''.join('\t'.join(map(str,row))+'\n' for row in rows));print('EXACT_GUARD_SAMPLE',len(roots),len(rows))
