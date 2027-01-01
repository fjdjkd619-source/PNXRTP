"""Exact final test-only core delta: one Level tick method, one BlockLeaves native method, four guard helper classes."""
from pathlib import Path
import hashlib,json,runpy,subprocess,zipfile
P=Path('recovery-r16/candidates/stage671-nexuz-hardware-kit/overlay-core.py')
assert subprocess.check_output(['git','hash-object',str(P)],text=True).strip()=='9240e1c7774c8ad4fb0356d880361fd4427fea11'
overlay=runpy.run_path(str(P))['overlay']
root=Path('build-candidate')
jar=root/'production-candidate-core.jar'; target=root/'stage680-composed-core.jar'
level='org/powernukkitx/level/Level.class'
leaf='org/powernukkitx/block/BlockLeaves.class'
prefix='org/powernukkitx/block/LeafDecayBoundary'
helper={prefix+n+'.class' for n in ('','$Pos','$Intent','$Bag')}
def compiled(dirname):
 d=root/dirname
 assert not any(f.is_symlink() for f in d.rglob('*'))
 return {f.relative_to(d).as_posix():f.read_bytes() for f in d.rglob('*.class')}
donor=compiled('stage680-leaf-donor');merged=compiled('stage680-merged')
assert set(merged)=={level,leaf}
assert helper<=set(donor) and leaf in donor
# If javac emits an original compiler-generated sibling, never copy it; only its
# original baseline remains. Any other unexpected compiled path is a hard failure.
siblings=set(donor)-helper-{leaf}
assert all(n.startswith(leaf[:-6]+'$') for n in siblings),siblings
sha=lambda b:hashlib.sha256(b).hexdigest()
def image(path):
 with zipfile.ZipFile(path) as z:
  assert len(z.namelist())==len(set(z.namelist()))
  return {n:sha(z.read(n)) for n in z.namelist()}
old=image(jar);frozen=image(Path('ready/powernukkitx.jar'))
assert old[level]=='96a92eda3a71c7428dab3384ccb2626bdb99df7001e2133ffb474f75b68e10dc'
assert old[leaf]==frozen[leaf] and siblings<=set(old)
assert not helper&set(old)
for n in siblings:assert old[n]==frozen[n]
changes={**merged,**{n:donor[n] for n in helper}}
overlay(jar,target,changes)
new=image(target)
assert set(new)-set(old)==helper and set(old)<=set(new)
assert {n for n in old if old[n]!=new[n]}=={level,leaf}
assert all(new[n]==sha(b) for n,b in changes.items())
proof={'scope':'only native onUpdate leaf guard and owner tick, no adapter/WAL/ACK override or fixture runtime flags',
 'oldCoreSHA256':sha(jar.read_bytes()),'newCoreSHA256':sha(target.read_bytes()),
 'changed':{n:{'old':old[n],'new':new[n]} for n in sorted(merged)},
 'added':{n:new[n] for n in sorted(helper)},'retainedOriginalSiblings':sorted(siblings),
 'unchangedOriginalEntries':len(old)-2,'runtimeAcceptance':False}
(root/'stage680-core-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
target.replace(jar)
print('P121_STAGE680_CORE_EXACT',json.dumps(proof,sort_keys=True))
