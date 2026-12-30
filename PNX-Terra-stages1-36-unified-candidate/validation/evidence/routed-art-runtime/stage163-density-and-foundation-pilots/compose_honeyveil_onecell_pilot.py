"""One-cell dry base support diagnostic; leaves the exact source body/actor
suffix unchanged and does not register or publish this structure."""
import argparse,gzip,sys,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('author_root','pack','proof','output'):p.add_argument(n,type=Path)
p.add_argument('--canonical-rooted-dirt-alias',action='store_true',help='exact known Terra identifier for PNX dirt_with_roots, not a new block permission')
a=p.parse_args()
author,pack,proof,out=(getattr(a,n).resolve() for n in ('author_root','pack','proof','output'))
assert not out.exists() and out!=pack and pack not in out.parents and proof not in out.parents
out.mkdir(parents=True)
sys.path.insert(0,str(author/'recovery-r16/art'))
import compose_initial_author_overlay as c
alias='fantasy_r16_author_honeyveil_apiary'
base=pack/'structures/fantasy'/(alias+'.tesf')
manifest=json.loads((proof/'manifest.json').read_text())
assert manifest['output_tree']=='aea2b0fbba260ba40b44a5194c1679d79203570ebe33e91f7182b716196e3dbb'
r=manifest['records'][alias];raw=base.read_bytes();assert hashlib.sha256(raw).hexdigest()==r['script_sha256']
with gzip.open(proof/(alias+'.tsv.gz'),'rt') as f:
 cells={(int(x),int(y),int(z)):m.removeprefix('minecraft:') for x,y,z,m in (l.rstrip('\n').split('\t') for l in f)}
guard,stats=c.guards(cells,'dry_natural');assert stats==r['guard']
header='// R16 initial test alias, not production admission.\n';prefix=(header+'\n'.join(guard)+'\n').encode()
assert raw.startswith(prefix)
shell={tuple(p[i]+d[i] for i in range(3)) for p,m in cells.items() if m=='air' for d in c.N6 if tuple(p[i]+d[i] for i in range(3)) not in cells}
points=set(cells)|shell;feet={}
for (x,y,z),m in cells.items():
 if m not in ('air','water') and y<=0:feet[x,z]=min(feet.get((x,z),y),y)
bearing={(x,y-1,z) for (x,z),y in feet.items() if (x,y-1,z) not in cells}
oldbearing=c.check_materials(c.mask_boxes(bearing),c.GEO,'bearing')
assert guard[2:2+len(oldbearing)]==oldbearing
adaptive={p for p in bearing if (p[0],p[1]-1,p[2]) not in points}
strict=bearing-adaptive;assert adaptive and (adaptive|strict)==bearing and not adaptive.intersection(cells)
def test(mats,flag='allowed'):
 return flag+'=false;'+''.join('if(material=="minecraft:'+m+'")'+flag+'=true;' for m in mats)
def lower(y):
 try:return str(int(y)-1)
 except ValueError:return y+'-1'
effectiveGeo=c.GEO+(('rooted_dirt',) if a.canonical_rooted_dirt_alias else ())
pre=list(guard[:2]);pre.append('bool cover=false;')
pre+=c.check_materials(c.mask_boxes(strict),effectiveGeo,'strict_bearing') if strict else []
post=[]
for box in c.mask_boxes(adaptive):
 loops,pos,end=c.coords(box);x,y,z=pos
 read='material=getBlock('+','.join(pos)+');'
 below='material=getBlock('+','.join([x,lower(y),z])+');'
 pre.append(loops+read+test(effectiveGeo)+'if(!allowed){'+test(('air',)+c.COVER,'cover')+'if(!cover)fail;'+below+test(effectiveGeo)+'if(!allowed)fail;}'+end)
 post.append(loops+read+test(effectiveGeo)+'if(!allowed){'+test(('air',)+c.COVER,'cover')+'if(!cover)fail;block('+','.join(pos)+',"minecraft:stone_bricks",true);}'+end)
clearance=guard[2+len(oldbearing):]
if a.canonical_rooted_dirt_alias:
 old='if(material=="minecraft:dirt_with_roots")allowed=true;';new=old+'if(material=="minecraft:rooted_dirt")allowed=true;'
 clearance=[line.replace(old,new) for line in clearance]
pre+=clearance
pilot=(header+'\n'.join(pre+post)+'\n').encode()+raw[len(prefix):]
p=out/'honeyveil_onecell_pier_pilot.tesf';p.write_bytes(pilot)
(out/'adaptive-bearing.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in sorted(adaptive)))
(out/'strict-bearing.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in sorted(strict)))
j=dict(root=alias,scope='native detached read-only source terrain, test-only, new immutable policy candidate not registered',sourceSHA256=r['script_sha256'],pilotSHA256=hashlib.sha256(pilot).hexdigest(),unchangedGeometrySuffixSHA256=hashlib.sha256(raw[len(prefix):]).hexdigest(),bearing=len(bearing),adaptive=len(adaptive),strict=len(strict),maxAdditionalWrites=len(adaptive),maxAdditionalReads=2*len(adaptive),newReadsBounds=c.box_bounds(points|bearing|{(x,y-1,z) for x,y,z in adaptive}),newWriteBounds=c.box_bounds(set(cells)|adaptive),originalVoxels=len(cells))
if a.canonical_rooted_dirt_alias:j['canonicalAliasCorrection']='minecraft:rooted_dirt is exact Terra identifier of PNX minecraft:dirt_with_roots; verified separately'
(out/'manifest.json').write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(j,indent=2))
