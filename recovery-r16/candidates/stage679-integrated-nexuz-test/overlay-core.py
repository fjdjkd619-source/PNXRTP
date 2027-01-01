"""Compose exact independently constructed Stage674+677 core classes, after certified Stage675 manager overlay."""
from pathlib import Path
import hashlib,json,zipfile,runpy,subprocess
P=Path('recovery-r16/candidates/stage671-nexuz-hardware-kit/overlay-core.py')
assert subprocess.check_output(['git','hash-object',str(P)],text=True).strip()=='9240e1c7774c8ad4fb0356d880361fd4427fea11'
overlay=runpy.run_path(str(P))['overlay']
root=Path('build-candidate')
jar=root/'production-candidate-core.jar'
old=root/'stage679-baseline-core.jar'  # before Stage675, exact registry-patched Stage671b
target=root/'stage679-composed-core.jar'
pfx='org/powernukkitx/'
player=pfx+'Player.class'
level=pfx+'level/Level.class'
server=pfx+'Server.class'
manager=pfx+'level/generator/ChunkGenerationManager.class'
helper674={pfx+'NexuzChunkDeliveryPolicy'+x+'.class' for x in ('','$Track','$Column')}
helper677={pfx+'SafeInitialSpawn.class'}
helper675={pfx+'level/generator/NearHolePriority'+x+'.class' for x in ('','$Hole','$Selection')}
def compiled(dirname):
 d=root/dirname
 assert not any(f.is_symlink() for f in d.rglob('*'))
 return {f.relative_to(d).as_posix():f.read_bytes() for f in d.rglob('*.class')}
a=compiled('stage679-674')
b=compiled('stage679-677')
c=compiled('stage679-merged')
assert set(a)==helper674|{player,level}
assert set(b)==helper677|{player,server}
assert set(c)=={player}
changes={player:c[player],level:a[level],server:b[server],**{k:a[k] for k in helper674},**{k:b[k] for k in helper677}}
sha=lambda b:hashlib.sha256(b).hexdigest()
def image(path):
 with zipfile.ZipFile(path) as z:
  assert len(z.namelist())==len(set(z.namelist()))
  return {n:sha(z.read(n)) for n in z.namelist()}
original=image(old);mid=image(jar)
assert set(mid)-set(original)==helper675 and set(original)<=set(mid)
assert {n for n in original if original[n]!=mid[n]}=={manager}
assert not (helper674|helper677)&set(mid)
assert mid[player]=='a7538f964dfca2a51b5817aadca0e9c1b7504460dcb6fb252873882868944564'
assert mid[server]=='f5652067d46d89cbc1d04c8b9407d8b05a642c2ebae9646b60b9dbd2e955b7e2'
overlay(jar,target,changes)
result=image(target)
assert set(result)-set(original)==helper674|helper677|helper675 and set(original)<=set(result)
assert {n for n in original if original[n]!=result[n]}=={manager,player,level,server}
assert all(result[n]==sha(b) for n,b in changes.items()) and result[manager]==mid[manager]
proof={'scope':'native standalone no auth, no source reach or generation-journal overlay',
 'oldCoreSHA256':sha(old.read_bytes()),'newCoreSHA256':sha(target.read_bytes()),
 'changed':{n:{'old':original[n],'new':result[n]} for n in sorted({manager,player,level,server})},
 'added':{n:result[n] for n in sorted(helper674|helper677|helper675)},
 'unchangedOriginalEntries':len(original)-4,'runtimeAcceptance':False}
(root/'stage679-core-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
target.replace(jar)
print('P121_STAGE679_CORE_EXACT',json.dumps(proof,sort_keys=True))
