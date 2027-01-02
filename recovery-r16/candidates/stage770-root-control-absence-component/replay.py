#!/usr/bin/env python3
"""Replay existing Stage704b JFR artifacts without a server or world."""
import hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
src=(Path(__file__).parent/'replay.jsh').read_text()
specs=json.loads((Path(__file__).parent/'replay-meta.json').read_text())
assert len(sys.argv)==3,'two original artifacts in seed999,20261228 order'
for arg,d in zip(sys.argv[1:],specs):
 b=Path(arg).read_bytes();z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==27==len(set(z.namelist()))
 assert hashlib.sha256(b).hexdigest()==d['archiveSHA256'] and len(b)==d['archiveBytes']
 j=z.read('pair-evidence/on/server.jfr');assert hashlib.sha256(j).hexdigest()==d['recordingSHA256'] and len(j)==d['recordingBytes']
 print('ART',d['seed'],len(b),hashlib.sha256(b).hexdigest(),len(z.namelist()))
 jf=os.memfd_create('stage704b.jfr',0)
 try:
  with os.fdopen(os.dup(jf),'wb') as f:f.write(j)
  os.lseek(jf,0,0)
  script=src.replace('JPATH',f'/proc/self/fd/{jf}').replace('PHASES',','.join(str(x)+'L' for x in d['edges']))
  p=subprocess.run(['java','--module','jdk.jshell/jdk.internal.jshell.tool.JShellToolProvider','--execution','local','-','--feedback','concise'],pass_fds=(jf,),input=script.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
  result=p.stdout.decode();assert 'Error:' not in result and 'Exception' not in result and 'MISS|walk' in result and 'MISS|sprint' in result
  print('exit',p.returncode);print(result)
 finally:os.close(jf)
