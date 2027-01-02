#!/usr/bin/env python3
"""Overlay independently verified Stage740 classes ONLY into the local fixture engine.
Frozen Stage703 root is never rewritten. No installation or runtime network changes.
"""
import copy,hashlib,io,pathlib,sys,zipfile
CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
ART='ce9ee38612aeba9ad3c192a6c98fc7192945e2f7b83aafbbdc42746386742b65'
PREFIX='org/powernukkitx/level/'
BEFORE={
 PREFIX+'Level.class':'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',
 PREFIX+'Level$ColdGenerationReservation.class':'a43191fc8147b5af611e0a76a32552879fa192e057808dff19ccc07547d56e10',
 PREFIX+'Level$ColdNativeEnvelopeReservation.class':'f6fb234f2fadba77ca8026c524f6f614793ca581b57ee6102ff0052ed4870b47'}
AFTER={
 PREFIX+'Level.class':'b2be4048fb7bf2ef39494ce82cfbed426dd12ec8567b3652c6993cc5bb3f9559',
 PREFIX+'Level$ColdGenerationReservation.class':'55fc37452725f9bb16af6ccb231f303abcc25a846b68aaa0c0f2b5e45ca3b4fd',
 PREFIX+'Level$ColdNativeEnvelopeReservation.class':'a185fb41f65cf1554b3344e03c060f3d454cdaabeed73b6886d295dc400220b2',
 PREFIX+'Stage740PrivateAccessFlag.class':'52830e875c00a1a882069d9998491e8f5b2d017ddc26235f784f61b6c5ed980e'}
def sh(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def allowed(n):
    p='org/powernukkitx/'
    return n in (p+'Player.class',p+'Server.class',p+'OfflinePlayerUuid.class') or n.startswith((p+'network/process/handler/LoginHandler',p+'network/process/auth/OfflineSelfSignedChain'))
assert len(sys.argv)==5
root,base,artifact,out=map(pathlib.Path,sys.argv[1:])
assert sha(root)==CORE and sha(artifact)==ART and not out.exists() and out.name=='fixture-core.jar'
with zipfile.ZipFile(artifact) as z:
    assert z.testzip() is None
    d={n:z.read('stage740-classes/candidate/'+n) for n in AFTER}
    assert all(sh(b)==AFTER[n] for n,b in d.items())
    paths=[n.removeprefix('stage740-classes/candidate/') for n in z.namelist() if n.startswith('stage740-classes/candidate/')]
    assert len(paths)==len(set(paths)) and set(paths)==set(AFTER)
with zipfile.ZipFile(root) as r,zipfile.ZipFile(base) as b:
    nr,nb=set(r.namelist()),set(b.namelist())
    assert len(nr)==len(r.namelist()) and len(nb)==len(b.namelist()) and nr<=nb
    layout={n for n in nr if sh(r.read(n))!=sh(b.read(n))}
    assert all(allowed(n) for n in layout|nb-nr)
    assert all(sh(r.read(n))==sh(b.read(n))==h for n,h in BEFORE.items())
    assert not (set(AFTER)-set(BEFORE))&nb
    with zipfile.ZipFile(out,'x') as q:
        for i in b.infolist():q.writestr(copy.copy(i),d[i.filename] if i.filename in BEFORE else b.read(i.filename))
        for n in sorted(set(AFTER)-set(BEFORE)):
            i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;q.writestr(i,d[n])
    with zipfile.ZipFile(out) as q:
        assert q.testzip() is None
        nc=set(q.namelist());assert len(nc)==len(q.namelist()) and nb<=nc and nc-nb==set(AFTER)-set(BEFORE)
        assert {n for n in nb if sh(b.read(n))!=sh(q.read(n))}==set(BEFORE)
        assert all(sh(q.read(n))==h for n,h in AFTER.items())
        print('P121_STAGE741_EXACT_ENGINE_OVERLAY root='+sha(root)+' previousLocal='+sha(base)+' candidateLocal='+sha(out)+' retained='+str(len(nb)-len(BEFORE)))
