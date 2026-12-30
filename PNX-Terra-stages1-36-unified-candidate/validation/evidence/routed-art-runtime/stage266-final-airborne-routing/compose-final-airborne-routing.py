from pathlib import Path
import zipfile,hashlib,io,csv,re,json
s=Path(__file__).parent.resolve();p=s.parent;src=p/'pass121-final-art/Fantasy-R16-Pass121-CANONICAL.zip';proof=p/'pass121-final-art/proof121'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='a8f454836fc0d1e3fcacb78a8773559bf06e7cd6b0a4d74c3553c300c2b97873'
rows={r['alias']:r for r in csv.DictReader(open(proof/'bounds.tsv'),delimiter='\t')}
aliases=sorted(rows);assert len(aliases)==151
radius=max(max(abs(int(r[k])) for k in ('read_min_x','read_max_x','read_min_z','read_max_z')) for r in rows.values());assert radius==99
heights={k:v for k,v in zip(['fantasy_r16_author_zephyrglass_sky_cloister','fantasy_r16_author_aurewind_skyport','fantasy_r16_author_nimbus_hollow_flying_district','fantasy_r16_author_starvine_hanging_vineyard'],[244,253,248,261])}
historical={
 'features/fantasy/floating_islands.yml':('fantasy_floating_island','FANTASY_FLOATING_ISLANDS',4,205,'504b5b6b0628b0b59388fe1763171023939d180d300ae40871c774252f0a8f12',70),
 'features/fantasy/floating_islands_small.yml':('fantasy_floating_island_small','FANTASY_FLOATING_ISLANDS_SMALL',6,230,'6b3163f76bbbb463c1c6ac712400256b6f24771919fd38dfd37f8bec77c32fd7',37),
 'features/fantasy/floating_islands_giant.yml':('fantasy_floating_island_giant','FANTASY_FLOATING_ISLANDS_GIANT',1,244,'3b5bb31363a5d4540e648898b097fad5200c3e0b97b85e6f7d9a9fc5200be6e7',108)}
# Exact pinned historical giant has x,z in [-103,103] and leaf dx,dz in [-5,5].
with zipfile.ZipFile(src) as z:
 for root,_,_,_,digest,r in historical.values():
  data=z.read('structures/fantasy/'+root+'.tesf');assert sha(data)==digest
  if root.endswith('_giant'):
   text=data.decode();assert all(f'num {v} = -103' in text for v in ['x','z'])
   assert 'num dx=-5; dx <= 5;' in text and 'num dz=-5; dz <= 5;' in text
   calls=re.findall(r'block\(([^,]+),([^,]+),([^,]+),',text);assert calls and all(a in ('x','x+dx') and c in ('z','z+dz') for a,_,c in calls)
   assert 'getBlock(' not in text and r==103+5
assert 225>2*max(radius,*[x[-1] for x in historical.values()])
spec=[(a,'R16_AUTHOR_'+a.removeprefix('fantasy_r16_author_').upper(),4) for a in aliases]+[(r,f,w) for r,f,w,_,_,_ in historical.values()]
total=sum(w for _,_,w in spec);assert total==615
intervals={};at=0
for a,f,w in spec:intervals[a]=(at/total,(at+w)/total,f);at+=w
def sampler(t,indent):return f'{indent}- type: SAMPLER\n{indent}  sampler:\n{indent}    type: POSITIVE_WHITE_NOISE\n{indent}    salt: 710934\n{indent}    frequency: 1.0\n{indent}  threshold: {t!r}\n'
def distributor(a):
 lo,hi,_=intervals[a];return 'distributor:\n  type: AND\n  distributors:\n    - type: PADDED_GRID\n      width: 32\n      padding: 224\n      salt: 59317\n    - type: XOR\n      distributors:\n'+sampler(lo,'        ')+sampler(hi,'        ')
