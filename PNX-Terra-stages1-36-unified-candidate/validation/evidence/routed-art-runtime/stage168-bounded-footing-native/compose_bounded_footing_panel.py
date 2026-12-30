"""Private detached native feasibility candidates, NOT production registration.
Preserve every authored write and actor byte; only deterministic, bounded
structural footing additions and already-proven physical material alias.
No support through authored voxels, clearance shell, fluid/protected blocks
or more than the explicitly selected maximum depth.
"""
import argparse,csv,gzip,hashlib,json,sys
from collections import defaultdict
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('author','base_pack','base_proof','quality_proof','feasibility','output'):p.add_argument(n,type=Path)
p.add_argument('--depth',type=int,default=3,choices=range(1,9));a=p.parse_args()
author,pack,proof,newproof,feas,out=(getattr(a,n).resolve() for n in ('author','base_pack','base_proof','quality_proof','feasibility','output'))
assert not out.exists() and out not in [pack,proof,newproof] and not any(q in out.parents for q in (pack,proof,newproof))
out.mkdir(parents=True)
sys.path.insert(0,str(author/'recovery-r16/art'));import compose_initial_author_overlay as c
b=json.loads((proof/'manifest.json').read_text());q=json.loads((newproof/'manifest.json').read_text())
assert b['output_tree']=='aea2b0fbba260ba40b44a5194c1679d79203570ebe33e91f7182b716196e3dbb' and q['output_tree']=='94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9'
sites=defaultdict(list)
for row in csv.DictReader(feas.open(),delimiter='\t'):
 k=row['root']
 if row['verdict']=='POTENTIAL_ONLY' and 0<int(row['maxDepth'])<=a.depth and b['records'][k]['script_sha256']==q['records'][k]['script_sha256']:sites[k].append(row)
sha=lambda x:hashlib.sha256(x).hexdigest()
header='// R16 initial test alias, not production admission.\n';geo=c.GEO+('rooted_dirt',);cover=('air',)+c.COVER
def test(mats,flag):return flag+'=false;'+''.join('if(material=="minecraft:'+m+'")'+flag+'=true;' for m in mats)
def down(y,d):
 if not d:return y
 try:return str(int(y)-d)
 except ValueError:return y+'-'+str(d)
def level(pos,d,cap,post=False):
 x,y,z=pos;coords=','.join((x,down(y,d),z))
 read='material=getBlock('+coords+');'+test(geo,'allowed')
 if d==cap:return read+'if(!allowed)fail;'
 branch=test(cover,'cover')+'if(!cover)fail;'
 # post validates each deeper level before emitting a support at this depth.
 # Preflight already checked every column and exact original clearance first.
 branch+=level(pos,d+1,cap,post)
 if post:branch+='block('+coords+',"minecraft:stone_bricks",true);'
 return read+'if(!allowed){'+branch+'}'
records={};site_rows=[]
for k,ss in sorted(sites.items()):
 r=b['records'][k];maxdepth=max(int(s['maxDepth']) for s in ss)
 raw=(pack/'structures/fantasy'/(k+'.tesf')).read_bytes();assert sha(raw)==r['script_sha256']
 with gzip.open(proof/(k+'.tsv.gz'),'rt') as f:cells={(int(x),int(y),int(z)):m.removeprefix('minecraft:') for x,y,z,m in (l.rstrip('\n').split('\t') for l in f)}
 guard,stats=c.guards(cells,'dry_natural');assert stats==r['guard']
 prefix=(header+'\n'.join(guard)+'\n').encode();assert raw.startswith(prefix)
 shell={tuple(p[i]+d[i] for i in range(3)) for p,m in cells.items() if m=='air' for d in c.N6 if tuple(p[i]+d[i] for i in range(3)) not in cells}
 points=set(cells)|shell;feet={}
 for (x,y,z),m in cells.items():
  if m not in ('air','water') and y<=0:feet[x,z]=min(feet.get((x,z),y),y)
 bearing={(x,y-1,z) for (x,z),y in feet.items() if (x,y-1,z) not in cells};assert bearing
 old=c.check_materials(c.mask_boxes(bearing),c.GEO,'bearing');assert guard[2:2+len(old)]==old
 caps=defaultdict(set)
 for x,y,z in bearing:
  cap=0
  for d in range(1,maxdepth+1):
   if (x,y-d,z) in points:break
   cap=d
  caps[cap].add((x,y,z))
 assert sum(map(len,caps.values()))==len(bearing)
 support={(x,y-d,z) for cap,ps in caps.items() for x,y,z in ps for d in range(cap)}
 lower={(x,y-d,z) for cap,ps in caps.items() for x,y,z in ps for d in range(1,cap+1)}
 assert not support.intersection(cells) and not lower.intersection(points)
 pre=list(guard[:2]);pre.append('bool cover=false;')
 if caps[0]:pre+=c.check_materials(c.mask_boxes(caps[0]),geo,'strict')
 post=[]
 for cap,ps in sorted(caps.items()):
  if not cap:continue
  for box in c.mask_boxes(ps):
   loops,pos,end=c.coords(box);pre.append(loops+level(pos,0,cap)+end);post.append(loops+level(pos,0,cap,True)+end)
 oldlit='if(material=="minecraft:dirt_with_roots")allowed=true;';newlit=oldlit+'if(material=="minecraft:rooted_dirt")allowed=true;'
 pre += [line.replace(oldlit,newlit) for line in guard[2+len(old):]]
 pilot=(header+'\n'.join(pre+post)+'\n').encode()+raw[len(prefix):]
 root=out/k;root.mkdir();(root/'pilot.tesf').write_bytes(pilot)
 (root/'caps.tsv').write_text(''.join(f'{x}\t{y}\t{z}\t{cap}\n' for cap,ps in sorted(caps.items()) for x,y,z in sorted(ps)))
 extra_reads=sum((2*cap+1)*len(ps) for cap,ps in caps.items() if cap) # old one read replaced by 2*(cap+1)
 records[k]=dict(root=k,sourceSHA256=sha(raw),pilotSHA256=sha(pilot),unchangedGeometrySuffixSHA256=sha(raw[len(prefix):]),depth=maxdepth,bearing=len(bearing),maxAdditionalWrites=len(support),maxAdditionalReads=extra_reads,newReadsBounds=c.box_bounds(points|bearing|lower),newWriteBounds=c.box_bounds(set(cells)|support),originalVoxels=len(cells),sites=len(ss))
 for s in ss:site_rows.append(s)
 print(k,'sites',len(ss),'depth',maxdepth,'support bound',len(support),'max extra reads',extra_reads,'source voxels',len(cells),flush=True)
with (out/'sites.tsv').open('w') as f:
 w=csv.DictWriter(f,site_rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(site_rows)
(out/'manifest.json').write_text(json.dumps({'scope':'detached bounded supports ONLY; no production','sourceTree':b['output_tree'],'qualityTree':q['output_tree'],'count':len(records),'sites':len(site_rows),'records':records},indent=2)+'\n')
print('BOUNDED_FOOTING_SOURCE_PANELS',len(records),'sites',len(site_rows))
