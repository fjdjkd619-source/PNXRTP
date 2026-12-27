#!/usr/bin/env python3
"""Check only local PNX resource manager boot/reload+stream of ORIGINAL PRIVATE Pastel and original overlay.
Fresh test; no user world, no client/account/handshake and no promise of client stack ordering."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,time
HERE=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__); 
 for n in ('core','pastel','original_overlay','new_out'):ap.add_argument(n,type=Path)
 ap.add_argument('--port',type=int,required=True)
 a=ap.parse_args();d=a.new_out.resolve();core=a.core.resolve();src=a.pastel.resolve();add=a.original_overlay.resolve()
 if sha(core)!='85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496' or sha(src)!='8a744ea9fd8c403e52be7fcd4457d2b7e593cf606083b10548d49fb5891910b4' or sha(add)!='418084fc25c1df2b3f55f2f834aa4a171ad653d26a2ac88973c691a6d2944f23':raise ValueError('not exact authorized fixture artifacts')
 if not 1024<=a.port<=65534 or any(os.environ.get(k,'') for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS')):raise ValueError('inherited JVM flags or invalid local port')
 d.mkdir();w=d/'fresh';w.mkdir();rp=w/'resource_packs';rp.mkdir();plugins=w/'plugins';plugins.mkdir()
 shutil.copyfile(src,rp/'PastelCuteWorld.mcpack');shutil.copyfile(add,rp/'PNXRTP-Hearthglass.mcpack')
 (w/'.pnxterra-resource-stack-test').write_text('hearthglass-private-stack-v1\n'+str(w.resolve())+'\n'+sha(add)+'\n')
 (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {a.port}\n  maxPlayers: 1\n  allowList: true\n  defaultLevelName: world\n  language: eng\nlevel-settings:\n  levelThread: false\n')
 # The matched integration core defaults a new Overworld to Terra; this resource-only
 # test deliberately does not install Terra. Select a registered native generator on a NEW world.
 world=w/'worlds/world';world.mkdir(parents=True)
 (world/'config.json').write_text(json.dumps({'format':'leveldb','enable':True,'generators':{'0':{
   'name':'flat','seed':20261227,'enableAntiXray':False,'antiXrayMode':'LOW','preDeobfuscate':True,
   'dimensionData':{'dimensionName':'minecraft:overworld','dimensionId':0,'minHeight':-64,'maxHeight':319,'height':384,'chunkSectionCount':24},'preset':{}}}}))
 (w/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={a.port}\nwhite-list=true\nxbox-auth=true\nlevel-name=world\n')
 cl=d/'classes';cl.mkdir();subprocess.run(['javac','-proc:none','-d',str(cl),'-cp',str(core),str(HERE/'OriginalOverlayStackProbe.java')],check=True)
 (cl/'plugin.yml').write_text('name: OriginalOverlayStackProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.OriginalOverlayStackProbe\napi: 3.0.0\nload: POSTWORLD\n')
 subprocess.run(['jar','cf',str(plugins/'OriginalOverlayStackProbe.jar'),'-C',str(cl),'.'],check=True)
 log=d/'server.log';start=time.monotonic();stop=False
 with log.open('wb') as out:
  proc=subprocess.Popen(['java','-Xms192m','-Xmx768m','-XX:ActiveProcessorCount=2','-Djava.awt.headless=true','-jar',str(core)],cwd=w,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<90:
    time.sleep(.5);txt=log.read_text(errors='replace')
    if 'ORIGINAL_OVERLAY_SERVER_PASS' in txt or 'ORIGINAL_OVERLAY_SERVER_FAIL' in txt:break
  finally:
   if proc.poll() is None:
    try:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=30);stop=True
    except (BrokenPipeError,subprocess.TimeoutExpired):
     proc.terminate()
     try:proc.wait(10)
     except subprocess.TimeoutExpired:proc.kill();proc.wait()
 raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
 rows=re.findall(r'ORIGINAL_OVERLAY_RESOURCE phase=(boot|reload) id=(\S+) version=(\S+) size=(\d+) maxChunk=(\d+) chunks=(\d+) sha=(\w+)',raw)
 ok=len(rows)==4 and len(set((x[0],x[1]) for x in rows))==4 and raw.count('ORIGINAL_OVERLAY_SERVER_PASS')==1 and 'ORIGINAL_OVERLAY_SERVER_FAIL' not in raw and re.findall(r'Opening server on ([^\s]+)',raw)==[f'127.0.0.1:{a.port}'] and proc.returncode==0 and stop
 report={'serverVerdict':'PASS' if ok else 'FAIL','nativeRuntime':'Actual unmodified PNX resource manager startup, registry lookup, replay/reload and delivery-sized byte stream; not client download, display, refusal, packet, or client stack precedence. No Terra/world-generation acceptance here.','startupAndReloadRows':rows,'stackOrder':re.findall(r'ORIGINAL_OVERLAY_SERVER_PASS ([^\n\r]+)',raw),'stoppedCleanly':stop,'childExit':proc.returncode,'packFileChecksumsUnchanged':sha(src)==sha(rp/'PastelCuteWorld.mcpack') and sha(add)==sha(rp/'PNXRTP-Hearthglass.mcpack'),'sourceCore':sha(core),'realClients':0}
 (d/'resource-stack-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(0 if ok and report['packFileChecksumsUnchanged'] else 1)
if __name__=='__main__':main()
