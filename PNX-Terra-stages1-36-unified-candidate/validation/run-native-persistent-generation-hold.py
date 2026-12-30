#!/usr/bin/env python3
"""Four exact native owners: actual SIGKILL before and after atomic hold release."""
import hashlib,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:])
    assert not out.exists()
    helper=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'))
    make,run=helper['make'],helper['run']
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),str(HERE/'NativePersistentGenerationHoldProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativePersistentGenerationHoldProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativePersistentGenerationHoldProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    java=jdk/'bin/java'
    seed=out/'pending-killed';make(seed,jar);run(seed,core,java,'seed-hold','NATIVE_HOLD_PENDING_RAW',True)
    cold=out/'pending-cold';make(cold,jar,seed);run(cold,core,java,'inspect-held','NATIVE_HOLD_COLD_QUARANTINE')
    done=out/'released-killed';make(done,jar);run(done,core,java,'fresh-release','NATIVE_HOLD_SETTLED_RAW',True)
    cold=out/'released-cold';make(cold,jar,done);run(cold,core,java,'inspect-released','NATIVE_HOLD_COLD_RELEASE')
    print('NATIVE_HOLD_SCOPE_PASS four exact owners; actual cold quarantine and atomic release; test-only protocol')
if __name__=='__main__':main()
