#!/usr/bin/env python3
"""Check all candidate and upstream adapter Java sources, not just selected copied files."""
import argparse, hashlib, json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def collect(root):
    if not root.is_dir():raise ValueError(f'not a source tree: {root}')
    return {f.relative_to(root).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in root.rglob('*.java')}
def inspect(candidate,staged,manifest,catalog=None):
    original=collect(candidate);actual=collect(staged);recorded=json.loads(manifest.read_text())
    if catalog:
        if not catalog.is_file():raise ValueError('missing selected exact catalog')
        digest=hashlib.sha256(catalog.read_bytes()).hexdigest()
        if digest!='70e9be6999edf081a7a713345c752fcb9880d25399d1682a57eef6d94f08cd08':raise ValueError('unreviewed exact generated catalog')
        original['crosschunk/bounds/OrigenBoundsCatalog.java']=digest
    out={}; errors=[]
    for path in sorted(original.keys()|actual.keys()|recorded.keys()):
        want,got=original.get(path),actual.get(path); row=recorded.get(path)
        if want and want==got:status='candidate-match'
        elif row and (want,got)==(row['candidate'],row['staged']):status=row['status']
        else:status='unexpected';errors.append(path)
        out[path]={'status':status,'candidate':want,'staged':got}
    return {'errors':errors,'rows':out,'counts':{k:sum(s['status']==k for s in out.values()) for k in sorted({s['status'] for s in out.values()})}}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('staged',type=Path);p.add_argument('--catalog',type=Path);p.add_argument('--strict-release',action='store_true');p.add_argument('--report',type=Path);a=p.parse_args()
    report=inspect(base/'source/org/powernukkitx/terra',a.staged/'src/main/java/org/powernukkitx/terra',base/'validation/adapter-source-ownership.json',a.catalog)
    if a.report:a.report.write_text(json.dumps(report,indent=2)+'\n')
    print('Staged Java provenance: '+json.dumps(report['counts'],sort_keys=True))
    for k in report['errors']:print('Unrecognized source drift: '+k)
    blocked=report['counts'].get('open-reviewed-drift',0)+report['counts'].get('open-missing',0)
    if blocked:print(f'Unresolved candidate/staged differences: {blocked}. Not a release-parity pass.')
    if report['errors'] or (a.strict_release and blocked):p.exit(1)
