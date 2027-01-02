#!/usr/bin/env python3
"""Verify actual per-run raw images against Stage773b and run exact independent semantic gate."""
import hashlib,json,pathlib,subprocess,sys,zipfile
capture,pinsfile,comparator,priorfile,out=map(pathlib.Path,sys.argv[1:])
h=lambda x:hashlib.sha256(x).hexdigest()
pins=json.loads(pinsfile.read_text())
manifest=json.loads((capture/'capture.json').read_text())
actual={k:v['classSHA'] for k,v in manifest.items() if isinstance(v,dict)}
assert actual==pins and len(pins)==47 and sum(k.startswith('old/') for k in pins)==22
paths={}
for k,v in pins.items():
    label,n=k.split('/',1);p=capture/label/'classes'/n
    assert p.is_file() and not p.is_symlink() and h(p.read_bytes())==v
    paths[p]=v
assert {p for p in capture.rglob('*.class')}==set(paths)
archive=out/'raw-capture.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(capture.rglob('*')):
        assert not p.is_symlink()
        if p.is_file():z.write(p,'proof/raw-capture/'+p.relative_to(capture).as_posix())
r=subprocess.run([sys.executable,str(comparator),str(archive)],capture_output=True,text=True)
(out/'rawcomp-report.json').write_text(r.stdout);(out/'rawcomp-stderr.txt').write_text(r.stderr)
print(r.stdout,end='');print(r.stderr,end='',file=sys.stderr)
assert r.returncode==0,'actual per-run semantic proof red'
report=json.loads(r.stdout);prior=json.loads(priorfile.read_text())
for k in ('selectedClasses','sameMethods','allowedChangedMethods','unallowed','validateChainExact','validateChainRelocation','nativeRun','selected'):
    assert report[k]==prior[k],k
actualCounts={n:{'same':len(v['same']),'changed':len(v['changed']),'allowedChanged':v['changed'],'relocated':len(v['unchangedRelocationDetails'])} for n,v in report['classes'].items()}
assert actualCounts==prior['classCounts']
assert report['validateChainExact'] and not report['unallowed'] and report['sameMethods']==142 and report['allowedChangedMethods']==13 and report['selectedClasses']==17
print('P121_STAGE773C_EXACT_RAW_GATE classes=17 unchangedMethods=142 allowedChanged=13 unallowed=0 oldAndNewClassPins=47 nativeRunBeforeGate=false')
