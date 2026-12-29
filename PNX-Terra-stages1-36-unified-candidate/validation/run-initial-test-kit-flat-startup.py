#!/usr/bin/env python3
"""Actual PowerNukkitX/Terra startup + pack stack + op registry in a fresh loopback FLAT copy.
No production generator performance, terrain placement, player, or live server claim.
"""
import argparse,hashlib,json,pathlib,re,shutil,socket,subprocess,time

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('payload','jdk','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--expected-aliases',type=int,default=59)
 a=p.parse_args();assert 59<=a.expected_aliases<=150;expected_pages=(a.expected_aliases+7)//8;source,jdk,out=(getattr(a,n).resolve() for n in ('payload','jdk','output'));assert not out.exists()
 checks={};root=source.resolve()
 for l in (source/'SHA256SUMS').read_text().splitlines():
  digest,name=l.split('  ',1);f=(source/name).resolve();assert f.is_relative_to(root) and f.is_file() and not (source/name).is_symlink() and name not in checks and sha(f)==digest;checks[name]=digest
 assert not (source/'worlds/world/db').exists() and len(checks)>1700
 out.mkdir();w=out/'flat-fixture';shutil.copytree(source,w)
 config=w/'worlds/world/config.json';d=json.loads(config.read_text());overworld=d['generators']['0'];overworld['name']='flat';overworld['preset']={};d['generators']={'0':overworld};config.write_text(json.dumps(d))
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 settings=w/'pnx.yml';s,n=re.subn(r'(?m)^  port: \d+$','  port: '+str(port),settings.read_text());assert n==1;settings.write_text(s)
 properties=w/'server.properties';properties.write_text(re.sub(r'(?m)^server-port=\d+$','server-port='+str(port),properties.read_text()))
 log=out/'server.log';start=time.monotonic();state='STARTUP_TIMEOUT';pages=0;proc=None;order=[]
 with log.open('wb') as f:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-Xms256m','-Xmx2560m','-XX:ActiveProcessorCount=3','-jar',str(w/'powernukkitx.jar'),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<180 and proc.poll() is None:
    text=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    if re.search(r'Done \(',text):state='STARTED';break
    time.sleep(1)
   if state=='STARTED':
    for i in range(1,expected_pages+1):proc.stdin.write(f'r16structures list fantasy_r16_author_ {i}\n'.encode());proc.stdin.flush()
    until=time.monotonic()+25
    while time.monotonic()<until and proc.poll() is None:
     text=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));pages=len(set(re.findall(rf'R16 structures: {a.expected_aliases} matches; page (\d+)/{expected_pages}\.',text)))
     if pages==expected_pages:break
     time.sleep(1)
    if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 text=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));order=re.findall(r'Resource pack loaded successfully: "([^"]+)"',text);ids=set(re.findall(r'(?:[\w.-]+:)?fantasy_r16_author_[a-z0-9_]+',text));ids={x.split(':')[-1] for x in ids};wals=list((w/'plugins/PNX-Terra').glob('journal/**/*.wal'))
 ok=state=='STARTED' and proc.returncode==0 and pages==expected_pages and len(ids)==a.expected_aliases and order==['00-PastelCuteWorld.mcpack','10-PNXRTP-Luminara-Atelier.mcpack','20-PNXRTP-Hearthglass.mcpack'] and not wals
 result={'verdict':'PASS' if ok else 'FAIL','seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'resourcePackServerOrder':order,'authorPages':pages,'authorAliasesListed':len(ids),'placementWalsCreated':len(wals),'scope':'actual boot of same full pack/adapter/core/resources on fresh FLAT world; no generator terrain or player/client proof'}
 (out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert ok
if __name__=='__main__':main()
