#!/usr/bin/env python3
"""Actual marked isolated native cold-owner boolean API red/green.
Old clean Stage76 builds the source world; later Core uses separate copies.
"""
import pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    old,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:4])
    new=pathlib.Path(sys.argv[4]).resolve() if len(sys.argv)>4 else None
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run,sha=h['make'],h['run'],h['sha']
    assert sha(old)=='3d0f64b689c315845e44fb9ca307f2e8dc527a476acf56a1f9964466c8ab39a4'
    java=jdk/'bin/java'
    if new is None:
        assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
        subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(old),'-d',str(cl),str(HERE/'NativePersistentGenerationHoldProbe.java')],check=True)
        (cl/'plugin.yml').write_text('name: NativePersistentGenerationHoldProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativePersistentGenerationHoldProbe\napi: 3.0.0\nload: POSTWORLD\n')
        jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
        seed=out/'pending-killed';make(seed,jar);run(seed,old,java,'seed-hold','NATIVE_HOLD_PENDING_RAW',True)
        red=out/'pending-red';make(red,jar,seed);run(red,old,java,'inspect-held-boolean-red','NATIVE_HOLD_BOOLEAN_RED')
        released=out/'released-killed';make(released,jar);run(released,old,java,'fresh-release','NATIVE_HOLD_SETTLED_RAW',True)
        print('BOOLEAN_BOUNDARY_RED actual false success 12/12; held data not published')
    else:
        jar=out/'probe.jar';assert jar.is_file() and sha(new)!=sha(old)
        seed=out/'pending-killed';released=out/'released-killed'
        originals={p:sha(p) for w in (seed,released) for p in (w/'worlds').rglob('*') if p.is_file()}
        green=out/'pending-green';make(green,jar,seed);run(green,new,java,'inspect-held-boolean-green','NATIVE_HOLD_BOOLEAN_GREEN')
        cold=out/'released-green';make(cold,jar,released);run(cold,new,java,'inspect-released','NATIVE_HOLD_COLD_RELEASE')
        assert all(sha(p)==digest for p,digest in originals.items()),'stopped source modified'
        print('BOOLEAN_BOUNDARY_GREEN actual cold held refusal 12/12; released 12/12 normal; raw/physical four intact')
if __name__=='__main__':main()
