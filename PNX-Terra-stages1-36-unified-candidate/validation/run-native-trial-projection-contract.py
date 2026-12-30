"""Fresh disposable native PNX detached trial target exact geometry contract."""
from pathlib import Path
import sys, subprocess, time, shutil, zipfile, json
H=Path(__file__).parent.resolve()
def main():
 core,jdk,out=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert core.is_file() and (jdk/'bin/java').is_file() and not out.exists()
 out.mkdir();fixture=out/'fixture';(fixture/'plugins').mkdir(parents=True);(fixture/'worlds/world').mkdir(parents=True);cl=out/'classes';cl.mkdir()
 shutil.copy2(H/'fixtures/native-trial-projection/pnx.yml',fixture/'pnx.yml')
 shutil.copy2(H/'fixtures/native-trial-projection/world-config.json',fixture/'worlds/world/config.json')
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core),'-d',str(cl),str(H/'NativeTrialProjectionProbe.java')],check=True)
 with zipfile.ZipFile(fixture/'plugins/NativeTrialProjectionProbe.jar','x',compression=zipfile.ZIP_DEFLATED) as z:
  z.writestr('plugin.yml','name: NativeTrialProjectionProbe\nmain: org.powernukkitx.terra.probe.NativeTrialProjectionProbe\nversion: 1.0.0\napi: ["3.0.0"]\nload: POSTWORLD\n')
  for f in cl.rglob('*.class'):z.write(f,f.relative_to(cl).as_posix())
 log=out/'native.log';start=time.monotonic();state='TIMEOUT'
 with log.open('wb') as f:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-Xmx1600m','-XX:ActiveProcessorCount=2','-jar',str(core),'--disable-ansi'],cwd=fixture,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<180:
    text=log.read_text(errors='replace')
    if 'TRIAL_PROJECTION_ALL_PASS pieces=377 targets=36 cells=94049 exact=true detached=true' in text and 'TRIAL_TARGET_VAULT_EXACT minecraft:vault actorBlocks=6' in text and 'Done (' in text:state='PASS';break
    if 'java.lang.IllegalStateException:' in text and 'NativeTrialProjectionProbe' in text:state='RED';break
    time.sleep(1)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 result=dict(state=state,seconds=round(time.monotonic()-start,3),childExit=proc.returncode,scope='native detached projection, no actual full generation or client')
 (out/'result.json').write_text(json.dumps(result,indent=2));print(log.read_text(errors='replace')[-9000:]);print(result);assert state=='PASS' and proc.returncode==0
if __name__=='__main__':main()
