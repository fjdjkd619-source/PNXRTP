from pathlib import Path
import shutil,json,hashlib,zipfile
s=Path(__file__).parent.resolve();p=s.parent;old=p/'stage250-native-reservations/payload';root=s/'payload';root.mkdir(exist_ok=True)
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
files={n:h for h,n in (l.split('  ',1) for l in (old/'SHA256SUMS').read_text().splitlines())}
discard=('.pnxterra-natural-silversong','powernukkitx.jar','plugins/R16SpawnWarmup.jar','MANIFEST.json')
base,=p.glob('library-read-*/PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip')
for n,d in files.copy().items():
 if n in discard:files.pop(n);continue
 src=old/n
 out=root/n;out.parent.mkdir(parents=True,exist_ok=True)
 if src.is_file() and not src.is_symlink() and sha(src)==d:shutil.copy2(src,out)
 else:
  with zipfile.ZipFile(base) as z:data=z.read(n)
  assert hashlib.sha256(data).hexdigest()==d,(n,'not exact original');out.write_bytes(data)
for name,src in (('powernukkitx.jar',s/'core-candidate.jar'),('plugins/R16SpawnWarmup.jar',s/'R16TrialRecoveryWarmup.jar')):
 shutil.copy2(src,root/name);files[name]=sha(root/name)
(root/'plugins/R16SpawnWarmup').mkdir(exist_ok=True)
marker='.pnxterra-native-trial-collision';(root/marker).write_text('isolated candidate trial origin anchor then remote target restart, no existing world\n');files[marker]=sha(root/marker)
m=json.loads((old/'MANIFEST.json').read_text());m.update(core=files['powernukkitx.jar'],status='diagnostic-stage257-trial-target',technicalHead='Stage257 isolated target-local exact native trial plan plus existing Stage250 bound reservations and thin index');(root/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n');files['MANIFEST.json']=sha(root/'MANIFEST.json')
(root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(files.items())))
assert all(sha(root/n)==h for n,h in files.items()) and not (root/'worlds/world/db').exists() and not (root/'engine').exists()
shutil.copy2(p/'stage250-native-reservations/cloud-java-probe',s/'cloud-java-probe')
print('EXACT_ISOLATED_NEW_WORLD',len(files),m['core'],m['adapter'],m['packTree'],flush=True)
