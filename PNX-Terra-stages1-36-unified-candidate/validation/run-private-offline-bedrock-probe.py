#!/usr/bin/env python3
"""Run the actual local NetHerNet offline two-player probe, in an explicitly
marked disposable fixture. No online authentication or live server access."""
import argparse,pathlib,subprocess,time,re,json,os
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('root','core','client_classes','jdk','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--port',type=int,required=True)
 p.add_argument('--timeout',type=int,default=180)
 p.add_argument('--isolated-resume',action='store_true')
 a=p.parse_args();root,core,cl,jdk,out=(getattr(a,n).resolve() for n in ('root','core','client_classes','jdk','output'))
 assert not out.exists() and (root/'.pnxterra-local-protocol-fixture').read_text()=='pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n'
 cfg=(root/'pnx.yml').read_text();assert '  ip: 127.0.0.1' in cfg and '  xboxAuth: false' in cfg
 assert 1024<=a.port<=65534 and 30<=a.timeout<=1200 
 out.mkdir();serverlog=out/'server.log';clientlog=out/'client.log';start=time.monotonic();state='STARTUP_TIMEOUT';client=None;server=None
 env=os.environ.copy();env['PNX_JAVA']=str(jdk/'bin/java')
 for name in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS'):env.pop(name,None)
 servercmd=['bash',str(root/'start-isolated-native-diagnostic.sh'),'resume'] if a.isolated_resume else [str(jdk/'bin/java'),'-Xms512m','-Xmx2560m','-XX:ActiveProcessorCount=3','-jar',str(core),'--disable-ansi']
 with serverlog.open('wb') as f:
  server=subprocess.Popen(servercmd,cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<180 and server.poll() is None:
    data=serverlog.read_text(errors='replace')
    if 'Done (' in data and 'Opening server on' in data:
     state='STARTED';break
    time.sleep(1)
   if state=='STARTED':
    with clientlog.open('wb') as c:
     client=subprocess.Popen([str(jdk/'bin/java'),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',str(cl)+os.pathsep+str(core),'NativeOfflineBedrockTwoPlayerProbe',str(root),str(a.port)],cwd=root,env=env,stdout=c,stderr=subprocess.STDOUT)
     try:client.wait(timeout=a.timeout)
     except subprocess.TimeoutExpired:client.terminate();client.wait(timeout=15)
    state='CLIENT_PASS' if client.returncode==0 and 'OFFLINE_TWO_PLAYER_PROTOCOL_PASS' in clientlog.read_text(errors='replace') else 'CLIENT_REFUSED_OR_TIMEOUT'
   if server.poll() is None:
    server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=60)
  finally:
   if client is not None and client.poll() is None:client.kill();client.wait(timeout=15)
   if server.poll() is None:server.kill();server.wait(timeout=15)
 result={'verdict':'PASS' if state=='CLIENT_PASS' and server.returncode==0 else 'FAIL','state':state,'seconds':round(time.monotonic()-start,2),'serverExit':server.returncode,'clientExit':None if client is None else client.returncode,'scope':'explicitly offline self-signed local automated protocol sessions only, not authentic Xbox identity, real player/client visual acceptance or target host'}
 (out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert result['verdict']=='PASS'
if __name__=='__main__':main()
