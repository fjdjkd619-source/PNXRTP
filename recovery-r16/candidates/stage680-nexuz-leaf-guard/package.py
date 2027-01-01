import os,sys,json,zipfile,hashlib
from pathlib import Path
p=Path(sys.argv[1])
# Old release's setup scripts/docs are not the current operator workflow.
history=p/'docs'/'historical-p121';history.mkdir(parents=True,exist_ok=True)
for name in ('NEXUZ-SEPARATE-TEST-RU.txt','IMMUTABLE_NEW_WORLD_RU.md','OPERATOR_RECOVERY_RU.md','HEARTHGLASS_OVERLAY.md','prepare-separate-test-network.py','configure-terra-world.sh'):
 old=p/name
 if old.exists():old.rename(history/name)

def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
m=json.loads((p/'MANIFEST.json').read_text())
m.update(core=sha(p/'powernukkitx.jar'),adapter=sha(p/'plugins/PNX-Terra-1.0.0.jar'),
 pregenPlugin=sha(p/'plugins/PNXRTP-1.2.0-P121.jar'),texturePack=sha(next((p/'resource_packs').glob('*.mcpack'))),
 status='initial-test-only',productionAcceptance=False,privateOwnerOnly=False,includesExistingWorlds=False,testOnlyEngineFlagsEnabled=False,
 technicalHead=os.environ.get('GITHUB_SHA','operator-candidate'),networkBinding='0.0.0.0:27052',networkDefaults={'enableQuery':False,'signalingPort':27052,'udpPort':27052},accessDefaults={'allowList':False,'xboxAuth':False})
pack=next((p/'resource_packs').glob('*.mcpack'))
with zipfile.ZipFile(pack) as spec:
 header=json.loads(spec.read('manifest.json'))['header']
m['resourcePacks']={pack.name:{'sha256':sha(pack),'uuid':header['uuid'],'version':header['version']}}
m['pregenPluginVersion']='1.2.0'
m['nexuzBenchPlugin']=sha(p/'plugins/NexuzBench.jar')
m['testEvidence']={
 'status':'BUILD_ONLY; native host, movement, restart and speed acceptance pending',
 'basis':'Exact successful Stage679 class composition plus Stage674 native leaf-boundary guard. Original packs/addons and all durable checks retained. Actual guard durability acceptance still pending.',
 'registryEvidence':'Stage657b separately observed 8/8 ON native startup with true BLOCK-before-ITEM; this exact standalone composition still needs runtime verification',
 'notIncluded':'Stage649 derived fixture-only epoch/index/addon overlays; no loopback-auth bridge or offline identity rewrite',
 'scope':'Nexuz disposable separate test only; no release or speed claim'
}
m['candidateLabel']='Stage680 Nexuz integrated native leaf-boundary guard test; no release'
m['stableHotPair']={'enabled':True,'trace':True,'scope':'existing immutable owner stable-layer view only'}
m['integratedTest']={'nearHoleFocus':True,'fullInlineDefault':False,'entityTraceDefault':True,'safeInitialSpawn':True,'durabilityFaultUnresolved':True}
m['leafBoundaryGuard']={'enabled':True,'fixtureUnsafeFlagSet':False,'scope':'exact deferred native decay-bit writes and owner level tick replay; actual durable acceptance pending'}
m['benchmarkProfile']={'seed':999,'cpu':3,'ramMiB':6144,'java':25,'heapMiB':2560,'freshSeparateDirectory':True}
# All three dimensions start from the same benchmark seed. Existing worlds are never migrated.
cfg=p/'worlds/world/config.json'
spec=json.loads(cfg.read_text())
assert set(spec['generators'])=={'0','1','2'}
assert spec['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
for g in spec['generators'].values():g['seed']=999
cfg.write_text(json.dumps(spec,indent=2)+'\n')
# No root launcher in this archive that would redirect the operator's existing server.
(p/'NEXUZ-root-start.sh').unlink(missing_ok=True)
(p/'.pnxterra-nexuz-bench').write_text('PNXRTP-NEXUZ-BENCH-v1\n')
(p/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n')
# Verify R16 pack and addon bytes have not changed from the exact frozen input.
def tree_sha(dir):
 result={}
 for f in sorted(dir.rglob('*')):
  if f.is_symlink():raise RuntimeError('unexpected symlink '+str(f))
  if f.is_file():result[f.relative_to(dir).as_posix()]=sha(f)
 return result
for d in ('plugins/PNX-Terra/packs','plugins/PNX-Terra/addons'):
 assert tree_sha(Path('ready')/d)==tree_sha(p/d),d
# Owner explicitly chose open initial-test server: no Xbox authentication/allowlist.
pf=p/'pnx.yml'
pnx=pf.read_text()
# The pinned ready template has no network-settings section. Fail rather than create duplicate keys
# if the input schema changes; the operator can edit all three values after extraction.
assert not any(line.strip().split(':',1)[0] in ('network-settings','enableQuery','nethernet','signalingPort','udpPort') for line in pnx.splitlines()), 'Unexpected existing network configuration: merge deliberately'
pnx=pnx.replace('ip: 127.0.0.1','ip: 0.0.0.0').replace('port: 19132','port: 27052').replace('  xboxAuth: true','  xboxAuth: false').replace('  allowList: true','  allowList: false')
assert '  ip: 0.0.0.0\n' in pnx and '  port: 27052\n' in pnx
assert '  xboxAuth: false\n' in pnx and '  allowList: false\n' in pnx
pnx=pnx.rstrip()+'\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingPort: 27052\n    udpPort: 27052\n'
pf.write_text(pnx)
pf=p/'server.properties'
properties=pf.read_text().replace('server-ip=127.0.0.1','server-ip=0.0.0.0').replace('server-port=19132','server-port=27052').replace('white-list=true','white-list=false').replace('xbox-auth=true','xbox-auth=false')
assert 'white-list=false' in properties.splitlines() and 'xbox-auth=false' in properties.splitlines()
pf.write_text(properties)
files=[p/'powernukkitx.jar',p/'plugins/PNX-Terra-1.0.0.jar',p/'plugins/PNXRTP-1.2.0-P121.jar',p/'plugins/NexuzBench.jar',p/'plugins/PNX-Terra/config.yml']+list((p/'plugins/PNX-Terra/packs').rglob('*'))+list((p/'plugins/PNX-Terra/addons').rglob('*'))
(p/'ENGINE_SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(p)}\n' for f in sorted(files) if f.is_file()))
(p/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(p)}\n' for f in sorted(p.rglob('*')) if f.is_file() and f.name!='SHA256SUMS'))
assert not any((p/q).exists() for q in ('engine','server.lock','worlds/world/db','plugins/PNX-Terra/journal','keys'))
out=Path('PNXRTP-NEXUZ-STAGE680-HARDWARE-TEST.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in sorted(p.rglob('*')):
  if f.is_symlink():raise RuntimeError('unexpected symlink '+str(f))
  if f.is_file():z.write(f,f.relative_to(p).as_posix())
  elif f.is_dir() and not any(f.iterdir()):z.write(f,f.relative_to(p).as_posix()+'/')
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
Path(str(out)+'.sha256').write_text(f'{sha(out)}  {out.name}\n')
print(out.name,out.stat().st_size,sha(out))
