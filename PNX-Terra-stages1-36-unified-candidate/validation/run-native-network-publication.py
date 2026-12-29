#!/usr/bin/env python3
"""Actual old/new PNX callers, including existing cache and truly cold held ownership."""
import hashlib,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def sha_tree(source):
    return {p.relative_to(source):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'worlds').rglob('*') if p.is_file()}
def main():
    old,core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:5])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),
        '-d',str(cl),str(HERE/'NativeNetworkPublicationProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeNetworkPublicationProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeNetworkPublicationProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    for name,c in [('red',old),('green',core)]:
        w=out/('warm-'+name);make(w,jar);run(w,c,jdk/'bin/java','warm-'+name,'NETWORK_WARM_'+name.upper(),False)
    w=out/'seed';make(w,jar);run(w,old,jdk/'bin/java','warm-seed','NETWORK_HELD_SEED',True)
    baseline=sha_tree(w)
    for name,c in [('red',old),('green',core)]:
        target=out/('cold-'+name);make(target,jar,w);run(target,c,jdk/'bin/java','cold-'+name,'NETWORK_COLD_'+name.upper(),True)
    assert sha_tree(w)==baseline
if __name__=='__main__':main()
