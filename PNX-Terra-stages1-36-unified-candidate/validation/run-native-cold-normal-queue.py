#!/usr/bin/env python3
"""Actual marked flat cold group and native normal queue red/green. No activation."""
import pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    core,jdk,pending,preflight,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:6]);mode=sys.argv[6]
    assert mode in ('red','green') and not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/NativeFrozenTickCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    # javac requires class filename; preserve original old source bytes.
    source=out/'ColdPendingNativePreflight.java';source.write_bytes(preflight.read_bytes())
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),str(source),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeColdPendingAdmissionProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeColdPendingAdmissionProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeColdPendingAdmissionProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    dest=out/'world-fixture';make(dest,jar,pending);run(dest,core,jdk/'bin/java','cold-normal-scope-'+mode,'COLD_NORMAL_SCOPE_'+mode.upper(),True)
if __name__=='__main__':main()
