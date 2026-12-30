from pathlib import Path
import zipfile,hashlib,os,json
s=Path(__file__).resolve().parent
archive=s.parent/'PNXRTP-Fantasy-R16-151-QUALITY32-NATIVE-PHYSICS-INITIAL-TEST.zip'
root=s/'payload';assert not root.exists();root.mkdir()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(archive)=='ab5278793fd51c4ca593aec990eff9cc6616f6e4d8736908cd705c90b8199c6f'
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==1974 and len(set(z.namelist()))==1974 and all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(root)
checks={n:h for h,n in (l.split('  ',1) for l in (root/'SHA256SUMS').read_text().splitlines())};assert all(sha(root/n)==h for n,h in checks.items())
core=s.parent/'stage181-unack-prephysics-investigation/powernukkitx-scoped-fence.jar';adapter=s/'PNX-Terra-1.0.0.jar'
assert sha(core)=='e5179a78fdc446286cff1fe2b614d1c096045cecbdf729ddd592aca44a78ab97' and sha(adapter)=='6171d8a44b16f28ff695119d82eb816e9730a79260c1c0a81f4b4aa490009efd'
for p,ref in ((root/'powernukkitx.jar',core),(root/'plugins/PNX-Terra-1.0.0.jar',adapter)):
 p.unlink();os.link(ref,p);checks[p.relative_to(root).as_posix()]=sha(p)
m=json.loads((root/'MANIFEST.json').read_text());m.update(core=sha(core),adapter=sha(adapter),status='isolated-production-gate-candidate-only',productionAcceptance=False);m['technicalHead']='Stage181b scoped early fence with Stage182 default bound immutable raw prephysics protection; test-only variant, not release'
(root/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');checks['MANIFEST.json']=sha(root/'MANIFEST.json')
(root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(checks.items())))
ref=s.parent/'stage173-next-art-frozen/alias/pack';pack=root/'plugins/PNX-Terra/packs/OVERWORLD'
for p in pack.rglob('*'):
 if not p.is_file():continue
 q=ref/p.relative_to(pack);assert sha(p)==sha(q);tmp=p.with_name(p.name+'.duplicate-source');os.link(q,tmp);os.replace(tmp,p)
assert all(sha(root/n)==h for n,h in checks.items())
print('PRODUCTION_GATE_TEST_BOUND_INPUT',len(checks),flush=True)
