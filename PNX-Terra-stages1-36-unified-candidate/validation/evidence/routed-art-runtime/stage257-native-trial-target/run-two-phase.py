from pathlib import Path
import subprocess,os,time,re,json,shutil
s=Path(__file__).parent.resolve();p=s.parent;root=s/'payload';env=os.environ.copy();env['PNX_JAVA']=str(s/'cloud-java-probe');env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
def phase(mode,cmd,needle,limit):
 log=s/(mode+'.log');start=time.monotonic();state='TIMEOUT';sent=None;complete=None
 with log.open('xb') as f:
  proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),mode],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<limit:
    data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    if 'Done (' in data and sent is None:
     proc.stdin.write((cmd+'\n').encode());proc.stdin.flush();sent=time.monotonic()
    if 'R16 warmup refused:' in data or 'R16_SPAWN_WARMUP_STOPPED' in data or 'Journal FileStore physical disk reservation denied' in data or 'Target-local trial chamber failed' in data:state='REFUSED';break
    if needle in data and complete is None:complete=time.monotonic()
    if complete and time.monotonic()-complete>=5:state='COMPLETE';break
    time.sleep(2)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=90)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
 result=dict(state=state,mode=mode,childExit=proc.returncode,seconds=round(time.monotonic()-start,2),commandSeconds=round(complete-sent,2) if complete and sent else None,anchors=data.count('Anchor population durably completed'),durable=data.count('DURABLE_PREPHYSICS_PROJECTION_PASS'));(s/(mode+'-result.json')).write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
 assert state=='COMPLETE' and proc.returncode==0
def readback(phase):
 db=root/'worlds/world/db'
 cp=':'.join(map(str,[p/'stage250-native-reservations/readback-classes',p/'technical-runtime-thin247/verify-classes',s/'core-candidate.jar',root/'plugins/PNX-Terra-1.0.0.jar']))
 r=subprocess.run([str(p/'jdk25/bin/java'),'-Xmx1024m','-XX:ActiveProcessorCount=2','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.NativeVaultPhysicalReadback',str(db)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
 (s/(phase+'-vault-readback.txt')).write_text(r.stdout);print(r.stdout,flush=True);assert r.returncode==0
 return r.stdout
assert not (root/'worlds/world/db').exists()
phase('fresh','r16warmup start 1','R16_SPAWN_WARMUP_COMPLETE 1/1 originAnchorComplete=true',240)
before=readback('before');assert 'vaultActor=false' in before,'unexpected early target Vault, cannot prove absent target'
phase('resume','r16warmup start 2','R16_SPAWN_WARMUP_COMPLETE 1/1 allDurableAndLightingReady=true',800)
after=readback('after');assert 'block=minecraft:vault' in after and 'vaultActor=true' in after
print('NATIVE_REMOTE_VAULT_RESTART_PASS',flush=True)
