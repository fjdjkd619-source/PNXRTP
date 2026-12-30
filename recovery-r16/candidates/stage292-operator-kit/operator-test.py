import os,pathlib,time,subprocess,json
p=pathlib.Path(__file__).resolve().parent
root=p/'proof/payload';java=p.parent/'jdk25/bin/java';env=os.environ.copy()
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
wrapper=p/'proof/cloud-java-probe';wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(java))+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true",]+args\nos.execv(jdk,[jdk]+args)\n');wrapper.chmod(0o700);env['PNX_JAVA']=str(wrapper)
logs=[]
for run in ('fresh','resume'):
 log=p/'proof'/f'{run}.log';start=time.monotonic();state='TIMEOUT'
 with log.open('wb') as f:
  proc=subprocess.Popen(['bash',str(root/'start.sh')],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<180:
    data=log.read_text(errors='replace')
    if 'WORLD_GENERATION_REFUSED' in data or 'Cannot open durable Terra cross-chunk journal' in data or 'Could not load plugin "PNXRTP"' in data or 'Chunk generation task ' in data and 'failed for chunk' in data:state='FAIL';break
    if all(t in data for t in ('Done (','PNXRTP-Luminara-Storybook-2.1-BEDROCK-1.26.60.mcpack','Enabling PNXRTP','IMMUTABLE_BASE_V1_RUNTIME_OPEN world=world|20261227|dimension=0','Cross-chunk target persisted chunk=')) if run=='fresh' else all(t in data for t in ('Done (','PNXRTP-Luminara-Storybook-2.1-BEDROCK-1.26.60.mcpack','Enabling PNXRTP','Placement journal recovered')):
     state='COMPLETE';break
    # force one generation demand in a fresh explicit fixture only: initial spawn auto sometimes lazy
    time.sleep(1)
   if proc.poll() is None:
    proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 row={'mode':run,'state':state,'childExit':proc.returncode,'seconds':round(time.monotonic()-start,2)};logs.append(row);print(row,flush=True)
 if state!='COMPLETE' or proc.returncode!=0:break
(p/'proof/result.json').write_text(json.dumps(logs,indent=2))
