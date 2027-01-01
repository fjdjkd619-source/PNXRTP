"""Generate exact legacy owner fixture from pinned Stage685/706, only setup and trace selection."""
from pathlib import Path
import subprocess
P=Path('recovery-r16/candidates/stage685-cloud-native-owner-pair')
Q=Path('recovery-r16/candidates/stage706-native-proto-dry-pair')
def get(p,h):
    assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()==h
    return p.read_text()
def once(s,a,b):
    assert s.count(a)==1,a;return s.replace(a,b,1)
a=get(P/'run.py','ac836bb7adddf5609ae86eeba32a9ae3b7bdc7d2')
b=get(Q/'run.py','a97209a7716c073d907522a73ca43414b799df2d')
a=once(a,'CORE="4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569"','CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"')
a=once(a,'OLD="0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74"','OLD="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"')
a=once(a,'ADAPTER="8c33c9c558f3dbc6d18f6a42faafbceab1d4686ed1bebdbd2ba69b1b28cd10fe"','ADAPTER=os.environ["PNX_STAGE731_ADAPTER_SHA"];assert re.fullmatch("[0-9a-f]{64}",ADAPTER) and ADAPTER!=OLD')
a=once(a,'import argparse,hashlib,json,os,re,shutil,signal,subprocess,sys,time','import argparse,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time')
old="""    exact_replace(root/'server.properties','server-ip=0.0.0.0','server-ip=127.0.0.1')
    exact_replace(root/'pnx.yml','ip: 0.0.0.0','ip: 127.0.0.1')
"""
start=b.index('    # Exact Stage703b cloud kit');end=b.index("    cfg=root/'worlds/world/config.json';",start)
a=once(a,old,b[start:end])
start=b.index('def stopped_wal(');end=b.index('def phase(',start)
a=once(a,'def phase(root,phase_name,arm,seed,java,cg,cpus,evidence):',b[start:end]+'def phase(root,phase_name,arm,seed,java,cg,cpus,evidence):')
a=once(a,"'-Dpnxterra.shard.selectiveGet='+flag,'-Dpnxterra.shard.selectiveTrace=true',","'-Dpnxterra.fixture.stage731.reuseCheckedId='+flag,'-Dpnxterra.fixture.stage731.reuseTrace=true',")
# Explicitly prove no changed config before first process launches.
start=b.index("    if phase_name=='fresh':");end=b.index("    path=evidence/(phase_name+'-server.log');",start)
a=once(a,"    path=evidence/(phase_name+'-server.log');",b[start:end]+"    path=evidence/(phase_name+'-server.log');")
a=once(a,"    return status\ndef main():","    try:status['stoppedWal']=stopped_wal(root,seed)\n    except Exception as e:status['stoppedWalError']=type(e).__name__+': '+str(e);status['success']=False\n    return status\ndef main():")
a=once(a,"or 'Durable target persistence failed' in s:","or 'Durable target persistence failed' in s or 'Exception while unloading/saving level' in s:")
a=once(a,"'scope':'cloud-only native headless explicit COMPLETE plus real owner read workload; no movement or Nexuz'","'scope':'cloud-only Stage731 native headless fixed12 real owner read workload; no movement or Nexuz'")
out=Path('stage731-fixture');out.mkdir(exist_ok=False);(out/'run.py').write_text(a)

a=get(P/'Stage685OwnerBench.java','8d2efa8b2f1f9fae36503f0b36c108166cc1fdcc')
b=get(Q/'Stage706ProtoBench.java','c3558c9133e45faa8b7fe7efbdf4092ea6ec189b')
start=b.index('            var cfg=getServer().getSettings();');end=b.index('\n',b.index('            out("ARMED",',start))+1
a=once(a,'            out("ARMED","phase="+phase+" cpus="+Runtime.getRuntime().availableProcessors()+" heap="+Runtime.getRuntime().maxMemory());\n',b[start:end])
a=once(a,'''        Field mode=index.getClass().getDeclaredField("SELECTIVE_GET");mode.setAccessible(true);
        boolean actual=mode.getBoolean(null),expected=Boolean.getBoolean("pnxterra.shard.selectiveGet");
        req(actual==expected,"loaded selective mode mismatch");''','''        Class<?> pd=Class.forName("org.powernukkitx.terra.crosschunk.journal.PlacementDigest",false,journal.getClass().getClassLoader());
        Field mode=pd.getDeclaredField("FIXTURE_REUSE_CHECKED_ID");mode.setAccessible(true);
        boolean actual=mode.getBoolean(null),expected=Boolean.getBoolean("pnxterra.fixture.stage731.reuseCheckedId");
        req(actual==expected,"loaded checked ID reuse mode mismatch");''')
a=once(a,' store=legacy-sharded selective=', ' store=legacy-sharded reuseId=')
(out/'Stage685OwnerBench.java').write_text(a)
print('P121_STAGE731_FIXTURE exact Stage685 owner fixed12 probe + Stage706 loopback and CRC stopped WAL checks; Stage731 mode only')
