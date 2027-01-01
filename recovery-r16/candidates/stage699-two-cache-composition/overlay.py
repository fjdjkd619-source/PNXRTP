from pathlib import Path
import hashlib,json,sys,zipfile
frozen,localR,localM,rle,memo,candidate,out,pins=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(frozen.read_bytes())=='0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74'
evidence=json.loads(pins.read_text())
assert sha(rle.read_bytes())==evidence['stage688']['seed999']['adapterSHA256']
assert sha(memo.read_bytes())==evidence['stage692']['seed999']['adapterSHA256']
pkg='org/powernukkitx/terra/';outer=pkg+'TerraGenerator.class';terrain=pkg+'TerraGenerator$TerrainStage.class'
addR={pkg+'RleDetachedCache'+s+'.class' for s in ('','$Reader','$Snapshot','$Store')}
addM={pkg+'OriginalColumnMemo'+s+'.class' for s in ('','$Counts','$MemoColumn','$Key','$Group','$Store')}
delta={outer,terrain};new=addR|addM
def index(z):
    assert len(set(z.namelist()))==len(z.namelist())
    return {n:sha(z.read(n)) for n in z.namelist()}
def digest(idx):return sha(''.join(n+'\0'+idx[n]+'\n' for n in sorted(idx)).encode())
with zipfile.ZipFile(frozen) as f,zipfile.ZipFile(rle) as r,zipfile.ZipFile(memo) as m,zipfile.ZipFile(localR) as lr,zipfile.ZipFile(localM) as lm:
    fi,ri,mi=map(index,(f,r,m))
    assert index(lr)==ri and index(lm)==mi,'independently recompiled donor entry drift'
    assert digest(ri)==evidence['stage688']['seed999']['fullEntryDigest']==evidence['stage688']['seed20261228']['fullEntryDigest']
    assert digest(mi)==evidence['stage692']['seed999']['fullEntryDigest']==evidence['stage692']['seed20261228']['fullEntryDigest']
    for n,h in evidence['stage688']['seed999']['pins'].items():assert ri[n]==h,n
    for n,h in evidence['stage692']['seed999']['pins'].items():assert mi[n]==h,n
    assert set(ri)-set(fi)==addR and set(mi)-set(fi)==addM and set(fi)<=set(ri) and set(fi)<=set(mi)
    assert {n for n in fi if ri[n]!=fi[n]}=={outer}
    assert {n for n in fi if mi[n]!=fi[n]}==delta
    assert not addR&addM
    compiled={p.relative_to(candidate).as_posix():p.read_bytes() for p in candidate.rglob('*.class')}
    assert set(compiled)=={n for n in fi if n.startswith(pkg+'TerraGenerator') and n.endswith('.class')}|new
    for n in sorted(new):assert sha(compiled[n])==(ri if n in addR else mi)[n],('compiled helper not exact native donor',n)
    changes={outer:compiled[outer],terrain:m.read(terrain),**{n:r.read(n) for n in addR},**{n:m.read(n) for n in addM}}
    # Only combined outer class is taken from compilation. Deliberate TerrainStage
    # and helpers are taken byte-for-byte from independently executed native donors.
    with zipfile.ZipFile(out,'w') as dst:
        for e in f.infolist():dst.writestr(e,changes[e.filename] if e.filename in delta else f.read(e))
        for n in sorted(new):dst.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as dst:
        di=index(dst);assert set(di)-set(fi)==new and set(fi)<=set(di)
        assert {n for n in fi if fi[n]!=di[n]}==delta
        assert dst.namelist()[:len(f.namelist())]==f.namelist()
        assert di[terrain]==mi[terrain] and all(di[n]==(ri if n in addR else mi)[n] for n in new)
        proof={'sourceAdapter':sha(frozen.read_bytes()),'candidateAdapter':sha(out.read_bytes()),'rleActualDonor':sha(rle.read_bytes()),'columnActualDonor':sha(memo.read_bytes()),'rleFullEntryDigest':digest(ri),'columnFullEntryDigest':digest(mi),'combinedEntryDigest':digest(di),'changed':{n:{'before':fi[n],'after':di[n]} for n in sorted(delta)},'added':{n:di[n] for n in sorted(new)},'originalUntouchedEntryBytesRetained':True,'exactDonorHelpersAndTerrainBytes':True,'defaultOn':False,'runtimeAcceptance':False,'productionAcceptance':False}
(out.parent/'stage699-overlay-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE699_OVERLAY_EXACT',json.dumps(proof,sort_keys=True))
