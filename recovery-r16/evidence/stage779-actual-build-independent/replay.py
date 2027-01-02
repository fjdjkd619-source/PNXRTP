import sys,zipfile,io,hashlib,re,json
raw=sys.stdin.buffer.read();z=zipfile.ZipFile(io.BytesIO(raw));sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==19640 and sha(raw)=='42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e' and len(z.namelist())==13 and z.testzip() is None
manifest=dict((n,h) for h,n in (l.split() for l in z.read('SHA256SUMS').decode().splitlines()))
assert set(manifest)==set(z.namelist())-{'SHA256SUMS'} and all(sha(z.read(n))==h for n,h in manifest.items())
base=json.loads(z.read('proof/baseline.log').decode().split(' ',1)[1]);overlay=json.loads(z.read('proof/overlay.log').decode().split(' ',1)[1])
assert base['baselineEntryCount']==overlay['baselineEntries']==6339 and base['entryInventorySHA']=='16448256b60e0a000f1941f3e3dd7671740b0694c2eff1a9e600da888fe0220e'
assert base['historicalZIP']==overlay['historicalStage776AdapterZipSHA']=='fb7d384c9d706bdf960d8792aab78a67156c56085aac3c9205295f4b14170db4'
assert base['reencodedZIP']==overlay['baselineReencodedZipSHA'] and not base['nativeRun'] and not overlay['nativeRun'] and not overlay['productionAcceptance']
classes={n[8:]:h for n,h in manifest.items() if n.startswith('classes/')}
assert classes==overlay['changed']|overlay['added'] and len(classes)==5
for n in classes:assert z.read('classes/'+n)[:8]==(b'\xca\xfe\xba\xbe\x00\x00\x00E' if n in overlay['added'] else b'\xca\xfe\xba\xbe\x00\x00\x00A')
assert z.read('proof/off.log')==b'P121_STAGE779_CONTRACT OFF exact no selected sample\n'
rows=z.read('proof/on.log').decode().splitlines()
pat=re.compile(r'^P121_STAGE779_PERSIST id=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) phaseNs=(\d+(?:,\d+){8}) terminal=(\d+) coordinatorReturn=(\d+) originalReturned=(true|false) valid=(true|false)$')
r=[pat.fullmatch(x) for x in rows[:-1]]
assert len(r)==4 and all(r)
assert [(int(x[1]),int(x[6]),int(x[7]),x[8],x[9]) for x in r]==[(1,8,2,'true','true'),(2,8,1,'true','true'),(3,2,0,'false','true'),(4,0,0,'false','false')]
for x in r:assert sum(map(int,x[5].split(',')))==int(x[4])
print(json.dumps({'artifactSHA':sha(raw),'members':manifest,'baseline':base,'overlay':overlay,'syntheticRows':rows,'inverseReported':z.read('proof/inverse.log').decode().splitlines(),'nativeRun':False},indent=2))
