#!/usr/bin/env python3
"""Actual disposable standalone Core provider creation/refusal test."""
import argparse,hashlib,pathlib,shutil,socket,subprocess,time

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('core','jdk','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--core-sha',required=True);a=p.parse_args();core,jdk,w=(getattr(a,n).resolve() for n in ('core','jdk','output'))
 assert hashlib.file_digest(core.open('rb'),'sha256').hexdigest()==a.core_sha
 here=pathlib.Path(__file__).resolve().parent;normal=here.parents[1]/'verification/core-textures/chunk-probe/normal-world-config.json'
 w.mkdir();(w/'plugins').mkdir();(w/'classes').mkdir();(w/'worlds/world').mkdir(parents=True)
 (w/'.fresh-world-creation-fixture').write_text('fresh-world-creation-fixture-v1\n'+str(w)+'\n')
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-Xlint:all','-Werror','-cp',str(core),'-d',str(w/'classes'),str(here/'FreshWorldCreationRuntimeProbe.java')],check=True)
 (w/'classes/plugin.yml').write_text('name: FreshWorldCreationRuntimeProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.FreshWorldCreationRuntimeProbe\napi: 3.0.0\nload: POSTWORLD\n')
 subprocess.run([str(jdk/'bin/jar'),'cf',str(w/'plugins/FreshWorldCreationRuntimeProbe.jar'),'-C',str(w/'classes'),'.'],check=True)
 shutil.copy2(normal,w/'worlds/world/config.json')
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
  sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n')
 log=w/'server.log'
 with log.open('wb') as out:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-ea','-XX:ActiveProcessorCount=2','-Xmx1g','-jar',str(core),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
  try:
   for _ in range(90):
    t=log.read_text(errors='replace')
    if 'FRESH_WORLD_RUNTIME_PASS' in t or 'FRESH_WORLD_RUNTIME_FAILURE' in t or proc.poll() is not None:break
    time.sleep(1)
   else:raise RuntimeError('bounded fixture startup timed out')
   ok='FRESH_WORLD_RUNTIME_PASS native provider creation=1, refusals=7' in t and 'FRESH_WORLD_RUNTIME_FAILURE' not in t
   proc.stdin.write(b'stop\n');proc.stdin.flush();assert proc.wait(timeout=45)==0
   print('\n'.join(l for l in t.splitlines() if 'FRESH_WORLD_RUNTIME_' in l));assert ok
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
if __name__=='__main__':main()
