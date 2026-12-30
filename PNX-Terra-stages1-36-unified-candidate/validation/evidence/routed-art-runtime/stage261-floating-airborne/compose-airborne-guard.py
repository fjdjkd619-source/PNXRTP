from pathlib import Path
import zipfile,hashlib,io,csv,re,json
s=Path(__file__).parent.resolve();p=s.parent;src=p/'stage260-natural-slot-planner/candidate.zip';proof=p/'pass100-native/pass100-native-success.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='f5857561d5dc21eee63eea6542d0c997bca1bb6aa0691ac9a786b59edd698b87'
with zipfile.ZipFile(proof) as z:rows={r['alias']:r for r in csv.DictReader(io.StringIO(z.read('proof100/bounds.tsv').decode()),delimiter='\t')}
origins={'zephyrglass_sky_cloister':244,'aurewind_skyport':253,'nimbus_hollow_flying_district':248,'starvine_hanging_vineyard':261}
roots={'fantasy_r16_author_'+k:v for k,v in origins.items()}
MULTI=re.compile(r'^(.*)material=getBlock\(([^,]+),([^,]+),([^)]*)\);allowed=false;((?:if\(material=="minecraft:[a-z0-9_]+"\)allowed=true;)+)if\(!allowed\)fail;(\}{0,3})\n$')
SINGLE=re.compile(r'^(?:for\(num [xyz]=-?\d+;[xyz]<=-?\d+;[xyz]=[xyz]\+1\)\{){0,3}if\(getBlock\((?:[xyz]|-?\d+),(?:[xyz]|-?\d+),(?:[xyz]|-?\d+)\)!="minecraft:air"\)fail;\}{0,3}\n$')
records={}
with zipfile.ZipFile(src) as z,zipfile.ZipFile(s/'candidate.zip','x',compression=zipfile.ZIP_DEFLATED) as out:
 for n in z.namelist():
  data=z.read(n);alias=Path(n).stem
  if alias in roots and n.startswith('structures/fantasy/') and n.endswith('.tesf'):
   lines=data.decode().splitlines(keepends=True)
   assert lines[:3]==['// R16 initial test alias, not production admission.\n','// Full exact preflight: all checks precede any physical or actor write.\n','str material="minecraft:air";bool allowed=false;\n']
   new=lines[:3];mult=0;support=0;idx=3
   while idx<len(lines):
    line=lines[idx]
    if SINGLE.fullmatch(line):new.append(line);idx+=1;continue
    m=MULTI.fullmatch(line)
    if not m:break
    loops,x,y,zz,chain,close=m.groups();mats=re.findall(r'material=="([^"]+)"',chain);assert len(mats) in (35,41) and len(set(mats))==len(mats)
    assert 'minecraft:air' not in mats if len(mats)==35 else 'minecraft:air' in mats
    new.append(f'{loops}if(getBlock({x},{y},{zz})!="minecraft:air")fail;{close}\n');mult+=1
    if len(mats)==35:
     assert re.fullmatch(r'-?\d+',y);iy=int(y)
     # All intermediate layers below original bearing must be empty, not only endpoints.
     for gap in range(1,9):new.append(f'{loops}if(getBlock({x},{iy-gap},{zz})!="minecraft:air")fail;{close}\n')
     support+=1
    idx+=1
   assert idx>3 and mult>0 and support>0 and 'block(' in lines[idx]
   suffix=''.join(lines[idx:]).encode();data2=''.join(new+lines[idx:]).encode()
   assert data2.endswith(suffix)
   y=roots[alias];r=rows[alias];assert r['mode']=='floating_lab'
   assert y+int(r['read_min_y'])-8>=-64 and y+int(r['read_max_y'])<=319
   records[alias]=dict(path=n,old=sha(data),new=sha(data2),suffix=sha(suffix),replacedMaterialChecks=mult,clearanceSupportRows=support,addedAirChecks=8*support,minReadY=int(r['read_min_y'])-8,maxReadY=int(r['read_max_y']),altitude=y,stage='airborne detached candidate, not active natural route')
   data=data2
  elif alias in roots and n.startswith('features/fantasy/') and n.endswith('.yml'):
   old=data.decode();a=old.index('locator:\n');b=old.index('\nstructures:',a);y=roots[alias]
   data=(old[:a]+f'locator:\n  type: PATTERN\n  range:\n    min: {y}\n    max: {y+1}\n  pattern:\n    type: MATCH_AIR\n    offset: 0\n'+old[b:]).encode()
  out.writestr(n,data)
with zipfile.ZipFile(src) as a,zipfile.ZipFile(s/'candidate.zip') as b:
 assert len(a.namelist())==len(b.namelist())==1893 and set(a.namelist())==set(b.namelist()) and b.testzip() is None
 changed=[n for n in a.namelist() if a.read(n)!=b.read(n)];assert len(changed)==8 and all(Path(n).stem in roots for n in changed)
 h=hashlib.sha256()
 for n in sorted(b.namelist()):h.update(n.encode()+b'\0'+hashlib.sha256(b.read(n)).digest())
 (s/'manifest.json').write_text(json.dumps(dict(scope='four truly airborne structures: exact physical/actor suffix retained, strict air at every prior guard position +8 bearing layers, fixed one-y locator, no biome attachments/default switch; historical collision still open',source=sha(src.read_bytes()),tree=h.hexdigest(),zip=sha((s/'candidate.zip').read_bytes()),records=records),indent=2))
 print('AIRBORNE_CANDIDATE',h.hexdigest(),sha((s/'candidate.zip').read_bytes()),len(changed))
