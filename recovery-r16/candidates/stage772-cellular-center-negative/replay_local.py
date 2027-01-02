#!/usr/bin/env python3
"""Replay archived NEGATIVE locally with the exact original workflow ZIP.
No native server, no workflow or host access, no downloadable executable candidate.
Requires a Java21 runtime with jdk.compiler and a fresh output directory for evidence.
"""
import argparse,collections,gzip,hashlib,io,json,os,shutil,subprocess,sys,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUTER='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
INNER='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
ADDON='plugins/PNX-Terra/addons/Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar'
ADAPTER='plugins/PNX-Terra-1.0.0.jar'
ORIGINALS={'powernukkitx.jar':'89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02',ADAPTER:'6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0',ADDON:'fcca49d956185af70a9cb59494f2b94bb6f76868799a5821274cfca0c7445402'}
def sha(b):return hashlib.sha256(b).hexdigest()
def git_blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def analyze(rows_a,rows_b):
    assert rows_a.keys()==rows_b.keys()
    ds=[(rows_a[i],rows_b[i]) for i in rows_a if rows_a[i]!=rows_b[i]]
    def nan(text):
        n=int(text,16)
        return (n&0x7ff0000000000000)==0x7ff0000000000000 and (n&0x000fffffffffffff)!=0
    return {'differentRows':len(ds),'differentFiniteInputRows':sum(a.split()[4]=='finite' for a,b in ds),
            'differentCallbackRows':sum(a.split(maxsplit=13)[13]!=b.split(maxsplit=13)[13] for a,b in ds),
            'bothResultNaNRows':sum(nan(a.split()[12]) and nan(b.split()[12]) for a,b in ds),
            'returnTypeCounts':dict(collections.Counter(a.split()[3] for a,b in ds)),'examples':ds[:2]}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('outer',type=Path);p.add_argument('out',type=Path);p.add_argument('mode',choices=('interpreter','tiered','rows'))
    p.add_argument('--java',default='java')
    a=p.parse_args();a.outer=a.outer.resolve();a.out=a.out.resolve()
    data=a.outer.read_bytes();assert sha(data)==OUTER
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None
        kit=z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
    assert sha(kit)==INNER
    java=shutil.which(a.java);assert java
    version=subprocess.run([java,'-version'],capture_output=True,text=True,check=True)
    assert 'version "21.' in version.stderr
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'java-version.txt').write_text(version.stderr)
    env=dict(os.environ)
    for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
    with tempfile.TemporaryDirectory(prefix='stage772-negative-replay-') as name:
        root=Path(name)
        with zipfile.ZipFile(io.BytesIO(kit)) as z:
            for n,d in zip(ORIGINALS,('core.jar','adapter.jar','orig.jar')):
                b=z.read(n);assert sha(b)==ORIGINALS[n];(root/d).write_bytes(b)
        for n in ('tools','classes','contract'):(root/n).mkdir()
        for n in ('Transform772.java','Stage772Permit.java','overlay.py','audit_frozen.py'):
            (root/n).write_bytes((HERE/n).read_bytes())
        cs=HERE.parent/'stage679-integrated-nexuz-test'/'ExactClassComposition.java'
        assert git_blob(cs.read_bytes())=='b808101bf07e753938a69921fcf2b199bf9d9496'
        (root/'ExactClassComposition.java').write_bytes(cs.read_bytes())
        (root/'Contract772.java').write_bytes((HERE/('Contract772-rows.java.txt' if a.mode=='rows' else 'Contract772.java')).read_bytes())
        def run(label,argv,cwd=root):
            q=subprocess.run(argv,cwd=cwd,env=env,capture_output=True,text=True,timeout=240)
            with gzip.open(a.out/(label+'.txt.gz'),'wt',encoding='utf-8') as f:f.write(q.stdout);f.write(q.stderr)
            if q.returncode:raise RuntimeError(f'{label} exit={q.returncode}')
            return q.stdout
        javac=[java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-implicit:none','-sourcepath','']
        run('tools-compile',javac+['-cp','core.jar','-d','tools','ExactClassComposition.java','Transform772.java'])
        run('transform',[java,'-Xverify:all','-cp','tools:core.jar','Transform772','orig.jar','classes'])
        run('helper-compile',javac+['-cp','orig.jar:adapter.jar:core.jar','-d','classes','Stage772Permit.java'])
        run('overlay',[sys.executable,'overlay.py','orig.jar','classes','candidate.jar',str(a.out/'overlay-proof.json')])
        run('inverse-audit',[sys.executable,'audit_frozen.py',str(a.outer),'candidate.jar'])
        run('contract-compile',javac+['-cp','candidate.jar:adapter.jar:core.jar','-d','contract','Contract772.java'])
        base=root/'build772'/'paired-on';addon=base/ADDON;adapter=base/ADAPTER;addon.parent.mkdir(parents=True)
        shutil.copyfile(root/'candidate.jar',addon);shutil.copyfile(root/'adapter.jar',adapter)
        common=[java,'-Xverify:all','-Xmx512m']
        if a.mode=='interpreter':common.append('-Xint')
        if a.mode=='rows':common.append('-Dstage772.contract.rows=true')
        cls='stage772.Contract772'
        def cp(ad,ap):return ':'.join(str(p) for p in (root/'contract',ad,ap,root/'core.jar'))
        orig=[*common,'-cp',cp(root/'orig.jar',root/'adapter.jar'),cls,'baseline',str(root/'orig.jar'),str(root/'adapter.jar')]
        flags=['-Dpnxterra.fixture.stage772.lazyCellCenter=true','-Dpnxterra.fixture.stage772.lazyCellCenterTrace=true']
        logs={'A1':run('A1',orig)}
        logs['OFF']=run('OFF',common+flags+['-cp',cp(addon,adapter),cls,'off',str(addon),str(adapter)],base)
        (base/'.stage772-build-only').write_text('STAGE772-BUILD-ONLY-v1\n'+str(base)+'\n')
        logs['ON']=run('ON',common+flags+['-cp',cp(addon,adapter),cls,'on',str(addon),str(adapter)],base)
        if a.mode!='interpreter':logs['A2']=run('A2',orig)
        bits={k:next(l for l in t.splitlines() if l.startswith('P121_STAGE772_CONTRACT_BITS ')) for k,t in logs.items()}
        for k,t in logs.items():
            traces=[l for l in t.splitlines() if l.startswith('P121_STAGE772_CELL_CENTER ')]
            assert len(traces)==(4 if k=='ON' else 0)
        result={'mode':a.mode,'scope':'isolated local Java21 build-only, no native world','strictRawDigestParity':len(set(bits.values()))==1,'bits':bits,'productionAcceptance':False}
        if a.mode=='rows':
            rows={k:{int(l.split()[1]):l for l in t.splitlines() if l.startswith('ROW ')} for k,t in logs.items()}
            result['rows']={k:{'count':len(d),'finite':sum(l.split()[4]=='finite' for l in d.values()),'sha':sha(('\n'.join(d.values())+'\n').encode())} for k,d in rows.items()}
            result['comparisons']={x+'/'+y:analyze(rows[x],rows[y]) for x,y in [('A1','A2'),('A1','OFF'),('A1','ON'),('OFF','ON')]}
            result['strictRawDigestParity'] &= all(not p['differentRows'] for p in result['comparisons'].values())
        (a.out/'result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        print(json.dumps(result,indent=2,sort_keys=True))
        # Never normalize NaN or waive raw mismatches. Candidate JAR dies with temp dir.
        return 0 if result['strictRawDigestParity'] else 1
if __name__=='__main__':sys.exit(main())
