from pathlib import Path
import hashlib,sys,zipfile,json
base,over,dest=map(Path,sys.argv[1:4]); mode=sys.argv[4]
def digest(b):return hashlib.sha256(b).hexdigest()
changes={p.relative_to(over).as_posix():p.read_bytes() for p in over.rglob('*.class')}
p='org/powernukkitx/'
trace=p+'NexuzActorLifecycleTrace.class'; helper=p+'level/ActorViewCleanup.class'
native={p+'Player.class'}|({p+'level/PlayerChunkManager.class'} if mode=='on' else set())
if mode in ('on','off'):assert set(changes)==native|{trace,helper},set(changes)
else:
 assert mode=='auth-fixture' and all(n.startswith(p+'network/process/handler/LoginHandler') or n.startswith(p+'network/process/auth/OfflineSelfSignedChain') for n in changes)
 assert p+'network/process/handler/LoginHandler.class' in changes and all(n.endswith('.class') for n in changes)
with zipfile.ZipFile(base) as z,zipfile.ZipFile(dest,'w') as w:
 assert len(z.namelist())==len(set(z.namelist()))
 expected=set(changes);existing=expected&set(z.namelist());added=expected-existing
 if mode in ('on','off'):assert existing==native and added=={trace,helper}
 for e in z.infolist():w.writestr(e,changes.pop(e.filename,z.read(e)))
 for n,b in changes.items():w.writestr(n,b,compress_type=zipfile.ZIP_DEFLATED)
def inventory(path):
 with zipfile.ZipFile(path) as z:
  assert len(z.namelist())==len(set(z.namelist()))
  return {n:digest(z.read(n)) for n in z.namelist()}
a,b=inventory(base),inventory(dest)
assert not set(a)-set(b) and set(b)-set(a)==added
actual={n for n in a if a[n]!=b[n]}
if mode in ('on','off'):assert actual==existing
else:assert actual<=existing and p+'network/process/handler/LoginHandler.class' in actual
print('P121_STAGE684_ZIP',json.dumps({'mode':mode,'changed':{n:[a[n],b[n]]for n in sorted(existing)},'added':{n:b[n]for n in sorted(added)},'unchanged':len(a)-len(existing)},sort_keys=True))
