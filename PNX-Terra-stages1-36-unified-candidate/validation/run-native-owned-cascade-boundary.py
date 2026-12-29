#!/usr/bin/env python3
"""Actual marked isolated native descendant owner boundary refusal."""
import pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:])
    assert not out.exists()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),str(HERE/'NativeOwnedCascadeBoundaryProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeOwnedCascadeBoundaryProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeOwnedCascadeBoundaryProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    w=out/'world-fixture';make(w,jar);run(w,core,jdk/'bin/java','causal-negative','OWNED_CAUSAL_BOUNDARY_REFUSED',True)
if __name__=='__main__':main()
