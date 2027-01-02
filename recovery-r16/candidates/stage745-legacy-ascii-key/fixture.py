"""Derive exact already corrected Stage731b fixed12 owner fixture, change only new decoder flag and post-stop evidence archive."""
from pathlib import Path
import subprocess,runpy,ast,hashlib
source=Path('recovery-r16/candidates/stage731b-checked-placement-id-fixture/fixture.py')
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=='3a5c3549a1ae8c4b991af95838696d17176774a9'
runpy.run_path(str(source))
def once(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b,1)
prev=Path('stage731-fixture')
out=Path('stage745-fixture')
assert prev.is_dir() and not out.exists()
a=(prev/'run.py').read_text()
a=once(a,'PNX_STAGE731_ADAPTER_SHA','PNX_STAGE745_ADAPTER_SHA')
a=once(a,"'-Dpnxterra.fixture.stage731.reuseCheckedId='+flag,'-Dpnxterra.fixture.stage731.reuseTrace=true'","'-Dpnxterra.fixture.stage745.asciiKey='+flag,'-Dpnxterra.fixture.stage745.asciiKeyTrace=true'")
a=once(a,'Stage731 native headless fixed12 real owner read workload','Stage745 native headless fixed12 real owner read workload')
# This is after clean server exit and the existing stopped WAL CRC validation.
# Both phases retain actual physical bytes for later independent audit, not
# substituted for any original proof. Bound archive to 128 MiB per phase.
a=once(a,'import argparse,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time','import argparse,gzip,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time')
a=once(a,"    try:status['stoppedWal']=stopped_wal(root,seed)\n",'''    try:
        status['stoppedWal']=stopped_wal(root,seed)
        if status['success'] and status['exit']==0 and status['graceful']:
            ws=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
            assert len(ws)==1 and ws[0].is_file() and not ws[0].is_symlink()
            w=ws[0];size=w.stat().st_size
            assert 0<size<=128*1024*1024
            rawsha=sha(w);arch=evidence/(phase_name+'-stopped-native.wal.gz')
            with w.open('rb') as src,arch.open('xb') as fout:
                with gzip.GzipFile(filename='',fileobj=fout,mode='wb',compresslevel=3,mtime=0) as dst:
                    shutil.copyfileobj(src,dst,1024*1024)
            assert sha(w)==rawsha and w.stat().st_size==size
            pol=Path(str(w)+'.generation-policy');assert pol.is_file() and not pol.is_symlink()
            po=evidence/(phase_name+'-stopped-native.generation-policy')
            shutil.copyfile(pol,po);assert sha(po)==policy(root)
            status['physicalWalArchive']={'rawBytes':size,'rawSHA256':rawsha,'gzipSHA256':sha(arch),'policySHA256':sha(po)}
''')
b=(prev/'Stage685OwnerBench.java').read_text()
b=once(b,'org.powernukkitx.terra.crosschunk.journal.PlacementDigest",false,journal.getClass().getClassLoader())','org.powernukkitx.terra.crosschunk.journal.LegacyAsciiKey745",false,journal.getClass().getClassLoader())')
b=once(b,'getDeclaredField("FIXTURE_REUSE_CHECKED_ID")','getDeclaredField("ENABLED")')
b=once(b,'pnxterra.fixture.stage731.reuseCheckedId','pnxterra.fixture.stage745.asciiKey')
b=once(b,'loaded checked ID reuse mode mismatch','loaded exact ASCII decoder mode mismatch')
b=once(b,' store=legacy-sharded reuseId=',' store=legacy-sharded asciiKey=')
assert 'pnxterra.stage706.seed' not in b and b.count('pnxterra.stage685.seed')==1
assert b.count('for(int x=4;x<4+COLUMNS;x++)for(int z=11;z<11+WIDTH;z++)targets.add(new Target(x,z));')==1
assert b.count('getServer().getScheduler().scheduleRepeatingTask(this,this::bind,10);')==1
assert 'reuseCheckedId' not in a+b and 'pnxterra.shard.selectiveGet=' not in a
ast.parse(a)
out.mkdir();(out/'run.py').write_text(a);(out/'Stage685OwnerBench.java').write_text(b)
print('P121_STAGE745_FIXTURE exact Stage731b owner fixed12 native loopback, new decoder flag only and post-stop archive')
for p in (out/'run.py',out/'Stage685OwnerBench.java'):print('P121_STAGE745_FIXTURE_SHA',p.name,hashlib.sha256(p.read_bytes()).hexdigest())
