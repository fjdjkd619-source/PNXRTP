#!/usr/bin/env python3
"""Actual generation-provider placeholder hydration from stopped native Stage92 fixtures."""
import hashlib,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def sha_tree(source):
    return {p.relative_to(source):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'worlds').rglob('*') if p.is_file()}
def main():
    old,core,jdk,exact,legacy,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:7])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),
        '-d',str(cl),str(HERE/'NativeTickPersistenceProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeTickPersistenceProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeTickPersistenceProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    sources={x:sha_tree(x) for x in (exact,legacy)}
    for name,c,source in [('red',old,exact),('green',core,exact),('legacy',core,legacy)]:
        w=out/('hydrate-'+name);make(w,jar,source);run(w,c,jdk/'bin/java','tick-hydrate-'+name,'NATIVE_TICK_HYDRATE_'+name.upper()+'_PASS',True)
    assert all(sha_tree(w)==sha for w,sha in sources.items())
if __name__=='__main__':main()
