#!/usr/bin/env python3
"""Real native held group, long clock and large exact tick queue persistence."""
import hashlib,json,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def sha_tree(source):
    return {p.relative_to(source):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'worlds').rglob('*') if p.is_file()}
def main():
    old,core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:5])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),
        '-d',str(cl),str(HERE/'NativeTickPersistenceProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeTickPersistenceProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeTickPersistenceProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    seeds={}
    for name,c in [('red',old),('green',core)]:
        w=out/('seed-'+name);make(w,jar)
        cfg=w/'worlds/world/config.json';j=json.loads(cfg.read_text());j['generators']['0']['name']='flat';cfg.write_text(json.dumps(j))
        with (w/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
        run(w,c,jdk/'bin/java','tick-seed-'+name,'NATIVE_TICK_SEED_'+name.upper(),True);seeds[name]=(w,sha_tree(w))
    for name,c,source in [('red',old,'red'),('green',core,'green'),('legacy',core,'red')]:
        w=out/('cold-'+name);make(w,jar,seeds[source][0]);run(w,c,jdk/'bin/java','tick-cold-'+name,'NATIVE_TICK_COLD_'+name.upper(),True)
    assert all(sha_tree(w)==sha for w,sha in seeds.values())
if __name__=='__main__':main()
