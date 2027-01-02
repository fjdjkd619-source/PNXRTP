#!/usr/bin/env python3
"""Stage765 source-only exact derivation. No native launch, no candidate assembly.
Must be invoked from reviewed repository root; only writes a new dedicated directory.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re

HERE=Path(__file__).resolve().parent
BASE=Path('recovery-r16/candidates/stage706-native-proto-dry-pair')
OUTPUT=Path('build765-derived')
EXPECTED={
'run.py':('a97209a7716c073d907522a73ca43414b799df2d','run.py'),
'Stage706ProtoBench.java':('c3558c9133e45faa8b7fe7efbdf4092ea6ec189b','Stage765FixedBench.java'),
'analyze.py':('7f771aee00813027eed1022cd459a4e855df9f75','analyze.py'),
'plugin.yml':('ed69028e2150493b0e650c7b95e79115985bd6c6','plugin.yml'),
}
def sha(s):return hashlib.sha256(s).hexdigest()
def gitblob(s):return hashlib.sha1(f'blob {len(s)}'.encode()+b'\0'+s).hexdigest()
def derive(source,spec):
    old=source.decode('utf-8');s=old;history=[]
    for r in spec['replacements']:
        assert set(r)=={'old','new','count'} and r['old'] and r['count']>0
        a,b=r['old'],r['new'];assert s.count(a)==r['count'],(a[:100],s.count(a),r['count'])
        start=0;offset=0;positions=[];parts=[]
        for m in re.finditer(re.escape(a),s):
            p=m.start();pref=s[start:p];parts.append(pref);offset+=len(pref);positions.append(offset)
            parts.append(b);offset+=len(b);start=p+len(a)
        parts.append(s[start:]);s=''.join(parts);history.append((a,b,positions))
    inverse=s
    for a,b,positions in reversed(history):
        for p in reversed(positions):
            assert inverse[p:p+len(b)]==b
            inverse=inverse[:p]+a+inverse[p+len(b):]
    assert inverse.encode()==source,'exact full inverse failed'
    raw=s.encode();assert len(raw)==spec['generatedBytes'] and sha(raw)==spec['generatedSHA256'],'generated SHA mismatch'
    if spec['target'].endswith('.py'):ast.parse(s,filename=spec['target'])
    return raw

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--verify-only',action='store_true')
    a=arg.parse_args()
    cfg=json.loads((HERE/'derivation.json').read_text())
    assert cfg['version']==1 and set(cfg['sources'])==set(EXPECTED)
    products={}
    for name,spec in cfg['sources'].items():
        expected,target=EXPECTED[name];p=BASE/name
        assert p.is_file() and not p.is_symlink() and (spec['gitBlob'],spec['target'])==(expected,target)
        src=p.read_bytes();assert gitblob(src)==expected
        products[target]=derive(src,spec)
        print(f'P121_STAGE765_DERIVE source={name} blob={expected} output={target} sha={sha(products[target])} inverse=exact')
    verifier=(HERE/'stage765_verify.py').read_bytes();ast.parse(verifier.decode())
    products['stage765_verify.py']=verifier
    if not a.verify_only:
        assert not OUTPUT.exists() and not OUTPUT.is_symlink()
        OUTPUT.mkdir()
        for name,value in products.items():
            with (OUTPUT/name).open('xb') as f:f.write(value)
        print('P121_STAGE765_DERIVE written dedicated source-only fixture; no final artifact pins admitted')
    else:print('P121_STAGE765_DERIVE verify-only; no files written')

if __name__=='__main__':main()
