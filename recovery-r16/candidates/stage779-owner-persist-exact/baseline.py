import hashlib,sys,zipfile,json,pathlib
a,b,actual=map(pathlib.Path,sys.argv[1:]);sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(a.read_bytes())=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
assert sha(actual.read_bytes())=='c516e36e0dcb356373188aa964d389a5adc9499adf56c6ce460c37506680bc06'
P='org/powernukkitx/terra/crosschunk/bounds/'
pins={P+'P121SparseReach.class':'181e10b7c5f3990fe1783d37e9fbacf2e3497b3a0779dab948b230c43f9881ce',P+'SparseVerifyMirror712.class':'bb3a80abd886a7e90a5ad50bfc94e9cf7aa5654151c1388d9bdf146b89091fc1',P+'SparseVerifyMirror712$Entry.class':'59fc8cedc7b3d7f8b322fce9259a9ce9d3778af7c55d1c807cb1117056215ee3'}
hist='fb7d384c9d706bdf960d8792aab78a67156c56085aac3c9205295f4b14170db4'
with zipfile.ZipFile(actual) as z:
 assert len(z.namelist())==173 and z.testzip() is None
 assert z.read('build705/712-adapter-sha.txt').decode().strip()==hist
 assert all(json.loads(z.read('pair-evidence/'+m+'/result.json'))['adapterSha']==hist for m in ['off','on','off-cold','on-cold'])
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b) as new:
 assert old.testzip() is None and new.testzip() is None
 names=set(old.namelist());nn=set(new.namelist());assert len(names)==len(old.namelist()) and len(nn)==len(new.namelist())
 assert nn-names==set(pins)-names and names<=nn
 assert {n for n in names if old.read(n)!=new.read(n)}=={P+'P121SparseReach.class'}
 assert all(sha(new.read(n))==h for n,h in pins.items())
 # Historical Stage776 workflow applied this exact Stage712 entry overlay to the above pinned original adapter.
 # Its ZIP timestamps may differ; compare entry payloads, never pretend regenerated container SHA is same.
 exact={n:sha(new.read(n)) for n in nn}
 print('P121_STAGE779_EXACT_BASELINE '+json.dumps({'baselineEntryCount':len(nn),'entryInventorySHA':sha(json.dumps(exact,sort_keys=True,separators=(',',':')).encode()),'historicalZIP':hist,'reencodedZIP':sha(b.read_bytes()),'stage712Pins':pins,'nativeRun':False},sort_keys=True))
