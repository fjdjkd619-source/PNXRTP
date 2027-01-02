import pathlib,sys,zipfile,hashlib
base,archive,classes,out=map(pathlib.Path,sys.argv[1:])
h=lambda x:hashlib.sha256(x).hexdigest()
raw=archive.read_bytes();assert h(raw)=='42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e'
P='org/powernukkitx/terra/crosschunk/finalize/'
orig={P+'ChunkFinalizationCoordinator.class':'343d8bb53572f4f8ec74726617eb6fe6028178747b5fa6709a0fd310d3374bac',P+'PnxCrossChunkFinalizer.class':'ecd0ed4964ec8fdacdbbda6cd07de7a706c5c11573080c8cae3ee9bc3d7d2ca5',P+'OwnerPersistence779.class':'237ea9ec0e9a01141c88b77f3a74cf4d0b0cff6fe48d31ac0192efbf7248e7a5',P+'OwnerPersistence779$State.class':'0bdbe152e9b317e4174e2c5e85a975a33c0845e5ede1ac5747ff3ae85d53cdea',P+'OwnerPersistence779$Sample.class':'7ec536f76f9901dbdc2294c2af4d47ccdca4657c0b52134a840529c162baafeb'}
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==13 and z.testzip() is None
 manifest=dict((n,d) for d,n in (l.split() for l in z.read('SHA256SUMS').decode().splitlines()))
 assert set(manifest)==set(z.namelist())-{'SHA256SUMS'} and all(h(z.read(n))==d for n,d in manifest.items())
 changes={n:z.read('classes/'+n) for n in orig};assert {n:h(b) for n,b in changes.items()}==orig
with zipfile.ZipFile(base) as z:
 inv={n:h(z.read(n)) for n in z.namelist()};import json
 assert len(inv)==len(z.namelist())==6339 and h(json.dumps(inv,sort_keys=True,separators=(',',':')).encode())=='16448256b60e0a000f1941f3e3dd7671740b0694c2eff1a9e600da888fe0220e'
 if classes.name!='noop':
  patch={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
  assert set(patch)=={P+'OwnerPersistence779.class',P+'OwnerPersistence779$State.class',P+'OwnerPersistence779$Sample.class',P+'OwnerPersistenceGuard779b.class'}
  assert all(h(patch[P+'OwnerPersistence779$'+n+'.class'])==orig[P+'OwnerPersistence779$'+n+'.class'] for n in ('State','Sample'))
  changes.update(patch)
 with zipfile.ZipFile(out,'w') as dest:
  for e in z.infolist():dest.writestr(e,changes[e.filename] if e.filename in changes else z.read(e))
  for n in sorted(set(changes)-set(inv)):dest.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out) as dest:
 assert dest.testzip() is None and len(dest.namelist())==len(set(dest.namelist()))
 assert {n for n in inv if z.read(n)!=dest.read(n)}=={P+'ChunkFinalizationCoordinator.class',P+'PnxCrossChunkFinalizer.class'}
 assert set(dest.namelist())-set(inv)==set(changes)-set(inv)
 assert all(dest.read(n)==b for n,b in changes.items())
 print('P121_STAGE779B_ADAPTER_EXACT',json.dumps({'baselineEntryCount':len(inv),'outputSHA':h(out.read_bytes()),'changedOrAdded':{n:h(b) for n,b in changes.items()},'nativeRun':False},sort_keys=True))
