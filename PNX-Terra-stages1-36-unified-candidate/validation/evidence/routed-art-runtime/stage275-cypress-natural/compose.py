from pathlib import Path
import zipfile,hashlib,re,json
s=Path(__file__).parent.resolve();p=s.parent;src=p/'pass121-final-art/Fantasy-R16-Pass121-CANONICAL.zip';slot=p/'stage266-final-airborne-routing/candidate.zip';sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(src.read_bytes())=='a8f454836fc0d1e3fcacb78a8773559bf06e7cd6b0a4d74c3553c300c2b97873' and sha(slot.read_bytes())=='bd763d6b50f5ad62ceeecf114f8f86a44f681222d9f1aa68406bf7e24ccce11f'
with zipfile.ZipFile(src) as a,zipfile.ZipFile(slot) as b:
 assert set(a.namelist())==set(b.namelist()) and len(a.namelist())==1893
 rows={n:a.read(n) for n in a.namelist()};delta={};rx=re.compile(rb'(?ms)^distributor:\n.*?(?=^locator:)')
 for n in a.namelist():
  if not(n.startswith('features/') and n.endswith('.yml')):continue
  old=rx.search(rows[n]);new=rx.search(b.read(n));
  if old and new and old.group()!=new.group() and b'salt: 59317' in new.group() and b'salt: 710934' in new.group():
   assert len(rx.findall(rows[n]))==1;delta[n]=rx.sub(lambda _:new.group(),rows[n])
 assert len(delta)==154,len(delta)
 name='biomes/land/tropical/equatorial/forest/bamboo_jungle.yml';marker=b'    - R16_AUTHOR_BAMBOO_RAINLEAF_TEA_ACADEMY\n';assert rows[name].count(marker)==1;delta[name]=rows[name].replace(marker,marker+b'    - R16_AUTHOR_CYPRESS_NINE_TIER_PAGODA\n');rows.update(delta)
 # No edits of authored shape, guards, actors, loot or historical locators.
 assert all(not n.endswith('.tesf') for n in delta)
 out=s/'candidate.zip'
 with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for n,b in sorted(rows.items()):z.writestr(n,b)
 h=hashlib.sha256();
 for n,b in sorted(rows.items()):h.update(n.encode()+b'\0'+hashlib.sha256(b).digest())
 with zipfile.ZipFile(out) as z:assert z.testzip() is None and all(z.read(n)==b for n,b in rows.items())
 proof=dict(scope='isolated source candidate 154 exact slot distributors and one Bamboo Jungle Cypress alias only; all 1893 P121 paths, scripts and loot unchanged',tree=h.hexdigest(),zip=sha(out.read_bytes()),changed=len(delta),seed=20261227,site=[-10992,68,-11245]);(s/'manifest.json').write_text(json.dumps(proof,indent=2));print(proof)
