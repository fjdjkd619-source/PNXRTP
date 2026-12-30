from pathlib import Path
import zipfile,hashlib,os,json,subprocess
s=Path(__file__).resolve().parent
archive=s.parent/'PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip'
root=s/'network-only-new-kit';assert not root.exists();root.mkdir()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
refs=[s.parent/'stage173-next-art-frozen/provisional/payload',s/'actual25-scoped-fence-retry/payload',s.parent/'stage173-next-art-frozen/alias/pack']
with zipfile.ZipFile(archive) as z:
 names=set(z.namelist());expected={n:h for h,n in (l.split('  ',1) for l in z.read('SHA256SUMS').decode().splitlines())};assert names==set(expected)|{'SHA256SUMS'}
 for n in z.namelist():
  f=root/n;f.parent.mkdir(parents=True,exist_ok=True)
  # Link only immutable exact matching large data. Helper only edits two
  # tiny configs+SHA and new receipt; do not link those.
  if n not in {'SHA256SUMS','pnx.yml','server.properties','MANIFEST.json'} and z.getinfo(n).file_size>51200:
   cands=[r/n for r in refs]
   pre='plugins/PNX-Terra/packs/OVERWORLD/'
   if n.startswith(pre):cands.append(refs[-1]/n[len(pre):])
   hit=next((x for x in cands if x.is_file() and sha(x)==expected[n]),None)
   if hit is not None:os.link(hit,f);continue
  f.write_bytes(z.read(n))
 assert {f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file()}==names
before={n:sha(root/n) for n in names}
script=s.parent/'stage180-network-quality32-proof/prepare-separate-test-network.py'
r=subprocess.run(['python',str(script),str(root),'--bind','0.0.0.0','--port','19142'],check=True,text=True,capture_output=True)
after={f.relative_to(root).as_posix():sha(f) for f in root.rglob('*') if f.is_file()}
assert set(after)-set(before)=={'NETWORK-OPERATOR-CHANGE.json'}
assert {n for n in before if before[n]!=after[n]}=={'pnx.yml','server.properties','SHA256SUMS'}
assert (root/'worlds/world/config.json').is_file() and not (root/'worlds/world/db').exists()
result={'inputArchive':archive.name,'sha256':sha(archive),'inputMembers':len(before),'changed':['pnx.yml','server.properties','SHA256SUMS'],'added':['NETWORK-OPERATOR-CHANGE.json'],'result':r.stdout.strip(),'noServerStarted':True}
(s/'network-new-result.json').write_text(json.dumps(result,indent=2))
print(result,flush=True)
