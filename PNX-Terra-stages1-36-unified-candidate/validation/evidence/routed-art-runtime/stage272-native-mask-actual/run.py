from pathlib import Path
import subprocess,time,json
p=Path(__file__).parent.resolve();w=p.parent;q=w/'stage270-final121-integrated';deadline=time.monotonic()+1800
while time.monotonic()<deadline:
 t=(q/'run.log').read_text(errors='replace');
 if 'COLD_RESULT' in t or 'Traceback' in t:break
 time.sleep(2)
else:raise RuntimeError('Stage270 still active; defer native probe')
log=p/'native-mask.log';start=time.monotonic();state='TIMEOUT'
with log.open('wb') as f:
 proc=subprocess.Popen([str(w/'jdk25/bin/java'),'-Xmx1600m','-XX:ActiveProcessorCount=3','-jar','powernukkitx.jar','--disable-ansi'],cwd=p/'fixture',stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<180:
   data=log.read_text(errors='replace')
   if 'NATIVE_ACTUAL_MASK_ALL_TYPES_PASS' in data and 'Done (' in data:state='PASS';break
   if 'IllegalStateException: exact native mask mismatch' in data or 'must exercise all five native types' in data or 'Exception in thread' in data:state='RED';break
   time.sleep(1)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
result={'state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode};(p/'result.json').write_text(json.dumps(result,indent=2));print(result,flush=True);assert state=='PASS' and proc.returncode==0
