#!/usr/bin/env python3
"""Owner-private, fresh-world-only PNXRTP initial-test kit; no download or live deployment.
All inputs and the full exact tree are independently pinned; no test-only JVM properties are enabled.
"""
import argparse,hashlib,json,shutil,subprocess,zipfile,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKS={
 'pastel':('00-PastelCuteWorld.mcpack','8a744ea9fd8c403e52be7fcd4457d2b7e593cf606083b10548d49fb5891910b4'),
 'luminara':('10-PNXRTP-Luminara-Atelier.mcpack','123be282ee002af3fe758fc3e4a650a60ab474a0e5ad5963a617189f0d79be61'),
 'hearthglass':('20-PNXRTP-Hearthglass.mcpack','418084fc25c1df2b3f55f2f834aa4a171ad653d26a2ac88973c691a6d2944f23')}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(v,msg):
 if not v:raise ValueError(msg)
def pack_tree(p):
 files={};h=hashlib.sha256()
 for f in sorted(p.rglob('*'),key=lambda f:f.relative_to(p).as_posix()):
  require(not f.is_symlink(),'pack tree symlink: '+str(f))
  if f.is_file():n=f.relative_to(p).as_posix();files[n]=sha(f);h.update(n.encode()+b'\0'+bytes.fromhex(files[n]))
  else:require(f.is_dir(),'pack tree special path')
 return files,h.hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('core','adapter','registry','overworld','pastel','luminara','hearthglass','pins','output'):p.add_argument(n,type=Path)
 p.add_argument('--license',action='append',default=[],type=Path,help='exact source license files, original naming preserved')
 p.add_argument('--evidence',action='append',default=[],type=Path,help='explicit selected test proofs to include in docs/evidence')
 p.add_argument('--isolated-native-preparation',type=Path,help='explicit compiled offline receipt preparer for separate diagnostic starter')
 p.add_argument('--isolated-native-preparation-sha',help='exact preparer SHA256')
 p.add_argument('--immutable-new-world-profile',action='store_true',help='explicit version-bound new separate world, ordinary engine, no fixture flags')
 p.add_argument('--ordinary-test-profile',action='store_true',help='ordinary unmarked trial config: spawnRadius 2, tickRadius 4, normal entity/random ticking')
 a=p.parse_args();pins=json.loads(a.pins.read_text());out=a.output.absolute();require(not out.exists() and not out.is_symlink(),'fresh private output required')
 expected_keys={'core','adapter','registry','packTree','packFiles','technicalHead','contentHead','status','testEvidence'}
 require(set(pins)==expected_keys and pins['status'] in {'initial-test-only','diagnostic-not-ready'},'explicit scoped evidence/provenance pins required')
 diagnostic=a.isolated_native_preparation is not None
 require(diagnostic==bool(a.isolated_native_preparation_sha),'explicit isolated preparation and SHA required together')
 require(sum((diagnostic,a.ordinary_test_profile,a.immutable_new_world_profile))<=1,'select at most one explicit trial profile')
 if diagnostic:
  f=a.isolated_native_preparation
  require(f.is_file() and not f.is_symlink() and sha(f)==a.isolated_native_preparation_sha,'wrong exact diagnostic preparer')
  with zipfile.ZipFile(f) as z:require(z.testzip() is None and 'org/powernukkitx/terra/crosschunk/identity/PrepareBoundImmutableFixture.class' in z.namelist(),'bad preparer JAR')
 for n in ('core','adapter','registry'):
  f=getattr(a,n);require(f.is_file() and not f.is_symlink() and sha(f)==pins[n],f'wrong exact {n}')
  with zipfile.ZipFile(f) as z:require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),f'bad {n} JAR')
 files,tree=pack_tree(a.overworld);require(tree==pins['packTree'] and len(files)==pins['packFiles'] and 'pack.yml' in files,'wrong complete pack tree')
 pack_meta={};ids=set()
 for n,(name,digest) in PACKS.items():
  f=getattr(a,n);require(f.is_file() and not f.is_symlink() and sha(f)==digest,'wrong resource pack '+n)
  with zipfile.ZipFile(f) as z:
   require(len(z.namelist())==len(set(z.namelist())) and z.testzip() is None,'invalid resource pack')
   m=json.loads(z.read('manifest.json'));uid=m['header']['uuid'];require(uid not in ids,'duplicate pack UUID');ids.add(uid)
   pack_meta[name]={'sha256':digest,'uuid':uid,'version':m['header']['version'],'name':m['header']['name']}
 out.mkdir(mode=0o700);bundle=out/'payload';bundle.mkdir(mode=0o700)
 def copy(src,dest):
  target=bundle/dest;target.parent.mkdir(parents=True,exist_ok=True);require(not target.exists(),'duplicate destination '+str(dest));shutil.copyfile(src,target)
 copy(a.core,'powernukkitx.jar');copy(a.adapter,'plugins/PNX-Terra-1.0.0.jar');copy(a.registry,'plugins/R16StructureRegistry.jar')
 for n,(name,_) in PACKS.items():copy(getattr(a,n),'resource_packs/'+name)
 for n in files:copy(a.overworld/n,'plugins/PNX-Terra/packs/OVERWORLD/'+n)
 for n in ('start.sh','offline-snapshot.py','configure-terra-world.sh','OPERATOR_RECOVERY_RU.md','HEARTHGLASS_OVERLAY.md'):copy(HERE/n,n)
 copy(HERE/'structure-admin/README-RU.md','docs/STRUCTURE_LIST_RU.md');copy(HERE/'INITIAL_TEST_KIT_RU.md','README-START-HERE-RU.md')
 if diagnostic:
  copy(a.isolated_native_preparation,'diagnostic-prepare.jar')
  copy(HERE/'start-isolated-native-diagnostic.sh','start-isolated-native-diagnostic.sh')
  copy(HERE/'ISOLATED_NATIVE_DIAGNOSTIC_RU.md','ISOLATED_NATIVE_DIAGNOSTIC_RU.md')
  readme=bundle/'README-START-HERE-RU.md'
  text=readme.read_text(encoding='utf-8')
  readme.write_text('**Для этого комплекта проверен отдельный явный изолированный диагностический запуск.** Начинайте с [ISOLATED_NATIVE_DIAGNOSTIC_RU.md](ISOLATED_NATIVE_DIAGNOSTIC_RU.md). Обычный start.sh оставлен для будущей приёмки production; не смешивайте режимы и не добавляйте экспериментальные JVM-флаги вручную.\n\n'+text,encoding='utf-8')
  subprocess.run(['python3',str(HERE.parent/'validation/prepare-bound-fixture-addons.py'),str(a.adapter),str(bundle/'plugins/PNX-Terra')],check=True)
 if a.immutable_new_world_profile:
  with zipfile.ZipFile(a.adapter) as z:require('org/powernukkitx/terra/crosschunk/identity/PrepareNewImmutableWorld.class' in z.namelist(),'missing exact native provisioner')
  copy(HERE/'start-immutable-new-world.sh','start-immutable-new-world.sh');copy(HERE/'IMMUTABLE_NEW_WORLD_RU.md','IMMUTABLE_NEW_WORLD_RU.md')
  readme=bundle/'README-START-HERE-RU.md';readme.write_text('**Для этой версии выбран явный новый мир immutable-base-v1.** Следуйте [IMMUTABLE_NEW_WORLD_RU.md](IMMUTABLE_NEW_WORLD_RU.md), не запускайте обычный start.sh и не смешивайте с диагностическим режимом.\n\n'+readme.read_text(encoding='utf-8'),encoding='utf-8')
  subprocess.run(['python3',str(HERE.parent/'validation/prepare-bound-fixture-addons.py'),str(a.adapter),str(bundle/'plugins/PNX-Terra')],check=True)
 for f in a.license:require(f.is_file() and not f.is_symlink(),'invalid license');copy(f,'licenses/'+f.name)
 for f in a.evidence:require(f.is_file() and not f.is_symlink(),'invalid evidence');copy(f,'docs/evidence/'+f.name)
 (bundle/'pnx.yml').write_text('settings:\n  ip: 127.0.0.1\n  port: 19132\n  defaultLevelName: world\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n  language: eng\nlevel-settings:\n  levelThread: false\ngameplay-settings:\n  viewDistance: 6\n  forceResources: true\n',encoding='utf-8')
 (bundle/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=19132\nwhite-list=true\nxbox-auth=true\nlevel-name=world\nforce-resources=true\n',encoding='utf-8')
 subprocess.run(['bash',str(HERE/'configure-terra-world.sh'),'--server-root',str(bundle),'--world','world','--seed','20261228'],check=True)
 if a.immutable_new_world_profile:
  config=bundle/'worlds/world/config.json';data=json.loads(config.read_text());data['generators']['0']['preset']['generation-policy']='immutable-base-v1';config.write_text(json.dumps(data,indent=2)+'\n')
 if a.ordinary_test_profile or a.immutable_new_world_profile:
  (bundle/'pnx.yml').write_text('settings:\n  ip: 127.0.0.1\n  port: 19132\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  forceResources: true\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\n',encoding='utf-8')
 if diagnostic:
  (bundle/'pnx.yml').write_text('settings:\n  ip: 127.0.0.1\n  port: 19132\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n  viewDistance: 6\n  forceResources: true\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\n',encoding='utf-8')
 manifest={**pins,'resourcePacks':pack_meta,'sourceReachDefault':256,'networkBinding':'127.0.0.1:19132','privateOwnerOnly':True,'includesExistingWorlds':False,'productionAcceptance':False,'testOnlyEngineFlagsEnabled':False}
 if a.ordinary_test_profile:manifest['ordinaryTrialProfile']=True
 if a.immutable_new_world_profile:manifest['immutableNewWorldProfile']=True
 if diagnostic:manifest['isolatedNativeDiagnosticAvailable']=True;manifest['diagnosticPreparationSHA256']=a.isolated_native_preparation_sha
 (bundle/'MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 rows=sorted((f.relative_to(bundle).as_posix(),sha(f))for f in bundle.rglob('*')if f.is_file());(bundle/'SHA256SUMS').write_text(''.join(f'{v}  {n}\n'for n,v in rows))
 output=out/'PNXRTP-Fantasy-R16-PRIVATE-INITIAL-TEST.zip'
 with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for n in sorted([n for n,_ in rows]+['SHA256SUMS']):
   f=bundle/n;i=zipfile.ZipInfo(n,date_time=(2026,12,30,0,0,0));i.create_system=3;i.external_attr=((stat.S_IFREG|(0o700 if n.endswith(('.py','.sh')) else 0o600))<<16);i.compress_type=zipfile.ZIP_STORED if n.endswith(('.jar','.mcpack')) else zipfile.ZIP_DEFLATED
   with f.open('rb') as src,z.open(i,'w') as dst:shutil.copyfileobj(src,dst,1<<20)
 with zipfile.ZipFile(output) as z:
  require(z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(rows)+1,'invalid archive inventory')
  for n,v in rows:
   with z.open(n) as f:require(hashlib.file_digest(f,'sha256').hexdigest()==v,'wrong zip member '+n)
  require(z.read('SHA256SUMS')==(bundle/'SHA256SUMS').read_bytes(),'manifest mismatch')
 print(json.dumps({'archive':str(output),'sha256':sha(output),'sizeBytes':output.stat().st_size,'members':len(rows)+1,'status':pins['status'],'fileHashesVerified':True},indent=2))
if __name__=='__main__':main()
