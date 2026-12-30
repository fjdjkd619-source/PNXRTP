#!/usr/bin/env python3
"""One read-only settled-world diagnostic, not a replacement for strict WAL projection checks.

Requires the same-run native trace, both stopped disposable DBs and identical WAL.
The core verifier takes private DB copies (never writes either authoritative DB).
"""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('trace',HERE/'explain-native-gravel-trace.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def require(ok,message):
    if not ok:raise ValueError(message)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('java','classpath','original_wal','resumed_wal','before_db','after_db','trace_log','output','expected_sha'):
        p.add_argument('--'+key.replace('_','-'),required=True)
    a=p.parse_args(); before,after,wa,wb,log,out=(Path(getattr(a,k)).resolve() for k in ('before_db','after_db','original_wal','resumed_wal','trace_log','output'))
    require(before!=after and wa!=wb and before.is_dir() and after.is_dir(),'separate stopped DBs and WAL copies required')
    require(sha(wa)==sha(wb)==a.expected_sha,'WALs must be byte-identical to identified stopped trace world')
    out.mkdir();tmp=out/'verify-tmp';tmp.mkdir();base=[a.java,'-Xmx1800m','-XX:ActiveProcessorCount=1','-Djava.io.tmpdir='+str(tmp),'-Dpnx.verify.legacyWithoutProjection=false'];entry=['-cp',a.classpath,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wa),'world|20261228|dimension=0','0','0','256']
    mismatches=[]
    for name,db in (('before',before),('after',after)):
        r=subprocess.run(base+['-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true']+entry+[str(db)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=240)
        (out/(name+'-strict.txt')).write_text(r.stdout);(out/(name+'-strict.err')).write_text(r.stderr)
        rows=[l for l in r.stdout.splitlines() if l.startswith('PHYSICAL_MISMATCH ')]
        require(r.returncode!=0 and 'physical WAL winner mismatch' in r.stderr and rows,'strict comparison must fail specifically on physical winners')
        pairs,net=trace.explain(log.read_text(errors='replace'),'\n'.join(rows),'world')
        require(net==len(rows),'unexplained strict row')
        mismatches.append(rows)
        print(f'{name}: strict FAIL unchanged, {net} rows explained by {len(pairs)} actual observed native moves')
    require(mismatches[0]==mismatches[1],'restart changed the exact strict mismatch rows')
    # This is byte-level full raw terrain/section fingerprint equality; strict
    # decoding ran separately for both DBs above and remains failed as expected.
    r=subprocess.run(base+['-Dpnx.verify.physicalBlocks=false']+entry+[str(before),str(after)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=240)
    (out/'fingerprints.txt').write_text(r.stdout);(out/'fingerprints.err').write_text(r.stderr)
    require(r.returncode==0 and 'PASS 5/5 matching before/after LevelDB terrain fingerprints' in r.stdout,'settled raw native terrain changed')
    require(sha(wa)==sha(wb)==a.expected_sha,'WAL changed during diagnostic')
    print('SETTLED_RESTART_DIAGNOSTIC_PASS: all five raw terrain fingerprints identical; strict WAL physical verdict remains FAIL, no waiver')

if __name__=='__main__':main()
