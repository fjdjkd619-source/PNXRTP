"""Fresh disposable native PNX outpost signed-height and actual native template entry contract."""
from pathlib import Path
import sys, subprocess, time, shutil, zipfile, json
H=Path(__file__).parent.resolve()
def main():
 core,jdk,out=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert core.is_file() and (jdk/'bin/java').is_file() and not out.exists()
 out.mkdir();fixture=out/'fixture';(fixture/'plugins').mkdir(parents=True);(fixture/'worlds/world').mkdir(parents=True);cl=out/'classes';cl.mkdir()
 shutil.copy2(H/'fixtures/native-trial-projection/pnx.yml',fixture/'pnx.yml')
 shutil.copy2(H/'fixtures/native-trial-projection/world-config.json',fixture/'worlds/world/config.json')
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core),'-d',str(cl),str(H/'NativeOutpostHeightProbe.java')],check=True)
 with zipfile.ZipFile(fixture/'plugins/NativeOutpostHeightProbe.jar','x',compression=zipfile.ZIP_DEFLATED) as z:
  z.writestr('plugin.yml','name: NativeOutpostHeightProbe\nmain: org.powernukkitx.terra.probe.NativeOutpostHeightProbe\nversion: 1.0.0\napi: ["3.0.0"]\nload: POSTWORLD\n')
  for f in cl.rglob('*.class'):z.write(f,f.relative_to(cl).as_posix())
 log=out/'native.log';start=time.monotonic();state='TIMEOUT'
 with log.open('wb') as f:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-Xmx1600m','-XX:ActiveProcessorCount=2','-jar',str(core),'--disable-ansi'],cwd=fixture,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<180:
    text=log.read_text(errors='replace')
    if 'NATIVE_OUTPOST_HEIGHT_CONTRACT_PASS' in text and 'NATIVE_OUTPOST_ACTUAL_TEMPLATE_ENTRY_PASS' in text and 'Done (' in text:state='PASS';break
    if 'java.lang.IllegalStateException:' in text and 'NativeOutpostHeightProbe' in text:state='RED';break
    time.sleep(1)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 result=dict(state=state,seconds=round(time.monotonic()-start,3),childExit=proc.returncode,scope='actual native template entry signed height and no out-of-range IChunk access; no complete target-local outpost/client')
 (out/'result.json').write_text(json.dumps(result,indent=2));print(log.read_text(errors='replace')[-9000:]);print(result);assert state=='PASS' and proc.returncode==0
if __name__=='__main__':main()
