#!/usr/bin/env python3
"""Stage761 exact Stage735b source derivation: diagnostic only, mirror ON both, physical stopped WAL."""
from pathlib import Path
import hashlib,shutil,subprocess
ROOT=Path("build705")
BASE=Path("recovery-r16/candidates/stage735b-primary-frontier-trail")
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def pinned(p,blob):
    assert subprocess.check_output(["git","hash-object",str(p)],text=True).strip()==blob,p
    return p.read_text()
def derive(s,reps,final):
    for old,new in reps:
        assert s.count(old)==1,old
        s=s.replace(old,new)
    assert sha(s)==final
    return s
p=ROOT/"R16NetworkReadinessProbe.java"
assert sha(p.read_text())=="258a7123aee83562831cd1226bfbd9fc6f72f32e41d09f84d4db0d4f447efb5f","exact unchanged metrics observer"
d=ROOT/"stage761-driver";d.mkdir(exist_ok=False)
s=pinned(BASE/"run.py","72e292510c33f50f7f8a6acc178da0b66497e42d")
RUN_REPS=[
  [
    "'-Dpnxterra.stage712.verifyMirror='+str(ARM=='on').lower(),'-Dpnxterra.stage712.verifyTrace=true',",
    "'-Dpnxterra.stage712.verifyMirror=true','-Dpnxterra.stage712.verifyTrace=true','-Dpnxterra.stage760.earlyEvent=true',"
  ],
  [
    "fixture_core_sha=sha(JAR)",
    "fixture_core_sha=sha(JAR)\nassert fixture_core_sha==os.environ['PNX_STAGE761_FIXTURE_CORE_SHA'], 'exact pinned Stage760 final diagnostic fixture overlay'\nnativeMarker=ROOT/'.pnxterra-stage760-native'\nassert nativeMarker.is_file() and not nativeMarker.is_symlink() and nativeMarker.read_text()=='PNXRTP-STAGE760-NATIVE-v1\\n'+str(ROOT)+'\\n'+CORE_SHA+'\\n'\nassert not (ROOT/'.pnxterra-stage760-build-link').exists() and not JAR.is_symlink() and not JAR.parent.is_symlink() and not (ROOT/'powernukkitx.jar').is_symlink() and not os.path.samefile(JAR,ROOT/'powernukkitx.jar')"
  ],
  [
    "except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)\nlog=text(E/'server.log');",
    "except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)\nstage743WalArchive=None;stage743WalArchiveError=None\ntry:\n    import gzip\n    assert server is not None and server.returncode==0 and wal_error is None\n    assert len(wals)==1 and wals[0].is_file() and not wals[0].is_symlink()\n    with wals[0].open('rb') as f:\n        n=os.fstat(f.fileno()).st_size\n        assert 0<n<=134217728, 'stopped fixture WAL evidence cap'\n        original=hashlib.file_digest(f,'sha256').hexdigest();f.seek(0)\n        out=E/'stage743-stopped-wal.gz'\n        with out.open('xb') as z:\n            with gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0) as g:shutil.copyfileobj(f,g,1024*1024)\n        assert f.tell()==n and os.fstat(f.fileno()).st_size==n\n    stage743WalArchive={'rawSize':n,'rawSha256':original,'gzipSize':out.stat().st_size,'gzipSha256':sha(out)}\nexcept Exception as exc:stage743WalArchiveError=type(exc).__name__+': '+str(exc)\nlog=text(E/'server.log');"
  ],
  [
    "(E/'result.json').write_text(json.dumps(result,indent=2))",
    "result['stage743WalArchive']=stage743WalArchive\nresult['stage743WalArchiveError']=stage743WalArchiveError\nresult['stage761ConfiguredFlags']={'earlyEvent':True,'verifyMirror':True,'nativeLayout':True,'rankOrAuthorityChange':False}\n(E/'result.json').write_text(json.dumps(result,indent=2))"
  ],
  [
    "Stage712 exact verify-only immutable sparse mirror, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release",
    "Stage761 exact Stage760 early accepted event diagnostic only, rank unchanged, sparse verify mirror ON both, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release"
  ]
]
(d/"run.py").write_text(derive(s,RUN_REPS,"777e87e258a3a0ace3a1ee9da2779e9776dcfc2b8323ffd2a484f2f729a69f28"))
s=pinned(BASE/"analyze.py","800e50493b99ebf04c3120cb714f8e14fde3e126")
# No strict motion/hardware/persistence/config/close/cold threshold change.
# Only identical mirror flag expectation and descriptive labels.
STRICT_REPS=[
  [
    "flag=str(mode=='on').lower()",
    "flag='true'"
  ],
  [
    "valid=valid and (bool(positive) if mode=='on' else not rows)",
    "valid=valid and bool(positive)"
  ],
  [
    "actual native hosted loopback synthetic clients, Stage703b adapter plus exact verify-only sparse mirror; identical adapter both arms, local auth+identity only; no phone/Nexuz or release",
    "actual native hosted loopback synthetic clients, exact Stage760 diagnostic only, native rank unchanged; Stage712 verify mirror ON both, local auth+identity only; no phone/Nexuz or release"
  ],
  [
    "Only sparse verify mirror differs; RLE/header/close/full-inline ON both; both use exact adapter overlay",
    "No rank or behavior switch; early event diagnostic, sparse verify mirror, RLE/header/close/full-inline ON both; exact same core/adapter overlay"
  ],
  [
    "(base/'paired-stage735b.json')",
    "(base/'paired-stage761-strict.json')"
  ],
  [
    "P121_STAGE735B_PAIR",
    "P121_STAGE761_STRICT_PAIR"
  ]
]
(d/"strict.py").write_text(derive(s,STRICT_REPS,"1a4cd8d5b517585ad1d88b62803584f3c0fdd18468d6f087d07b47dda76d410b"))
p=BASE/"fixture_config.py";pinned(p,"befaa53cb1a9e20c76391e6935b03d6c0f88da69")
shutil.copyfile(p,d/"fixture_config.py")
print("P121_STAGE761_DERIVE exact original Stage735b client/metrics/config/strict gates; fixed mirror ON, diagnostic ON both, no rank; physical WAL capture post-stop")
