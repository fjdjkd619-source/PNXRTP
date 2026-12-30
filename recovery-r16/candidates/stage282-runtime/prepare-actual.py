from pathlib import Path
import zipfile,hashlib,shutil,json
s=Path(__file__).parent.resolve();p=s.parent;root=s/'payload';root.mkdir();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=p/'stage270-final121-integrated/PNXRTP-Fantasy-R16-P121-PRIVATE-INITIAL-TEST-VALIDATED.zip';assert sha(base)=='70570ac2060f251475e9ffcdd3445cb69cc1aca094d0fe7330ee04ec5f01b9db';prefix='plugins/PNX-Terra/packs/OVERWORLD/'
with zipfile.ZipFile(base) as z:
 assert z.testzip() is None;checks={n:h for h,n in (l.split('  ',1) for l in z.read('SHA256SUMS').decode().splitlines())};assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in checks.items())
 for n in checks:
  if n.startswith(prefix):continue
  q=root/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(z.read(n))
pack=root/prefix;pack.mkdir(parents=True,exist_ok=True);candidate=p/'stage275-cypress-natural/candidate.zip';
with zipfile.ZipFile(candidate) as z:z.extractall(pack)
with zipfile.ZipFile(candidate) as z:
 assert z.testzip() is None and len(z.namelist())==1893 and set(z.namelist())=={f.relative_to(pack).as_posix() for f in pack.rglob('*') if f.is_file()}
 for n in z.namelist():
  b=z.read(n);assert (pack/n).read_bytes()==b;checks[prefix+n]=hashlib.sha256(b).hexdigest()
wc=root/'worlds/world/config.json';m=json.loads(wc.read_text());assert all(v['seed']==20261228 for v in m['generators'].values());
for v in m['generators'].values():v['seed']=20261227
wc.write_text(json.dumps(m,indent=2)+'\n');checks['worlds/world/config.json']=sha(wc)
script=root/'start-immutable-new-world.sh';t=script.read_text();assert t.count('20261228')==1;script.write_text(t.replace('20261228','20261227'));checks['start-immutable-new-world.sh']=sha(script)
marker=root/'.pnxterra-natural-cypress';marker.write_text('private isolated new-world actual native Cypress locator witness, seed20261227, exact footprint only\n');checks[marker.name]=sha(marker)
plugin=root/'plugins/R16SpawnWarmup.jar';shutil.copy2(s/'R16CypressWarmup.jar',plugin);(root/'plugins/R16SpawnWarmup').mkdir();checks['plugins/R16SpawnWarmup.jar']=sha(plugin)
for name,source in [('powernukkitx.jar',s/'core-candidate.jar'),('plugins/PNX-Terra-1.0.0.jar',s/'adapter-candidate.jar')]:
 shutil.copyfile(source,root/name);checks[name]=sha(root/name)
m=json.loads((root/'MANIFEST.json').read_text());m.update(core=checks['powernukkitx.jar'],adapter=checks['plugins/PNX-Terra-1.0.0.jar'],status='diagnostic-stage282-cypress-architecture-priority',packTree='c2ec1f59ec3e5848dbcdf40976525cd9b61ea6fbd87662408612bc032f7e7ffd',testEvidence={'actualCypressNativeDetachedLocator':True,'liveNaturalPlacement':'pending'});(root/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n');checks['MANIFEST.json']=sha(root/'MANIFEST.json');(root/'SHA256SUMS').write_text(''.join(f'{v}  {n}\n' for n,v in sorted(checks.items())));assert all(sha(root/n)==v for n,v in checks.items()) and not (root/'worlds/world/db').exists() and not (root/'engine').exists()
shutil.copy2(p/'stage270-final121-integrated/cloud-java-probe',s/'cloud-java-probe');print('STAGE282_EXACT_NEW_WORLD',len(checks),m['core'],m['adapter'],m['packTree'],flush=True)
