"""Reuse the actual Stage683 loopback driver without changing transport/motion/raw/ACK logic."""
from pathlib import Path
import subprocess
p=Path('recovery-r16/candidates/stage683-live-normal-view-rank/run.py')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='3b157c0e29f2775b74913bfed48b84e567b87f40'
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace("assert all(g['seed']==999 for g in json.loads((ROOT/'worlds/world/config.json').read_text())['generators'].values())", """seed=int(os.environ['PNX_STAGE691_SEED']);assert seed in (999,20261228)
world=ROOT/'worlds/world/config.json';cfg=json.loads(world.read_text())
assert all(g['seed']==999 for g in cfg['generators'].values())
for g in cfg['generators'].values():g['seed']=seed
world.write_text(json.dumps(cfg,indent=2)+'\\n')""")
replace("'-Dpnxterra.liveNearHoleFocus='+str(ARM=='on').lower(),'-Dpnxterra.liveNearHoleTrace=true',",
        "'-Dpnxterra.readyNearLightingReserve='+str(ARM=='on').lower(),'-Dpnxterra.readyNearLightingTrace=true',")
replace("'P121_STAGE683_SPAWN'","'P121_STAGE691_SPAWN'")
replace("'P121_STAGE683_FOCUS '","'P121_STAGE691_GATE '")
replace("'P121_STAGE683_LAUNCH '","'P121_STAGE691_LAUNCH '")
replace("phases={}","""submits=[dict(re.findall(r'(\\w+)=([^\\s]+)',l)) for l in log.splitlines() if 'P121_STAGE691_SUBMIT ' in l]
entries=[dict(re.findall(r'(\\w+)=([^\\s]+)',l)) for l in log.splitlines() if 'P121_STAGE691_ENTRY ' in l]
phases={}""")
replace("'arm':ARM,'names':names","'arm':ARM,'seed':seed,'names':names")
replace("'focus':focus,'nativeLaunch':launch,'phases':phases","'focus':focus,'nativeLaunch':launch,'reserveSubmits':submits,'reserveEntries':entries,'phases':phases")
replace("'P121_STAGE683_RESULT'","'P121_STAGE691_RESULT'")
replace("('raw','acks','focus','nativeLaunch')","('raw','acks','focus','nativeLaunch','reserveSubmits','reserveEntries')")
out=Path('build691/run.py');out.write_text(s)
compile(s,str(out),'exec')
print('P121_STAGE691_DRIVER_EXACT_FLAGS_ONLY',out)
