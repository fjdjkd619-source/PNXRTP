#!/usr/bin/env python3
"""Read-only Stage743 sampler derivation; no client or core/adapter changes."""
from pathlib import Path
import hashlib,shutil,subprocess
ROOT=Path("build705")
BASE=Path("recovery-r16/candidates/stage735b-primary-frontier-trail")
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def pinned(p,blob):
    assert subprocess.check_output(["git","hash-object",str(p)],text=True).strip()==blob,p
    return p.read_text()
def once(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
p=ROOT/"R16NetworkReadinessProbe.java";s=p.read_text()
assert sha(s)=="258a7123aee83562831cd1226bfbd9fc6f72f32e41d09f84d4db0d4f447efb5f"
s=once(s," private int samples;"," private int samples;\n private final Stage743BarrierProbe blockerProbe=new Stage743BarrierProbe();")
line='   System.out.printf(Locale.ROOT,"P121_NEAR_SAMPLE center=%d,%d ready=%d sent=%d demand=%d holes=%s%n",cx,cz,nearReady,nearSent,nearDemand,holes);'
s=once(s,line,line+"\n   blockerProbe.sample(p,level,cx,cz,holes);")
assert sha(s)=="9b73bec19dea49174a37b79e0b2f59f33ad3909bea35407c224724c4da0df751"
p.write_text(s)
s=pinned(BASE/"run.py","72e292510c33f50f7f8a6acc178da0b66497e42d")
line="'-Dpnxterra.fixture.computeWorkers=2','-jar',str(JAR),'--disable-ansi'],"
s=once(s,line,"'-Dpnxterra.stage743.blockers=true',"+line)
# Exact stopped native WAL bytes, independently recoverable from the CI artifact.
# This is post-stop only, never on a timed server or client path.
s=once(s,'''except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)
log=text(E/'server.log');''',
'''except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)
stage743WalArchive=None;stage743WalArchiveError=None
try:
    import gzip
    assert server is not None and server.returncode==0 and wal_error is None
    assert len(wals)==1 and wals[0].is_file() and not wals[0].is_symlink()
    with wals[0].open('rb') as f:
        n=os.fstat(f.fileno()).st_size
        assert 0<n<=134217728, 'stopped fixture WAL evidence cap'
        original=hashlib.file_digest(f,'sha256').hexdigest();f.seek(0)
        out=E/'stage743-stopped-wal.gz'
        with out.open('xb') as z:
            with gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0) as g:shutil.copyfileobj(f,g,1024*1024)
        assert f.tell()==n and os.fstat(f.fileno()).st_size==n
    stage743WalArchive={'rawSize':n,'rawSha256':original,'gzipSize':out.stat().st_size,'gzipSha256':sha(out)}
except Exception as exc:stage743WalArchiveError=type(exc).__name__+': '+str(exc)
log=text(E/'server.log');''')
s=once(s,'''(E/'result.json').write_text(json.dumps(result,indent=2))''',
'''result['stage743WalArchive']=stage743WalArchive
result['stage743WalArchiveError']=stage743WalArchiveError
(E/'result.json').write_text(json.dumps(result,indent=2))''')
assert sha(s)=="88765c7dc7057610e0e44b05718ac678bcb668431efdf294758faadae389fcc2"
d=ROOT/"stage743-driver";d.mkdir(exist_ok=False);(d/"run.py").write_text(s)
p=BASE/"fixture_config.py";pinned(p,"befaa53cb1a9e20c76391e6935b03d6c0f88da69")
shutil.copyfile(p,d/"fixture_config.py")
print("P121_STAGE743_DERIVE exact original Stage735b client/driver/fixture gates, only bounded passive observer and explicit opt-in flag")
