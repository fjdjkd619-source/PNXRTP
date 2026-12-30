from pathlib import Path
import zipfile,re,hashlib,itertools,json
s=Path(__file__).parent.resolve();p=s.parent;zpath=p/'pass121-final-art/Fantasy-R16-Pass121-CANONICAL.zip';assert hashlib.sha256(zpath.read_bytes()).hexdigest()=='a8f454836fc0d1e3fcacb78a8773559bf06e7cd6b0a4d74c3553c300c2b97873';name='structures/fantasy/fantasy_r16_author_everbloom_city.tesf';loop=re.compile(r'for\(num ([xyz])=(-?\d+);\1<=(-?\d+);\1=\1\+1\)');get=re.compile(r'getBlock\(([^,]+),([^,]+),([^\)]+)\)');allowed=re.compile(r'if\(material=="([^"]+)"\)allowed=true;')
with zipfile.ZipFile(zpath) as z:raw=z.read(name);text=raw.decode()
points=set();whitelist=None;lines=0
for l in text.splitlines():
 mats=tuple(allowed.findall(l))
 if not mats or 'minecraft:air' in mats:continue
 assert 'getBlock(' in l and 'if(!allowed)fail;' in l
 if whitelist is None:whitelist=mats
 assert mats==whitelist;lines+=1;m=get.search(l);ranges={k:range(int(a),int(b)+1) for k,a,b in loop.findall(l)}
 axes=[ranges[q] if q in ranges else [int(q)] for q in m.groups()]
 for xyz in itertools.product(*axes):points.add(xyz)
assert lines==415 and len(whitelist)==35
(s/'everbloom-support.tsv').write_text('x\ty\tz\n'+''.join('\t'.join(map(str,row))+'\n' for row in sorted(points)));(s/'everbloom-support-materials.txt').write_text('\n'.join(whitelist)+'\n');print(json.dumps(dict(source=hashlib.sha256(raw).hexdigest(),lines=lines,points=len(points),materials=len(whitelist),minY=min(y for x,y,z in points),maxY=max(y for x,y,z in points))))
