#!/usr/bin/env python3
"""Reopen only a copied real held Terra fixture with exact unchanged engine and policy.
A separate read-only POSTWORLD witness must not activate actors or generate chunks.
"""
import argparse,hashlib,json,shutil,subprocess,socket,re,time,pathlib,os
HERE=pathlib.Path(__file__).resolve().parent

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('core','held','jdk','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--detached',action='store_true',help='separate default flat bootstrap; inspect actual held Level without invoking initLevel; not ordinary startup')
 p.add_argument('--expect-startup-refusal',action='store_true',help='negative control only: held spawn must produce exit1 before network, with unchanged WAL; not cold recovery')
 p.add_argument('--settled',action='store_true',help='actual SETTLED detached cold observational witness only; no ACK or release')
 p.add_argument('--durable-members',action='store_true',help='read actual committed member proofs without copying any external expected TSV; detached only')
 p.add_argument('--durable-ack',action='store_true',help='marked exact actual cold ACK only on isolated copied held world; no release')
 p.add_argument('--durable-release',action='store_true',help='marked actual cold ACK and group-fenced native release on isolated copied held world')
 a=p.parse_args();assert not (a.detached and a.expect_startup_refusal);assert not a.settled or a.detached;assert not a.durable_members or (a.settled and a.detached);assert not a.durable_ack or a.durable_members;assert not a.durable_release or a.durable_ack;core,held,jdk,out=(getattr(a,n).resolve() for n in ('core','held','jdk','output'));assert not out.exists()
 result=json.loads((held/'result.json').read_text());assert result['verdict']==('SETTLED' if a.settled else 'HELD') and result['native_hold'] and result['exterior_beehive'] and result['child_exit']==-9
 source=held/'world-fixture';adapter=held/'PNX-Terra-1.0.0.jar';assert sha(adapter)==sha(source/'plugins/PNX-Terra-1.0.0.jar')
 out.mkdir();w=out/'world-fixture';w.mkdir();shutil.copytree(source/'worlds/world',w/('held-level/world' if a.detached else 'worlds/world'))
 if (source/'resource_packs').is_dir():shutil.copytree(source/'resource_packs',w/'resource_packs')
 isolated=out/'core-identity';isolated.mkdir();copied=isolated/core.name;shutil.copy2(core,copied);assert sha(core)==sha(copied);core=copied
 if a.settled and not a.durable_members:
  for name in ('native-liquid-sealed.tsv','actual-mixed-expected-terrain.tsv'):shutil.copy2(source/name,w/name)
 if a.detached:
  bootstrap=w/'worlds/bootstrap';bootstrap.mkdir(parents=True)
  cfg=json.loads((source/'worlds/world/config.json').read_text());cfg['generators']['0']['name']='flat';cfg['generators']['0']['preset']={};(bootstrap/'config.json').write_text(json.dumps(cfg))
 plugin=w/'plugins';plugin.mkdir();shutil.copy2(adapter,plugin/adapter.name);terra=plugin/'PNX-Terra';terra.mkdir();srcdata=source/'plugins/PNX-Terra'
 for n in ('packs','addons'):shutil.copytree(srcdata/n,terra/n)
 shutil.copy2(srcdata/'config.yml',terra/'config.yml');journal=terra/'journal';journal.mkdir();orig=list((srcdata/'journal').glob('*.wal'));assert len(orig)==1
 orig=orig[0];policy=orig.with_name(orig.name+'.generation-policy');shutil.copy2(orig,journal/orig.name);shutil.copy2(policy,journal/policy.name);wal=journal/orig.name;before=sha(wal)
 if not a.durable_members:shutil.copy2(source/'real-terra-envelope-pending.tsv',w/'real-terra-envelope-pending.tsv')
 (w/'.actual-terra-cold-held').write_text('actual-terra-cold-held-v1\n'+str(w)+'\n');(w/'.pnxterra-grouped-native-derived-fixture').write_text('pnxterra-grouped-native-derived-v1\n'+str(w)+'\n')
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 settings=(source/'pnx.yml').read_text();settings,n=re.subn(r'(?m)^  port: \d+$','  port: '+str(port),settings);assert n==1
 if a.detached:settings=settings.replace('defaultLevelName: world','defaultLevelName: bootstrap')
 (w/'pnx.yml').write_text(settings)
 witness='ActualTerraColdDurableWitness' if a.durable_members else 'ActualTerraColdHeldWitness'
 classes=out/'classes';classes.mkdir();subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core)+os.pathsep+str(adapter),'-d',str(classes),str(HERE/(witness+'.java'))],check=True)
 (classes/'plugin.yml').write_text('name: '+witness+'\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.'+witness+'\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
 subprocess.run([str(jdk/'bin/jar'),'cf',str(plugin/(witness+'.jar')),'-C',str(classes),'.'],check=True)
 log=out/'server.log';start=time.monotonic();verdict='PROCESS_TIMEOUT';proc=None
 flags=['-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.testOnly.actualTerraColdHeld=true','-Dpnxterra.testOnly.groupedNativeDerivedFixture=true','-Dpnxterra.testOnly.groupedNativeColdRecovery=true','-Dpnxterra.testOnly.groupedNativeColdPlan=true','-Dpnxterra.testOnly.bufferedNativeColdRead=true','-Dpnxterra.testOnly.groupedNativeColdBorrow=true']
 if a.detached:flags.append('-Dpnxterra.testOnly.actualTerraColdHeldDetached=true')
 if a.settled:flags.append('-Dpnxterra.testOnly.actualTerraColdSettled=true')
 if a.durable_members:flags.append('-Dpnxterra.testOnly.actualTerraColdDurableMembers=true')
 if a.durable_members:flags.append('-Dpnxterra.testOnly.actualTerraColdExteriorBeehive=true')
 if a.durable_ack:flags.append('-Dpnxterra.testOnly.actualTerraColdDurableAck=true')
 if a.durable_release:flags.append('-Dpnxterra.testOnly.actualTerraColdDurableRelease=true')
 with log.open('wb') as f:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m',*flags,'-jar',str(core),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<180:
    data=log.read_text(errors='replace')
    if 'ACTUAL_TERRA_COLD_HELD_PASS ' in data:verdict='PASS';break
    if 'ACTUAL_TERRA_COLD_HELD_FAIL' in data:verdict='FAIL';break
    if proc.poll() is not None:
     verdict='UNEXPECTED_EXIT'
     if a.expect_startup_refusal and proc.returncode==1 and 'Persistently held generation chunk requires explicit recovery' in data and 'Fatal server startup/runtime failure' in data and 'Done (' not in data and 'Network is RakNet' not in data and 'NullPointerException' not in data:verdict='HELD_STARTUP_REFUSED'
     break
    time.sleep(1)
   if proc.poll() is None:
    try:
     status=pathlib.Path(f'/proc/{proc.pid}/status');(out/'process-memory.txt').write_text('\n'.join(l for l in status.read_text().splitlines() if l.startswith(('VmHWM:','VmRSS:','Threads:')))+'\n')
     assert pathlib.Path(f'/proc/{proc.pid}/cwd').resolve()==w
    finally:proc.kill();proc.wait(timeout=30)
   res={'verdict':verdict,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'coreSHA':sha(core),'adapterSHA':sha(adapter),'walBefore':before,'walAfter':sha(wal),'originalWalUnchanged':sha(orig)==before,'mode':'detached-not-normal-startup' if a.detached else 'ordinary-cold-startup','durableMembers':a.durable_members,'durableAck':a.durable_ack,'durableRelease':a.durable_release,'scope':'copied actual cold SETTLED exact ACK and native release; detached no player or host' if a.durable_release else 'copied actual cold SETTLED exact ACK only; no native release, player or host' if a.durable_ack else 'copied actual cold SETTLED held observation; no ACK, native release, player or host' if a.settled else 'copied actual cold hold only; no effects, ACK, native release, player or host'}
   (out/'result.json').write_text(json.dumps(res,indent=2));print(json.dumps(res),flush=True);assert verdict==('HELD_STARTUP_REFUSED' if a.expect_startup_refusal else 'PASS') and ((res['walBefore']!=res['walAfter']) if a.durable_ack else (res['walBefore']==res['walAfter'])) and res['originalWalUnchanged']
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=30)
if __name__=='__main__':main()
