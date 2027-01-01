"""Fixture-only stopped state proof and exact root pnx bytes restoration.
No world/DB/journal/policy/engine writes or symlink traversal."""
import hashlib,json,pathlib
def sha(p):
    p=pathlib.Path(p)
    assert p.is_file() and not p.is_symlink(),p
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def snapshot(root):
    root=pathlib.Path(root)
    rows={}
    for rel in ('worlds/world','plugins/PNX-Terra/journal'):
        start=root/rel
        assert start.is_dir() and not start.is_symlink(),start
        rows[rel]={'kind':'dir'}
        for p in sorted(start.rglob('*')):
            assert not p.is_symlink(),p
            path=p.relative_to(root).as_posix()
            if p.is_dir():rows[path]={'kind':'dir'}
            else:rows[path]={'kind':'file','size':p.stat().st_size,'sha256':sha(p)}
    for rel in ('server.properties','plugins/PNX-Terra/config.yml'):
        p=root/rel;rows[rel]={'kind':'file','size':p.stat().st_size,'sha256':sha(p)}
    return rows
def canonical(rows):
    return (json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n').encode()
def checkpoint(root,e):
    raw=canonical(snapshot(root));p=e/'stopped-world-inputs.json';assert not p.exists();p.write_bytes(raw)
    return {'stoppedStateSha256':sha(p),'entries':len(json.loads(raw)),'postPnxSha256':sha(root/'pnx.yml'),'prebootPnxSha256':sha(e/'preboot-pnx.yml')}
def restore(root,e,arm):
    fresh=e.parent/arm
    f=json.loads((fresh/'result.json').read_text())
    assert f['cold'] is False and f['arm']==arm and f['state']=='CLIENT_MOTION_COMPLETE' and not f['error'] and f['serverExit']==0 and not f['durableError'] and not f['rawError'] and not f['walError']
    assert f['policyBefore']==f['policyAfter'] and f['policyAfter']
    assert (fresh/'driver-exit.txt').read_text().strip()=='0'
    q=f['checkpointProof'];p=fresh/'stopped-world-inputs.json';original=fresh/'preboot-pnx.yml'
    assert sha(p)==q['stoppedStateSha256'] and sha(original)==q['prebootPnxSha256']
    before=canonical(snapshot(root));assert before==p.read_bytes()
    target=root/'pnx.yml';assert sha(target)==q['postPnxSha256']
    # Preserve exact original fixture bytes outside the world. The only modified input is local root pnx.yml.
    old=original.read_bytes();assert b'  ip: 127.0.0.1\n' in old and b'    signalingMode: builtin\n' in old and b'    stun-servers: []\n' in old and b'    ice-servers: []\n' in old and b'    advertise-addresses: ["127.0.0.1"]\n' in old
    (e/'preboot-pnx.yml').write_bytes(old)
    # Refuse non-regular/symlink already checked by sha(target), and no world path is written.
    target.write_bytes(old);after=canonical(snapshot(root));assert target.read_bytes()==old and after==before
    return {'freshStoppedStateSha256':q['stoppedStateSha256'],'actualBeforeRestoreSha256':hashlib.sha256(before).hexdigest(),'actualAfterRestoreSha256':hashlib.sha256(after).hexdigest(),'beforePnxSha256':q['postPnxSha256'],'restoredPnxSha256':sha(target),'freshPrebootPnxSha256':q['prebootPnxSha256'],'entries':q['entries'],'onlyRootPnxRestored':True}
