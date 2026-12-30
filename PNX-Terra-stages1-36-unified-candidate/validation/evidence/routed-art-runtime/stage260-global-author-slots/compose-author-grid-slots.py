from pathlib import Path
import zipfile,hashlib,csv,io,re,json
s=Path(__file__).parent.resolve();p=s.parent;src=p/'pass100-native/candidate.zip';proof=p/'pass100-native/pass100-native-success.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='71921862192142f13ce35bcd0c96a1acdfe262e507bfa05ae9be0ac7fbc11bff'
with zipfile.ZipFile(proof) as z:rows=list(csv.DictReader(io.StringIO(z.read('proof100/bounds.tsv').decode()),delimiter='\t'))
aliases=sorted(r['alias'] for r in rows);assert len(aliases)==len(set(aliases))==151
radius=max(max(abs(int(r[k])) for k in ('read_min_x','read_max_x','read_min_z','read_max_z')) for r in rows)
assert radius==99 and 225>radius*2
def sampler(t,indent):
 return f'{indent}- type: SAMPLER\n{indent}  sampler:\n{indent}    type: POSITIVE_WHITE_NOISE\n{indent}    salt: 710934\n{indent}    frequency: 1.0\n{indent}  threshold: {t!r}\n'
pins={}
with zipfile.ZipFile(src) as z,zipfile.ZipFile(s/'candidate.zip','x',compression=zipfile.ZIP_DEFLATED) as out:
 for n in z.namelist():
  data=z.read(n)
  if n.startswith('features/fantasy/fantasy_r16_author_') and n.endswith('.yml'):
   alias=Path(n).stem;i=aliases.index(alias);lo=i/151;hi=(i+1)/151
   old=data.decode()
   exact='distributor:\n  type: PADDED_GRID\n  width: 4096\n  padding: 256\n  salt: 59317\n'
   assert old.count(exact)==1,n
   new='distributor:\n  type: AND\n  distributors:\n    - type: PADDED_GRID\n      width: 32\n      padding: 224\n      salt: 59317\n    - type: XOR\n      distributors:\n'+sampler(lo,'        ')+sampler(hi,'        ')
   data=old.replace(exact,new).encode()
   pins[alias]=dict(path=n,slot=i,low=lo,high=hi,old=sha(old.encode()),new=sha(data))
  out.writestr(n,data)
with zipfile.ZipFile(src) as a,zipfile.ZipFile(s/'candidate.zip') as b:
 assert len(a.namelist())==len(b.namelist())==1893 and set(a.namelist())==set(b.namelist()) and b.testzip() is None
 changed=[n for n in a.namelist() if a.read(n)!=b.read(n)];assert set(changed)=={r['path'] for r in pins.values()}
 assert len(pins)==151
 h=hashlib.sha256()
 for n in sorted(b.namelist()):h.update(n.encode()+b'\0'+hashlib.sha256(b.read(n)).digest())
 (s/'slot-plan.tsv').write_text(''.join(f"{r['slot']}\t{a}\tR16_AUTHOR_{a.removeprefix('fantasy_r16_author_').upper()}\n" for a,r in sorted(pins.items(),key=lambda x:x[1]['slot'])))
 (s/'manifest.json').write_text(json.dumps(dict(scope='isolated routing exclusivity only; all 151 registered feature distributors replaced, old 58/93 registration and all locator/script/biome bytes unchanged',source=sha(src.read_bytes()),tree=h.hexdigest(),zip=sha((s/'candidate.zip').read_bytes()),maxReadRadius=radius,gridWidth=32,gridPadding=224,slots=151,pins=pins),indent=2))
 print('SLOT_CANDIDATE',h.hexdigest(),sha((s/'candidate.zip').read_bytes()),len(changed))
