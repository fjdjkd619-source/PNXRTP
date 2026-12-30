#!/usr/bin/env python3
"""Exercise the actual archived launcher without overriding fail-closed heap admission. Start
a new local copy only, offline-friendly but authentication is not disabled. Not a host test."""
import argparse,hashlib,json,os,re,subprocess,time,zipfile
from pathlib import Path
H=Path(__file__).parent
def classify(registration_ok,failed):
 """This SHORT probe has no storage verifier, so it can never certify a playable world."""
 if failed:return ('WORLD_GENERATION_REFUSED',1)
 if not registration_ok:return ('REGISTRATION_FAILED',1)
 return ('REGISTERED_WORLD_NOT_PROVEN',2)
def run(a):
 z=a.kit.resolve(strict=True);d=a.out.absolute();java=a.java.resolve(strict=True);d.mkdir(mode=0o700);w=d/'fresh';w.mkdir()
 with z.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 if h!='9fe1b433bae30d2df8c2d3d7348b7a617ce39aeec68c24a429d113b6b36f2df7':raise ValueError('only frozen private kit05')
 with zipfile.ZipFile(z) as ar:
  if len(ar.infolist())!=1564 or ar.testzip() is not None:raise ValueError('not intact')
  ar.extractall(w)
 with (d/'sha256-check.log').open('wb')as f:subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=w,stdout=f,stderr=subprocess.STDOUT,check=True)
 if any(os.environ.get(k,'') for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS','PNX_TERRA_ACTIVE_PROCESSORS')):raise ValueError('refuse inherited JVM flags')
 env=os.environ.copy();env['PNX_JAVA']=str(java);log=d/'server.log';start=time.monotonic();sent=False;stopped=False;done=None
 with log.open('wb')as f:
  p=subprocess.Popen(['bash','start.sh'],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT,env=env)
  try:
   while p.poll() is None and time.monotonic()-start<70:
    time.sleep(.5);raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    if re.search(r'Done \([0-9.]+s\)!',raw) and done is None:
     done=time.monotonic();p.stdin.write(b'r16structures list fantasy_ancient_city 1\n');p.stdin.flush();sent=True
    if done is not None and time.monotonic()-done>12:break
  finally:
   if p.poll() is None:
    try:p.stdin.write(b'stop\n');p.stdin.flush();p.wait(45);stopped=True
    except (BrokenPipeError,subprocess.TimeoutExpired):
     p.terminate()
     try:p.wait(15)
     except subprocess.TimeoutExpired:p.kill();p.wait()
 raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
 data={'scope':'real archived launcher, no weakened cgroup guard; short clean-world registration preflight, not world/client acceptance','kitSha256':h,'shaCheckedMembers':len((w/'SHA256SUMS').read_text().splitlines()),'coreReportedDone':done is not None,'gracefulStop':stopped,'childExit':p.returncode,'listCommandSent':sent,'loopbackBound':re.findall(r'Opening server on ([^\s]+)',raw),'registryQueryResponse':re.findall(r'R16 structures: [^\r\n]+',raw),'registeredConfigPacks':re.findall(r'ConfigPack ready: [^\r\n]+',raw),'cgroupDiagnostics':[x.strip()[:400]for x in raw.splitlines() if 'cgroup' in x.lower()][:8],'reportedErrorLines':sum('[ERROR]' in x for x in raw.splitlines()),'fatalGenerationFailureObserved':bool(re.search(r'(?i)Failed to (?:complete|generate|initialize)|failed to open|memory budget.*denied|cgroup.*unavailable|unavailable.*cgroup',raw)),'authDiscoveryOffline':'UnknownHostException: client.discovery.minecraft-services.net' in raw,'normalTwoPlayerGate':'NOT_RUN','startupAcceptableOnlyAsComponent':False}
 data['startupAcceptableOnlyAsComponent']=data['loopbackBound']==['127.0.0.1:19132'] and data['coreReportedDone'] and data['gracefulStop'] and data['childExit']==0 and any('generationStages=13 dependencyReach=256' in s for s in data['registeredConfigPacks']) and bool(data['registryQueryResponse'])
 data['rolledBackTerrainTargets']=re.findall(r"Chunk generation task 'Terra Terrain' failed for chunk \(([-0-9]+, [-0-9]+)\).*?rolled back [A-Z_]+ -> [A-Z_]+",raw)
 data['normalGenerationPassed']=False
 data['verdict'],exit_code=classify(data['startupAcceptableOnlyAsComponent'],data['fatalGenerationFailureObserved'] or bool(data['rolledBackTerrainTargets']))
 data['preflightExit']=exit_code
 (d/'result.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,indent=2));return exit_code
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('kit',type=Path);p.add_argument('java',type=Path);p.add_argument('out',type=Path);raise SystemExit(run(p.parse_args()))
