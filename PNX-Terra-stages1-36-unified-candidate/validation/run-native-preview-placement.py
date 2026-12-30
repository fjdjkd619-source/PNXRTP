#!/usr/bin/env python3
"""Run two actual native preview /structure loads in an already prepared,
new explicitly marked flat fixture, stop, then reopen and verify all blocks/NBT.
Does not access production worlds or Bedrock clients."""
import argparse,pathlib,subprocess,time,os,json

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('core',type=pathlib.Path);p.add_argument('jdk',type=pathlib.Path);p.add_argument('fixture',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();core,jdk,root,out=(getattr(a,k).resolve() for k in ('core','jdk','fixture','output'))
 assert not out.exists() and not (root/'worlds/world/db').exists() and (root/'.r16-preview-placement-fixture').read_text()==f'r16-preview-placement-fixture-v1\n{root}\n' and 'server-ip=127.0.0.1' in (root/'server.properties').read_text() and 'white-list=true' in (root/'server.properties').read_text()
 out.mkdir();env=os.environ.copy()
 for n in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS'):env.pop(n,None)
 verdict={}
 for phase in ('write','verify'):
  (root/'.r16-preview-phase').write_text(phase+'\n');log=out/f'{phase}.log';start=time.monotonic();state='TIMEOUT'
  with log.open('wb') as f:
   proc=subprocess.Popen([str(jdk/'bin/java'),'-Xms256m','-Xmx1536m','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true','-jar',str(core)],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
   try:
    while time.monotonic()-start<180 and proc.poll() is None:
     text=log.read_text(errors='replace')
     if 'NATIVE_PREVIEW_PLACEMENT_FAIL' in text:state='FAIL';break
     if f'NATIVE_PREVIEW_PLACEMENT_PASS phase={phase}' in text:state='PASS';break
     time.sleep(1)
    if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
   finally:
    if proc.poll() is None:proc.kill();proc.wait(timeout=15)
  verdict[phase]={'state':state,'childExit':proc.returncode,'seconds':round(time.monotonic()-start,2)};(out/'result.json').write_text(json.dumps(verdict,indent=2));assert state=='PASS' and proc.returncode==0,verdict
 print('NATIVE_PREVIEW_ACTUAL_WRITE_RESTART_PASS',json.dumps(verdict))
if __name__=='__main__':main()