def locator(y):return f'locator:\n  type: PATTERN\n  range:\n    min: {y}\n    max: {y+1}\n  pattern:\n    type: MATCH_AIR\n    offset: 0\n'
MULTI=re.compile(r'^(.*)material=getBlock\(([^,]+),([^,]+),([^)]*)\);allowed=false;((?:if\(material=="minecraft:[a-z0-9_]+"\)allowed=true;)+)if\(!allowed\)fail;(\}{0,3})\n$')
SINGLE=re.compile(r'^(?:for\(num [xyz]=-?\d+;[xyz]<=-?\d+;[xyz]=[xyz]\+1\)\{){0,3}if\(getBlock\((?:[xyz]|-?\d+),(?:[xyz]|-?\d+),(?:[xyz]|-?\d+)\)!="minecraft:air"\)fail;\}{0,3}\n$')
def strictAir(data,alias):
 lines=data.decode().splitlines(keepends=True);assert lines[:3]==['// R16 initial test alias, not production admission.\n','// Full exact preflight: all checks precede any physical or actor write.\n','str material="minecraft:air";bool allowed=false;\n']
 new=lines[:3];mult=0;support=0;idx=3
 while idx<len(lines):
  l=lines[idx]
  if SINGLE.fullmatch(l):new.append(l);idx+=1;continue
  match=MULTI.fullmatch(l)
  if not match:break
  loops,x,y,zz,chain,close=match.groups();mats=re.findall(r'material=="([^"]+)"',chain);assert len(mats) in (35,41) and len(set(mats))==len(mats)
  new.append(f'{loops}if(getBlock({x},{y},{zz})!="minecraft:air")fail;{close}\n');mult+=1
  if len(mats)==35:
   assert re.fullmatch(r'-?\d+',y);iy=int(y)
   for gap in range(1,9):new.append(f'{loops}if(getBlock({x},{iy-gap},{zz})!="minecraft:air")fail;{close}\n')
   support+=1
  idx+=1
 assert mult>0 and support>0 and 'block(' in lines[idx]
 suffix=''.join(lines[idx:]).encode();result=''.join(new+lines[idx:]).encode();assert result.endswith(suffix)
 return result,dict(old=sha(data),new=sha(result),suffix=sha(suffix),airChecksAdded=8*support,minReadY=int(rows[alias]['read_min_y'])-8,maxReadY=int(rows[alias]['read_max_y']),altitude=heights[alias])
routes={'biomes/land/temperate/oceanic/fantasy/skyfall_meadow.yml':list(heights),'biomes/land/temperate/oceanic/fantasy/crystal_highlands.yml':['fantasy_r16_author_zephyrglass_sky_cloister'],'biomes/land/tropical/equatorial/mountain/cloud_forest.yml':list(heights)}
changes={};proofs={}
with zipfile.ZipFile(src) as z,zipfile.ZipFile(s/'candidate.zip','x',compression=zipfile.ZIP_DEFLATED) as out:
 for n in z.namelist():
  old=z.read(n);data=old;alias=Path(n).stem
  if n.startswith('features/fantasy/fantasy_r16_author_') and n.endswith('.yml'):
   text=old.decode();a=text.index('distributor:\n');b=text.index('\nlocator:',a);text=text[:a]+distributor(alias)+text[b:]
   if alias in heights:
    a=text.index('locator:\n');b=text.index('\nstructures:',a);text=text[:a]+locator(heights[alias])+text[b:]
   data=text.encode()
  elif n in historical:
   r,_,_,y,_,_=historical[n];text=old.decode();a=text.index('distributor:\n');b=text.index('\nlocator:',a);text=text[:a]+distributor(r)+text[b:]
   a=text.index('locator:\n');b=text.index('\nstructures:',a);text=text[:a]+locator(y)+text[b:];data=text.encode()
  elif n.startswith('structures/fantasy/') and n.endswith('.tesf') and alias in heights:
   data,proofs[alias]=strictAir(old,alias)
  elif n in routes:
   text=old.decode();match=re.search(r'(?m)^  structures:\n((?:  +-[^\n]+\n)+)',text);assert match,n
   indent=re.match(r'( +)-',match.group(1)).group(1)
   additions=''.join(indent+'- '+intervals[a][2]+'\n' for a in routes[n]);assert all(intervals[a][2] not in text for a in routes[n])
   text=text[:match.end()]+additions+text[match.end():];data=text.encode()
  if data!=old:changes[n]=dict(old=sha(old),new=sha(data))
  out.writestr(n,data)
with zipfile.ZipFile(src) as a,zipfile.ZipFile(s/'candidate.zip') as b:
 assert len(a.namelist())==len(b.namelist())==1893 and set(a.namelist())==set(b.namelist()) and b.testzip() is None
 assert len(changes)==154+4+3 and len(proofs)==4
 h=hashlib.sha256()
 for n in sorted(b.namelist()):h.update(n.encode()+b'\0'+hashlib.sha256(b.read(n)).digest())
 (s/'manifest.json').write_text(json.dumps(dict(scope='isolated final P121+154 global slots including historical island family, 4 airborne aliases assigned to candidate biomes, strict author air+clearance; historical air veto and actual runtime still required; no default/deployment',source=sha(src.read_bytes()),tree=h.hexdigest(),zip=sha((s/'candidate.zip').read_bytes()),historicalReachProof=dict(giant=108,standard=70,small=37),gap=225,slots=len(spec),routes=routes,proofs=proofs,changes=changes,intervals=intervals),indent=2))
 print('P121_AIRBORNE_ROUTING_CANDIDATE',h.hexdigest(),sha((s/'candidate.zip').read_bytes()),len(changes))
