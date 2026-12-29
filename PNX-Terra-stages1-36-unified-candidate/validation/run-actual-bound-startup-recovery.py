#!/usr/bin/env python3
"""Normal default Terra world startup on copied actual held SETTLED fixture.
Explicit exact immutable bound resume policy plus pre-admission recovery."""
import argparse,hashlib,json,shutil,subprocess,socket,re,time,pathlib,os
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('core','held','jdk','output'):p.add_argument(name,type=pathlib.Path)
 a=p.parse_args();core,held,jdk,out=(getattr(a,n).resolve() for n in ('core','held','jdk','output'));assert not out.exists()
 result=json.loads((held/'result.json').read_text());assert result['verdict']=='SETTLED' and result['durable_members'] and result['native_hold']
 source=held/'world-fixture';adapter=source/'plugins/PNX-Terra-1.0.0.jar';assert sha(adapter)==sha(held/'PNX-Terra-1.0.0.jar')
 out.mkdir();w=out/'world-fixture';w.mkdir();shutil.copytree(source/'worlds/world',w/'worlds/world')
 isolated=out/'core-identity';isolated.mkdir();copied=isolated/core.name;shutil.copy2(core,copied);assert sha(core)==sha(copied);core=copied
 plugins=w/'plugins';plugins.mkdir();shutil.copy2(adapter,plugins/adapter.name);terra=plugins/'PNX-Terra';terra.mkdir()
 source_data=source/'plugins/PNX-Terra'
 for n in ('packs','addons'):shutil.copytree(source_data/n,terra/n)
 shutil.copy2(source_data/'config.yml',terra/'config.yml')
 journal=terra/'journal';journal.mkdir();orig=list((source_data/'journal').glob('*.wal'));assert len(orig)==1
 orig=orig[0];policy=orig.with_name(orig.name+'.generation-policy');shutil.copy2(orig,journal/orig.name);shutil.copy2(policy,journal/policy.name);wal=journal/orig.name;before=sha(wal)
 (w/'.actual-released-normal-start').write_text('actual-released-normal-start-v1\n'+str(w)+'\n')
 (w/'.pnxterra-bound-resume-diagnostic').write_text('pnxterra-bound-resume-v1\n'+str(w)+'\n')
 (w/'.pnxterra-grouped-native-derived-fixture').write_text('pnxterra-grouped-native-derived-v1\n'+str(w)+'\n')
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 settings=(source/'pnx.yml').read_text().replace('defaultLevelName: bootstrap','defaultLevelName: world');settings,n=re.subn(r'(?m)^  port: \d+$','  port: '+str(port),settings);assert n==1 and 'defaultLevelName: world' in settings
 (w/'pnx.yml').write_text(settings)
 classes=out/'classes';classes.mkdir();subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core)+os.pathsep+str(adapter),'-d',str(classes),str(HERE/'ActualReleasedNormalStartupWitness.java')],check=True)
 (classes/'plugin.yml').write_text('name: ActualReleasedNormalStartupWitness\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.ActualReleasedNormalStartupWitness\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
 subprocess.run([str(jdk/'bin/jar'),'cf',str(plugins/'ActualReleasedNormalStartupWitness.jar'),'-C',str(classes),'.'],check=True)
 log=out/'server.log';start=time.monotonic();verdict='PROCESS_TIMEOUT';proc=None
 flags=['-Dpnxterra.testOnly.actualTerraColdDurableRelease=true',
        '-Dpnxterra.testOnly.actualTerraColdExteriorBeehive=true','-Dpnxterra.testOnly.actualTerraStartupRecovery=true',
        '-Dpnxterra.testOnly.realEnvelopeResume=true','-Dpnxterra.testOnly.realEnvelopeImmutableNative=true','-Dpnxterra.testOnly.realEnvelopeNativeDerived=true',
        '-Dpnxterra.testOnly.stableAnchorTerrain=true','-Dpnxterra.testOnly.boundImmutablePolicy=true','-Dpnxterra.testOnly.groupedAnchorPlacement=true',
        '-Dpnxterra.testOnly.groupedNativeDerivedFixture=true','-Dpnxterra.testOnly.groupedNativeColdRecovery=true','-Dpnxterra.testOnly.groupedNativeColdPlan=true',
        '-Dpnxterra.testOnly.bufferedNativeColdRead=true','-Dpnxterra.testOnly.groupedNativeColdBorrow=true','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true',
        '-Dpnx.terra.captureGenerationIdentity=true','-Dpnx.terra.smoke.generate-neighbors=true']
 with log.open('wb') as f:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m',*flags,'-jar',str(core),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<180:
    data=log.read_text(errors='replace')
    if 'ACTUAL_RELEASED_NORMAL_STARTUP_FAIL' in data:verdict='FAIL';break
    if proc.poll() is not None:verdict='UNEXPECTED_EXIT';break
    if 'ACTUAL_BOUND_NATIVE_STARTUP_RECOVERY_PASS ' in data and 'ACTUAL_RELEASED_NORMAL_STARTUP_PASS ' in data and 'Done (' in data and 'Opening server on' in data:
     verdict='PASS';break
    time.sleep(1)
   if proc.poll() is None:
    try:
     status=pathlib.Path(f'/proc/{proc.pid}/status');(out/'process-memory.txt').write_text('\n'.join(l for l in status.read_text().splitlines() if l.startswith(('VmHWM:','VmRSS:','Threads:')))+'\n')
     assert pathlib.Path(f'/proc/{proc.pid}/cwd').resolve()==w
    finally:
     proc.kill();proc.wait(timeout=30)
   res={'verdict':verdict,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'coreSHA':sha(core),'adapterSHA':sha(adapter),'walBefore':before,'walAfter':sha(wal),'originalWalUnchanged':sha(orig)==before,'scope':'normal default world startup of held actual 12 native chunks with explicit bound stable recovery; no real client or new generation acceptance'}
   (out/'result.json').write_text(json.dumps(res,indent=2));print(json.dumps(res),flush=True)
   assert verdict=='PASS' and proc.returncode==-9 and sha(wal)!=before and sha(orig)==before
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=30)
if __name__=='__main__':main()
