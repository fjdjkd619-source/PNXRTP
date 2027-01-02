#!/usr/bin/env python3
"""Stage751 exact Stage735b source derivation: rank property toggle only, mirror ON both, post-stop physical WAL evidence."""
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
p=ROOT/"R16NetworkReadinessProbe.java"
assert sha(p.read_text())=="258a7123aee83562831cd1226bfbd9fc6f72f32e41d09f84d4db0d4f447efb5f","exact unchanged metrics observer"
d=ROOT/"stage751-driver";d.mkdir(exist_ok=False)
s=pinned(BASE/"run.py","72e292510c33f50f7f8a6acc178da0b66497e42d")
for old,new in [["'-Dpnxterra.stage712.verifyMirror='+str(ARM=='on').lower(),'-Dpnxterra.stage712.verifyTrace=true',","'-Dpnxterra.stage712.verifyMirror=true','-Dpnxterra.stage712.verifyTrace=true',\n            '-Dpnxterra.stage749.anchorRank='+str(ARM=='on').lower(),'-Dpnxterra.stage749.anchorRankTrace=true',"],["fixture_core_sha=sha(JAR)","fixture_core_sha=sha(JAR)\nassert fixture_core_sha==os.environ['PNX_STAGE751_FIXTURE_CORE_SHA'], 'exact pinned Stage749 fixture overlay'"],["except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)\nlog=text(E/'server.log');","except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)\nstage743WalArchive=None;stage743WalArchiveError=None\ntry:\n    import gzip\n    assert server is not None and server.returncode==0 and wal_error is None\n    assert len(wals)==1 and wals[0].is_file() and not wals[0].is_symlink()\n    with wals[0].open('rb') as f:\n        n=os.fstat(f.fileno()).st_size\n        assert 0<n<=134217728, 'stopped fixture WAL evidence cap'\n        original=hashlib.file_digest(f,'sha256').hexdigest();f.seek(0)\n        out=E/'stage743-stopped-wal.gz'\n        with out.open('xb') as z:\n            with gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0) as g:shutil.copyfileobj(f,g,1024*1024)\n        assert f.tell()==n and os.fstat(f.fileno()).st_size==n\n    stage743WalArchive={'rawSize':n,'rawSha256':original,'gzipSize':out.stat().st_size,'gzipSha256':sha(out)}\nexcept Exception as exc:stage743WalArchiveError=type(exc).__name__+': '+str(exc)\nlog=text(E/'server.log');"],["(E/'result.json').write_text(json.dumps(result,indent=2))","result['stage743WalArchive']=stage743WalArchive\nresult['stage743WalArchiveError']=stage743WalArchiveError\nresult['stage751ConfiguredFlags']={'anchorRank':ARM=='on','anchorRankTrace':True,'verifyMirror':True}\n(E/'result.json').write_text(json.dumps(result,indent=2))"],["Stage712 exact verify-only immutable sparse mirror, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release","Stage751 exact Stage749 anchor existing-slot rank only; sparse verify mirror ON both, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release"]]:
    s=once(s,old,new)
assert sha(s)=="e52e64db58992071845188c6de2fee50fe5283c5d6017efd211179a700ceb0ee"
(d/"run.py").write_text(s)
s=pinned(BASE/"analyze.py","800e50493b99ebf04c3120cb714f8e14fde3e126")
# No change to strict motion, hardware, persistence, config, close or cold thresholds.
# Only both-always-ON mirror mode/positive expected and descriptive report labels.
for old,new in [["flag=str(mode=='on').lower()","flag='true'"],["valid=valid and (bool(positive) if mode=='on' else not rows)","valid=valid and bool(positive)"],["actual native hosted loopback synthetic clients, Stage703b adapter plus exact verify-only sparse mirror; identical adapter both arms, local auth+identity only; no phone/Nexuz or release","actual native hosted loopback synthetic clients, exact Stage749 existing-slot rank switch only; Stage712 verify mirror ON both, local auth+identity only; no phone/Nexuz or release"],["Only sparse verify mirror differs; RLE/header/close/full-inline ON both; both use exact adapter overlay","Only Stage749 rank differs; sparse verify mirror, RLE/header/close/full-inline ON both; both use exact same core/adapter overlay"],["(base/'paired-stage735b.json')","(base/'paired-stage751-strict.json')"],["P121_STAGE735B_PAIR","P121_STAGE751_STRICT_PAIR"]]:
    s=once(s,old,new)
assert sha(s)=="df7615d4fb511ca22b3be8f709b4415bd26998958c3e9330fe8dd89f605db980"
(d/"strict.py").write_text(s)
p=BASE/"fixture_config.py";pinned(p,"befaa53cb1a9e20c76391e6935b03d6c0f88da69")
shutil.copyfile(p,d/"fixture_config.py")
print("P121_STAGE751_DERIVE exact original Stage735b client/metrics/config/strict gates; fixed sparse mirror ON, one rank flag differs; physical WAL capture post-stop")
