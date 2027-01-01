"""One exact Stage680 native manager class delta + helper only. No auth or donor stubs."""
from pathlib import Path
import hashlib,zipfile,runpy,subprocess,sys,json
src,root,out=map(Path,sys.argv[1:])
sha=lambda v:hashlib.sha256(v).hexdigest()
assert sha(src.read_bytes())=='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
helper=Path('recovery-r16/candidates/stage671-nexuz-hardware-kit/overlay-core.py')
assert subprocess.check_output(['git','hash-object',str(helper)],text=True).strip()=='9240e1c7774c8ad4fb0356d880361fd4427fea11'
p='org/powernukkitx/level/generator/'
manager=p+'ChunkGenerationManager.class'
added={p+'ReadyNearLightingReserve'+n+'.class' for n in ('','$Selection','$Submission')}
classes={f.relative_to(root).as_posix():f.read_bytes() for f in root.rglob('*.class')}
assert set(classes)=={manager}|added,classes.keys()
runpy.run_path(str(helper))['overlay'](src,out,classes)
with zipfile.ZipFile(src) as old,zipfile.ZipFile(out) as new:
    a={n:sha(old.read(n)) for n in old.namelist()};b={n:sha(new.read(n)) for n in new.namelist()}
    assert len(a)==len(old.namelist()) and len(b)==len(new.namelist())
    assert set(b)-set(a)==added and set(a)<=set(b)
    assert {n for n in a if a[n]!=b[n]}=={manager}
    assert a[manager]=='af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35'
    print('P121_STAGE691_EXACT_CORE',json.dumps({'changed':manager,'added':sorted(added),'old':a[manager],'new':b[manager],
        'unchanged':len(a)-1,'coreSha':sha(out.read_bytes()),'runtimeAcceptance':False}))
