"""One exact Pass40 natural-distributor witness, ordinary chunk requests only."""
from pathlib import Path
import subprocess,os,time,re,json
s=Path(__file__).resolve().parent;root=s/'payload';env=os.environ.copy();env['PNX_JAVA']=str(s/'cloud-java-probe');env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
assert (root/'worlds/world/db').exists() and (root/'.pnxterra-natural-silversong').is_file()
log=s/'resume.log';start=time.monotonic();state='TIMEOUT';sent=None;complete=None
with log.open('xb') as f:
 proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'resume'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<900:
   data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
   if 'Done (' in data and sent is None:
    proc.stdin.write(b'r16warmup start 4\nr16warmup start 4\n');proc.stdin.flush();sent=time.monotonic()
   if 'R16 warmup refused:' in data or 'R16_SPAWN_WARMUP_STOPPED' in data or 'Journal FileStore physical disk reservation denied' in data or 'Chunk generation task ' in data and 'failed for chunk' in data:state='REFUSED';break
   if 'R16_SPAWN_WARMUP_COMPLETE 81/81 allDurableAndLightingReady=true' in data and complete is None:complete=time.monotonic()
   if complete and time.monotonic()-complete>=20:state='COMPLETE';break
   time.sleep(2)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=90)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));manifest=json.loads((root/'MANIFEST.json').read_text())
r={'scope':'same-directory recovery after controlled Stage250 timeout, five native reservations and thin index, actual Pass40 natural distributor witness seed20261228 origin(-507,71,3647), radius4 center(-32,227), only ordinary COMPLETE requests, isolated cloud','state':state,'core':manifest['core'],'adapter':manifest['adapter'],'packTree':manifest['packTree'],'childExit':proc.returncode,'seconds':round(time.monotonic()-start,2),'commandElapsedSeconds':round(complete-sent,2) if complete and sent else None,'duplicateStartRejected':'Already running:' in data,'centerConfirmed':'center=-32,227' in data,'durablePrephysicsRows':len(re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS',data)), 'anchorCompletionRows':data.count('Anchor population durably completed')}
(s/'resume-result.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
assert state=='COMPLETE' and r['childExit']==0 and r['centerConfirmed'] and r['duplicateStartRejected']
