import sys,zipfile,io,hashlib,json,re
raw=sys.stdin.buffer.read();z=zipfile.ZipFile(io.BytesIO(raw));sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==16507 and sha(raw)=='c71984495f4f34253d1bcfb2858c163ba4988067cd4ad8bf6612e7eb72513f48' and len(z.namelist())==15 and z.testzip() is None
manifest=dict((n,h) for h,n in (l.split() for l in z.read('SHA256SUMS').decode().splitlines()))
assert set(manifest)==set(z.namelist())-{'SHA256SUMS'} and all(sha(z.read(n))==h for n,h in manifest.items())
base=json.loads(z.read('proof/exact779.log').decode().split(' ',1)[1]);overlay=json.loads(z.read('proof/guarded-overlay.log').decode().split(' ',1)[1])
assert base['baselineEntryCount']==overlay['baselineEntryCount']==6339 and not base['nativeRun'] and not overlay['nativeRun']
P='org/powernukkitx/terra/crosschunk/finalize/'
classes={n[8:]:h for n,h in manifest.items() if n.startswith('classes/')}
assert set(classes)=={P+n+'.class' for n in ('OwnerPersistence779','OwnerPersistence779$Sample','OwnerPersistence779$State','OwnerPersistenceGuard779b')}
assert all(overlay['changedOrAdded'][n]==h for n,h in classes.items()) and set(overlay['changedOrAdded'])==set(base['changedOrAdded'])|{P+'OwnerPersistenceGuard779b.class'}
assert {n for n in base['changedOrAdded'] if base['changedOrAdded'][n]!=overlay['changedOrAdded'][n]}=={P+'OwnerPersistence779.class'}
assert all(z.read('classes/'+n)[:8]==b'\xca\xfe\xba\xbe\x00\x00\x00E' for n in classes)
assert z.read('proof/guard-contract.log')==b'P121_STAGE779B_GUARD_CONTRACT valid=2 negative=5 noServerOrLevelStarted=true\n'
assert z.read('proof/off.log')==b'P121_STAGE779_CONTRACT OFF exact no selected sample\n'
assert z.read('proof/source-inverse.log')==b'P121_STAGE779B_SOURCE_INVERSE scheduled guard only, exact\n'
rows=z.read('proof/on.log').decode().splitlines()
pat=re.compile(r'^P121_STAGE779_PERSIST id=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) phaseNs=(\d+(?:,\d+){8}) terminal=(\d+) coordinatorReturn=(\d+) originalReturned=(true|false) valid=(true|false)$')
r=[pat.fullmatch(x) for x in rows[:-1]]
assert len(r)==4 and all(r)
assert [(int(x[1]),int(x[6]),int(x[7]),x[8],x[9]) for x in r]==[(1,8,2,'true','true'),(2,8,1,'true','true'),(3,2,0,'false','true'),(4,0,0,'false','false')]
for x in r:assert sum(map(int,x[5].split(',')))==int(x[4])
print(json.dumps({'artifactSHA':sha(raw),'members':manifest,'base':base,'overlay':overlay,'syntheticRows':rows,'nativeRun':False,'guardContract':z.read('proof/guard-contract.log').decode().strip()},indent=2))
