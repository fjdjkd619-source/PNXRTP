import sys,pathlib,zipfile,hashlib,json
base,cls,out=map(pathlib.Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
P='org/powernukkitx/terra/crosschunk/finalize/'
name=P+'OwnerPersistenceGuard779b.class';new=cls.read_bytes()
pins={P+'ChunkFinalizationCoordinator.class':'343d8bb53572f4f8ec74726617eb6fe6028178747b5fa6709a0fd310d3374bac',P+'PnxCrossChunkFinalizer.class':'ecd0ed4964ec8fdacdbbda6cd07de7a706c5c11573080c8cae3ee9bc3d7d2ca5',P+'OwnerPersistence779.class':'aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f',P+'OwnerPersistence779$State.class':'0bdbe152e9b317e4174e2c5e85a975a33c0845e5ede1ac5747ff3ae85d53cdea',P+'OwnerPersistence779$Sample.class':'7ec536f76f9901dbdc2294c2af4d47ccdca4657c0b52134a840529c162baafeb',name:'fba0435a2128984c9b4c8452bb5b134074cfdf962fa4b1fe9ba297d66c8c7bd2'}
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'w') as b:
 assert len(a.namelist())==len(set(a.namelist()))==6343 and a.testzip() is None
 assert all(h(a.read(n))==d for n,d in pins.items())
 assert new[:8]==b'\xca\xfe\xba\xbe\x00\x00\x00E'
 for e in a.infolist():b.writestr(e,new if e.filename==name else a.read(e))
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
 assert a.namelist()==b.namelist() and b.testzip() is None and [n for n in a.namelist() if a.read(n)!=b.read(n)]==[name]
 assert b.read(name)==new
 print('P121_STAGE780B_ADAPTER_EXACT '+json.dumps({'oldReencodedSHA':h(base.read_bytes()),'newSHA':h(out.read_bytes()),'changedOnly':name,'newGuardSHA':h(new),'entryCount':len(b.namelist()),'nativeRun':False},sort_keys=True))
