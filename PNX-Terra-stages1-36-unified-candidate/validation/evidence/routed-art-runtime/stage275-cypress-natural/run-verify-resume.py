from pathlib import Path
import subprocess,os,json,time,re,hashlib
s=Path(__file__).parent.resolve();p=s.parent;root=s/'payload';deadline=time.monotonic()+1200
while time.monotonic()<deadline and not (s/'fresh-result.json').is_file():time.sleep(2)
assert (s/'fresh-result.json').is_file(),'fresh pending; defer'
f=json.loads((s/'fresh-result.json').read_text());print('FRESH_STATE',f,flush=True)
wal,=list((root/'plugins/PNX-Terra/journal').glob('*.pnxterra.wal'));receipt=Path(str(wal)+'.generation-policy');checkpoint=Path(str(wal)+'.checkpoint');db=root/'worlds/world/db'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else '-'
def authority():return [sha(wal),sha(receipt),sha(checkpoint)]
def readback(name):
 cp=os.pathsep.join(map(str,(s/'verify-classes',root/'powernukkitx.jar',root/'plugins/PNX-Terra-1.0.0.jar')))
 with (s/name).open('wb') as l:rc=subprocess.run([str(p/'jdk25/bin/java'),'-Xmx1600m','-XX:ActiveProcessorCount=2','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifyCypressNaturalRootRecovered',str(wal),str(db)],stdout=l,stderr=subprocess.STDOUT).returncode
 print('READBACK',name,rc,flush=True);return rc
before=authority();first=readback('fresh-native-root-readback.txt');assert before==authority(),'readback changed authority'
assert f['state']=='COMPLETE' and f['childExit']==0 and first==0,'natural root or complete target gate red; preserve stopped evidence'
env=os.environ.copy();env['PNX_JAVA']=str(s/'cloud-java-probe');env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
log=s/'cold.log';start=time.monotonic();state='TIMEOUT';sent=None;complete=None
with log.open('xb') as l:
 proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'resume'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<500:
   data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
   if 'Done (' in data and sent is None:proc.stdin.write(b'r16warmup start 2\n');proc.stdin.flush();sent=time.monotonic()
   if 'R16 warmup refused:' in data or 'R16_SPAWN_WARMUP_STOPPED' in data or 'Journal FileStore physical disk reservation denied' in data:state='REFUSED';break
   if 'R16_SPAWN_WARMUP_COMPLETE 20/20 allDurableAndLightingReady=true' in data and complete is None:complete=time.monotonic();state='COMPLETE';break
   time.sleep(2)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=55)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
data=log.read_text(errors='replace');res={'state':state,'childExit':proc.returncode,'seconds':round(time.monotonic()-start,2),'commandElapsedSeconds':round(complete-sent,2) if complete and sent else None,'newAnchors':data.count('Anchor population durably completed'),'before':before,'after':authority()};(s/'cold-result.json').write_text(json.dumps(res,indent=2));assert state=='COMPLETE' and proc.returncode==0 and res['newAnchors']==0 and res['before']==res['after'];assert readback('cold-native-root-readback.txt')==0;assert authority()==before
# The raw DB actor-record digest may include other actors in same chunk; all named proof lines must be exact.
proof=lambda name:sorted(l for l in (s/name).read_text().splitlines() if l.startswith(('NATURAL_ROOT_COMMITTED','NATURAL_ROOT_FOOTPRINT_ACK','NATURAL_CHEST_STORED')))
assert proof('fresh-native-root-readback.txt')==proof('cold-native-root-readback.txt');res['exactColdRootActorProof']=True;(s/'cold-result.json').write_text(json.dumps(res,indent=2));print('NATIVE_CYPRESS_COLD_DURABLE_PASS',res,flush=True)
