"""Stage744 exact diagnostic addon plus independently pinned one-tree certificate.
No production selection, only isolated fixtures. Base sparse overlay (when supplied) remains intact."""
import copy,hashlib,json,pathlib,zipfile,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
original,classes,oldcert,identity,base,out=map(pathlib.Path,sys.argv[1:])
out.mkdir(exist_ok=True)
assert sha(original.read_bytes())=='8b99c0ed889fee1156603e5911553a94acca14ed7c01813e5722b33969a34dc6'
assert sha(oldcert.read_bytes())=='b0e6825f951df989e13286a9774e68c350f729fea2d29a6a6d98f94de9e61dfc'
assert sha(identity.read_bytes())=='e852d8c9f347faa9e152dc60d8e405e75f822008fc966853274a9d68122e39bb'
P='com/dfsek/terra/addons/biome/extrusion/BiomeExtrusionProvider.class'
H='com/dfsek/terra/addons/biome/extrusion/RangeEnvelope744'
pins={P:'dda50e2c646c3dcdf1c32b869255798015cf79750e134d7d4c8f51a72f2ab5db',
      H+'.class':'c2a68439f3ed27ccd432ab0e1e45511ea4acd3fec84098bc2e60607893d5c503',
      H+'$State.class':'592d857fc42d49282530d216c267024063243a03f754524d61dd0f1ac0e294fe',
      H+'$Sample.class':'128ec067c339b60b349e7e26dcbbecd8d18e6cc31e0949eae3b033358318b7d7'}
rep={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
assert set(rep)==set(pins) and all(sha(rep[n])==h for n,h in pins.items())
addon=out/'addon744.jar';adapter=out/'adapter744.jar'
with zipfile.ZipFile(original) as a:
    old=set(a.namelist());assert len(old)==len(a.namelist()) and a.testzip() is None
    assert sha(a.read(P))=='45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63'
    assert set(rep)&old=={P}
    with zipfile.ZipFile(addon,'x') as q:
        for n in sorted(old|set(rep)):
            i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_STORED
            q.writestr(i,rep[n] if n in rep else a.read(n))
    with zipfile.ZipFile(addon) as q:
        assert q.testzip() is None and set(q.namelist())==old|set(rep)
        assert {n for n in old if a.read(n)!=q.read(n)}=={P}
        assert all(q.read(n)==b for n,b in rep.items())
addonSha=sha(addon.read_bytes())
assert addonSha=='112e1e4b569ba473a673739c5e01aff893047398741d5eddc8c5944eebf18eec' and addon.stat().st_size==55338
proof=json.loads(identity.read_text())
assert len(proof['oldFiles'])==37 and not proof['productionAcceptance']
name='Terra-biome-provider-extrusion-1.0.0-BETA+016961c19-all.jar'
agg=lambda d:sha(b''.join(k.encode()+b'\0'+bytes.fromhex(v) for k,v in sorted(d.items())))
assert proof['oldFiles'][name]=='8b99c0ed889fee1156603e5911553a94acca14ed7c01813e5722b33969a34dc6'
assert agg(proof['oldFiles'])=='2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e'
tree=agg(proof['oldFiles']|{name:addonSha})
repacked=agg(proof['oldFiles']|{name:sha(addon.read_bytes()+b'\0')})
assert tree=='7fc896884cd7245282ee4aa64e32bf6f965e8d9cf1fe99bde29c474a36afdea2'
assert repacked=='eb05adb47c8ba77993a36bb8dc488a22f0eea9ccf96ab0f5f1c85306afd542e4'
C='org/powernukkitx/terra/crosschunk/bounds/P121ReachCertificate.class'
I='org/powernukkitx/terra/crosschunk/bounds/Stage724bAddonIdentity.class'
previous='d891f7cfab51febc3d45531dd4f5884f5d6293c94d30663a3378c747a01be04b'
with zipfile.ZipFile(oldcert) as z:
    cert=z.read(C);oldId=z.read(I)
    assert sha(cert)=='0701570af6523702f03fc464a7b662e1fa6fa3e022e6c954af1ed1bc9d422518'
    assert sha(oldId)=='38711c23575812cfa8a3bfa54a7a576d8616533e0b0a54cdd9916bda2fba44ba'
    assert oldId.count(previous.encode())==1 and tree.encode() not in oldId
    newId=oldId.replace(previous.encode(),tree.encode())
    assert newId.replace(tree.encode(),previous.encode())==oldId
    assert sha(newId)=='d4ee0045285ca5439561ba5e8a10b301dc37fabb10449ed5f81d66b8557380d2'
with zipfile.ZipFile(base) as b:
    old=set(b.namelist());assert len(old)==len(b.namelist()) and b.testzip() is None
    assert sha(b.read(C))=='1d9394a6e269b7df9380aaa1143a03eb4e34fc7869dd5a9a20f6252c6a53adfa'
    assert I not in old
    # Stage735 sparse candidate is checked by its exact original workflow before composition.
    # Local contract may use frozen adapter directly; native workflow requires all three sparse classes.
    sparse='org/powernukkitx/terra/crosschunk/bounds/'
    if sparse+'SparseVerifyMirror712.class' in old:
        for n,h in {sparse+'P121SparseReach.class':'181e10b7c5f3990fe1783d37e9fbacf2e3497b3a0779dab948b230c43f9881ce',
                    sparse+'SparseVerifyMirror712.class':'bb3a80abd886a7e90a5ad50bfc94e9cf7aa5654151c1388d9bdf146b89091fc1',
                    sparse+'SparseVerifyMirror712$Entry.class':'59fc8cedc7b3d7f8b322fce9259a9ce9d3778af7c55d1c807cb1117056215ee3'}.items():assert sha(b.read(n))==h
    else:assert sha(base.read_bytes())=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
    with zipfile.ZipFile(adapter,'x') as q:
        for i in b.infolist():q.writestr(copy.copy(i),cert if i.filename==C else b.read(i))
        i=zipfile.ZipInfo(I,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_STORED;q.writestr(i,newId)
    with zipfile.ZipFile(adapter) as q:
        assert q.testzip() is None and set(q.namelist())==old|{I}
        assert {n for n in old if b.read(n)!=q.read(n)}=={C}
        assert q.read(C)==cert and q.read(I)==newId
report={'scope':'exact diagnostic-only addon, certificate old or single new tree, fixture-only; no acceptance',
        'addonSha':addonSha,'addonBytes':addon.stat().st_size,'baseAdapterSha':sha(base.read_bytes()),'adapterSha':sha(adapter.read_bytes()),'oldTree':proof['oldAddonTree'],'newTree':tree,'repackedTree':repacked,'helperSha':sha(newId),'certSha':sha(cert),'oldFiles':proof['oldFiles'],'newFiles':proof['oldFiles']|{name:addonSha},'candidateClasses':pins,'productionAcceptance':False}
(out/'stage744-build-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE744_EXACT_OVERLAY '+json.dumps({k:v for k,v in report.items() if not isinstance(v,dict)},sort_keys=True))
